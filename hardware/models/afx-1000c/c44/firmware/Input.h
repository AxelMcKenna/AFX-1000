#pragma once
#include <algorithm>
#include <atomic>
#include <bit>
#include <cstddef>
#include <cstdint>

namespace afx::c44 {
// Foreground selects the range while dry. The callback takes one snapshot
// for both channels and the existing output calibration and peak guard.
class Input {
    std::atomic<bool> requested{false};

  public:
    float left[128], right[128];

    void select(bool send) noexcept { requested.store(send, std::memory_order_relaxed); }

    template<class Guard>
    bool prepare(const float* l, const float* r, std::size_t n, Guard& guard) noexcept {
        if (!n || n > 128)
            return false;
        const bool send = requested.load(std::memory_order_relaxed);
        const float scale = send ? -2.f : -1.f;
        for (std::size_t i = 0; i < n; ++i) {
            // Reject NaN, infinity and out-of-range ADC samples before clipping.
            for (float v : {l[i], r[i]})
                if ((std::bit_cast<uint32_t>(v) & 0x7fffffffU) > 0x3f800000U)
                    return false;
            left[i] = std::clamp(l[i] * scale, -1.f, 1.f);
            right[i] = std::clamp(r[i] * scale, -1.f, 1.f);
        }
        guard.range(send);
        return guard.inspect(left, right, n);
    }
};
} // namespace afx::c44
