#pragma once
#include "rmx/controls/HardwareControls.h"
#include <algorithm>
#include <cmath>

namespace afx::c09 {
// C09 only. All state belongs to the foreground and is reset on control recovery.
class Controls final : public rmx::hardware::Controls {
    using Base = rmx::hardware::Controls;
    using Knob = rmx::hardware::Knob;
    using Param = rmx::Param;
    rmx::Engine& engine;
    float depthAnchor = 0;
    bool primed = false, wasOn = false;
    float lastGain[2]{-1.f, -1.f};
    int timeZone = -1, padZone = -1;

    // Enter a new zone only after crossing the boundary by the given fraction
    // of one zone. The initial sample and large jumps go straight to their zone.
    static float zone(float x, int& previous, float margin) noexcept {
        const float scaled = 8.f * x;
        if (previous < 0 || scaled < previous - margin || scaled >= previous + 1 + margin)
            previous = std::min(7, static_cast<int>(scaled));
        return (previous + .5f) / 8.f;
    }
    bool active(Param p) const noexcept { return engine.params.get(p) > .5f; }

  public:
    explicit Controls(rmx::Engine& e) noexcept : Base(e), engine(e) {}

    void knob(Knob id, float x) noexcept {
        if (!std::isfinite(x))
            return;
        x = std::clamp(x, 0.f, 1.f);
        if (id == Knob::SceneDepth) {
            const bool on = active(Param::SceneOn);
            if (!primed || (wasOn && !on))
                depthAnchor = x;
            wasOn = on;
            // The shared mapping starts a scene on any accepted depth change.
            // While off, measure *cumulative* movement from a stationary anchor.
            if (primed && !on && std::abs(x - depthAnchor) < .015f)
                return;
            primed = true;
            depthAnchor = x;
        } else if (id == Knob::SceneTime) {
            x = zone(x, timeZone, .08f);
        } else if (id == Knob::Input || id == Knob::Output) {
            // Unity within 1% of centre. Keep both endpoints and a continuous taper.
            const float distance = std::max(0.f, std::abs(x - .5f) - .01f);
            x = .5f + std::copysign(distance / .98f, x - .5f);
            // Do not let the general ADC deadband strand the gain just off unity.
            auto& previous = lastGain[id == Knob::Output];
            if (x == previous || (x != .5f && x != 0.f && x != 1.f && std::abs(x - previous) < 1.f / 512))
                return;
            previous = x;
            engine.params.set(id == Knob::Input ? Param::InputGain : Param::OutputGain,
                              (x - .5f) * (x < .5f ? 48.f : 24.f));
            return;
        }
        Base::knob(id, x);
        if (id == Knob::SceneDepth)
            wasOn = active(Param::SceneOn);
    }

    void touch(float x, bool down) noexcept {
        if (!down || !std::isfinite(x)) {
            padZone = -1;
            Base::touch(0.f, false);
            return;
        }
        Base::touch(zone(std::clamp(x, 0.f, 1.f), padZone, .125f), true);
    }

    auto feedback(uint32_t now) const noexcept {
        auto lights = Base::feedback(now);
        if (!active(Param::IsolateOn))
            std::fill_n(lights.begin() + 10, 4, 0);
        // Three separate amber dots replace the RGB ring. A dim first dot
        // distinguishes an armed scene at zero depth from a disabled scene.
        const float depth = engine.params.get(Param::SceneDepth);
        const bool on = active(Param::SceneOn);
        for (unsigned i = 0; i < 3; ++i) {
            const float fill = std::clamp(3.f * depth - i, 0.f, 1.f);
            lights[93 + i] = on
                ? std::max(i == 0 ? 600 : 0, static_cast<int>(4095 * fill)) : 0;
        }
        if (active(Param::SamplerMute))
            lights[24] = (now / 250) % 2 ? 4095 : 0;
        return lights;
    }
};
} // namespace afx::c09
