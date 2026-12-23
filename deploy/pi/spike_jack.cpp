// M1 feasibility spike, not the product host. Four in, four out: 1-2 through
// the engine, 3-4 delayed to match. Answers U1, U2 and U3 in docs/deck.md.
#include "rmx/Engine.h"
#include <array>
#include <atomic>
#include <chrono>
#include <csignal>
#include <cstdio>
#include <cstdlib>
#include <cstring>
#include <jack/jack.h>
#include <string>
#include <thread>
#if defined(__x86_64__)
#include <immintrin.h>
#endif

namespace {
constexpr uint32_t kRate = 48000;
constexpr uint32_t kMaxFrames = 4096;
constexpr size_t kPorts = 4;

volatile std::sig_atomic_t stopRequested = 0;
volatile std::sig_atomic_t resetRequested = 0;

void enableFlushToZero() {
#if defined(__aarch64__)
    uint64_t fpcr = 0;
    __asm__ __volatile__("mrs %0, fpcr" : "=r"(fpcr));
    __asm__ __volatile__("msr fpcr, %0" : : "r"(fpcr | (uint64_t{1} << 24)));
#elif defined(__x86_64__)
    _mm_setcsr(_mm_getcsr() | 0x8040); // FTZ | DAZ
#endif
}

struct Host {
    jack_client_t* client{};
    std::array<jack_port_t*, kPorts> in{}, out{};
    rmx::SampleBank bank = rmx::makeFactoryBank();
    rmx::Engine engine;
    // engine.latencySamples() of history for each cue channel.
    std::array<std::array<float, 64>, 2> cue{};
    size_t cueDelay{}, cueIndex{};

    jack_nframes_t expectedTime{};
    std::atomic<uint32_t> xruns{}, missedCycles{}, callbacks{}, overDeadline{}, worstPermille{},
        bufferFrames{};
    std::atomic<float> masterPeak{}, cuePeak{};
    std::atomic<bool> clearStats{}, serverGone{};

    void process(uint32_t frames) noexcept {
        const auto start = std::chrono::steady_clock::now();
        // PipeWire's JACK layer does not reliably raise the xrun callback when
        // this client is late, but the frame clock still jumps over lost cycles.
        const auto cycleTime = jack_last_frame_time(client);
        const bool missed = callbacks != 0 && cycleTime != expectedTime;
        expectedTime = cycleTime + frames;
        std::array<const float*, kPorts> source{};
        std::array<float*, kPorts> sink{};
        for (size_t i = 0; i < kPorts; ++i) {
            source[i] = static_cast<const float*>(jack_port_get_buffer(in[i], frames));
            sink[i] = static_cast<float*>(jack_port_get_buffer(out[i], frames));
        }
        engine.process(source[0], source[1], sink[0], sink[1], frames);
        float peak = 0;
        for (uint32_t f = 0; f < frames; ++f) {
            for (size_t c = 0; c < 2; ++c) {
                const float value = source[c + 2][f];
                sink[c + 2][f] = cue[c][cueIndex];
                cue[c][cueIndex] = value;
                peak = std::max(peak, std::abs(value));
            }
            cueIndex = (cueIndex + 1) % cueDelay;
        }
        if (clearStats.exchange(false, std::memory_order_relaxed)) {
            xruns = missedCycles = callbacks = overDeadline = worstPermille = 0;
            masterPeak = cuePeak = 0;
        }
        masterPeak = std::max(masterPeak.load(), engine.meters.input.load());
        cuePeak = std::max(cuePeak.load(), peak);
        bufferFrames = frames;
        ++callbacks;
        if (missed)
            ++missedCycles;
        const std::chrono::duration<double> spent = std::chrono::steady_clock::now() - start;
        const auto permille = static_cast<uint32_t>(spent.count() * kRate / frames * 1000);
        worstPermille = std::max(worstPermille.load(), permille);
        if (permille >= 1000)
            ++overDeadline;
    }
};

void printStats(const Host& host, const char* label) {
    std::printf("%s frames=%u callbacks=%u xruns=%u missed_cycles=%u worst_callback=%.1f%% over_deadline=%u "
                "peak_in_1-2=%.3f peak_in_3-4=%.3f bpm=%.1f\n",
                label, host.bufferFrames.load(), host.callbacks.load(), host.xruns.load(),
                host.missedCycles.load(), host.worstPermille.load() / 10., host.overDeadline.load(),
                static_cast<double>(host.masterPeak.load()), static_cast<double>(host.cuePeak.load()),
                static_cast<double>(host.engine.meters.tempo.load()));
    std::fflush(stdout);
}

int usage() {
    std::puts("usage: afx_spike_jack [--scene off|0-9] [--depth 0-1] [--output REGEX] [--seconds N]\n"
              "  --output  device input ports to connect to, default FLX4; 'none' to skip\n"
              "  SIGUSR1 clears the counters\nScenes:");
    for (size_t i = 0; i < rmx::sceneNames.size(); ++i)
        std::printf("  %zu  %s\n", i, rmx::sceneNames[i].data());
    return 2;
}

bool connectOutputs(Host& host, const std::string& pattern) {
    const char** ports =
        jack_get_ports(host.client, pattern.c_str(), JACK_DEFAULT_AUDIO_TYPE, JackPortIsInput);
    size_t count = 0;
    while (ports && ports[count])
        ++count;
    bool ok = count == kPorts;
    if (!ok)
        std::printf("U2 FAIL: '%s' matches %zu audio output channels, need exactly 4\n", pattern.c_str(),
                    count);
    for (size_t i = 0; i < count; ++i) {
        std::printf("device channel %zu: %s\n", i + 1, ports[i]);
        if (ok && jack_connect(host.client, jack_port_name(host.out[i]), ports[i]) != 0) {
            std::printf("could not connect out_%zu\n", i + 1);
            ok = false;
        }
    }
    jack_free(ports);
    return ok;
}
} // namespace

int main(int argc, char** argv) {
    int scene = -1;
    float depth = .6f;
    long seconds = 0;
    std::string output = "FLX4";
    for (int i = 1; i < argc; i += 2) {
        const std::string option = argv[i];
        if (i + 1 >= argc)
            return usage();
        const std::string value = argv[i + 1];
        if (option == "--scene" && value == "off")
            scene = -1;
        else if (option == "--scene" && value.size() == 1 && value[0] >= '0' && value[0] <= '9')
            scene = value[0] - '0';
        else if (option == "--depth")
            depth = std::strtof(value.c_str(), nullptr);
        else if (option == "--output")
            output = value;
        else if (option == "--seconds")
            seconds = std::strtol(value.c_str(), nullptr, 10);
        else
            return usage();
    }

    static Host host;
    host.client = jack_client_open(
        "afx-1000", static_cast<jack_options_t>(JackNoStartServer | JackUseExactName), nullptr);
    if (!host.client) {
        std::puts(
            "cannot open JACK client 'afx-1000': is the server running (use pw-jack), or another copy?");
        return 1;
    }
    if (jack_get_sample_rate(host.client) != kRate) {
        std::printf("server runs at %u Hz; the engine needs 48000\n", jack_get_sample_rate(host.client));
        jack_client_close(host.client);
        return 1;
    }

    host.engine.setBank(&host.bank);
    host.engine.prepare(kRate, kMaxFrames);
    host.cueDelay = host.engine.latencySamples();
    if (host.cueDelay == 0 || host.cueDelay > host.cue[0].size()) {
        std::printf("unexpected engine latency: %zu\n", host.cueDelay);
        return 1;
    }
    if (scene >= 0) {
        host.engine.params.set(rmx::Param::SceneType, static_cast<float>(scene));
        host.engine.params.set(rmx::Param::SceneDepth, depth);
        host.engine.params.set(rmx::Param::SceneOn, 1);
    }

    for (size_t i = 0; i < kPorts; ++i) {
        const auto number = std::to_string(i + 1);
        host.in[i] = jack_port_register(host.client, ("in_" + number).c_str(), JACK_DEFAULT_AUDIO_TYPE,
                                        JackPortIsInput, 0);
        host.out[i] = jack_port_register(host.client, ("out_" + number).c_str(), JACK_DEFAULT_AUDIO_TYPE,
                                         JackPortIsOutput, 0);
        if (!host.in[i] || !host.out[i]) {
            std::puts("cannot register ports");
            return 1;
        }
    }
    jack_set_thread_init_callback(host.client, [](void*) { enableFlushToZero(); }, nullptr);
    jack_set_process_callback(
        host.client,
        [](jack_nframes_t frames, void* arg) {
            static_cast<Host*>(arg)->process(frames);
            return 0;
        },
        &host);
    jack_set_xrun_callback(
        host.client,
        [](void* arg) {
            ++static_cast<Host*>(arg)->xruns;
            return 0;
        },
        &host);
    jack_on_shutdown(host.client, [](void* arg) { static_cast<Host*>(arg)->serverGone = true; }, &host);
    std::signal(SIGINT, [](int) { stopRequested = 1; });
    std::signal(SIGTERM, [](int) { stopRequested = 1; });
    std::signal(SIGUSR1, [](int) { resetRequested = 1; });
    if (jack_activate(host.client) != 0) {
        std::puts("cannot activate JACK client");
        return 1;
    }

    std::printf("running: scene=%s depth=%.2f frames=%u cue_delay=%zu\n",
                scene < 0 ? "off" : rmx::sceneNames[static_cast<size_t>(scene)].data(),
                static_cast<double>(depth), jack_get_buffer_size(host.client), host.cueDelay);
    int result = 0;
    if (output != "none" && !connectOutputs(host, output))
        result = 3;
    std::fflush(stdout);

    for (long elapsed = 0;
         result == 0 && !stopRequested && !host.serverGone && (!seconds || elapsed < seconds);) {
        std::this_thread::sleep_for(std::chrono::seconds(1));
        ++elapsed;
        if (resetRequested) {
            resetRequested = 0;
            host.clearStats = true;
            std::puts("counters cleared");
        } else if (elapsed % 10 == 0) {
            printStats(host, "stats");
        }
    }
    if (host.serverGone) {
        std::puts("JACK server went away");
        result = 4;
    }
    printStats(host, "final");
    jack_client_close(host.client);
    return result;
}
