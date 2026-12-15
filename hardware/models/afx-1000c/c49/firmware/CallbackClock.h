#pragma once
#include <cstdint>

namespace afx::c49 {

// libDaisy TIM2 counts up modulo 2^32. GetUs() scales the absolute
// timestamp and therefore loses the modulus needed for subtraction.
class CallbackClock {
    uint32_t ticksPerUs_{};

  public:
    // Configure once before starting audio. These are the two clock plans
    // of the pinned Daisy Seed library with the default TIM2 prescaler.
    bool configure(uint32_t hz) noexcept {
        ticksPerUs_ = (hz == 200000000u || hz == 240000000u) ? hz / 1000000u : 0u;
        return ticksPerUs_ != 0;
    }

    // A block must take less than a complete TIM2 cycle. Round up so the
    // first tick beyond 2400 us still trips the existing deadline check.
    uint32_t elapsedUs(uint32_t start, uint32_t finish) const noexcept {
        if (!ticksPerUs_)
            return UINT32_MAX;
        const uint32_t ticks = finish - start;
        return ticks / ticksPerUs_ + (ticks % ticksPerUs_ != 0);
    }
};

} // namespace afx::c49
