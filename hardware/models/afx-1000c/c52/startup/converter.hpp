// Shared average model of TPS63000 startup, REG5 and the insert branch.
// Units: ms, mA, V and uF. Keep charge checks at the call sites.
#pragma once
#include <algorithm>
#include <cassert>
#include <cmath>

namespace converter {
struct Step {
    bool valid;
    double branch, load, source, next, draw;
};

template <class Config>
Step advance(const Config& c, double t, double dt, double star, double reg, double rail,
             bool enabled, double& swAt, double target, double remote, double divider = 0) {
    if (reg >= 2.45 && swAt > 1e5)
        swAt = t - dt + c.swDelay;
    const bool on = t - dt >= swAt;
    if (on && reg < 2.45) {
        return {false, 0, 0, 0, 0, 0};
    }
    // Free-running U4 until regulation. Limit both winding current
    // and average input power. Linear interpolation is a hypothesis.
    const double wind = enabled ? 400 + (c.ceiling - 400) * std::min(1., reg / 1.2) : 0;
    // Solve I*(reg + 0.5*dt*I/C) <= eta*Vin*wind. Ignore the
    // simultaneous branch withdrawal for this conservative ceiling.
    const double power = c.eta * star * wind;
    const double available = !enabled ? 0 : std::min(wind, 2 * power /
        (reg + std::sqrt(reg * reg + 2 * power * dt / c.regCap)));
    // U15 135 mohm path, charge sharing solved implicitly. Forward only.
    const double load = on ? std::min(25.53, rail * remote / dt) : 0;
    const double free = reg + dt * (available - divider) / c.regCap;
    const double sink = rail - dt * load / remote;
    const double joint = (free - sink) / (dt / remote + dt / c.regCap + .000135);
    const double held = (target - sink) / (dt / remote + .000135);
    const double branch = on ? std::clamp(std::min(joint, held), 0., c.swLimit) : 0;
    const double source = std::min(available, (target - reg) * c.regCap / dt + branch + divider);
    const double next = reg + dt * (source - branch - divider) / c.regCap;
    const double draw = enabled ? source * (reg + next) / (2 * c.eta * star) : 0;
    assert(draw <= wind + 1e-6);
    return {true, branch, load, source, next, draw};
}
}
