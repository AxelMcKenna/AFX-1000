#pragma once
#include <cstddef>

namespace afx::c43 {
// C43 removes the inverting ADC stage. Restore the previous DSP input
// convention before mixing samples or generating asymmetric effects.
struct Polarity {
    float left[128], right[128];
    bool prepare(const float* l, const float* r, std::size_t frames) noexcept {
        if (frames == 0 || frames > 128)
            return false;
        for (std::size_t i = 0; i < frames; ++i) {
            left[i] = -l[i];
            right[i] = -r[i];
        }
        return true;
    }
};
} // namespace afx::c43
