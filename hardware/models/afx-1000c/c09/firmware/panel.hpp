#pragma once
// C09 controller. Pure data transforms, no MCU or register setup.
#include <array>
#include <cstdint>

namespace panel {
constexpr unsigned slot(unsigned id) {
    // 6 switched common anodes with 16 occupied sinks on each row.
    if (id < 48) return 18*(id/16) + id%16;
    if (id < 69) return 18*(3+(id-48)/8) + 8+(id-48)%8;
    if (id < 93) return 18*(3+(id-69)/8) + (id-69)%8;
    return 5*18 + 13 + (id-93);
}
using Lights = std::array<uint16_t,96>;
using Frame = std::array<uint8_t,218>;
constexpr uint16_t expand(uint16_t x) {
    return x >= 4095 ? 65535 : uint16_t((x << 4) | (x >> 8));
}
constexpr Frame encode(const Lights& lights) {
    Frame bytes{};
    // TI SNVSC36A table 7-7. Write from 0x200, little-endian 16-bit mode 3.
    bytes[0]=0x80;
    bytes[1]=0x20;
    for (unsigned i=0;i<lights.size();++i) {
        const unsigned pos=2+2*slot(i);
        auto value=expand(lights[i]);
        bytes[pos]=uint8_t(value);
        bytes[pos+1]=uint8_t(value>>8);
    }
    return bytes;
}
// Q7 first, 4 bytes of active-low keys then a fifth register strapped 01011010.
// A mismatch invalidates the sample. The caller must signal a missed poll.
constexpr bool decode(const std::array<uint8_t,5>& bytes, uint32_t& keys) {
    if (bytes[4]!=0x5a) return false;
    keys=0;
    for (unsigned i=0;i<4;++i)
        for (unsigned j=0;j<8;++j)
            if (!(bytes[i] & (128u>>j))) keys |= uint32_t(1)<<(8*i+j);
    return true;
}
}
