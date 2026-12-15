#include "Input.h"
#include "../../c07/firmware/Insert.h"
#include <array>
#include <cassert>
#include <cstdio>
#include <limits>

struct Guard {
    bool send = false;
    void range(bool s) { send = s; }
    bool inspect(const float*, const float*, std::size_t) { return true; }
};

int main() {
    afx::c44::Input stage;
    Guard guard;
    std::array<float,129> l{}, r{};
    unsigned samples = 0;
    for (bool send : {false, true, false}) {
        stage.select(send);
        for (std::size_t n = 1; n <= 128; ++n) {
            for (std::size_t i = 0; i < n; ++i) {
                l[i] = float(i) / 128;
                r[i] = -float(n-i) / 128;
            }
            const auto a = l, b = r;
            assert(stage.prepare(l.data(), r.data(), n, guard));
            assert(guard.send == send && l == a && r == b);
            for (std::size_t i = 0; i < n; ++i) {
                assert(stage.left[i] == (send ? std::max(-1.f,-2*l[i]) : -l[i]));
                assert(stage.right[i] == (send ? std::min(1.f,-2*r[i]) : -r[i]));
                ++samples;
            }
        }
    }
    assert(!stage.prepare(l.data(),r.data(),0,guard));
    assert(!stage.prepare(l.data(),r.data(),129,guard));
    for (float v : {std::numeric_limits<float>::infinity(), std::numeric_limits<float>::quiet_NaN(),1.01f,-1.01f}) {
        l[42] = v;
        assert(!stage.prepare(l.data(),r.data(),128,guard));
        l[42] = 0;
        r[127] = v;
        assert(!stage.prepare(l.data(),r.data(),128,guard));
        r[127] = 0;
    }
    afx::c07::Insert real;
    float a = -.46f, b = .13f;
    stage.select(true);
    assert(stage.prepare(&a,&b,1,real));
    assert(real.finish(stage.left,stage.right,1) && real.nearLimit());
    assert(stage.left[0] == .92f && stage.right[0] == -.26f);
    a = .6f;
    assert(stage.prepare(&a,&b,1,real));
    assert(real.finish(stage.left,stage.right,1));
    assert(stage.left[0] == -.94f && stage.right[0] == -.26f*.94f);
    std::printf("Checked %u stereo frames, bounds, HI and linked limiter\n",samples);
}
