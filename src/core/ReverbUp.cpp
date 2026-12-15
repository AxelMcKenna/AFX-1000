#include "rmx/CalibratedReverbUp.h"
#include "rmx/ReverbUpControlCalibration.h"
#include "rmx/ReverbUpMotionCalibration.h"
#include <stdexcept>
#include <functional>

namespace rmx {
namespace {
double mainMix(int raw) noexcept {return std::min(1.,4.*std::max(0,raw-3)/252);}
float dryLevel(int) noexcept {return 1.f;}
double returnShape(int main,int amount) noexcept {
    const double a=amount<=127?1:.65+.35*std::pow((255.-amount)/128,2);
    return .7*(a+std::pow(std::min(1.,main/183.),2)*std::pow(1-a,3));
}
double postBandpassGain(int main) noexcept {
    const float u=static_cast<float>(std::max(0,main-3))*(1.f/252.f);
    return 1.f+.8f*(((u*u)*u)*u);
}
double decay(int raw) noexcept {return 1+49*std::pow(std::max(0.,raw-3.)/252,3);}
}
void CalibratedReverbUp::Delay::prepare(size_t maximum){data.assign(maximum+1,0);head=written=0;}
void CalibratedReverbUp::Delay::clear() noexcept {std::fill(data.begin(),data.end(),0);head=written=0;}
double CalibratedReverbUp::Delay::tap(size_t delay) const noexcept {return delay>written?0:data[(head+data.size()-delay)%data.size()];}
void CalibratedReverbUp::Delay::push(double value) noexcept {data[head]=value;written=std::min(written+1,data.size());if(++head==data.size())head=0;}
void CalibratedReverbUp::Filter::biquad(double hz,bool high) noexcept {
    const double w=2*std::numbers::pi*hz/48000,alpha=std::sin(w)/std::sqrt(2.);
    b0=(1+(high?1:-1)*std::cos(w))/2/(1+alpha);b1=(high?-2:2)*b0;b2=b0;
    a1=-2*std::cos(w)/(1+alpha);a2=(1-alpha)/(1+alpha);
}
void CalibratedReverbUp::Filter::onePole(double hz,bool high) noexcept {
    const double t=std::tan(std::numbers::pi*hz/48000),pole=(1-t)/(1+t);
    b0=high?(1+pole)/2:(1-pole)/2;b1=high?-b0:b0;b2=0;a1=-pole;a2=0;
}
void CalibratedReverbUp::Filter::clear() noexcept {s1=s2=0;}
double CalibratedReverbUp::Filter::tick(double x) noexcept {const double y=b0*x+s1;s1=b1*x-a1*y+s2;s2=b2*x-a2*y;return y;}
void CalibratedReverbUp::AllPass::prepare(size_t size){length=size;delay.prepare(size);}
double CalibratedReverbUp::AllPass::tick(double x) noexcept {const double y=delay.tap(length)-.7*x;delay.push(x+.7*y);return y;}

void CalibratedReverbUp::prepare(size_t maxFrames){
    if(!maxFrames||maxFrames>maximumCallbackFrames)throw std::invalid_argument("Reverb callback capacity must be 1..4096");
    for(size_t j=0;j<5;++j)for(size_t ch=0;ch<2;++ch){
        size_t maximum=1;
        for(const auto& row:reverbUpMotionControls)maximum=std::max(maximum,static_cast<size_t>(std::ceil(row.delays[j][ch]))+2);
        combs[j][ch].prepare(maximum);
    }
    for(auto& chain:inputFilters){chain[1].b0=1;}
    for(auto& filter:outputHigh)filter.biquad(17330,false);
    for(auto& pair:feedbackFilters)for(auto& filter:pair){filter.b0=reverbUpFeedback[0];filter.b1=reverbUpFeedback[1];filter.a1=reverbUpFeedback[2];}
    allpasses[0][0].prepare(335);allpasses[0][1].prepare(1091);
    allpasses[1][0].prepare(395);allpasses[1][1].prepare(1031);
    callbackInput.assign(maxFrames,{});reset();
}
void CalibratedReverbUp::reset(bool clearStorage) noexcept {
    for(auto& pair:combs)for(auto& delay:pair){if(clearStorage)delay.clear();else delay.invalidate();}
    for(auto& chain:allpasses)for(auto& ap:chain){if(clearStorage)ap.delay.clear();else ap.delay.invalidate();}
    for(auto& chain:inputFilters)for(auto& filter:chain)filter.clear();
    for(auto& filter:outputFilter)filter.clear();
    for(auto& filter:outputHigh)filter.clear();
    for(auto& pair:feedbackFilters)for(auto& filter:pair)filter.clear();
    collected={};pending={};pendingDry={};received=available=outputHead=0;
    delays={};readWindowDelays={};delayCurrent={};delayTarget={};delayStep={};coefficients={};targetCoefficients={};steps={};stagedRemaining={};
    started=prepared=activationPrepared=lastSelected=everActivated=geometryStart=amountStart=false;
    slowMain=pendingMain=0;mainPeriod=60;sharedBlocks=geometryRemaining=mixRemaining=0;frame=32;inputAge=0;
    fastMix=fastMixTarget=fastMixStep=0;dryGain=compensation=1;startupFade=inputFade=dryStep=0;dryCurrent=dryTarget=1;
    warmRemaining=dryRemaining=dryRestart=0;state={};
}
void CalibratedReverbUp::startSelected() noexcept {
    reset(false);initialize();inputAge=160;inputFade=1;
}
void CalibratedReverbUp::setControls(Controls controls) noexcept {
    controls.main=std::clamp(controls.main,0,255);controls.amount=std::clamp(controls.amount,0,255);
    controls.cutoff=std::clamp(controls.cutoff,0,255);target=controls;
}
void CalibratedReverbUp::initialize() noexcept {configure(target);started=true;}
CalibratedReverbUp::Input CalibratedReverbUp::ingest(Stereo input) noexcept {
    float routing=1;if(inputAge<160){startupFade+=.00625f;routing=startupFade;}
    const Stereo routed{static_cast<float>(static_cast<float>(input.l*routing)*routing),
                        static_cast<float>(static_cast<float>(input.r*routing)*routing)};
    inputFade=std::clamp(inputFade+(state.enabled?.00625f:-.00625f),0.f,1.f);
    std::array<double,2> source{routed.l,routed.r};for(auto& value:source)value*=inputFade;
    const bool selected=inputAge>=32&&state.enabled;++inputAge;
    return {routed,source,selected};
}
void CalibratedReverbUp::control(bool selected) noexcept {
    const auto approach=[](int a,int b){return a+(a<b?1:(a>b?-1:0));};
    Controls c=state;c.main=approach(c.main,target.main);c.cutoff=approach(c.cutoff,target.cutoff);c.enabled=target.enabled;
    if(!everActivated&&selected){
        c=target;slowMain=pendingMain=c.main;mainPeriod=60;
        sharedBlocks=geometryRemaining=mixRemaining=0;stagedRemaining.fill(0);steps.fill(0);prepared=false;
    }
    geometryStart=amountStart=false;
    if(!sharedBlocks){
        if(slowMain!=target.main){
            const int desired=15-std::min(5,std::abs(target.main-slowMain));mainPeriod=approach(mainPeriod,desired);
            pendingMain=approach(slowMain,target.main);sharedBlocks=static_cast<size_t>(mainPeriod);geometryStart=true;
        }else if(c.amount!=target.amount){c.amount=approach(c.amount,target.amount);sharedBlocks=5;amountStart=true;}
    }
    configure(c);
}
void CalibratedReverbUp::configure(Controls c) noexcept {
    if(!prepared){slowMain=pendingMain=c.main;fastMix=mainMix(c.main);}
    const int roomMain=geometryStart?pendingMain:slowMain;
    const auto& row=reverbUpControls[static_cast<size_t>(roomMain)];
    if(!prepared||geometryStart){
        for(size_t j=0;j<5;++j)for(size_t ch=0;ch<2;++ch){
            const float requested=reverbUpMotionControls[static_cast<size_t>(roomMain)].delays[j][ch];
            delayTarget[j][ch]=requested;
            if(!prepared)delayCurrent[j][ch]=requested;
            delayStep[j][ch]=sharedBlocks?(requested-delayCurrent[j][ch])*(1.f/static_cast<float>(sharedBlocks*32)):0;
            delays[j][ch]=static_cast<int>(delayCurrent[j][ch]);
        }
        geometryRemaining=sharedBlocks*32;
    }
    const double effectiveDecay=geometryStart&&c.main<=3?std::min(8.,decay(c.amount)):decay(c.amount);
    const double exponent=decay(128)/effectiveDecay;
    std::array<double,15> requested{};
    for(size_t j=0;j<5;++j){
        const auto& observed=reverbUpMotionControls[static_cast<size_t>(roomMain)];
        requested[j]=static_cast<float>(std::pow(observed.gainL[j],exponent));
        requested[j+5]=static_cast<float>(std::pow(observed.gainR[j],exponent));
    }
    double wet=row.wetGain*reverbUpAmountGain[static_cast<size_t>(c.amount)]/reverbUpAmountGain[128];
    wet*=1+reverbUpMainCorrection[static_cast<size_t>(roomMain)]*reverbUpAmountCorrection[static_cast<size_t>(c.amount)];
    const auto& filterRow=reverbUpMotionControls[static_cast<size_t>(c.main)];
    const double numerator=filterRow.bandpassB;
    requested[10]=.189f;
    const double roomNumerator=reverbUpMotionControls[static_cast<size_t>(roomMain)].bandpassB;
    requested[11]=roomMain<4?returnShape(roomMain,c.amount):wet/(requested[10]*postBandpassGain(roomMain)*mainMix(roomMain)*roomNumerator);
    requested[12]=filterRow.bandpassA[0];requested[13]=filterRow.bandpassA[1];requested[14]=numerator;
    if(c.main!=state.main){fastMixTarget=mainMix(c.main);fastMixStep=(fastMixTarget-fastMix)/32;mixRemaining=32;}
    if(!prepared){coefficients=targetCoefficients=requested;prepared=true;}
    else for(size_t j=0;j<15;++j)if(requested[j]!=targetCoefficients[j]){
        if(j>=12){coefficients[j]=targetCoefficients[j]=requested[j];stagedRemaining[j]=0;continue;}
        if(j!=10&&!geometryStart&&!amountStart)continue;
        const size_t length=j==10?1:(geometryStart?(j<10?sharedBlocks*32:160):
            (j<10?160:static_cast<size_t>(c.amount<state.amount?2000:1500)*32));
        targetCoefficients[j]=requested[j];stagedRemaining[j]=length;
        steps[j]=(requested[j]-coefficients[j])/static_cast<double>(length);
        if(j<10)steps[j]=static_cast<float>((static_cast<float>(requested[j])-static_cast<float>(coefficients[j]))*(1.f/static_cast<float>(length)));
    }
    compensation=1+.5*c.cutoff/255;dryGain=dryLevel(c.main);
    if(!activationPrepared){inputFade=c.enabled?1.f:0.f;dryCurrent=dryTarget=1;activationPrepared=true;}
    else if(c.main!=state.main&&lastSelected)setDry(static_cast<float>(dryGain),32);
    const double hz=54*std::pow(6310./54,std::max(0.,static_cast<double>(c.cutoff)-4)/251);
    for(auto& filter:outputFilter)filter.biquad(hz,true);
    state=c;
}
void CalibratedReverbUp::setDry(float next,size_t length) noexcept {
    dryTarget=next;dryRemaining=length;dryStep=(next-dryCurrent)*(1.f/static_cast<float>(length));
}
std::array<Stereo,2> CalibratedReverbUp::tick(Input input) noexcept {
    if(geometryRemaining)for(size_t j=0;j<5;++j)for(size_t ch=0;ch<2;++ch)delays[j][ch]=static_cast<int>(delayCurrent[j][ch]);
    const int blockSample=static_cast<int>(frame%32);
    if(!blockSample)readWindowDelays=delays;
    if(mixRemaining){fastMix+=fastMixStep;if(!--mixRemaining)fastMix=fastMixTarget;}
    if(frame%32==31&&sharedBlocks&&!--sharedBlocks)slowMain=pendingMain;
    for(size_t j=0;j<15;++j)if(stagedRemaining[j]){
        if(j>=10)coefficients[j]+=steps[j];
        else if(!warmRemaining)coefficients[j]=static_cast<float>(static_cast<float>(coefficients[j])+static_cast<float>(steps[j]));
        if(!--stagedRemaining[j])coefficients[j]=targetCoefficients[j];
    }
    ++frame;
    if(input.selected!=lastSelected){
        lastSelected=input.selected;setDry(static_cast<float>(input.selected?dryGain:1),160);
        if(input.selected&&!everActivated){everActivated=true;warmRemaining=12416;dryRestart=frame+32;}
    }
    if(dryRestart&&frame==dryRestart){setDry(dryTarget,160);dryRestart=0;}
    if(dryRemaining){dryCurrent+=dryStep;--dryRemaining;}
    const bool warming=warmRemaining;
    auto source=input.source;std::array<double,2> wet{};
    for(size_t ch=0;ch<2;++ch){
        auto& bandpass=inputFilters[ch][0];bandpass.b0=coefficients[14];bandpass.b1=0;bandpass.b2=state.main<=3?0:-coefficients[14];
        bandpass.a1=coefficients[12];bandpass.a2=coefficients[13];
        source[ch]*=coefficients[10]*fastMix;
        for(auto& filter:inputFilters[ch])source[ch]=filter.tick(source[ch]);
        source[ch]*=postBandpassGain(state.main);
    }
    for(size_t j=0;j<5;++j){
        const int leftIndex=1+blockSample+readWindowDelays[j][0]-delays[j][0];
        const int rightIndex=1+blockSample+readWindowDelays[j][1]-delays[j][1];
        const double left=warming||leftIndex<0||leftIndex>=40?0:combs[j][0].tap(static_cast<size_t>(delays[j][0]))*coefficients[j];
        const double right=warming||rightIndex<0||rightIndex>=40?0:combs[j][1].tap(static_cast<size_t>(delays[j][1]))*coefficients[j+5];
        const double fl=feedbackFilters[j][0].tick(left),fr=feedbackFilters[j][1].tick(right);
        combs[j][0].push(source[0]+fr);combs[j][1].push(warming&&j==0?0:source[1]+fl);
        wet[0]+=left;wet[1]+=right;
    }
    if(geometryRemaining){
        for(size_t j=0;j<5;++j)for(size_t ch=0;ch<2;++ch){
            if(!warming)delayCurrent[j][ch]+=delayStep[j][ch];
            if(geometryRemaining==1)delayCurrent[j][ch]=delayTarget[j][ch];
            delays[j][ch]=static_cast<int>(delayCurrent[j][ch]);
        }
        --geometryRemaining;
    }
    for(size_t ch=0;ch<2;++ch){
        for(auto& ap:allpasses[ch])wet[ch]=ap.tick(wet[ch]);
        wet[ch]=outputHigh[ch].tick(outputFilter[ch].tick(wet[ch]))*coefficients[11];
    }
    if(warming)--warmRemaining;
    const double direct=dryCurrent;
    const Stereo dry{static_cast<float>(input.routed.l*direct),static_cast<float>(input.routed.r*direct)};
    const Stereo output{static_cast<float>(input.routed.l*direct+compensation*wet[0]),static_cast<float>(input.routed.r*direct+compensation*wet[1])};
    if(!dryRemaining){dryCurrent=dryTarget;dryStep=0;}
    return {output,dry};
}
bool CalibratedReverbUp::process(std::span<const Stereo> input,std::span<Stereo> output,std::span<Stereo> dry) noexcept {
    if(input.size()!=output.size()||(!dry.empty()&&dry.size()!=input.size())||input.size()>callbackInput.size())return false;
    if(!dry.empty()){
        const std::less<const Stereo*> before;
        if(before(dry.data(),output.data()+output.size())&&before(output.data(),dry.data()+dry.size()))return false;
    }
    if(input.empty())return true;
    if(callbackInput.empty())return false;
    for(const auto sample:input)if(!std::isfinite(sample.l)||!std::isfinite(sample.r))return false;
    if(!started)initialize();
    std::copy(input.begin(),input.end(),callbackInput.begin());
    std::copy_n(callbackInput.begin(),input.size(),output.begin());
    if(!dry.empty())std::copy_n(callbackInput.begin(),input.size(),dry.begin());
    size_t read=0,written=0;
    while(read<input.size()){
        const auto take=std::min(32-received,input.size()-read);
        for(size_t i=0;i<take;++i)collected[received+i]=ingest(callbackInput[read+i]);
        received+=take;read+=take;
        const auto emit=std::min(available,input.size()-written);
        for(size_t i=0;i<emit;++i){output[written+i]=pending[outputHead+i];if(!dry.empty())dry[written+i]=pendingDry[outputHead+i];}
        written+=emit;available-=emit;outputHead+=emit;
        if(received==32){
            control(collected[0].selected);
            for(size_t i=0;i<32;++i){const auto result=tick(collected[i]);pending[i]=result[0];pendingDry[i]=result[1];}
            received=0;available=32;outputHead=0;
        }
    }
    return true;
}
bool CalibratedReverbUp::processGeneratedBlock(std::span<const Stereo,32> input,std::span<const Stereo,32> generated,std::span<Stereo,32> output) noexcept {
    if(callbackInput.empty()||received||available)return false;
    for(size_t i=0;i<32;++i)if(!std::isfinite(input[i].l)||!std::isfinite(input[i].r)||!std::isfinite(generated[i].l)||!std::isfinite(generated[i].r))return false;
    if(!started)initialize();
    for(size_t i=0;i<32;++i){
        auto value=ingest(input[i]);const auto added=generated[i];
        value.routed=value.routed+added;
        value.source[0]+=static_cast<double>(added.l)*inputFade;value.source[1]+=static_cast<double>(added.r)*inputFade;
        collected[i]=value;
    }
    control(collected[0].selected);
    for(size_t i=0;i<32;++i)output[i]=tick(collected[i])[0];
    return true;
}
size_t CalibratedReverbUp::storageBytes() const noexcept {
    size_t bytes=callbackInput.capacity()*sizeof(Stereo);
    for(const auto& pair:combs)for(const auto& delay:pair)bytes+=delay.data.capacity()*sizeof(double);
    for(const auto& chain:allpasses)for(const auto& ap:chain)bytes+=ap.delay.data.capacity()*sizeof(double);
    return bytes;
}
}
