#pragma once
#include "WireFormat.h"
#include <initializer_list>

namespace afx::c07 {
// NXP MPR121, eight electrodes, grounded ADDR. All transactions run in foreground.
template <class Write, class Read, class Delay>
bool prepareStrip(Write write, Read read, Delay delay) {
    constexpr uint8_t addr = 0x5a;
    if (!write(addr, 0x80, {0x63}))
        return false;
    delay(2);
    uint8_t cfg = 0;
    if (!read(addr, 0x5d, &cfg, 1) || cfg != 0x24 || !write(addr, 0x5e, {0}))
        return false;
    // Rising/falling/touched baseline filters. Keep each write <= BoardIO's 8 bytes.
    if (!write(addr, 0x2b, {1, 1, 0, 0, 1, 1, 0xff, 2}) || !write(addr, 0x33, {0, 0, 0}))
        return false;
    for (int i = 0; i < 8; ++i)
        if (!write(addr, 0x41 + 2 * i, {12, 6}))
            return false;
    // FFI 6 samples, 16 uA, CDT 0.5 us, SFI 4, ESI 1 ms. Initialise baselines.
    if (!write(addr, 0x5b, {0, 0x10, 0x20, 0x88}))
        return false;
    delay(150);
    return read(addr, 0x5e, &cfg, 1) && cfg == 0x88;
}

inline bool stripPosition(const uint8_t (&frame)[38], rmx::embedded::Touch& out) {
    // Burst from register 0 through 0x25, including ELE0..7 baseline MSBs.
    if ((frame[1] & 0x80) || frame[2])
        return false;
    std::array<uint16_t, 8> delta{};
    for (int i = 0; i < 8; ++i) {
        int filtered = frame[4 + i * 2] | (frame[5 + i * 2] << 8);
        int baseline = frame[0x1e + i] << 2;
        if (filtered > 1023 || baseline == 0)
            return false;
        delta[i] = static_cast<uint16_t>(std::max(0, baseline - filtered));
    }
    out = rmx::embedded::touchPosition(delta);
    return true;
}
} // namespace afx::c07
