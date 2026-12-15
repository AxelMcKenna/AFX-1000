#include "RelayFeedback.h"
#include <cassert>
#include <cstdint>
#include <initializer_list>

// 48 kHz, 128 frames per callback. One tick = 1/3 microsecond.
// Request is sampled by the callback. Disregard a coincident rising edge
// on release of CLEAR_N. Two subsequent rising edges must propagate to D28.
int main() {
    using rmx::embedded::RelayFeedback;
    static_assert(RelayFeedback::responseMs == 20);
    for (uint32_t base : {0u, UINT32_MAX - 10u}) {
        for (int initial : {0, 1}) {
            for (int phase = 0; phase < 8000; phase += 25) {
                for (bool healthy : {false, true}) {
                    RelayFeedback feedback;
                    bool first = false, second = false;
                    bool heartbeat = initial;
                    int callback = phase;
                    for (unsigned ms = 0; ms <= 20; ++ms) {
                        while (healthy && callback < int(ms * 3000)) {
                            heartbeat = !heartbeat;
                            if (callback > phase && heartbeat) {
                                second = first;
                                first = true;
                            }
                            callback += 8000;
                        }
                        auto result = feedback.update(true, second, base + ms);
                        if (healthy && ms >= 14)
                            assert(second);
                        assert(result.fault == (!healthy && ms == 20));
                        assert(result.allowPermit != result.fault);
                    }
                }
            }
        }
    }
}
