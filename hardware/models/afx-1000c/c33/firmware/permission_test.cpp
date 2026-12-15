#include "Permission.h"
#include "../../c15/firmware/Timing.h"
#include <cassert>
#include <cstdint>
#include <cstdio>
#include <initializer_list>

using afx::c33::Permission;
using afx::c33::PermitOutput;
using rmx::embedded::RearmDelay;

struct Pins {
    bool d26{}, d28{};
    int rises{};
    void relayPermit(bool high) {
        rises += high && !d26;
        d26 = high;
    }
    bool hardwareArmed() const { return d28; }
};

static_assert(afx::c15::coldHoldMs == 12500 && RearmDelay::stableMs == 550);
static_assert(Permission::responseMs == 20);

// Simulate foreground requests every millisecond. 128 frames at 48 kHz
// take 8000 thirds of a microsecond. Discount the coincident clock edge.
void clockTest(uint32_t start, int offset, bool initial, bool qualified) {
    Pins io;
    PermitOutput out;
    Permission monitor;
    bool first = false, beat = initial;
    int callback = offset;
    bool request = false;
    for (unsigned ms = 0; ms <= 22; ++ms) {
        while (callback < int(ms * 3000)) {
            assert(out.drive(io, request));
            beat = !beat;
            if (callback > offset && beat && io.d26 && qualified) {
                io.d28 = first;
                first = true;
            }
            callback += 8000;
        }
        auto result = monitor.update(true, io.d28, out.asserted(), start + ms);
        if (!result.allowPermit)
            out.clear(io);
        request = result.allowPermit;
        assert(result.fault == (!qualified && ms >= 20));
        assert(result.allowPermit != result.fault);
        if (ms >= 14 && qualified)
            assert(io.d28 && io.d26);
        if (ms >= 20 && !qualified)
            assert(!io.d26);
    }
    assert(io.rises == 1);
}

void dropTest(uint32_t base, unsigned pattern) {
    Permission monitor;
    assert(monitor.update(true, false, false, base).allowPermit);
    assert(monitor.update(true, true, true, base + 12).allowPermit);
    // Once low, every possible 19-sample bounce pattern must stay inhibited.
    for (unsigned ms = 0; ms <= 20; ++ms) {
        const bool d28 = ms > 0 && ((pattern >> (ms - 1)) & 1u);
        auto result = monitor.update(true, d28, ms == 0, base + 13 + ms);
        assert(!result.allowPermit && result.fault == (ms == 20));
    }
    assert(monitor.update(false, false, false, base + 34).fault);
    assert(!monitor.update(true, true, false, base + 800).allowPermit);
}

void edges(uint32_t base) {
    Pins io;
    Permission stuck, early, late, missed, idle;
    PermitOutput out;
    assert(stuck.update(true, true, false, base).fault);
    assert(early.update(true, false, false, base).allowPermit);
    assert(early.update(true, true, false, base + 1).fault);
    io.d28 = true;
    assert(!out.drive(io, true) && !io.d26 && io.rises == 0);
    assert(late.update(true, false, false, base).allowPermit);
    assert(late.update(true, true, true, base + 20).fault);
    assert(missed.update(true, false, false, base).allowPermit);
    assert(missed.update(true, true, true, base + 19).allowPermit);
    assert(!missed.update(true, true, false, base + 20).allowPermit);
    for (unsigned ms = 0; ms <= 20; ++ms) {
        auto result = idle.update(false, true, false, base + ms);
        assert(!result.allowPermit && result.fault == (ms == 20));
    }
    // Manual switch pole skew cancels the loss. First qualify dry,
    // then wait the full 550 ms again, including across clock wrap.
    for (unsigned skew = 0; skew < 20; ++skew) {
        Permission manual;
        RearmDelay delay;
        assert(manual.update(true, false, false, base).allowPermit);
        assert(manual.update(true, true, true, base + 10).allowPermit);
        for (unsigned t = 0; t <= skew; ++t) {
            auto r = manual.update(t != skew, false, t == 0, base + 11 + t);
            assert(!r.allowPermit && !r.fault);
        }
        assert(!delay.update(false, base + 11 + skew));
        for (unsigned t = 0; t <= 550; ++t) {
            uint32_t now = base + 12 + skew + t;
            auto r = manual.update(delay.update(true, now), false, false, now);
            assert(!r.fault && r.allowPermit == (t == 550));
        }
    }
    // Recorded counterexample in the inherited monitor.
    rmx::embedded::RelayFeedback prior;
    assert(prior.update(true, true, base).allowPermit);
    assert(!prior.update(true, false, base + 1).allowPermit);
    assert(prior.update(true, true, base + 2).allowPermit);
}

int main() {
    for (uint32_t start : {0u, UINT32_MAX - 14u}) {
        edges(start);
        for (unsigned p = 0; p < (1u << 19); ++p)
            dropTest(start, p);
        for (int offset = 0; offset < 8000; offset += 25)
            for (bool initial : {false, true})
                for (bool good : {false, true})
                    clockTest(start, offset, initial, good);
    }
    std::puts("1048576 dropout histories, 2560 heartbeat cases, 40 manual transitions and edge tests passed");
}
