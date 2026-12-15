#pragma once
#ifdef AFX_C09
#include "../../c09/firmware/Trim.h"
#elif defined(AFX_C08)
#include "../../c08/firmware/Trim.h"
#else
#include "Trim.h"
#endif
#include <algorithm>
#include <atomic>
#include <bit>
#include <cmath>
#include <cstddef>
#include <cstdint>

namespace afx::c07 {
// One audio writer. The foreground changes range only under hardware bypass.
class Insert {
    float gain = 1.f;
    unsigned hold = 0;
    std::atomic<bool> send{false}, warning{false};

    static bool finite(float v) noexcept {
        return (std::bit_cast<uint32_t>(v) & 0x7f800000u) != 0x7f800000u;
    }

  public:
    static constexpr float ceiling = .94f;
#ifdef AFX_C08
    static constexpr unsigned settleMs = 7500;
#else
    static constexpr unsigned settleMs = 4500;
#endif
    void range(bool sendReturn) noexcept { send.store(sendReturn, std::memory_order_relaxed); }
    bool nearLimit() const noexcept { return warning.load(std::memory_order_relaxed); }

    // Call before the engine so input metering also works with aliased buffers.
    bool inspect(const float* l, const float* r, size_t n) noexcept {
        for (size_t i = 0; i < n; ++i) {
            if (!finite(l[i]) || !finite(r[i]))
                return false;
            if (std::max(std::abs(l[i]), std::abs(r[i])) >= .90f)
                hold = 48000;
        }
        return true;
    }

    // F06 limits effect peaks to .9995. Bound the calibrated DAC feed as well.
    bool finish(float* l, float* r, size_t n) noexcept {
        const auto& trim = c07Trim[send.load(std::memory_order_relaxed)];
        for (size_t i = 0; i < n; ++i) {
            const float a = l[i] * trim[0], b = r[i] * trim[1];
            if (!finite(a) || !finite(b))
                return false;
            const float peak = std::max(std::abs(a), std::abs(b));
            // Linked, instant reduction, ~100 ms recovery at 48 kHz.
            gain += (1.f - gain) / 4800.f;
            if (peak * gain > ceiling) {
                gain = ceiling / peak;
                hold = 48000;
            }
            l[i] = a * gain;
            r[i] = b * gain;
            if (hold)
                --hold;
        }
        warning.store(hold != 0, std::memory_order_relaxed);
        return true;
    }
};
} // namespace afx::c07
