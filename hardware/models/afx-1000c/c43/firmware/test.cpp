#include "Polarity.h"
#include "../../c07/firmware/Insert.h"
#include <array>
#include <cassert>
#include <cstdint>
#include <cstdio>
#include <limits>

int main() {
    afx::c43::Polarity p{};
    afx::c07::Insert guard;
    std::array<float, 129> left{}, right{};
    unsigned samples = 0;
    for (size_t n = 1; n <= 128; ++n) {
        for (size_t i = 0; i < n; ++i) {
            left[i] = static_cast<float>(i) / 128.f;
            right[i] = -static_cast<float>(n-i) / 128.f;
        }
        auto beforeL = left, beforeR = right;
        assert(guard.inspect(left.data(), right.data(), n));
        assert(p.prepare(left.data(), right.data(), n));
        for (size_t i = 0; i < n; ++i) {
            assert(p.left[i] == -left[i] && p.right[i] == -right[i]);
            ++samples;
        }
        assert(left == beforeL && right == beforeR);
    }
    assert(!p.prepare(left.data(), right.data(), 0));
    assert(!p.prepare(left.data(), right.data(), 129));
    left[42] = std::numeric_limits<float>::quiet_NaN();
    assert(!guard.inspect(left.data(), right.data(), 128));
    std::printf("Checked %u stereo frames before DSP\n", samples);
}
