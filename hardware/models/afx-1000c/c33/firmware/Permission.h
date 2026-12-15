#pragma once

#include "RelayFeedback.h"
#include <atomic>
#include <cstdint>

namespace afx::c33 {

// Foreground only. D28 is U24.9 permission, not a relay contact sensor.
// An observed dropout cannot become an acknowledgement of a new request.
class Permission {
    enum class Phase { Idle, Clearing, Requested, Confirmed, Dropped, Fault };
    Phase phase_ = Phase::Idle;
    uint32_t since_{};

  public:
    using Result = rmx::embedded::RelayFeedback::Result;
    static constexpr auto responseMs = rmx::embedded::RelayFeedback::responseMs;

    Result update(bool desired, bool armed, bool asserted, uint32_t now) noexcept {
        const auto expired = static_cast<uint32_t>(now - since_) >= responseMs;
        if (phase_ == Phase::Fault)
            return {false, true};
        if (!desired) {
            // Foreground may sample D28 immediately before it removes D26.
            // Allow propagation on shutdown, but diagnose a stuck-high line.
            if (!armed) {
                phase_ = Phase::Idle;
            } else if (phase_ != Phase::Clearing) {
                phase_ = Phase::Clearing;
                since_ = now;
            } else if (expired) {
                phase_ = Phase::Fault;
            }
            return {false, phase_ == Phase::Fault};
        }
        switch (phase_) {
        case Phase::Idle:
        case Phase::Clearing:
            if (armed) {
                phase_ = Phase::Fault;
                break;
            }
            phase_ = Phase::Requested;
            since_ = now;
            break;
        case Phase::Requested:
            if (expired || (armed && !asserted))
                phase_ = Phase::Fault;
            else if (armed)
                phase_ = Phase::Confirmed;
            break;
        case Phase::Confirmed:
            if (!armed || !asserted) {
                phase_ = Phase::Dropped;
                since_ = now;
            }
            break;
        case Phase::Dropped:
            // Give the other pole of the manual switch time to cancel.
            // Keep D26 low even if D28 bounces back during that interval.
            if (expired)
                phase_ = Phase::Fault;
            break;
        case Phase::Fault:
            break;
        }
        return {phase_ == Phase::Requested || phase_ == Phase::Confirmed, phase_ == Phase::Fault};
    }
};

// Only the audio callback may assert D26. The foreground may revoke a
// request and clear the pin. Recheck D28 at the actual rising command to
// cover the interval between foreground request and callback service.
class PermitOutput {
    static_assert(std::atomic<bool>::is_always_lock_free);
    std::atomic<bool> high_{};

  public:
    bool asserted() const noexcept { return high_.load(std::memory_order_acquire); }

    template <class IO> void clear(IO& io) noexcept {
        io.relayPermit(false);
        high_.store(false, std::memory_order_release);
    }

    template <class IO> bool drive(IO& io, bool on) noexcept {
        if (!on) {
            clear(io);
            return true;
        }
        if (!asserted() && io.hardwareArmed()) {
            clear(io);
            return false;
        }
        io.relayPermit(true);
        high_.store(true, std::memory_order_release);
        return true;
    }
};
} // namespace afx::c33
