#include "RelayFeedback.h"
#include "Timing.h"
#include <cassert>
#include <cstdint>
#include <initializer_list>

// D28 reports permission, not actual transfer. Model a two-heartbeat response
// after the user exits dry bypass. A missing permission must never be retried
// by the foreground after it latches a fault.
int main() {
    using namespace rmx::embedded;
    static_assert(afx::c15::coldHoldMs == 12500 && RearmDelay::stableMs == 550);
    for (uint32_t base : {0u, UINT32_MAX - 300u}) {
        for (unsigned held : {0u, 7250u, 10000u}) {
            for (unsigned dry : {0u, 300u, 7200u, 10000u}) {
                RearmDelay delay;
                RelayFeedback monitor;
                bool permit = false, fault = false, everWet = false;
                for (unsigned ms = 0; ms <= 11000; ++ms) {
                    const bool armed = permit && ms >= held;
                    const bool desired = delay.update(!fault && ms >= dry, base + ms);
                    const auto status = monitor.update(desired, armed, base + ms);
                    fault |= status.fault;
                    permit = status.allowPermit && !fault;
                    assert(!armed || (ms >= dry + 550 && ms >= held));
                    if (ms < dry + 550 || fault)
                        assert(!permit);
                    if (status.fault)
                        assert(ms == dry + 570);
                    everWet |= armed;
                }
                assert(fault == (held > dry + 570));
                assert(everWet == !fault);
            }
        }
        RelayFeedback monitor;
        assert(monitor.update(true, false, base).allowPermit);
        assert(monitor.update(true, true, base + 2).allowPermit);
        auto missing = monitor.update(true, false, base + 3);
        assert(!missing.allowPermit && !missing.fault);
        assert(monitor.update(true, false, base + 23).fault);
    }
}
