// Average charge sensitivity model only. No device macro models.
// ms, mA, V, uF, uC. Stop on loss of input range, branch UV or breaker exposure.
#include <algorithm>
#include <cassert>
#include <cmath>
#include <cstdio>
#include <cstdlib>
#include <initializer_list>

#ifdef NDEBUG
#error Run with charge and range assertions enabled
#endif

namespace {
constexpr double trip = 3334. / (1.30 * 1.002) * .88;
constexpr double remote = 65.12, target = 5.17, delay = 42.02;
struct Case {
    double enable, knee, top, ramp, starCap, regCap, base, fold, ceiling, eta, swLimit, swDelay;
};
struct Result {
    const char* status = "timeout";
    double low = 10, lowA = 10, below = 0, lag = -1, reached = -1, insertAt = -1, starAt = -1;
    double peak = 0, limited = 0, energy = 0, maxPower = 0;
};

Result run(const Case& c, double dt, bool trace) {
    Result r;
    const double slew = c.top / c.ramp, alpha = -std::expm1(-dt / .010);
    double star = 0, vana = 0, reg = 0, rail = 0, swAt = 1e6;
    double qStar = 0, qReg = 0;
    bool enabled = false, settled = false;
    double release = 1e6, below = 0;
    const bool supervisor = c.enable > 4.2 && c.enable < 4.3;
    for (int i = 0; i * dt < 90; ++i) {
        const double t = (i + 1) * dt;
        if (vana >= c.enable && release > 1e5)
            release = t - dt + (supervisor ? .040 : 0.);
        enabled |= t - dt >= release;
        if (enabled && star < 1.8) {
            r.status = "vin";
            break;
        }
        if (reg >= 2.45 && swAt > 1e5)
            swAt = t - dt + c.swDelay;
        const bool on = t - dt >= swAt;
        if (on && reg < 2.45) {
            r.status = "branch";
            break;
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
        const double free = reg + dt * available / c.regCap;
        const double sink = rail - dt * load / remote;
        const double joint = (free - sink) / (dt / remote + dt / c.regCap + .000135);
        const double held = (target - sink) / (dt / remote + .000135);
        const double branch = on ? std::clamp(std::min(joint, held), 0., c.swLimit) : 0;
        const double source = std::min(available, (target - reg) * c.regCap / dt + branch);
        const double next = reg + dt * (source - branch) / c.regCap;
        const double draw = enabled ? source * (reg + next) / (2 * c.eta * star) : 0;
        assert(draw <= wind + 1e-6);
        // Non-converter load ramps linearly to its allocation by the selected knee.
        // No 24 V boost during this cold-start interval.
        const double other = c.base * std::min(1., star / c.knee);
        const double limit = trip * (star < 1.9 ? c.fold : 1.);
        const double wanted = draw + other + c.starCap * std::min(slew, (c.top - star) / dt);
        r.peak = std::max(r.peak, wanted);
        if (settled && wanted > trip) {
            r.status = "breaker";
            break;
        }
        const double pass = std::min(limit, wanted);
        const double v = star + dt * (pass - draw - other) / c.starCap;
        const double watts = (c.top - (v + star) / 2) * pass * .001;
        r.energy += std::max(0., watts) * dt;
        r.maxPower = std::max(r.maxPower, watts);
        if (wanted > limit) r.limited += dt;
        if (enabled) r.low = std::min({r.low, v, star});
        rail += dt * (branch - load) / remote;
        qStar += dt * (pass - draw - other);
        qReg += dt * (source - load);
        vana += alpha * ((star + v) / 2 - vana);
        if (enabled) {
            r.lowA = std::min(r.lowA, vana);
            below = vana < 4.2 ? below + dt : 0;
            r.below = std::max(r.below, below);
        }
        star = v;
        reg = next;
        assert(std::abs(qStar - star * c.starCap) < 1e-6);
        assert(std::abs(qReg - reg * c.regCap - rail * remote) < 1e-6);
        assert(star >= 0 && star < c.top + 1e-8 && rail >= 0 && reg >= 0 && reg < target + 1e-8);
        if (trace && (i % 10 == 0 || (enabled && v < 1.8)))
            std::printf("%.6f,%.6f,%.6f,%.6f,%.6f,%.4f,%.4f,%.4f,%.4f\n",
                        t,star,vana,reg,rail,wanted,pass,draw,watts);
        settled |= star >= c.top - 1e-8;
        if (star >= 4.50 && r.starAt < 0) r.starAt = t + delay;
        if (reg >= 4.356 && r.reached < 0) r.reached = t + delay;
        if (rail >= 4.356 && r.insertAt < 0) r.insertAt = t + delay;
        if (settled && rail >= 4.9 && reg >= target - 1e-6) {
            r.lag = r.reached - r.starAt;
            r.status = (r.reached > 110 || r.insertAt > 116 || r.lag > 10) ? "late" : "clear";
            break;
        }
    }
    return r;
}
}

int main(int argc, char** argv) {
    assert(argc == 2 || argc == 3);
    const double dt = std::atof(argv[1]) / 1000;
    const int witness = argc == 3 ? std::atoi(argv[2]) : 0;
    assert(dt > 0 && dt <= .002);
    if (witness)
        std::puts("ms_from_slew,star_V,vana_V,reg_V,insert_V,demand_mA,pass_mA,u4_mA,pass_W");
    else
        std::puts("id,enable_V,knee_V,top_V,ramp_ms,star_uF,reg_uF,base_mA,fold,wind_mA,eta,limit_mA,delay_ms,status,low_V,lowA_V,under4V2_ms,peak_mA,limited_ms,loss_mJ,max_W,star_ms,reg_ms,insert_ms,lag_ms");
    int id = 0;
    for (double start : {1.9, 2.1, 4.2 * 1.012, 4.05, 4.40, 4.30})
    for (double knee : {1.9, 3.3})
    for (double top : {4.55, 5.355})
    for (double ramp : {10., 21., 58.46})
    for (double bus : {376., 624.12})
    for (double cap : {50., 108.})
    for (double base : {100., 300., 500., 700., 901.36})
    for (double fold : {.4, .6, 1.})
    for (double wind : {1600., 2000.})
    for (double eta : {.7, .9})
    for (double limit : {230., 305.})
    for (double wait : {0., 3.}) {
        ++id;
        if (witness && id != witness) continue;
        const Case c{start,knee,top,ramp,bus,cap,base,fold,wind,eta,limit,wait};
        const auto r = run(c, dt, witness);
        if (witness) return 0;
        std::printf("%d,%g,%g,%g,%g,%g,%g,%g,%g,%g,%g,%g,%g,%s,%.6f,%.6f,%.5f,%.3f,%.5f,%.5f,%.5f,%.5f,%.5f,%.5f,%.5f\n",
            id,start,knee,top,ramp,bus,cap,base,fold,wind,eta,limit,wait,r.status,
            r.low,r.lowA,r.below,r.peak,r.limited,r.energy,r.maxPower,r.starAt,r.reached,r.insertAt,r.lag);
    }
    assert(!witness);
}
