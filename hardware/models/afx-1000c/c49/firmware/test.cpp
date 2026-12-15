#ifdef NDEBUG
#error Enable assertions for the callback timing test
#endif
#include "CallbackClock.h"
#include <cassert>
#include <cstdio>
#include <initializer_list>

static uint32_t legacy(uint32_t a, uint32_t b, uint32_t mhz) {
    return b / mhz - a / mhz;
}

int main() {
    afx::c49::CallbackClock clock;
    assert(clock.elapsedUs(0, 10) == UINT32_MAX);
    for (const uint32_t mhz : {200u, 240u}) {
        assert(clock.configure(mhz * 1000000));
        const uint32_t budget = 2400 * mhz;
        const uint32_t origin = 0u - 500 * mhz;
        assert(clock.elapsedUs(origin, 500 * mhz) == 1000);
        assert(legacy(origin, 500 * mhz, mhz) > 4000000000u);
        // Every wrap position for a full budget, both sides of the deadline,
        // plus the adjacent non-wrapping cases.
        for (uint32_t i = 0; i <= budget + 2; ++i) {
            const uint32_t a = 0u - i;
            for (uint32_t length : {0u, 1u, mhz - 1, mhz, budget - 1, budget, budget + 1, UINT32_MAX}) {
                const uint32_t b = a + length;
                const uint32_t elapsed = clock.elapsedUs(a, b);
                assert(elapsed == (uint64_t{length} + mhz - 1) / mhz);
                assert((elapsed > 2400) == (length > budget));
            }
        }
        // An imposed 1 ms callback every 128 frames for 12 hours at 48 kHz.
        // A 64-bit time base supplies the reference, rounded down at sample time.
        uint32_t falseFaults = 0;
        constexpr uint32_t blocks = 12 * 3600 * 375;
        for (uint32_t n = 0; n < blocks; ++n) {
            const uint32_t a = static_cast<uint32_t>(uint64_t{n} * mhz * 1000000 / 375);
            const uint32_t b = a + mhz * 1000;
            falseFaults += legacy(a, b, mhz) > 2400;
            assert(clock.elapsedUs(a, b) == 1000);
        }
        assert(falseFaults != 0);
        std::printf("%u MHz, %u synthetic blocks, C44 false flags %u, C49 none\n",
                    mhz, blocks, falseFaults);
    }
    for (uint32_t hz : {0u, 999999u, 239999999u, 240000001u, UINT32_MAX}) {
        assert(!clock.configure(hz));
        assert(clock.elapsedUs(12, 13) > 2400);
    }
}
