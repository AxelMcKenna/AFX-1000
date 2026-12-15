#include "RelayFeedback.h"
#include "../../c07/firmware/Insert.h"
#include <cassert>
#include <initializer_list>

using namespace rmx::embedded;
static_assert(afx::c07::Insert::settleMs == 7500);
static_assert(RearmDelay::stableMs == 550);

int main() {
    for (int delay : {180, 300, 360, 390, 420, 520, 600}) {
        RearmDelay rearm;
        RelayFeedback relay;
        bool permit = false, fault = false;
        for (int ms = 0; ms <= 590; ++ms) {
            auto result = relay.update(rearm.update(true, ms), permit && ms >= delay, ms);
            if (ms < 550)
                assert(!result.allowPermit);
            permit = result.allowPermit;
            if (result.fault) {
                assert(ms == 570 && !permit);
                fault = true;
                break;
            }
        }
        assert(fault == (delay == 600));
        if (!fault) {
            assert(permit);
            auto loss = relay.update(true, false, 591);
            assert(!loss.allowPermit && !loss.fault);
            assert(relay.update(true, false, 611).fault);
        }
        assert(!rearm.update(false, 612));
        assert(!rearm.update(true, 613));
    }
}
