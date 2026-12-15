#pragma once
#include <cstdint>
#include <cstring>
extern "C" uint8_t __live_start[], __live_end[];

namespace panel {
// After hw.Init has mapped QSPI. Only the startup path reads this region.
// The DSP sees exactly the linked binary tables in internal D2 RAM.
inline bool restoreTables() {
    const auto* source = reinterpret_cast<const uint8_t*>(0x900c0000u);
    uint32_t crc = ~uint32_t{0};
    for (unsigned i = 0; i < 0x1fffcu; ++i) {
        crc ^= source[i];
        for (int bit = 0; bit < 8; ++bit)
            crc = (crc >> 1) ^ (0xedb88320u & (0u - (crc & 1u)));
    }
    if (~crc != *reinterpret_cast<const uint32_t*>(0x900dfffcu)) return false;
    auto length = reinterpret_cast<uintptr_t>(__live_end) - reinterpret_cast<uintptr_t>(__live_start);
    std::memcpy(__live_start, source, length);
    return std::memcmp(__live_start, source, length) == 0;
}
}
