#pragma once

namespace afx::c49 {

// Both SAI1 blocks and their DMA request and stream enables must agree.
// Verify the peripheral state after the Seed API, which returns void.
struct AudioTransfer {
    bool a, b, requestA, requestB, streamA, streamB;
    bool running() const noexcept {
        return a && b && requestA && requestB && streamA && streamB;
    }
    bool stopped() const noexcept {
        return !a && !b && !requestA && !requestB && !streamA && !streamB;
    }
};
} // namespace afx::c49
