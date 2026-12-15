#include "rmx/Engine.h"
#include "rmx/FactoryDrums.h"
#include "rmx/SampleReader.h"

namespace rmx {
namespace {
// Only performance controls are interpolated per sample. User selectors and
// other discrete settings are consumed once per block, including on the MCU.
constexpr std::array smoothedParameters{Param::InputGain,Param::OutputGain,Param::Low,Param::Mid,Param::High,
    Param::SceneDepth,Param::SceneTime,Param::SceneResonance,Param::XLevel,Param::XPitch,Param::SamplerMute,Param::ReleaseAmount};
float db(float x) noexcept { return std::pow(10.f,x/20.f); }
Stereo finite(Stereo x) noexcept { return {std::isfinite(x.l)?std::clamp(x.l,-16.f,16.f):0, std::isfinite(x.r)?std::clamp(x.r,-16.f,16.f):0}; }
void approach(float& value,float target,float alpha) noexcept {
    value+=(target-value)*alpha;
    // Float one-pole smoothers can otherwise stall just short of 0/1,
    // leaking a dry source through a fully engaged release or bypass.
    if(std::abs(target-value)<1e-4f) value=target;
}
float level(Stereo x) noexcept { return std::max(std::abs(x.l),std::abs(x.r)); }
}
void Engine::prepare(double sampleRate,uint32_t maxBlock) {
    sr=std::clamp(sampleRate,8000.,192000.);
    const auto block=std::clamp<size_t>(maxBlock,1,CalibratedReverbDown::maximumCallbackFrames);
    sceneOutput.assign(block,{});outputFrames.assign(block,{});parallelOutput.assign(block,{});
    sourceFrames.assign(block,{});drumCues.assign(block,{});
    if(sr==48000){reverbDown.prepare(block);reverbUp.prepare(block);factoryRelease.prepare();}
    const auto capacity=static_cast<size_t>(sr*16)+4;
    if(sr==48000)history.attach(factoryRelease.legacyStorage());else history.prepare(capacity);
    sceneProcessor.prepare(sr);
    if(sr==48000)factorySpiral.prepare(sceneProcessor.loanableEchoStorage(),sceneProcessor.loanableSpiralStorage());
    for(auto& isolator:isolators) isolator.prepare(sr);
    if(sr==48000){
        std::array<std::span<Stereo>,12> storage{};
        for(size_t i=0;i<isolators.size();++i){const auto available=isolators[i].loanableStorage();std::copy(available.begin(),available.end(),storage.begin()+static_cast<std::ptrdiff_t>(i*6));}
        factoryTrans.prepare(storage);factoryCut.prepare(factoryTrans);
    }
    // Eight beats at the slowest supported tempo require twelve seconds.
    capturedRoll.assign(static_cast<size_t>(sr*60/40*xPadBeatValues.back())+4,{});
    smoothing=1-std::exp(-1.f/static_cast<float>(sr*.008));
    protectionRelease=1-std::exp(-1.f/static_cast<float>(sr*.05));
    tempoTracker.prepare(sr);
    reset();
}
void Engine::reset() noexcept {
    sceneProcessor.reset(); history.reset(); rollInput={}; rollInputMix=0;
    factorySpiral.reset();reverbDown.reset();reverbUp.reset();routingCollected={};routingPending={};scenePending={};
    scenePadPending={};unselectedPadPending={};
    routingReceived=routingAvailable=routingHead=0;routingAge=0;routingFade=0;
    coldSceneType=-1;coldEffect=coldMix=coldMixStep=coldDirectStep=0;coldDirect=coldTarget=1;
    for(auto& isolator:isolators) isolator.reset();
    voices={}; sequence.clear();
    factoryRelease.reset();factoryReleaseEnabled=false;factoryGate.reset();factoryTrans.reset();factoryCut.reset();
    factoryDrums.reset();factoryRoll.reset();factorySequence.clear();factoryRollPlaying=true;factoryPreviousHold=factoryPreviousQuantize=factoryPreviousSequence=releaseSceneBypass=false;pendingDrumCue={};factoryMask=0;
    sourceRouteGain=sourceRouteTarget=sourceRouteStep={};sourceRouteRemaining=0;sourceRouteReady=false;
    sceneSelection={};
    frame=0; beat=0; bpm=params.get(Param::Tempo); lastTap=0;
    rollPad=-1; selectedPad=0; sourceRoll=false; capturedLength=0; captureCopied=0; capturePosition=0;
    rollNext=0; rollStart=0; releaseRead=0; releaseAge=0; nudgeDirection=0; nudgeOffset=0; tapIntervals={}; tapCount=0; tapIndex=0; tapped=false;
    previousRelease=false; previousOverdub=false;
    bypassMix=params.get(Param::Bypass); sceneMix=0; releaseMix=0;
    p=params.snapshot(); smooth=p;
    protectionGain=1;meters.protectionGain.store(1,std::memory_order_relaxed);
    isolateInputMix=(get(Param::IsolateSource)==0||get(Param::IsolateSource)==2)?1.f:0.f;
    isolatePadMix=(get(Param::IsolateSource)==1||get(Param::IsolateSource)==2)?1.f:0.f;
    sceneInputMix=(get(Param::SceneSource)==0||get(Param::SceneSource)==2)?1.f:0.f;
    scenePadMix=(get(Param::SceneSource)==1||get(Param::SceneSource)==2)?1.f:0.f;
    tempoTracker.reset(); autoPhaseSlew=0; wasExternalSync=false;
    Event e; while(queue.pop(e)) {}
}
bool Engine::enqueue(Event e) noexcept {
    e=captureEvent(e);
    if(queue.push(e)) return true;
    meters.droppedEvents.fetch_add(1,std::memory_order_relaxed); return false;
}
Event Engine::captureEvent(Event e)const noexcept {
    if(e.type==EventType::Trigger||e.type==EventType::SelectPad) {
        if(e.bank==255)e.bank=static_cast<uint8_t>(params.get(Param::Bank));
        if(e.source==255)e.source=static_cast<uint8_t>(params.get(Param::SampleSource));
    }
    return e;
}
void Engine::set(Param parameter,float value) noexcept {
    params.set(parameter,value); p[static_cast<size_t>(parameter)]=params.get(parameter);
}
bool Engine::trigger(int pad,float velocity,int bank,int source,bool toggleLoop) noexcept {
    selectedPad=pad%4;
    const bool internal=(source<0?static_cast<int>(get(Param::SampleSource)):source)==0;
    if(internal&&(factoryMask&(1u<<(pad%4)))){
        pendingDrumCue.trigger|=static_cast<uint8_t>(1u<<(pad%4));pendingDrumCue.velocity[pad%4]=std::clamp(velocity,0.f,1.f);return false;
    }
    const int slot=internal?16+pad%4:(bank<0?static_cast<int>(get(Param::Bank)):bank%4)*4+pad%4;
    Voice* voice=&voices[0];
    for(auto& v:voices) { if(v.slot<0) { voice=&v; break; } if(v.age>voice->age) voice=&v; }
    if(samples&&!internal&&samples->slots[slot].playback.loop&&validSamplePlayback(slot,samples->slots[slot].playback))
        for(auto& v:voices)if(v.slot==slot) {
            if(toggleLoop) {stopSample(pad,bank<0?static_cast<int>(get(Param::Bank)):bank,1);return true;}
            voice=&v;break;
        }
    *voice={slot,0,std::clamp(velocity,0.f,1.f),0,{}};
    if(internal) {
        const auto setting=[&](Param first) {return get(static_cast<Param>(static_cast<unsigned>(first)+pad%4));};
        constexpr float decayRates[]{9,15,12,38};
        constexpr float decayFactors[]{1.7f,1,.62f};
        const auto decay=static_cast<size_t>(setting(Param::KickDecay));
        const bool tight=setting(Param::KickEnvelope)>.5f;
        voice->envelope=db(setting(Param::KickGain));
        voice->envelopeStep=std::exp(-(decayRates[pad%4]*(decayFactors[decay]-1)+(tight?3.f:0.f))/static_cast<float>(sr));
        voice->punch=tight?.35f:0.f;voice->punchStep=std::exp(-1.f/static_cast<float>(sr*.012));
    }
    return false;
}
void Engine::stopSample(int pad,int bank,int source) noexcept {
    if(source==0)stopFactoryDrums(static_cast<uint8_t>(1u<<(pad%4)));
    const int slot=source==0?16+pad%4:(bank%4)*4+pad%4;
    for(auto& voice:voices)if(voice.slot==slot)voice.slot=-1;
}
void Engine::hit(int pad,float velocity,int bank,int source,bool toggleLoop) noexcept {
    if(bank<0)bank=static_cast<int>(get(Param::Bank));
    if(source<0)source=static_cast<int>(get(Param::SampleSource));
    const bool stopped=trigger(pad,velocity,bank,source,toggleLoop);
    if(get(Param::Overdub)>.5f&&source==0&&factorySequenceEligible()){
        pendingDrumCue.record|=static_cast<uint8_t>(1u<<(pad%4));return;
    }
    if(get(Param::Overdub)>.5f&&!sequence.record(beat+nudgeOffset,{static_cast<unsigned>(pad%4),static_cast<unsigned>(bank),velocity,source==0,stopped}))
        meters.droppedEvents.fetch_add(1,std::memory_order_relaxed);
}
void Engine::event(Event e) noexcept {
    switch(e.type) {
        // Hardware one-shots are immediate, including when QUANTIZE is on.
        case EventType::Trigger:
            set(Param::XSource,0);
            if(get(Param::Overdub)>.5f&&factorySequenceEligible()&&factorySequence.stripTouched())break;
            if(frame>0&&factoryRollEligible()&&(e.source==255||e.source==0))pendingDrumCue.selectPad=static_cast<uint8_t>(e.pad%4+1);
            hit(e.pad,e.velocity,e.bank==255?-1:e.bank,e.source==255?-1:e.source);break;
        case EventType::SelectPad:
            selectedPad=e.pad%4;set(Param::XSource,0);
            if(frame>0&&factoryRollEligible()&&(e.source==255||e.source==0))pendingDrumCue.selectPad=static_cast<uint8_t>(selectedPad+1);
            break;
        case EventType::RollPosition:
            pendingDrumCue.rollPosition=true;pendingDrumCue.rollBeat=static_cast<uint8_t>(xPadBeatChoice(p,get(Param::XRoll)));break;
        case EventType::RollStart: {
            if(get(Param::Overdub)>.5f&&factorySequenceEligible()){
                rollPad=-1;pendingDrumCue.rollAction=3;pendingDrumCue.rollPad=e.pad%4;
                pendingDrumCue.rollBeat=static_cast<uint8_t>(xPadBeatChoice(p,get(Param::XRoll)));break;
            }
            if(factoryRollEligible()){
                rollPad=-1;pendingDrumCue.rollAction=1;pendingDrumCue.rollPad=e.pad%4;
                pendingDrumCue.rollBeat=static_cast<uint8_t>(xPadBeatChoice(p,get(Param::XRoll)));break;
            }
            rollPad=e.pad%4; selectedPad=rollPad; rollStart=beat+nudgeOffset; if(get(Param::XSource)>.5f) sourceRoll=false;
            const double division=xPadDivision(p);
            rollNext=get(Param::Quantize)>.5f?std::ceil(rollStart/division-1e-7)*division:rollStart;
            break;
        }
        case EventType::RollStop: pendingDrumCue.rollAction=2;if(get(Param::XHold)<.5f)rollPad=-1;break;
        case EventType::ClearSequence: sequence.clear();pendingDrumCue.control|=64;break;
        case EventType::MutePad: if(factorySequenceEligible())pendingDrumCue.mute^=static_cast<uint8_t>(1u<<(e.pad%4));else sequence.toggleMute(e.pad);break;
        case EventType::DeletePad:
            sequence.erase(e.pad%4);pendingDrumCue.erase|=static_cast<uint8_t>(1u<<(e.pad%4));
            if(factorySequenceEligible())break;
            stopFactoryDrums(static_cast<uint8_t>(1u<<(e.pad%4)));
            for(auto& voice:voices) if(voice.slot>=0&&voice.slot%4==e.pad%4) voice.slot=-1;
            break;
        case EventType::Nudge: nudgeOffset+=(e.velocity<0?-1:1)/96.; break;
        case EventType::NudgeStart: nudgeDirection=e.velocity<0?-1:1; break;
        case EventType::NudgeStop: nudgeDirection=0; break;
        case EventType::Panic:
            voices={}; rollPad=-1; sourceRoll=false; sequence.clear(); nudgeDirection=0; nudgeOffset=0;
            stopFactoryDrums();
            pendingDrumCue.flush=true;pendingDrumCue.control|=64;
            set(Param::SceneOn,0); set(Param::IsolateOn,0); set(Param::ReleaseAmount,0); set(Param::Low,0); set(Param::Mid,0); set(Param::High,0); set(Param::XHold,0); set(Param::Overdub,0);
            break;
        case EventType::Tap:
            if(tapped&&frame>lastTap) {
                const double interval=(frame-lastTap)/sr;
                if(interval>=.25&&interval<=1.5) {
                    tapIntervals[tapIndex++%tapIntervals.size()]=interval; tapCount=std::min(tapCount+1,tapIntervals.size());
                    double sum=0; for(size_t i=0;i<tapCount;++i) sum+=tapIntervals[i];
                    bpm=60*tapCount/sum; set(Param::Tempo,static_cast<float>(bpm)); set(Param::AutoTempo,0);
                } else { tapCount=0; tapIndex=0; }
            }
            lastTap=frame; tapped=true; beat=std::floor(beat); break;
    }
}
Stereo Engine::sample() noexcept {
    Stereo out{};
    const float pitch=sm(Param::XPitch);
    const double ratio=std::pow(2.,pitch*(pitch<0?get(Param::PitchDownRange):get(Param::PitchUpRange))/(24*12.));
    for(auto& v:voices) {
        if(v.slot<0||!samples) continue;
        const auto& asset=v.slot<16?samples->slots[static_cast<size_t>(v.slot)]:samples->internal[static_cast<size_t>(v.slot-16)];
        if(asset.frames.empty()||!std::isfinite(asset.rate)||asset.rate<8000||asset.rate>192000) {v.slot=-1;continue;}
        const bool loop=v.slot<16&&asset.playback.loop&&validSamplePlayback(static_cast<size_t>(v.slot),asset.playback);
        if(v.position>=asset.frames.size()) {
            if(loop)v.position=std::fmod(v.position,static_cast<double>(asset.frames.size()));
            else {v.slot=-1;continue;}
        }
        const auto index=static_cast<size_t>(v.position);
        const float fadeIn=std::min(1.f,(static_cast<float>(v.age)+1)/std::min(v.slot>=16?size_t{4}:size_t{32},asset.frames.size()));
        const float fadeOut=loop?1.f:std::min(1.f,static_cast<float>(asset.frames.size()-index)/std::min(size_t{64},asset.frames.size()));
        const double pitchStep=ratio*asset.rate/sr;
        const Stereo value=loop?v.stretch.process(asset.frames,v.position,pitchStep,
            asset.rate/sr*bpm/asset.playback.bpm,sr,asset.rate):
            readOneShot(asset.frames,v.position,pitchStep);
        out=out+value*(v.velocity*fadeIn*fadeOut*v.envelope*(1+v.punch));
        v.envelope*=std::max(0.f,1+(v.envelopeStep-1)*static_cast<float>(ratio));
        v.punch*=std::max(0.f,1+(v.punchStep-1)*static_cast<float>(ratio));
        if(!loop)v.position+=pitchStep;
        if(v.age<std::numeric_limits<uint32_t>::max())++v.age;
    }
    Stereo roll{};
    if(sourceRoll&&capturedLength>1) {
        if(captureCopied<capturedLength) {
            // The hardware records FROM the touch, not the preceding audio.
            // Monitor live input during the first pass; then repeat that fixed
            // capture. There is no moving recapture on subsequent repetitions.
            capturedRoll[captureCopied++]=rollInput; roll=rollInput;
        } else {
            const auto i=static_cast<size_t>(capturePosition)%capturedLength;
            const float fade=std::min(1.f,static_cast<float>(i)/32.f)*std::min(1.f,static_cast<float>(capturedLength-i)/32.f);
            roll=mix(capturedRoll[i],capturedRoll[(i+1)%capturedLength],static_cast<float>(capturePosition-std::floor(capturePosition)))*fade;
            capturePosition=std::fmod(capturePosition+ratio,static_cast<double>(capturedLength));
        }
    }
    return out*(sm(Param::XLevel)*(1-sm(Param::SamplerMute)))+roll*rollInputMix;
}
Stereo Engine::isolate(Stereo x,size_t bus) noexcept {
    isolators[bus].tempo(bpm);
    return isolators[bus].process(x,{sm(Param::Low),sm(Param::Mid),sm(Param::High)},beat+nudgeOffset);
}
Stereo Engine::scene(Stereo x) noexcept {
    return sceneProcessor.process(x,sm(Param::SceneDepth),sm(Param::SceneTime),sm(Param::SceneResonance),sceneMix,bpm,beat,peak(rollInput));
}
Engine::ReleaseFrame Engine::releaseControls() noexcept {
    const bool active=get(Param::ReleaseAmount)>.005f;
    const bool start=active&&!previousRelease;
    if(!active&&previousRelease) {
        if(get(Param::ReleaseKeepScene)<.5f) {set(Param::SceneOn,0);pendingDrumCue.control|=128;}
        if(get(Param::ReleaseKeepIsolate)<.5f) { set(Param::Low,0); set(Param::Mid,0); set(Param::High,0); }
        if(get(Param::ReleaseKeepSampler)<.5f) {
            set(Param::XHold,0); set(Param::Overdub,0); rollPad=-1; sourceRoll=false; voices={}; sequence.clear();
            stopFactoryDrums();
            // Consume the sampler reset on the shared command clock too;
            // a long callback must not replay a recorded hit after the stop.
            pendingDrumCue.control=static_cast<uint8_t>((pendingDrumCue.control|64u|16u|1u)&~32u);
            factoryPreviousSequence=factoryPreviousHold=false;
        }
    }
    previousRelease=active;
    approach(releaseMix,static_cast<float>(active),smoothing);
    return {bpm,sm(Param::ReleaseAmount),get(Param::ReleaseTime),releaseMix,
            static_cast<int>(get(Param::ReleaseType)),active,start};
}
Stereo Engine::release(Stereo x,const ReleaseFrame& controls) noexcept {
    if(controls.start){releaseAge=0;releaseRead=0;}
    Stereo wet{};
    if(controls.active||controls.mix>.0001f) {
        const float lever=controls.amount;
        const double duration=std::max(.05,static_cast<double>(controls.time)*60/controls.bpm)*(2.5-1.5*lever)*sr;
        const int type=controls.type;
        if(type==0) { releaseRead+=1+lever*3*std::exp(-releaseAge/duration); wet=history.read(releaseAge+releaseRead+1)*static_cast<float>(std::exp(-releaseAge/(duration*2))); }
        else if(type==1) { const double length=std::min(sr*8.,sr*60/controls.bpm*(lever<.5?1.:lever<.85?.5:.25)); wet=history.read(releaseAge+length-std::fmod(releaseAge,length))*static_cast<float>(std::pow(.35+.3*lever,releaseAge/length)); }
        else { const double speed=std::max(0.,1-releaseAge/duration); releaseRead+=speed; wet=history.read(releaseAge-releaseRead+2)*static_cast<float>(speed); }
        ++releaseAge;
    }
    history.push(x);
    return mix(x,wet,controls.mix);
}

unsigned Engine::latencySamples() const noexcept {
    return sr==48000?32:0;
}

void Engine::renderSharedSources(size_t count,int type,bool coldProfile,bool measuredDown,bool measuredUp,bool measuredSpiral,bool rawSpiral,
                                CalibratedReverbDown::Controls downControls,CalibratedReverbUp::Controls upControls,CalibratedSpiral::Controls spiralControls) noexcept {
    // Untouched startup slots follow the original callback's passthrough
    // ordering. All generated audio and parallel buses share one output FIFO.
    for(size_t i=0;i<count;++i){sceneOutput[i]=sourceFrames[i].input+sourceFrames[i].legacy;parallelOutput[i]={sourceFrames[i].raw,{},sourceFrames[i].wetDry,factoryReleaseEnabled};}
    downControls.enabled=measuredDown&&sourceFrames[0].sceneEnabled;reverbDown.setControls(downControls);reverbDown.beginProcessing();
    upControls.enabled=measuredUp&&sourceFrames[0].sceneEnabled;reverbUp.setControls(upControls);reverbUp.beginProcessing();
    for(size_t start=0;start<count;){
        const auto& cue=drumCues[start];
        if(cue.stop&(1u<<factoryRoll.instrument()))factoryRoll.stop(true);
        if(cue.control&64)factorySequence.clearPattern();
        if(cue.control&128)releaseSceneBypass=true;
        if(cue.control&16)factorySequence.enable((cue.control&32)!=0);
        factorySequence.quantize(factoryPreviousQuantize);
        factorySequence.toggleMute(cue.mute);factorySequence.erase(cue.erase);
        factorySequence.record(cue.record,cue.velocity,factoryRoll.currentBeat());
        if(cue.control&4)factoryRoll.setQuantize((cue.control&8)!=0);
        if(cue.control&1)factoryRoll.setHold((cue.control&2)!=0);
        if(cue.rollPosition){
            factorySequence.stripDivision(cue.rollBeat);
            if(factoryRoll.position())factoryDrums.trigger(factoryRoll.instrument());
        }
        if(cue.selectPad)factoryRoll.select(cue.selectPad-1);
        if(cue.rollAction==2){factoryRoll.release();factorySequence.strip(cue.rollBeat,false);}
        else if(cue.rollAction==3)factorySequence.strip(cue.rollBeat,true);
        else if(cue.rollAction==1&&factoryRoll.start(cue.rollPad,xPadBeatValues[cue.rollBeat]))factoryDrums.trigger(cue.rollPad);
        for(unsigned pad=0;pad<4;++pad){
            if(cue.stop&(1u<<pad))factoryDrums.stop(pad);
            if((cue.trigger&(1u<<pad))&&!(cue.selectPad&&factoryRoll.selectOnly()))factoryDrums.trigger(pad,cue.velocity[pad]);
        }
        if(cue.flush)for(size_t i=0;i<32;++i){
            scenePending[i]=scenePending[i]-scenePadPending[i];routingPending[i].unselected=routingPending[i].unselected-unselectedPadPending[i];
            scenePadPending[i]=unselectedPadPending[i]={};
        }
        factoryDrums.beginProcessing();
        size_t end=start+1;while(end<count&&!drumCues[end].trigger&&!drumCues[end].stop&&!drumCues[end].flush&&!drumCues[end].selectPad&&!drumCues[end].rollAction&&!drumCues[end].rollPosition&&!drumCues[end].control&&!drumCues[end].record&&!drumCues[end].mute&&!drumCues[end].erase)++end;
        size_t read=start,written=start;
        while(read<end){
            const auto take=std::min(32-routingReceived,end-read);
            std::copy_n(sourceFrames.begin()+static_cast<std::ptrdiff_t>(read),take,routingCollected.begin()+static_cast<std::ptrdiff_t>(routingReceived));
            read+=take;routingReceived+=take;
            const auto emit=std::min(routingAvailable,end-written);
            std::copy_n(scenePending.begin()+static_cast<std::ptrdiff_t>(routingHead),emit,sceneOutput.begin()+static_cast<std::ptrdiff_t>(written));
            std::copy_n(routingPending.begin()+static_cast<std::ptrdiff_t>(routingHead),emit,parallelOutput.begin()+static_cast<std::ptrdiff_t>(written));
            written+=emit;routingAvailable-=emit;routingHead+=emit;
            if(routingReceived==32){generateSharedBlock(type,coldProfile,measuredDown,measuredUp,measuredSpiral,rawSpiral,downControls,upControls,spiralControls);routingReceived=0;routingAvailable=32;routingHead=0;}
        }
        start=end;
    }
}
void Engine::generateSharedBlock(int type,bool coldProfile,bool measuredDown,bool measuredUp,bool measuredSpiral,bool rawSpiral,
                                CalibratedReverbDown::Controls downControls,CalibratedReverbUp::Controls upControls,CalibratedSpiral::Controls spiralControls) noexcept {
    std::array<Stereo,32> drums{},selected{},generated{},discard{},spiralSource{};
    std::array<float,32> inputGains{};
    auto& selection=sceneSelection;
    const bool transitioning=selection.eligible&&selection.active;
    if(transitioning){
        type=selection.selected;
        measuredDown=type==9;measuredUp=type==4;measuredSpiral=type==3||type==8;rawSpiral=true;
        coldProfile=(type==0||type==1||type==5||type==6||type==7)&&(type==1||get(Param::SceneResonance)==0);
        sceneProcessor.configure(SceneSettings{type});spiralControls.direction=type==8?1:0;
        const float wetTarget=selection.requested==selection.selected?1.f:0.f;
        if(selection.wetTarget!=wetTarget){selection.wetTarget=wetTarget;selection.wetStep=(wetTarget-selection.wet)*.00625f;selection.wetRemaining=160;}
        const float inputTarget=selection.previousEnabled?1.f:0.f;
        if(selection.initialize==2&&(type==1||type==7)){selection.input=0;selection.inputTarget=-1;}
        if(selection.inputTarget!=inputTarget){selection.inputTarget=inputTarget;selection.inputStep=(inputTarget-selection.input)*.00625f;selection.inputRemaining=160;}
        for(auto& value:inputGains){selection.input+=selection.inputStep;value=selection.input;if(selection.inputRemaining&&!--selection.inputRemaining){selection.input=selection.inputTarget;selection.inputStep=0;}}
    }
    sceneProcessor.setStorageLoaned(measuredSpiral,rawSpiral);factorySpiral.setStorageState(measuredSpiral,rawSpiral);
    if(transitioning&&selection.initialize==2){
        sceneProcessor.restartSelectedEffect();
        if(measuredUp){upControls.enabled=true;reverbUp.setControls(upControls);reverbUp.startSelected();}
        if(measuredDown){downControls.enabled=true;reverbDown.setControls(downControls);reverbDown.startSelected();}
        if(measuredSpiral){factorySpiral.setControls(spiralControls);factorySpiral.startSelected(type==8);}
    }
    if(factoryRoll.advance(routingCollected[0].bpm))factoryDrums.trigger(factoryRoll.instrument());
    factoryDrums.setMuteMask(factorySequence.muteMask());
    factorySequence.advance(factoryRoll.currentBeat(),factoryRollPlaying,[&](unsigned pad,float velocity){factoryDrums.trigger(pad,velocity);});
    factoryDrums.generateBlock(drums);
    std::array<std::array<float,4>,32> routes{};
    const bool measuredRouting=get(Param::UserSettings)<.5f;
    if(measuredRouting){
        const int source=static_cast<int>(get(Param::SceneSource));
        const float input=source==0||source==2?1.f:0.f,pads=source==1||source==2?1.f:0.f;
        const std::array<float,4> target{1-input,1-pads,input,pads};
        if(!sourceRouteReady){sourceRouteGain=sourceRouteTarget=target;sourceRouteReady=true;}
        if(target!=sourceRouteTarget){
            sourceRouteTarget=target;
            for(unsigned i=0;i<4;++i)sourceRouteStep[i]=(target[i]-sourceRouteGain[i])*.00625f;
            sourceRouteRemaining=160;
        }
        for(auto& route:routes){
            for(unsigned i=0;i<4;++i)sourceRouteGain[i]+=sourceRouteStep[i];
            route=sourceRouteGain;
            if(sourceRouteRemaining&&!--sourceRouteRemaining){sourceRouteGain=sourceRouteTarget;sourceRouteStep={};}
        }
    }else sourceRouteReady=false;
    // One selected source drives the nonlinear detector and processor. It is
    // already on the shared source fade, before Scene's generated-source input.
    const bool useFactoryGate=get(Param::UserSettings)<.5f&&get(Param::IsolateMode)==3
        &&get(Param::IsolateSource)==get(Param::SceneSource);
    const bool useFactoryTrans=get(Param::UserSettings)<.5f&&get(Param::IsolateMode)==2
        &&get(Param::IsolateSource)==get(Param::SceneSource)
        &&get(Param::AutoTempo)<.5f&&get(Param::Tempo)==120;
    const bool useFactoryCut=get(Param::UserSettings)<.5f&&get(Param::IsolateMode)==1
        &&get(Param::IsolateSource)==get(Param::SceneSource)
        &&get(Param::AutoTempo)<.5f&&get(Param::Tempo)==120;
    const bool useFactoryIsolator=useFactoryGate||useFactoryTrans||useFactoryCut;
    // Cut/Add and Trans/Roll are exclusive owners of the legacy Isolator rings.
    for(auto& isolator:isolators)isolator.setStorageLoaned(useFactoryTrans||useFactoryCut);
    factoryTrans.setStorageActive(useFactoryTrans);factoryCut.setStorageActive(useFactoryCut);
    std::array<unsigned,3> rawBands{};
    for(unsigned band=0;band<3;++band)rawBands[band]=static_cast<unsigned>(std::clamp(
        static_cast<int>(std::lround((get(static_cast<Param>(static_cast<unsigned>(Param::Low)+band))+1)*127.5f)),0,255));
    factoryGate.setControls(rawBands,useFactoryGate&&get(Param::IsolateOn)>.5f);
    factoryTrans.setControls(rawBands,useFactoryTrans&&get(Param::IsolateOn)>.5f);
    factoryCut.setControls(rawBands,useFactoryCut&&get(Param::IsolateOn)>.5f);
    std::array<Stereo,32> gateSource{},gateOutput{};
    float gateFade=routingFade;auto gateAge=routingAge;
    for(size_t i=0;i<32;++i){
        float gain=1;if(gateAge++<160){gateFade+=.00625f;gain=gateFade;}
        const auto& source=routingCollected[i];
        const Stereo routed{(source.input.l*gain)*gain,(source.input.r*gain)*gain};
        const auto pads=source.legacy*gain+drums[i]*source.mute;
        const bool shared=measuredRouting&&get(Param::IsolateSource)==get(Param::SceneSource);
        gateSource[i]=routed*(shared?routes[i][2]:source.isoInput)+pads*(shared?routes[i][3]:source.isoPad);
    }
    std::array<float,32> noiseDetector{};
    const bool noiseSidechain=type==2&&get(Param::UserSettings)>.5f&&get(Param::NoiseWave)==4&&get(Param::NoiseModMode)==0;
    factoryGate.process(gateSource,gateOutput,noiseSidechain?std::span<float>(noiseDetector):std::span<float>{});
    sceneProcessor.setNoiseSidechain(noiseDetector,factoryGate.lowThreshold(),noiseSidechain);
    std::array<Stereo,32> transOutput{};factoryTrans.process(gateSource,transOutput);
    std::array<Stereo,32> cutOutput{};factoryCut.process(gateSource,cutOutput);
    const auto& factoryIsolated=useFactoryCut?cutOutput:useFactoryTrans?transOutput:gateOutput;
    if(routingAge==0)coldSceneType=coldProfile&&routingCollected[0].sceneEnabled?type:-1;
    if(type!=coldSceneType||!coldProfile)coldSceneType=-1;
    for(size_t i=0;i<32;++i){
        const auto& source=routingCollected[i];
        const float sceneInput=measuredRouting?routes[i][2]:source.sceneInput,scenePad=measuredRouting?routes[i][3]:source.scenePad;
        const float dryInput=measuredRouting?routes[i][0]:1-source.sceneInput,dryPad=measuredRouting?routes[i][1]:1-source.scenePad;
        const bool shared=measuredRouting&&get(Param::IsolateSource)==get(Param::SceneSource);
        float gain=1;if(routingAge<160){routingFade+=.00625f;gain=routingFade;}
        const auto frame=routingAge++;
        auto fade=[gain](Stereo x){return Stereo{(x.l*gain)*gain,(x.r*gain)*gain};};
        Stereo input=source.input,pads=source.legacy*gain+drums[i]*source.mute;
        isolators[0].tempo(source.bpm);isolators[1].tempo(source.bpm);
        const auto legacyInput=isolators[0].process(input,source.bands,source.beat);
        const auto legacyPads=isolators[1].process(pads,source.bands,source.beat);
        if(!useFactoryIsolator){
            input=mix(input,legacyInput,(shared?routes[i][2]:source.isoInput)*source.isoEnabled);
            pads=mix(pads,legacyPads,(shared?routes[i][3]:source.isoPad)*source.isoEnabled);
        }
        const auto routed=fade(input);selected[i]=input*sceneInput;generated[i]=pads*scenePad;
        if(useFactoryIsolator){selected[i]={};generated[i]=factoryIsolated[i];}
        unselectedPadPending[i]=pads*dryPad;
        // Only the fully dry send is a removable pad stem. Scene-off can
        // still have a nonzero smoother and already-processed queued audio.
        scenePadPending[i]=!useFactoryIsolator&&!measuredDown&&!measuredUp&&!measuredSpiral&&source.sceneMix==0?generated[i]:Stereo{};
        routingPending[i]={fade(source.raw),routed*dryInput+unselectedPadPending[i],fade(source.wetDry)};
        const auto send=useFactoryIsolator?factoryIsolated[i]:routed*sceneInput+generated[i];spiralSource[i]=send;
        if(!measuredDown&&!measuredUp&&!measuredSpiral){
            // The identified initial activation is separate from later
            // gestures. Once disabled, keep the ordinary control smoother.
            if(!source.sceneEnabled)coldSceneType=-1;
            const bool cold=coldSceneType==type&&coldProfile&&source.sceneEnabled;
            const bool first=cold&&frame<32;
            if(cold&&frame>=32&&frame<192)coldEffect=std::min(1.f,coldEffect+.00625f);
            if(frame>=192)coldEffect=1;
            const bool filterMotion=coldProfile&&(type==0||type==1||type==5||type==6||type==7);
            const auto steady=sceneProcessor.process(send,filterMotion?routingCollected.back().depth:source.depth,
                filterMotion?routingCollected.back().time:source.time,source.resonance,transitioning?inputGains[i]:cold?1.f:source.sceneMix,
                source.bpm,source.beat,source.sidechain,cold?coldEffect:1,first,transitioning,transitioning&&(selection.requested!=selection.selected||!source.sceneEnabled),selection.previousEnabled);
            auto result=steady;
            if(cold){
                if(first){coldMix+=.00625f;result=send;}
                else if(frame<224){
                    if(frame==32){
                        const int raw=std::clamp(static_cast<int>(std::floor(source.depth*255+1.e-4f)),0,255);
                        const float position=std::clamp(1.f-(raw-3)*(type==7?1.f/126:1.f/63),0.f,1.f);
                        coldTarget=(type==0||type==1)?1.f:position*position;
                        coldDirectStep=(coldTarget-coldDirect)*.00625f;coldMixStep=(1-coldMix)*.00625f;
                    }
                    if(frame==64)coldDirectStep=(coldTarget-coldDirect)*.00625f;
                    coldDirect+=coldDirectStep;if(frame<192)coldMix+=coldMixStep;
                    result=send*coldDirect+(steady-send*coldTarget)*coldMix;
                    if(frame==191)coldMix=1;
                    if(frame==223)coldDirect=coldTarget;
                }
            }
            scenePending[i]=result;
        }
    }
    factorySpiral.recordRaw(spiralSource);spiralControls.enabled=measuredSpiral&&routingCollected.back().sceneEnabled;factorySpiral.setControls(spiralControls);factorySpiral.setTempo(routingCollected.back().bpm);
    if(measuredSpiral)factorySpiral.process(spiralSource,scenePending);
    downControls.enabled=measuredDown&&routingCollected.back().sceneEnabled;reverbDown.setControls(downControls);
    upControls.enabled=measuredUp&&routingCollected.back().sceneEnabled;reverbUp.setControls(upControls);
    if(!reverbDown.processGeneratedBlock(selected,generated,measuredDown?std::span<Stereo,32>(scenePending):std::span<Stereo,32>(discard))&&measuredDown)scenePending={};
    if(!reverbUp.processGeneratedBlock(selected,generated,measuredUp?std::span<Stereo,32>(scenePending):std::span<Stereo,32>(discard))&&measuredUp)scenePending={};
    if(transitioning){
        // The common return gain is independent of the effect's direct level.
        // Keeping an unconditional dry signal here leaks through HPF/LPF.
        const float base=(type==0||type==5||type==6||type==7)?sceneProcessor.dryCoefficient():1.f;
        const float directTarget=selection.previousEnabled?base:1.f;
        if(selection.directTarget!=directTarget||selection.initialize){selection.directTarget=directTarget;selection.directStep=(directTarget-selection.direct)*.00625f;selection.directRemaining=160;}
        if(selection.initialize)--selection.initialize;
        for(size_t i=0;i<32;++i){
            selection.wet+=selection.wetStep;selection.direct+=selection.directStep;
            scenePending[i]=spiralSource[i]*selection.direct+(scenePending[i]-spiralSource[i]*base)*selection.wet;
            if(selection.wetRemaining&&!--selection.wetRemaining){selection.wet=selection.wetTarget;selection.wetStep=0;}
            if(selection.directRemaining&&!--selection.directRemaining){selection.direct=selection.directTarget;selection.directStep=0;}
        }
        if(selection.wet==0&&selection.selected!=selection.requested){selection.selected=selection.requested;selection.initialize=2;coldSceneType=-1;}
        selection.previousEnabled=routingCollected.back().sceneEnabled;
    }
    // Release's Default return turns off the complete Scene contribution,
    // including already ringing returns. An ordinary Scene button-off keeps
    // its tails. Carry this action on the common source clock, then leave it
    // when the user enables a Scene effect again.
    if(releaseSceneBypass){
        if(routingCollected.back().sceneEnabled)releaseSceneBypass=false;
        else scenePending=spiralSource;
    }
    for(size_t i=0;i<32;++i){routingPending[i].factoryRelease=factoryReleaseEnabled;}
    if(factoryReleaseEnabled){
        std::array<Stereo,32> released{};factoryRelease.process(scenePending,released,routingCollected[0].bpm);scenePending=released;
    }
}
void Engine::detectTempo(Stereo x) noexcept {
    tempoTracker.process(x.l,x.r);
    if(frame%256==0) {
        meters.confidence.store(tempoTracker.certainty(),std::memory_order_relaxed);
        if(get(Param::AutoTempo)>.5f&&tempoTracker.certainty()>.15f) bpm=tempoTracker.bpm();
        autoPhaseSlew=get(Param::AutoTempo)>.5f&&get(Param::Quantize)>.5f&&tempoTracker.phaseLocked()?tempoTracker.phaseSlew(beat):0;
    }
}
void Engine::process(const float* left,const float* right,float* outL,float* outR,uint32_t frames,Transport transport,std::span<const Event> events) noexcept {
    if(!frames) return;
    if(outputFrames.empty()){std::fill_n(outL,frames,0);std::fill_n(outR,frames,0);return;}
    p=params.snapshot();
    transport.synced=transport.synced&&std::isfinite(transport.bpm)&&transport.bpm>=40&&transport.bpm<=240;
    if(wasExternalSync&&!transport.synced) { tempoTracker.reset();autoPhaseSlew=0;meters.confidence.store(0,std::memory_order_relaxed); }
    wasExternalSync=transport.synced;
    if(transport.synced) meters.confidence.store(1,std::memory_order_relaxed);
    if(get(Param::UserSettings)<.5f) for(size_t i=0;i<parameterCount;++i) if(parameters[i].advanced) p[i]=parameters[i].initial;
    // Hosts can restore controls after prepare and before the first callback.
    // Start from those controls instead of ramping through stale defaults;
    // that ramp otherwise leaves sample-hold effects at a different phase.
    if(frame==0){
        smooth=p;bypassMix=get(Param::Bypass);
        const auto isoSource=static_cast<int>(get(Param::IsolateSource)),fxSource=static_cast<int>(get(Param::SceneSource));
        isolateInputMix=isoSource==0||isoSource==2?1.f:0.f;isolatePadMix=isoSource==1||isoSource==2?1.f:0.f;
        sceneInputMix=fxSource==0||fxSource==2?1.f:0.f;scenePadMix=fxSource==1||fxSource==2?1.f:0.f;
    }
    if(transport.synced&&std::isfinite(transport.bpm)&&transport.bpm>=40&&transport.bpm<=240) { bpm=transport.bpm; if(std::isfinite(transport.beat)) beat=transport.beat; }
    else if(get(Param::AutoTempo)<.5f) bpm=get(Param::Tempo);
    IsolatorSettings iso;
    iso.mode=static_cast<int>(get(Param::IsolateMode));iso.lowHz=get(Param::LowCrossover);iso.highHz=get(Param::HighCrossover);
    for(unsigned b=0;b<3;++b) {
        auto value=[&](Param first){return static_cast<int>(get(static_cast<Param>(static_cast<unsigned>(first)+b)));};
        iso.minimum[b]=value(Param::IsolateMinLow);iso.maximum[b]=value(Param::IsolateMaxLow);
        iso.addPattern[b]=value(Param::AddPatternLow);iso.transPattern[b]=value(Param::TransPatternLow);iso.rollPattern[b]=value(Param::BandRollPatternLow);
        iso.gateDepth[b]=value(Param::GateDepthLow);iso.driveDepth[b]=value(Param::DriveDepthLow);
    }
    iso.kickStrength=static_cast<int>(get(Param::CutKickStrength));iso.cutHpfResonance=get(Param::CutHpfResonance)>.5f;iso.cutLpfResonance=get(Param::CutLpfResonance)>.5f;
    for(auto& isolator:isolators) isolator.configure(iso);
    SceneSettings sceneSettings;sceneSettings.type=static_cast<int>(get(Param::SceneType));
    {
        auto& selection=sceneSelection;const int requested=sceneSettings.type;
        const bool spiralPair=(requested==3||requested==8)&&(selection.selected==3||selection.selected==8);
        selection.eligible=sr==48000&&get(Param::UserSettings)<.5f&&get(Param::AutoTempo)<.5f&&get(Param::Tempo)==120&&requested!=2&&selection.selected!=2;
        if(selection.selected<0||!selection.eligible||(!selection.active&&spiralPair)){
            selection={};selection.selected=selection.requested=requested;
        }else{
            if(!selection.active&&selection.selected!=requested){
                selection.active=true;
                selection.input=selection.inputTarget=get(Param::SceneOn)>.5f?1.f:0.f;
                selection.direct=selection.directTarget=(selection.selected==0||selection.selected==5||selection.selected==6||selection.selected==7)?sceneProcessor.dryCoefficient():1.f;
            }
            selection.requested=requested;
            if(selection.active)sceneSettings.type=selection.selected;
        }
    }
    auto integer=[&](Param p){return static_cast<int>(get(p));};
    sceneSettings.sub2Mode[0]=integer(Param::BpfModMode);sceneSettings.waveform[0]=integer(Param::BpfWave);sceneSettings.resonance[0]=integer(Param::BpfResonance);
    sceneSettings.sub2Mode[5]=integer(Param::HpfModMode);sceneSettings.waveform[5]=integer(Param::HpfWave);sceneSettings.resonance[5]=integer(Param::HpfResonance);
    sceneSettings.sub2Mode[6]=integer(Param::LpfModMode);sceneSettings.waveform[6]=integer(Param::LpfWave);sceneSettings.resonance[6]=integer(Param::LpfResonance);
    sceneSettings.sub2Mode[2]=integer(Param::NoiseModMode);sceneSettings.waveform[2]=integer(Param::NoiseWave);sceneSettings.resonance[2]=integer(Param::NoiseResonance);
    sceneSettings.feedbackCharacter[0]=integer(Param::BpfFeedbackChar);
    sceneSettings.feedbackCharacter[1]=integer(Param::EchoFeedbackChar);
    sceneSettings.feedbackCharacter[3]=integer(Param::SpiralUpFeedbackChar);
    sceneSettings.feedbackCharacter[5]=integer(Param::HpfFeedbackChar);
    sceneSettings.feedbackCharacter[6]=integer(Param::LpfFeedbackChar);
    sceneSettings.feedbackCharacter[7]=integer(Param::CrushFeedbackChar);
    sceneSettings.feedbackCharacter[8]=integer(Param::SpiralDownFeedbackChar);
    sceneSettings.waveform[7]=integer(Param::CrushWave);sceneSettings.width[0]=integer(Param::BpfWidth);sceneSettings.width[2]=integer(Param::NoiseWidth);sceneSettings.width[7]=integer(Param::CrushWidth);
    sceneSettings.noiseMinimum=integer(Param::NoiseMinimum);sceneSettings.noiseMaximum=integer(Param::NoiseMaximum);
    sceneSettings.echoFilter=integer(Param::EchoFilter);sceneSettings.echoFeedbackMode=integer(Param::EchoFeedbackMode);
    sceneSettings.spiralPitchMode={integer(Param::SpiralUpPitchMode),integer(Param::SpiralDownPitchMode)};sceneSettings.spiralTimeSpan={integer(Param::SpiralUpTimeSpan),integer(Param::SpiralDownTimeSpan)};
    sceneSettings.roomSize={integer(Param::ReverbUpRoomSize),integer(Param::ReverbDownRoomSize)};sceneSettings.reverbTime={integer(Param::ReverbUpTime),integer(Param::ReverbDownTime)};
    sceneSettings.width[1]=integer(Param::EchoWidth);
    sceneSettings.reverbFilter={integer(Param::ReverbUpFilter),integer(Param::ReverbDownFilter)};
    for(const auto group:sceneDelayGroups)for(unsigned region=0;region<4;++region)
        sceneSettings.delayBeats[group.scene][region]=integer(static_cast<Param>(static_cast<unsigned>(group.first)+region));
    sceneSettings.feedback=get(Param::Feedback);sceneSettings.decay=get(Param::ReverbDecay);sceneSettings.noiseColor=get(Param::NoiseColor);sceneProcessor.configure(sceneSettings);
    const bool measuredDown=sr==48000&&sceneSettings.type==9&&sceneSettings.roomSize[1]==0
        &&sceneSettings.reverbTime[1]==1&&sceneSettings.reverbFilter[1]==0&&sceneSettings.decay==.72f;
    const bool measuredUp=sr==48000&&sceneSettings.type==4&&sceneSettings.roomSize[0]==0
        &&sceneSettings.reverbTime[0]==1&&sceneSettings.reverbFilter[0]==2&&sceneSettings.decay==.72f;
    auto factorySceneSettings=SceneSettings{};factorySceneSettings.type=sceneSettings.type;
    const bool measuredSpiral=sr==48000&&(sceneSettings.type==3||sceneSettings.type==8)&&sceneSettings==factorySceneSettings
        &&48*std::floor(60000/std::clamp(bpm,40.,240.))<CalibratedSpiral::rawStorageFrames-2;
    const bool rawSpiral=sr==48000&&(get(Param::UserSettings)<.5f||sceneSettings==factorySceneSettings)&&((sceneSettings.type!=3&&sceneSettings.type!=8)||measuredSpiral);
    const bool coldSceneProfile=sceneSettings==factorySceneSettings&&(sceneSettings.type==0||sceneSettings.type==1
        ||sceneSettings.type==5||sceneSettings.type==6||sceneSettings.type==7)
        &&(sceneSettings.type==1||get(Param::SceneResonance)==0);
    const auto rawControl=[](float value,float scale){return std::clamp(static_cast<int>(std::floor(value*scale+1.e-4f)),0,255);};
    uint8_t nextFactoryMask=0;
    if(sr==48000&&get(Param::PitchDownRange)==parameters[static_cast<size_t>(Param::PitchDownRange)].initial
        &&get(Param::PitchUpRange)==parameters[static_cast<size_t>(Param::PitchUpRange)].initial){
        for(unsigned pad=0;pad<4;++pad){
            nextFactoryMask|=static_cast<uint8_t>(1u<<pad);
            const auto value=[&](Param first){return static_cast<int>(get(static_cast<Param>(static_cast<size_t>(first)+pad)));};
            factoryDrums.setProfile(pad,value(Param::KickGain),static_cast<unsigned>(value(Param::KickDecay)),value(Param::KickEnvelope)!=0);
        }
    }
    if(nextFactoryMask!=factoryMask){
        stopFactoryDrums(static_cast<uint8_t>(nextFactoryMask^factoryMask));
        for(auto& voice:voices)if(voice.slot>=16&&((nextFactoryMask^factoryMask)&(1u<<(voice.slot-16))))voice.slot=-1;
        factoryMask=nextFactoryMask;
    }
    const int drumLevel=rawControl(get(Param::XLevel),255.f/1.5f);
    const float travel=get(Param::XPitch);
    const int drumPitch=std::clamp(static_cast<int>(std::lround(128+travel*(travel<0?128.f/24:127.f/24))),0,255);
    factoryDrums.setControls(static_cast<unsigned>(drumLevel),static_cast<unsigned>(drumPitch));
    const bool measuredRelease=sr==48000&&get(Param::UserSettings)<.5f;
    if(measuredRelease!=factoryReleaseEnabled){factoryRelease.invalidate();history.invalidate();}
    factoryReleaseEnabled=measuredRelease;
    if(sr==48000)factoryRelease.setControls(static_cast<unsigned>(get(Param::ReleaseType)),static_cast<unsigned>(std::clamp(static_cast<int>(get(Param::ReleaseAmount)*3.f),0,3))*85u,factoryReleaseEnabled);
    factoryRollPlaying=transport.playing;
    // The reference keeps its roll timer running at the last BPM when host
    // playback stops, then relocates to host PPQ when playback resumes.
    if(sr==48000)factoryRoll.beginCallback(transport.synced&&transport.playing&&std::isfinite(transport.beat),transport.beat,frames);
    factoryRoll.setDivision(xPadDivision(p));
    if(!factoryRollEligible()){
        if(factoryRoll.active()){
            rollPad=static_cast<int>(factoryRoll.instrument());rollStart=beat+nudgeOffset;
            const auto division=xPadDivision(p);
            rollNext=get(Param::Quantize)>.5f?std::ceil(rollStart/division-1e-7)*division:rollStart;
        }
        factoryRoll.stop();
    }
    CalibratedReverbDown::Controls downControls{rawControl(get(Param::SceneDepth),255),
        rawControl(get(Param::SceneTime),255.f/7),rawControl(get(Param::SceneResonance),255),false};
    CalibratedReverbUp::Controls upControls{downControls.main,downControls.amount,downControls.cutoff,false};
    CalibratedSpiral::Controls spiralControls{static_cast<unsigned>(downControls.main),static_cast<unsigned>(downControls.amount),static_cast<unsigned>(downControls.cutoff),false,sceneSettings.type==8?1:0};

    const bool overdub=get(Param::Overdub)>.5f;
    if(!overdub&&previousOverdub) {sequence.clear();if(!factoryPreviousSequence){voices={};stopFactoryDrums();pendingDrumCue.flush=true;}}
    previousOverdub=overdub;
    if(sr==48000){
        const bool nextSequence=overdub&&factorySequenceEligible();
        if(nextSequence!=factoryPreviousSequence){pendingDrumCue.control|=static_cast<uint8_t>(16|(nextSequence?32:0));factoryPreviousSequence=nextSequence;}
        const bool hold=get(Param::XHold)>.5f&&!overdub,quantize=get(Param::Quantize)>.5f;
        if(hold!=factoryPreviousHold){pendingDrumCue.control|=static_cast<uint8_t>(1|(hold?2:0));factoryPreviousHold=hold;}
        if(quantize!=factoryPreviousQuantize){pendingDrumCue.control|=static_cast<uint8_t>(4|(quantize?8:0));factoryPreviousQuantize=quantize;}
    }
    Event e; while(queue.pop(e)) event(e);
    size_t eventIndex=0;
    float inputPeak=0,outputPeak=0,minimumProtection=1;
    // Source/transport/control work precedes the block Scene stage. Release's
    // side effects are still consumed at their original sample positions;
    // only its audio/history work waits for Scene output.
    for(uint32_t offset=0;offset<frames;){
    const auto count=static_cast<uint32_t>(std::min<size_t>(outputFrames.size(),frames-offset));
    for(uint32_t k=0;k<count;++k,++frame) {
        const auto i=offset+k;
        while(eventIndex<events.size()&&events[eventIndex].offset<=i) event(events[eventIndex++]);
        for(auto parameter:smoothedParameters) {
            const auto k=static_cast<size_t>(parameter);approach(smooth[k],p[k],smoothing);
        }
        const double performanceBeat=beat+nudgeOffset;
        sequence.advance(performanceBeat,transport.playing,[&](Sequencer::Hit hit) {
            if(hit.stop)stopSample(static_cast<int>(hit.pad),static_cast<int>(hit.bank),hit.internal?0:1);
            else trigger(static_cast<int>(hit.pad),hit.velocity,static_cast<int>(hit.bank),hit.internal?0:1);
        });
        if(rollPad>=0&&performanceBeat+1e-8>=rollNext&&transport.playing) {
            if(get(Param::XSource)>.5f) {
                // Freeze once per gesture. Repetition must not capture a new
                // moving window on every cycle of a held roll.
                if(!sourceRoll) {
                    capturedLength=std::min(capturedRoll.size(),static_cast<size_t>(std::llround(sr*60/bpm*xPadDivision(p))));
                    captureCopied=0; capturePosition=0; sourceRoll=true;
                }
            } else hit(rollPad,1,-1,-1,false);
            const double division=xPadDivision(p);
            rollNext=performanceBeat+division;
        }
        Stereo raw{left?left[i]:0,right?right[i]:(left?left[i]:0)}; raw=finite(raw);
        Stereo input=raw*db(sm(Param::InputGain));
        inputPeak=std::max(inputPeak,level(input));
        if(!transport.synced) detectTempo(input);
        rollInput=input;
        const float rollTarget=sourceRoll&&rollPad>=0&&get(Param::XSource)>.5f?std::min(1.f,sm(Param::XLevel))*(1-sm(Param::SamplerMute)):0.f;
        approach(rollInputMix,rollTarget,smoothing);
        if(rollTarget==0&&rollInputMix<1e-6f) sourceRoll=false;
        Stereo drums=sample();
        drumCues[k]=pendingDrumCue;pendingDrumCue.trigger=pendingDrumCue.stop=pendingDrumCue.selectPad=pendingDrumCue.rollAction=pendingDrumCue.control=pendingDrumCue.record=pendingDrumCue.mute=pendingDrumCue.erase=0;pendingDrumCue.flush=pendingDrumCue.rollPosition=false;
        input=input*(1-rollInputMix);
        const int isoSource=static_cast<int>(get(Param::IsolateSource));
        approach(isolateInputMix,(isoSource==0||isoSource==2)?1.f:0.f,smoothing);
        approach(isolatePadMix,(isoSource==1||isoSource==2)?1.f:0.f,smoothing);
        const float isolateEnabled=get(Param::IsolateOn)>.5f?1.f:0.f;
        const int sceneSource=static_cast<int>(get(Param::SceneSource));
        approach(sceneInputMix,(sceneSource==0||sceneSource==2)?1.f:0.f,smoothing);
        approach(scenePadMix,(sceneSource==1||sceneSource==2)?1.f:0.f,smoothing);
        approach(sceneMix,get(Param::SceneOn),smoothing);
        // FX SOURCE selects the whole processing chain, including RELEASE.
        // Unselected sources bypass it. Noise is generated inside scene() even
        // when neither input is selected.
        sourceFrames[k]={raw,input,drums,raw*db(sm(Param::InputGain)),{sm(Param::Low),sm(Param::Mid),sm(Param::High)},
            isolateInputMix,isolatePadMix,isolateEnabled,sceneInputMix,scenePadMix,sceneMix,
            coldSceneProfile?get(Param::SceneDepth):sm(Param::SceneDepth),
            coldSceneProfile?get(Param::SceneTime):sm(Param::SceneTime),
            sm(Param::SceneResonance),peak(rollInput),1-sm(Param::SamplerMute),bpm,beat+nudgeOffset,get(Param::SceneOn)>.5f};
        auto& output=outputFrames[k];
        output.release=releaseControls();output.wetOnly=get(Param::WetOnly)>.5f;
        output.gain=db(sm(Param::OutputGain));
        approach(bypassMix,get(Param::Bypass),smoothing);
        output.bypass=bypassMix;
        if(transport.playing) {
            beat+=bpm/(60*sr);
            // Follow confident detected pulse phase gradually; never jump the
            // sequencer timeline or override an external host/MIDI/Link clock.
            if(!transport.synced&&get(Param::AutoTempo)>.5f&&get(Param::Quantize)>.5f) beat+=autoPhaseSlew/sr;
            nudgeOffset+=nudgeDirection*.02*bpm/(60*sr);
        }
    }
    if(sr==48000)renderSharedSources(count,sceneSettings.type,coldSceneProfile,measuredDown,measuredUp,measuredSpiral,rawSpiral,downControls,upControls,spiralControls);
    else {
    for(uint32_t k=0;k<count;++k){
        const auto& source=sourceFrames[k];Stereo input=source.input,drums=source.legacy;
        isolators[0].tempo(source.bpm);isolators[1].tempo(source.bpm);
        input=mix(input,isolators[0].process(input,source.bands,source.beat),source.isoInput*source.isoEnabled);
        drums=mix(drums,isolators[1].process(drums,source.bands,source.beat),source.isoPad*source.isoEnabled);
        const Stereo send=input*source.sceneInput+drums*source.scenePad;
        sceneOutput[k]=sceneProcessor.process(send,source.depth,source.time,source.resonance,source.sceneMix,source.bpm,source.beat,source.sidechain);
        parallelOutput[k]={source.raw,input+drums-send,source.wetDry};
    }
    }
    for(uint32_t k=0;k<count;++k){
        const auto i=offset+k;const auto& output=outputFrames[k];
        const auto audio=parallelOutput[k];
        Stereo processed;
        if(audio.factoryRelease)processed=audio.unselected+sceneOutput[k];
        else processed=audio.unselected+release(sceneOutput[k],output.release);
        if(output.wetOnly)processed=processed-audio.wetDry;
        processed=finite(mix(processed*output.gain,audio.raw,output.bypass));
        // Sample-peak ceiling with linked stereo gain. No lookahead, allocation
        // or per-channel saturation; full-scale excess cannot reach the device.
        const float magnitude=level(processed),target=outputProtection&&magnitude>.9995f?.9995f/magnitude:1.f;
        if(!outputProtection)protectionGain=1;
        if(target<protectionGain)protectionGain=target;
        else protectionGain+=(target-protectionGain)*protectionRelease;
        minimumProtection=std::min(minimumProtection,protectionGain);
        outL[i]=processed.l*protectionGain;outR[i]=processed.r*protectionGain;
        outputPeak=std::max(outputPeak,level({outL[i],outR[i]}));
    }
    offset+=count;
    }
    meters.sequenceSteps.store(static_cast<unsigned>(sequence.size())+factorySequence.size(),std::memory_order_relaxed); meters.padMuteMask.store(sequence.muteMask()|factorySequence.muteMask(),std::memory_order_relaxed);
    meters.protectionGain.store(minimumProtection,std::memory_order_relaxed);
    meters.input.store(inputPeak,std::memory_order_relaxed); meters.output.store(outputPeak,std::memory_order_relaxed); meters.tempo.store(static_cast<float>(bpm),std::memory_order_relaxed);
}

SampleBank makeFactoryBank(double rate,bool fillSampleBanks) {
    SampleBank bank;
    for(int slot=0;slot<(fillSampleBanks?16:4);++slot) {
        auto& s=fillSampleBanks?bank.slots[static_cast<size_t>(slot)]:bank.internal[static_cast<size_t>(slot)]; s.rate=rate;
        s=makeDrumSample(static_cast<unsigned>(slot%4),static_cast<unsigned>(slot/4),rate);
    }
    if(fillSampleBanks)for(size_t pad=0;pad<4;++pad)bank.internal[pad]=bank.slots[pad];
    return bank;
}
}
