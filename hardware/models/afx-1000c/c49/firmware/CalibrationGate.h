#pragma once
#include <cstdint>

namespace afx::c49 {
struct CalibrationGate {
    static constexpr uint32_t chord = (1u << 2) | (1u << 11);
    bool manual, permit, armed, fault;
    bool dryRequested() const noexcept { return manual && !permit && !armed && !fault; }

    // A shifted magnet can put the entire stroke outside the stored limits.
    // Only request calibration mode. Never accept this sample as an endpoint.
    bool repairAtBoot(uint32_t keys) const noexcept {
        // Bits 29..31 are persistent selector positions, not momentary keys.
        return dryRequested() && (keys & ((1u << 29) - 1)) == chord && (keys >> 30) != 3;
    }
};
} // namespace afx::c49
