#pragma once

#include <atomic>
#include <cstdint>

namespace afx::c49 {

// One writer (ADC1 DMA half-transfer interrupt), two independent observers.
// Consecutive half-transfer marks in circular mode span all ten channels.
class ScanCount {
    static_assert(std::atomic<uint32_t>::is_always_lock_free);
    std::atomic<uint32_t> count_{};

  public:
    void mark() noexcept {
        count_.store(count_.load(std::memory_order_relaxed) + 1u, std::memory_order_release);
    }
    uint32_t read() const noexcept { return count_.load(std::memory_order_acquire); }
};

class ScanProgress {
    uint32_t previous_{}, changedAt_{};
    uint32_t needed_ = 2;
    bool started_{};

  public:
    static constexpr uint32_t maxAgeMs = 20;
    bool update(uint32_t marks, uint32_t now) noexcept {
        // Check age before accepting new progress. A delayed poll cannot
        // use a change seen after the deadline to hide an expired interval.
        if (!started_ || static_cast<uint32_t>(now - changedAt_) > maxAgeMs) {
            started_ = true;
            previous_ = marks;
            changedAt_ = now;
            needed_ = 2;
            return false;
        }
        const uint32_t delta = marks - previous_;
        if (delta != 0) {
            previous_ = marks;
            changedAt_ = now;
            needed_ = delta >= needed_ ? 0 : needed_ - delta;
        }
        return needed_ == 0;
    }
};

} // namespace afx::c49
