#pragma once
#if !defined(AFX_C49) || defined(__arm__) || defined(NDEBUG)
#error This two-sector fake is for C49 host tests with assertions only
#endif
#include <algorithm>
#include <array>
#include <cassert>
#include <cstdint>
#include <cstring>

namespace daisy {
struct QSPIHandle {
    enum class Result { OK, ERR };
    static constexpr uint32_t base = 0x7f0000, sector = 4096;
    alignas(32) std::array<uint8_t, 2 * sector> bytes;
    unsigned erased = sector, programmed = 20, erases{}, writes{};
    bool failErase{}, failProgram{};
    const uint8_t* replaceRead{};

    QSPIHandle() { bytes.fill(0xff); }

    uint8_t* at(uint32_t address) {
        assert(address == base || address == base + sector);
        return bytes.data() + (address - base);
    }
    Result EraseSector(uint32_t address) {
        ++erases;
        assert(erased <= sector);
        std::fill_n(at(address), erased, 0xff);
        return failErase ? Result::ERR : Result::OK;
    }
    Result WritePage(uint32_t address, uint32_t count, uint8_t* data) {
        ++writes;
        assert(count == 20 && programmed <= count);
        auto dst = at(address);
        for (uint32_t i = 0; i < programmed; ++i)
            dst[i] &= data[i];
        return failProgram ? Result::ERR : Result::OK;
    }
    void* GetData(uint32_t address) {
        if (replaceRead && writes)
            return const_cast<uint8_t*>(replaceRead);
        return at(address);
    }
};
} // namespace daisy

inline void dsy_dma_invalidate_cache_for_buffer(uint8_t* data, int bytes) {
    assert(reinterpret_cast<uintptr_t>(data) % 32 == 0 && bytes == 32);
}
