#pragma once
#include <cstdint>

namespace afx::c15 {
// C55 holds the hardware permission chain low after a line-rail fault.
// Allow 2.5 s for rail start and sense qualification, then up to 10 s for CT.
// The manual switch does not reset U33 or start this timer.
inline constexpr uint32_t coldHoldMs = 12500;
} // namespace afx::c15
