#include "Controls.h"
#include <cassert>
#include <memory>

#include <array>
#include <bit>
#include <cstdio>
#include <vector>

namespace {
using rmx::hardware::Knob;

// Two seconds at 48 kHz. Feed centre-position controls once per millisecond.
// The perturbation represents error AFTER the MCU's existing low-pass filter.
template <typename Control>
std::vector<float> play(bool perturb, bool expectScene) {
    auto engine = std::make_unique<rmx::Engine>();
    engine->prepare(48000, 128);
    Control knobs(*engine);
    std::vector<float> out(2 * 96000);
    for (int ms = 0; ms < 2000; ++ms) {
        const float noise = perturb && ms ? (ms % 2 ? .008f : -.008f) : 0.f;
        knobs.knob(Knob::Input, .5f + noise);
        knobs.knob(Knob::Output, .5f - noise);
        knobs.knob(Knob::SceneTime, .5f + noise);
        knobs.knob(Knob::SceneDepth, .5f + noise);
        float l[48], r[48];
        for (int i = 0; i < 48; ++i) {
            const double phase = (48 * ms + i) * 6.283185307179586 / 48000;
            l[i] = .19 * std::sin(phase * 83) + .05 * std::sin(phase * 7013);
            r[i] = .17 * std::sin(phase * 997) - .04 * std::sin(phase * 12347);
        }
        engine->process(l, r, out.data() + 48 * ms, out.data() + 96000 + 48 * ms, 48, {});
    }
    assert((engine->params.get(rmx::Param::SceneOn) > .5f) == expectScene);
    return out;
}

void compareAudio() {
    const auto reference = play<rmx::hardware::Controls>(false, false);
    const auto original = play<rmx::hardware::Controls>(true, true);
    const auto revised = play<afx::c09::Controls>(true, false);
    int changed = 0;
    double energy = 0;
    for (size_t i = 0; i < reference.size(); ++i) {
        energy += reference[i] * reference[i];
        assert(std::isfinite(reference[i]) && std::isfinite(original[i]));
        changed += original[i] != reference[i];
        assert(std::bit_cast<uint32_t>(reference[i]) == std::bit_cast<uint32_t>(revised[i]));
    }
    assert(energy > 1 && changed > 0);
    std::printf("Synthetic jitter, changed channel samples before %d, after 0 of %zu\n", changed, revised.size());
}
} // namespace

int main() {
    compareAudio();
    using rmx::hardware::Button;
    using rmx::hardware::Knob;
    using rmx::Param;
    auto engine = std::make_unique<rmx::Engine>();
    auto& params = engine->params;
    afx::c09::Controls c(*engine);
    constexpr std::array<double,8> printed{1./16, 1./8, 1./4, 1./2, 3./4, 1., 2., 4.};
    for (int i = 0; i < 8; ++i) {
        c.touch((i + .5f) / 8.f, true);
        assert(rmx::xPadDivision(params.snapshot()) == printed[i]);
        c.touch(0, false);
    }
    auto tap = [&](Button key, unsigned t) {
        c.button(key, true, t);
        c.button(key, false, t + 30);
    };
    c.knob(Knob::SceneDepth, .5f);
    for (int i = 0; i < 5000; ++i) {
        c.knob(Knob::SceneDepth, .5f + (i % 23 - 11) * .001f);
        assert(params.get(Param::SceneOn) == 0);
    }
    for (int i = 1; i <= 20; ++i)
        c.knob(Knob::SceneDepth, .5f + i * .001f);
    assert(params.get(Param::SceneOn) == 1);
    c.knob(Knob::SceneDepth, .53f);
    assert(std::abs(params.get(Param::SceneDepth) - .53f) < .002f);
    params.set(Param::SceneOn, 0); // engine cleared the scene on lever return
    c.knob(Knob::SceneDepth, .54f);
    c.knob(Knob::SceneDepth, .53f);
    assert(params.get(Param::SceneOn) == 0);
    tap(Button::Scene1, 100);
    assert(params.get(Param::SceneOn) == 1 && params.get(Param::SceneType) == 1);
    for (int n = 0; n <= 3; ++n) {
        c.knob(Knob::SceneDepth, n / 3.f);
        auto lights = c.feedback(200);
        assert(lights[1] && lights[93]);
        for (int k = 0; k < 3; ++k)
            assert(lights[93 + k] == (k < n ? 4095 : n == 0 && k == 0 ? 600 : 0));
    }
    tap(Button::Scene1, 250);
    for (int k = 93; k < 96; ++k)
        assert(!c.feedback(300)[k]);
    tap(Button::Isolate2, 350);
    assert(c.feedback(400)[12] == 4095);
    tap(Button::Isolate2, 450);
    assert(c.feedback(500)[12] == 0);
    params.set(Param::SamplerMute, 1);
    assert(c.feedback(500)[24] == 0 && c.feedback(750)[24] == 4095);

    for (int n = 1; n < 8; ++n) {
        const float edge = n / 8.f;
        c.knob(Knob::SceneTime, edge - .05f);
        c.touch(edge - .05f, true);
        for (int i = 0; i < 100; ++i) {
            c.knob(Knob::SceneTime, edge + (i % 2 ? .009f : -.009f));
            c.touch(edge + (i % 2 ? .015f : -.015f), true);
            assert(params.get(Param::SceneTime) == n-1 && params.get(Param::XRoll) == n-1);
        }
        c.knob(Knob::SceneTime, edge + .011f);
        c.touch(edge + .016f, true);
        assert(params.get(Param::SceneTime) == n && params.get(Param::XRoll) == n);
        c.knob(Knob::SceneTime, edge - .009f);
        c.touch(edge - .015f, true);
        assert(params.get(Param::SceneTime) == n && params.get(Param::XRoll) == n);
        c.knob(Knob::SceneTime, edge - .011f);
        c.touch(0.f, false);
        c.touch(edge - .001f, true);
        assert(params.get(Param::SceneTime) == n-1 && params.get(Param::XRoll) == n-1);
    }
    for (auto id : {Knob::Input, Knob::Output}) {
        const auto gain = id == Knob::Input ? Param::InputGain : Param::OutputGain;
        for (float edge : {.489f, .511f}) {
            c.knob(id, .2f);
            c.knob(id, edge);
            assert(params.get(gain) != 0.f);
            c.knob(id, .5f);
            assert(params.get(gain) == 0.f);
        }
        for (int i = 0; i <= 1000; ++i) {
            c.knob(id, i / 1000.f);
            if (i == 0) assert(params.get(gain) == -24.f);
            if (490 <= i && i <= 510) assert(params.get(gain) == 0.f);
            if (i == 1000) assert(params.get(gain) == 12.f);
        }
    }
}
