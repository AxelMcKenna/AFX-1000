#include "BoardIO.h"
#ifdef AFX_C49
#include "../../models/afx-1000c/c49/firmware/AudioTransfer.h"
#include "../../models/afx-1000c/c49/firmware/CalibrationGate.h"
#include "../../models/afx-1000c/c49/firmware/CallbackClock.h"
#include "../../models/afx-1000c/c49/firmware/KnobScan.h"
#include "../../models/afx-1000c/c49/firmware/LeverGate.h"
#include <stm32h7xx_hal.h>
#endif
#ifdef AFX_C43
#include "../../models/afx-1000c/c43/firmware/Polarity.h"
#elif defined(AFX_C44)
#include "../../models/afx-1000c/c44/firmware/Input.h"
#endif
#ifdef AFX_C09
#include "../../models/afx-1000c/c09/firmware/Tables.h"
#include "../../models/afx-1000c/c09/firmware/Controls.h"
#endif
#ifdef AFX_C07
#include "../../models/afx-1000c/c07/firmware/Insert.h"
static_assert(!rmx::embedded::externalConverter);
#endif
#include "BootCard.h"
#include "Calibration.h"
#include "ConnectionMode.h"
#include "ControlRecovery.h"
#include "ControlReset.h"
#include "RelayFeedback.h"
#ifdef AFX_C33
#include "../../models/afx-1000c/c33/firmware/Permission.h"
#endif
#ifdef AFX_C15
#include "../../models/afx-1000c/c15/firmware/Timing.h"
#endif
#include "daisy_seed.h"
#include "rmx/SampleReader.h"
#include "rmx/controls/HardwareControls.h"
#if RMX_EXTERNAL_CONVERTER
#include "ConverterPower.h"
#include "Es9292.h"
#include "ExternalAudio.h"
#include "InputQualification.h"
#endif
#include <atomic>
#include <memory_resource>
#include <new>

void initializeAudioMemory();
size_t audioMemoryUsed();
namespace {
#ifdef AFX_C09
using Controls = afx::c09::Controls;
#else
using Controls = rmx::hardware::Controls;
#endif
daisy::DaisySeed hw;
#ifdef AFX_C49
afx::c49::CallbackClock callbackClock;
afx::c49::ScanCount knobScans;
afx::c49::ScanProgress audioScans, foregroundScans;
static_assert(afx::c49::ScanProgress::maxAgeMs == rmx::embedded::ControlRecovery::touchFreshMs);
#endif
#ifdef AFX_C07
afx::c07::Insert insert;
#ifdef AFX_C43
afx::c43::Polarity polarity;
#elif defined(AFX_C44)
afx::c44::Input fixedInput;
#endif
#endif
alignas(rmx::Engine) std::byte engineStorage[sizeof(rmx::Engine)];
rmx::Engine* engine{};
alignas(rmx::SampleBank) std::byte bankStorage[sizeof(rmx::SampleBank)];
rmx::SampleBank* bank{};
alignas(Controls) std::byte controlStorage[sizeof(Controls)];
Controls* controls{};
rmx::hardware::Debouncer debounce;
rmx::embedded::BoardIO io;
rmx::embedded::Calibration calibration(hw.qspi);
rmx::embedded::ConnectionMode connection;
#ifdef AFX_C33
afx::c33::Permission relayFeedback;
afx::c33::PermitOutput permitOutput;
#else
rmx::embedded::RelayFeedback relayFeedback;
#endif
rmx::embedded::RearmDelay rearmDelay;
rmx::embedded::ControlRecovery recovery;
std::atomic<bool> fault{}, requestProcessing{};
rmx::embedded::PriorityControlReset controlReset;
std::atomic<uint32_t> blocks{}, maxCallbackUs{}, deadlineMisses{}, lastHealthyControls{};
std::atomic<uint32_t> audioHeapBytes{};
#ifndef AFX_C09
rmx::embedded::CardReport cardReport;
#endif
#if RMX_EXTERNAL_CONVERTER
rmx::embedded::ExternalAudio externalAudio;
rmx::embedded::ConverterSession<rmx::embedded::BoardIO> converter(io);
rmx::embedded::InputQualification inputQualification;
#endif

inline void clearPermit() {
#ifdef AFX_C33
    permitOutput.clear(io);
#else
    io.relayPermit(false);
#endif
}

void audioFault() {
    fault.store(true, std::memory_order_relaxed);
    requestProcessing.store(false, std::memory_order_relaxed);
    clearPermit();
#if RMX_EXTERNAL_CONVERTER
    externalAudio.audible(false);
    externalAudio.inputQualified(false);
#endif
}

#ifdef AFX_C49
bool controlsLive() {
    const uint32_t now = daisy::System::GetNow();
    return audioScans.update(knobScans.read(), now) &&
           static_cast<uint32_t>(now - lastHealthyControls.load(std::memory_order_relaxed)) <= 20;
}
#endif

void audio(daisy::AudioHandle::InputBuffer input, daisy::AudioHandle::OutputBuffer output, size_t frames) {
#ifdef AFX_C49
    const uint32_t start = daisy::System::GetTick();
    const bool controlsFresh = controlsLive();
#else
    const uint32_t start = daisy::System::GetUs();
    const bool controlsFresh =
        static_cast<uint32_t>(daisy::System::GetNow() -
                              lastHealthyControls.load(std::memory_order_relaxed)) <= 20;
#endif
    // A direct event runs after queued events and before sample zero. It cannot
    // be lost when the foreground event queue is full. Never clear large delay
    // buffers in the callback. Stalled controls also revoke held DSP gestures.
    const auto reset = controlReset.begin(controlsFresh);
    const rmx::Event panic{rmx::EventType::Panic};
#ifdef AFX_C44
    if (!fixedInput.prepare(input[0], input[1], frames, insert)) {
        audioFault();
        std::fill_n(output[0], frames, 0.f);
        std::fill_n(output[1], frames, 0.f);
        return;
    }
#elif defined(AFX_C07)
    if (!insert.inspect(input[0], input[1], frames)) {
        audioFault();
        std::fill_n(output[0], frames, 0.f);
        std::fill_n(output[1], frames, 0.f);
        return;
    }
#endif
#ifdef AFX_C43
    if (!polarity.prepare(input[0], input[1], frames)) {
        audioFault();
        std::fill_n(output[0], frames, 0.f);
        std::fill_n(output[1], frames, 0.f);
        return;
    }
    const float* corrected[] = {polarity.left, polarity.right};
#elif defined(AFX_C44)
    const float* corrected[] = {fixedInput.left, fixedInput.right};
#else
    const auto corrected = input;
#endif
    engine->process(corrected[0], corrected[1], output[0], output[1], static_cast<uint32_t>(frames), {},
                    reset.reset ? std::span<const rmx::Event>(&panic, 1) : std::span<const rmx::Event>{});
#ifdef AFX_C07
    if (!insert.finish(output[0], output[1], frames))
        audioFault();
#endif
    for (size_t i = 0; i < frames; ++i) {
        if (!std::isfinite(output[0][i]) || !std::isfinite(output[1][i])) {
            output[0][i] = output[1][i] = 0;
            fault.store(true, std::memory_order_relaxed);
        }
        output[0][i] = std::clamp(output[0][i], -1.f, 1.f);
        output[1][i] = std::clamp(output[1][i], -1.f, 1.f);
    }
#ifdef AFX_C49
    const uint32_t elapsed = callbackClock.elapsedUs(start, daisy::System::GetTick());
#else
    const uint32_t elapsed = daisy::System::GetUs() - start;
#endif
    if (elapsed > maxCallbackUs.load(std::memory_order_relaxed))
        maxCallbackUs.store(elapsed, std::memory_order_relaxed);
    if (elapsed > 2400) {
        deadlineMisses.fetch_add(1, std::memory_order_relaxed);
        fault.store(true, std::memory_order_relaxed);
    }
    const bool healthy = !fault.load(std::memory_order_relaxed);
    if (!healthy) {
        std::fill_n(output[0], frames, 0.f);
        std::fill_n(output[1], frames, 0.f);
    }
    // Callback owns the running relay permit. A stalled foreground loop cannot
    // keep it enabled with a stale request. Physical bypass also gates it in HW.
#ifdef AFX_C49
    const bool stillFresh = controlsLive() && controlsFresh;
#else
    const bool stillFresh = static_cast<uint32_t>(daisy::System::GetNow() -
                                                  lastHealthyControls.load(std::memory_order_relaxed)) <= 20;
#endif
    controlReset.observeFreshness(stillFresh);
#ifdef AFX_C33
    const bool enable = healthy && stillFresh && !reset.reset && !controlReset.pending() &&
                        requestProcessing.load(std::memory_order_relaxed);
    if (!permitOutput.drive(io, enable)) {
        audioFault();
        std::fill_n(output[0], frames, 0.f);
        std::fill_n(output[1], frames, 0.f);
        controlReset.complete(reset);
        return;
    }
#else
    io.relayPermit(healthy && stillFresh && !reset.reset && !controlReset.pending() &&
                   requestProcessing.load(std::memory_order_relaxed));
#endif
    controlReset.complete(reset);
    if (healthy)
        io.audioHeartbeat();
    blocks.fetch_add(1, std::memory_order_relaxed);
}
void displayWord(std::array<uint16_t, 96>& led, std::array<uint8_t, 3> word) {
    for (size_t digit = 0; digit < 3; ++digit)
        for (size_t bit = 0; bit < 8; ++bit)
            led[69 + 8 * digit + bit] = word[digit] & (1 << bit) ? 4095 : 0;
}
#ifdef AFX_C49
static_assert(afx::c49::CalibrationGate::chord == ((1u << unsigned(rmx::hardware::Button::Tap)) |
                                                 (1u << unsigned(rmx::hardware::Button::Bank))));
afx::c49::CalibrationGate calibrationGate() {
    return {io.manualBypass(), permitOutput.asserted(), io.hardwareArmed(),
            fault.load(std::memory_order_relaxed)};
}

afx::c49::AudioTransfer audioTransfer() {
    // Pinned libDaisy maps SAI1 A/B to DMA1 streams 0/1, independent of direction.
    const uint32_t a = SAI1_Block_A->CR1;
    const uint32_t b = SAI1_Block_B->CR1;
    return {bool(a & SAI_xCR1_SAIEN), bool(b & SAI_xCR1_SAIEN),
            bool(a & SAI_xCR1_DMAEN), bool(b & SAI_xCR1_DMAEN),
            bool(DMA1_Stream0->CR & DMA_SxCR_EN), bool(DMA1_Stream1->CR & DMA_SxCR_EN)};
}
#endif
bool startAudio() {
#if RMX_EXTERNAL_CONVERTER
    return externalAudio.start(audio, audioFault);
#else
    hw.StartAudio(audio);
#ifdef AFX_C49
    return audioTransfer().running();
#else
    return true;
#endif
#endif
}
bool stopAudio() {
#if RMX_EXTERNAL_CONVERTER
    return externalAudio.stop();
#else
    hw.StopAudio();
#ifdef AFX_C49
    return audioTransfer().stopped();
#else
    return true;
#endif
#endif
}
[[noreturn]] void initializationFailed() {
    audioFault();
    io.disableConverter();
    for (;;) {
        hw.SetLed(true);
        daisy::System::Delay(100);
        hw.SetLed(false);
        daisy::System::Delay(100);
    }
}
} // namespace

#ifdef AFX_C49
// Override only the HAL weak half-transfer hook. Leave libDaisy in charge
// of the IRQ, full-transfer and error handlers.
extern "C" void HAL_ADC_ConvHalfCpltCallback(ADC_HandleTypeDef* adc) {
    if (adc->Instance == ADC1 && adc->ErrorCode == HAL_ADC_ERROR_NONE)
        knobScans.mark();
}
#endif

int main() {
    hw.Init(true);
    const bool initialized = io.initialize();
    if (!initialized)
        initializationFailed();
#ifdef AFX_C49
    if (!callbackClock.configure(daisy::System::GetTickFreq()))
        initializationFailed();
#endif
#ifdef AFX_C09
    if (!panel::restoreTables())
        initializationFailed();
#endif
    initializeAudioMemory();
    if (!rmx::sample_reader::initializeTable())
        initializationFailed();
    try {
        engine = new (engineStorage) rmx::Engine;
#ifdef AFX_C09
        // Populate all 16 user slots with generated drums on the cardless panel.
        bank = new (bankStorage) rmx::SampleBank(rmx::makeFactoryBank(48000, true));
#else
        bank = new (bankStorage) rmx::SampleBank(rmx::makeFactoryBank(48000, false));
#endif
        controls = new (controlStorage) Controls(*engine);
        engine->setBank(bank);
        engine->prepare(48000, 128);
    } catch (const std::bad_alloc&) {
        initializationFailed();
    }
#ifndef AFX_C09
    // Filesystem access ends before audio, heartbeat, converter startup or permit.
    cardReport = rmx::embedded::loadBootCard(*bank, engine->params);
#endif
    engine->params.set(rmx::Param::WetOnly, 0.f);
    audioHeapBytes.store(static_cast<uint32_t>(audioMemoryUsed()), std::memory_order_relaxed);
#if RMX_EXTERNAL_CONVERTER
    rmx::embedded::ConverterPower<rmx::embedded::BoardIO> converterPower(io);
    for (;;) {
        const auto power = converterPower.poll(daisy::System::GetNow());
        if (power == decltype(converterPower)::State::Fault)
            initializationFailed();
        if (power == decltype(converterPower)::State::Ready)
            break;
        // Audio/heartbeat/permit have not started. E11 stays in dry bypass.
        daisy::System::Delay(1);
    }
    if (!converter.prepare(daisy::System::GetNow()) || !externalAudio.initialize(hw))
        initializationFailed();
#else
    hw.SetAudioSampleRate(daisy::SaiHandle::Config::SampleRate::SAI_48KHZ);
    hw.SetAudioBlockSize(128);
#endif
    daisy::AdcChannelConfig adc[10];
    for (size_t i = 0; i < 10; ++i)
        adc[i].InitSingle(daisy::DaisySeed::GetPin(15 + i));
    hw.adc.Init(adc, 10);
    hw.adc.Start();
#ifdef AFX_C15
    daisy::System::Delay(afx::c15::coldHoldMs);
#elif defined(AFX_C07)
    // Let both bias dividers settle with K1 dry before starting heartbeat.
    daisy::System::Delay(afx::c07::Insert::settleMs);
#endif
    daisy::System::Delay(20);
    std::array<float, 10> filtered{};
    for (size_t i = 0; i < 10; ++i) {
        filtered[i] = hw.adc.GetFloat(i);
        controls->knob(static_cast<rmx::hardware::Knob>(i), filtered[i]);
    }
    uint32_t keys;
    if (!io.buttons(keys) || !io.pollRearStatus())
        initializationFailed();
    debounce.begin(keys);
    controls->initializeButtons(keys & 0x1fffffff);
    calibration.load();
    if (!startAudio())
        initializationFailed();
    uint32_t lastPoll = 0, lastTouch = 0, lastLed = 0, chordAt = 0;
    bool chordDown = false, chordFired = false, calibrating = false, haveHome = false;
#ifdef AFX_C49
    // ControlRecovery blocks held keys until released. Processing stays
    // inhibited until a fresh home and endpoint are saved or power is cycled.
    calibrating = calibrationGate().repairAtBoot(keys);
    afx::c49::LeverGate lever;
#endif
    bool primePending = true;
    rmx::embedded::CallbackProgress callbackProgress;
    uint16_t homeRaw = 0;
#if RMX_EXTERNAL_CONVERTER
    uint32_t lastConverterPoll = 0;
#endif
    auto inhibitControls = [&] {
        requestProcessing.store(false, std::memory_order_relaxed);
        clearPermit();
#ifdef AFX_C49
        lever.reset();
#endif
        controls->release(0, false);
        engine->params.set(rmx::Param::XHold, 0);
        engine->params.set(rmx::Param::Overdub, 0);
#if RMX_EXTERNAL_CONVERTER
        externalAudio.inputQualified(false);
        externalAudio.audible(false);
#endif
    };
    auto cancelControlFrame = [&](uint32_t at) {
        inhibitControls();
        recovery = {};
        primePending = true;
        controlReset.request();
        chordDown = chordFired = false;
        rearmDelay.update(false, at);
#ifdef AFX_C33
        if (relayFeedback.update(false, io.hardwareArmed(), false, at).fault)
            audioFault();
#else
        relayFeedback.update(false, io.hardwareArmed(), at);
#endif
    };
    for (;;) {
        const uint32_t now = daisy::System::GetNow();
        if (static_cast<uint32_t>(now - lastPoll) < 1)
            continue;
        const bool loopDelayed = static_cast<uint32_t>(now - lastPoll) > 20;
        lastPoll = now;
        const bool rearHealthy = io.pollRearStatus();
#if RMX_EXTERNAL_CONVERTER
        if (!rearHealthy)
            audioFault();
        if (externalAudio.hardwareError())
            audioFault();
        if (!fault.load(std::memory_order_relaxed) && static_cast<uint32_t>(now - lastConverterPoll) >= 4) {
            lastConverterPoll = now;
            if (converter.poll(now, blocks.load(std::memory_order_relaxed), rearHealthy,
                               io.analogQualified()) ==
                rmx::embedded::ConverterSession<rmx::embedded::BoardIO>::State::Fault)
                audioFault();
        }
        // An observed hardware qualifier loss also revokes permit between codec
        // polls. E09's physical ANALOG_OK path does not depend on this polling.
        if (converter.ready() && !io.analogQualified())
            audioFault();
        if (fault.load(std::memory_order_relaxed))
            io.disableConverter();
#endif
        const auto gain = connection.update(io.sendReturn(), now);
        if (!gain.ready) {
            requestProcessing.store(false, std::memory_order_relaxed);
            clearPermit();
#if RMX_EXTERNAL_CONVERTER
            externalAudio.inputQualified(false);
            externalAudio.audible(false);
#endif
        }
        io.connectionGain(gain.driveSendReturn);
#ifdef AFX_C44
        fixedInput.select(gain.driveSendReturn);
#elif defined(AFX_C07)
        insert.range(gain.driveSendReturn);
#endif
#if RMX_EXTERNAL_CONVERTER
        auto inputState = inputQualification.update(converter.ready() && gain.ready &&
                                                        !fault.load(std::memory_order_relaxed),
                                                    io.inputQualified(), rearHealthy, now);
        bool inputReady = inputState.ready;
        if (!inputReady) {
            requestProcessing.store(false, std::memory_order_relaxed);
            clearPermit();
            externalAudio.inputQualified(false);
            externalAudio.audible(false);
        }
        if (inputState.fault)
            audioFault();
#endif
        const bool buttonsValid = io.buttons(keys);
        uint16_t angle = 0;
        const bool angleValid = io.releaseAngle(angle);
        const bool touchSampled = static_cast<uint32_t>(now - lastTouch) >= 4;
        rmx::embedded::Touch touch{};
        bool touchValid = false;
        if (touchSampled) {
            lastTouch = now;
            touchValid = io.touch(touch);
        }
        const bool callbackStale = controlReset.takeStaleObservation();
        const bool callbackAlive = callbackProgress.update(blocks.load(std::memory_order_relaxed), now);
        const bool frameTimedOut = static_cast<uint32_t>(daisy::System::GetNow() - now) > 20;
        const uint32_t frameGeneration = controlReset.generation();
#ifdef AFX_C49
        const bool knobsLive = foregroundScans.update(knobScans.read(), now);
#endif
        const bool otherValid = rearHealthy && !loopDelayed && !frameTimedOut && angleValid && gain.ready &&
#ifdef AFX_C49
                                knobsLive &&
#endif
                                callbackAlive && !callbackStale && !controlReset.pending() &&
                                (!calibration.ready() || calibrating || calibration.plausible(angle)) &&
                                !fault.load(std::memory_order_relaxed)
#if RMX_EXTERNAL_CONVERTER
                                && converter.ready() && io.analogQualified()
#endif
            ;
#ifdef AFX_C49
        const int displacement = calibration.displacement(angle);
        const bool leverHome = angleValid && lever.home(displacement);
#endif
        const auto state = recovery.update(
            {now, keys, buttonsValid, otherValid, touchSampled, touchValid, touch.active, touch.position,
#ifdef AFX_C49
             leverHome});
#else
             angleValid && (!calibration.ready() || calibration.position(angle) < .015f)});
#endif
        bool healthy = state.healthy;
        if (!healthy || state.clearGestures)
            inhibitControls();
        if (state.clearGestures) {
            controlReset.request();
            primePending = true;
            chordDown = chordFired = false;
            healthy = false;
        }
        if (state.reprime)
            primePending = true;
        bool primedThisFrame = false;
        if (healthy && primePending && !controlReset.pending()) {
            debounce.begin(state.keys);
            controls->~Controls();
            controls = new (controlStorage) Controls(*engine);
            controls->initializeButtons(0);
            for (size_t i = 0; i < 10; ++i) {
                filtered[i] = hw.adc.GetFloat(i);
                controls->knob(static_cast<rmx::hardware::Knob>(i), filtered[i]);
            }
            chordDown = chordFired = false;
            primePending = false;
            primedThisFrame = true;
        }
        const bool canDispatch = healthy && state.dispatch && !primePending && !primedThisFrame &&
                                 !controlReset.pending() && frameGeneration == controlReset.generation();
        if (canDispatch) {
            const uint32_t edges = debounce.update(state.keys, now), stable = debounce.state();
            // Validate debounced selector state too, before any button side effect.
            if (!controls->releaseSelection(stable & (uint32_t(1) << 30), stable & (uint32_t(1) << 31))) {
                cancelControlFrame(now);
                continue;
            }
            for (size_t i = 0; i < 29; ++i)
                if (edges & (uint32_t(1) << i))
                    controls->button(static_cast<rmx::hardware::Button>(i), bool(stable & (uint32_t(1) << i)),
                                     now);
            controls->settings(stable & (uint32_t(1) << 29));
            const bool chord =
                io.manualBypass() && (stable & (uint32_t(1) << 2)) && (stable & (uint32_t(1) << 11));
            if (chord && !chordDown) {
                chordAt = now;
                chordFired = false;
            }
            if (chord && !chordFired && static_cast<uint32_t>(now - chordAt) >= 2000) {
                chordFired = true;
                calibrating = true;
                if (!haveHome) {
                    homeRaw = angle;
                    haveHome = true;
                } else {
                    cancelControlFrame(now);
                    daisy::System::Delay(10);
                    if (!stopAudio()) {
                        // Calibration.save requires audio stopped; do not write
                        // QSPI or start a second stream after a stop failure.
                        audioFault();
                        continue;
                    }
#ifdef AFX_C49
                    // The chord predates the shutdown delay. Confirm dry again.
                    if (calibrationGate().dryRequested() && calibration.save(homeRaw, angle)) {
#else
                    if (calibration.save(homeRaw, angle)) {
#endif
                        haveHome = false;
                        calibrating = false;
                        controls->release(0);
                        engine->params.set(rmx::Param::Bank, 0);
                    }
                    // The current state/touch/angle snapshot predates QSPI I/O.
                    // It must never reach knob, touch or long-action dispatch.
                    blocks.store(0, std::memory_order_relaxed);
#if RMX_EXTERNAL_CONVERTER
                    converter.restartSilent(daisy::System::GetNow());
                    inputQualification.update(false, false, rearHealthy, daisy::System::GetNow());
                    inputReady = false;
#endif
                    if (!startAudio())
                        audioFault();
                    continue;
                }
            }
            chordDown = chord;
            for (size_t i = 0; i < 10; ++i) {
                filtered[i] += .25f * (hw.adc.GetFloat(i) - filtered[i]);
                controls->knob(static_cast<rmx::hardware::Knob>(i), filtered[i]);
            }
#ifdef AFX_C49
            const bool allowLever = calibration.ready() && !calibrating && state.releaseAllowed;
            controls->release(lever.update(displacement, calibration.travelCounts(), allowLever), allowLever);
#else
            controls->release(calibration.position(angle), calibration.ready() && state.releaseAllowed);
#endif
            if (state.touchUpdated)
                controls->touch(state.touchPosition, state.touchActive);
            controls->tick(now);
        } else {
#ifdef AFX_C49
            lever.reset();
#endif
            controls->release(0, false);
        }
        // A callback may have detected stale controls while preempting this
        // frame. Cancel late effects and require another acknowledged reset.
        const bool interrupted = frameGeneration != controlReset.generation();
        const bool late = static_cast<uint32_t>(daisy::System::GetNow() - now) > 20;
        if ((canDispatch || primedThisFrame) && (interrupted || late)) {
            // A reset may already have completed during preemption. Issue a new
            // ticket so any effects emitted after that reset are also cleared.
            cancelControlFrame(now);
            continue;
        }
        if (interrupted || controlReset.pending() || late) {
            healthy = false;
            inhibitControls();
            primePending = true;
        }
#if RMX_EXTERNAL_CONVERTER
        healthy = healthy && converter.ready() && io.analogQualified();
        externalAudio.inputQualified(inputReady && converter.ready() &&
                                     !fault.load(std::memory_order_relaxed));
        externalAudio.audible(healthy && inputReady && !fault.load(std::memory_order_relaxed));
#endif
        const bool bypassRequested = io.manualBypass();
        engine->params.set(rmx::Param::Bypass, bypassRequested ? 1.f : 0.f);
        if (healthy)
            lastHealthyControls.store(now, std::memory_order_relaxed);
        const bool eligible = healthy && !primePending && !controlReset.pending() &&
                              frameGeneration == controlReset.generation() && calibration.ready() &&
                              !calibrating && !bypassRequested
#if RMX_EXTERNAL_CONVERTER
                              && inputReady
#endif
                              && blocks.load(std::memory_order_relaxed) > 128 &&
                              !fault.load(std::memory_order_relaxed);
        const bool desired = rearmDelay.update(eligible, now);
#ifdef AFX_C33
        const bool permission = io.hardwareArmed();
        const auto relay = relayFeedback.update(desired, permission, permitOutput.asserted(), now);
#else
        const auto relay = relayFeedback.update(desired, io.hardwareArmed(), now);
#endif
        if (relay.fault)
            fault.store(true, std::memory_order_relaxed);
        requestProcessing.store(relay.allowPermit && !fault.load(std::memory_order_relaxed),
                                std::memory_order_relaxed);
        if (!relay.allowPermit)
            clearPermit();
#ifdef AFX_C09
        // One row per foreground poll keeps the full LED upload out of the audio callback.
        if (!io.serviceDisplay())
            audioFault();
#endif
        if (static_cast<uint32_t>(now - lastLed) >= 33) {
            lastLed = now;
            auto led = controls->feedback(now);
#ifdef AFX_C07
            // Flash HI, retaining tempo between flashes. Fault/calibration take priority.
            if (insert.nearLimit() && !bypassRequested && (now / 250) % 2)
                displayWord(led, {0x76, 0x06, 0});
#endif
#if RMX_EXTERNAL_CONVERTER
            if (!inputReady && !bypassRequested)
                displayWord(led, {0x06, 0x54, 0});
#endif
            if (!calibration.ready() || calibrating)
                displayWord(led, haveHome ? std::array<uint8_t, 3>{0x79, 0x54, 0x5e}
                                          : std::array<uint8_t, 3>{0x39, 0x77, 0x38});
            if (!healthy || fault.load(std::memory_order_relaxed)) {
                displayWord(led, {0x79, 0x50, 0x50});
                led[93] = 4095;
                led[94] = led[95] = 0;
            }
            if (!io.feedback(led))
                fault.store(true, std::memory_order_relaxed);
            hw.SetLed(healthy && !fault.load(std::memory_order_relaxed));
        }
    }
}
