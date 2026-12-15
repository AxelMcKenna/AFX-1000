#ifdef NDEBUG
#error Enable assertions for scan tests
#endif
#ifndef AFX_C08
#error Use the C49 rearm configuration
#endif
#include "KnobScan.h"
#include "ControlReset.h"
#include "../../c33/firmware/Permission.h"
#include <cassert>
#include <cstdio>
#include <initializer_list>

using afx::c49::ScanCount;
using afx::c49::ScanProgress;
using namespace rmx::embedded;

static void sweep(uint32_t origin, uint32_t count) {
    for (uint32_t gap = 1; gap <= 40; ++gap) {
        ScanProgress monitor;
        assert(!monitor.update(count, origin));
        assert(!monitor.update(count, origin + 1));
        assert(!monitor.update(count + 1, origin + 2));
        assert(monitor.update(count + 2, origin + 3));
        const auto now = origin + 3 + gap;
        // A new count first observed too late cannot erase the gap.
        assert(monitor.update(count + 4, now) == (gap <= 20));
        if (gap > 20)
            assert(!monitor.update(count + 5, now + 1));
        assert(monitor.update(count + 6, now + 2));
        assert(monitor.update(count + 6, now + 22));
        assert(!monitor.update(count + 6, now + 23));
        assert(!monitor.update(count + 7, now + 24));
        assert(!monitor.update(count + 7, now + 45));
        assert(!monitor.update(count + 8, now + 46));
        assert(monitor.update(count + 9, now + 47));
    }
}

struct IO {
    bool pin{}, feedback{};
    void relayPermit(bool value) { pin = value; }
    bool hardwareArmed() { return feedback; }
};

static void recovery(uint32_t origin, bool midBlock) {
    ScanCount scans;
    ScanProgress foreground, audio;
    PriorityControlReset reset;
    RearmDelay rearm;
    ControlRecovery controls;
    afx::c33::PermitOutput permit;
    IO io;
    static_assert(RearmDelay::stableMs == 550);
    static_assert(ScanProgress::maxAgeMs == ControlRecovery::touchFreshMs);

    // First callback resets the engine. No data at startup.
    assert(!foreground.update(scans.read(), origin));
    assert(!audio.update(scans.read(), origin));
    auto initial = reset.begin(false);
    assert(initial.reset);
    reset.complete(initial);
    // No pot values are changing. DMA is still making regular progress.
    for (uint32_t ms = 1; ms <= 1000; ++ms) {
        const uint32_t now = origin + ms;
        scans.mark();
        scans.mark();
        assert(foreground.update(scans.read(), now));
        assert(audio.update(scans.read(), now));
        assert(!reset.begin(true).reset);
        const auto state = controls.update({now, 0, true, true, true, true, false, 0, true});
        assert(state.healthy);
        auto ready = rearm.update(state.dispatch, now);
        assert(permit.drive(io, ready));
        assert(io.pin == (ms >= 552));
    }
    assert(permit.asserted());
    io.feedback = true;
    const uint32_t stop = origin + 1000;
    // Both readings remain within the permitted window up to and including 20 ms.
    assert(foreground.update(scans.read(), stop + 20));
    const bool entry = audio.update(scans.read(), stop + (midBlock ? 20 : 21));
    auto ticket = reset.begin(entry);
    assert(ticket.reset == !midBlock);
    const bool exit = audio.update(scans.read(), stop + 22) && entry;
    reset.observeFreshness(exit);
    assert(!exit && reset.pending());
    assert(permit.drive(io, exit && !ticket.reset && !reset.pending()));
    assert(!io.pin && !permit.asserted());
    reset.complete(ticket);
    assert(reset.pending() == midBlock);
    assert(reset.takeStaleObservation() && !reset.takeStaleObservation());
    // Invalid controls cancel pending actions, even with a held button and strip.
    assert(!foreground.update(scans.read(), stop + 22));
    auto lost = controls.update({stop + 22, 1, true, false, true, true, true, .5f, false});
    assert(lost.clearGestures && !lost.dispatch && !lost.healthy);
    assert(!rearm.update(lost.healthy, stop + 22));
    reset.request();
    reset.complete(reset.begin(false));
    assert(!reset.pending());
    io.feedback = false;
    for (uint32_t ms = 23; ms <= 574; ++ms) {
        const uint32_t now = stop + ms;
        scans.mark();
        const bool ok = foreground.update(scans.read(), now);
        const bool fresh = audio.update(scans.read(), now);
        assert(ok == (ms >= 24) && ok == fresh);
        assert(!reset.begin(fresh).reset);
        auto state = controls.update({now, 1, true, ok, true, true, true, .5f, false});
        assert(!state.keys && !state.touchActive && !state.releaseAllowed);
        assert(state.reprime == (ms == 24));
        assert(state.dispatch == (ms > 24));
        const bool ready = rearm.update(state.healthy && !reset.pending(), now);
        assert(permit.drive(io, ready && fresh));
        assert(io.pin == (ms == 574));
    }
}

int main() {
    for (auto origin : {0u, UINT32_MAX - 10, UINT32_MAX - 1015}) {
        for (uint32_t count : {0u, UINT32_MAX, UINT32_MAX - 1, UINT32_MAX - 5})
            sweep(origin, count);
        recovery(origin, false);
        recovery(origin, true);
    }
    std::puts("480 scan gaps and six callback, held-control and rearm scenarios passed");
}
