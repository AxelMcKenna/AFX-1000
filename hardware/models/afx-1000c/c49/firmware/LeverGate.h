#pragma once
#include <algorithm>
#include <cstdint>

namespace afx::c49 {
// Count distances from the calibrated home, positive toward the end stop.
class LeverGate {
    bool active{};

  public:
    static constexpr int rest = 16, engage = 20;
    static constexpr bool home(int counts) noexcept { return counts <= rest; }
    void reset() noexcept { active = false; }

    float update(int counts, int travel, bool allowed) noexcept {
        if (!allowed || travel < 200 || travel > 700 || home(counts)) {
            reset();
            return 0;
        }
        if (counts >= engage)
            active = true;
        if (!active)
            return 0;

        // Map the first active counts above the controls' 1.5% threshold.
        // Match the original curve from halfway through full travel.
        if (2 * counts >= travel)
            return std::min(1.f, float(counts) / travel);
        return .015f + .485f * (counts - rest) / (.5f * travel - rest);
    }
};
} // namespace afx::c49
