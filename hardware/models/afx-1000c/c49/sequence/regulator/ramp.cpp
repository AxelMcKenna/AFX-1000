// Average charge model for a hypothetical W.U4 replacement. No TI device model.
// Units throughout are V, mA, ms, uF and uC. Run with assertions enabled.
#include <algorithm>
#include <cassert>
#include <cmath>
#include <cstdio>

#ifdef NDEBUG
#error The convergence and charge checks require assertions
#endif

namespace {
constexpr double reference = 3334. / (1.3 * 1.002) * .88;
constexpr double insert = 65.12, idle = 25.53;
struct Case {
    double top, rise, bank, cap, iss, ceiling, efficiency, limit, delay, residual, precharge, threshold, timer;
};
struct Result {
    double peak{}, regAt{}, insertAt{}, lag{}, longest{}, minAfter{6}, sag{};
    bool uv{}, incomplete{};
    unsigned flags() const {
        return (peak >= reference) | ((lag + .005 > 10 || regAt > 110 || insertAt > 116) << 1)
             | (uv << 2) | ((longest >= 3) << 3) | (incomplete << 4) | ((sag > .2) << 5);
    }
};

Result run(const Case& c, double step) {
    Result out;
    const double slope = c.top / c.rise;
    const double ss = c.cap * 1.3 / c.iss;
    constexpr double target = 5.17, path = .135 / 1000;
    // Pair the earliest release with current and the latest with timing.
    // Startup delay and the current law are hypotheses to challenge on a fixture.
    const double begin = 33.16 + 8 + (4.2 * 1.02 * 1.015 + .020) / slope + .100 + .100;
    const double starCross = 33.16 + 8 + 4.50 / slope;
    constexpr double base = 851.36 + 30 + 20 + 1;
    const double charging = 624.12 * slope;
    out.peak = base + charging;
    double reg = c.precharge, rail = 0, enable = 1e6, limiting = 0;
    double delivered = c.precharge * c.bank, used = 0;
    // Direct U15 cases begin below UVLO. The timed option also admits
    // charged REG5 after a recognized reset holds U15 off.
    double highest = reg;
    for (int k = 0; k * step < 25; ++k) {
        // Do not integrate long intervals where the regulator is off-load
        // at the target and the switch is still waiting to be enabled.
        if (reg >= target - 1e-10 && enable < 1e5 && k * step < enable - step)
            k = static_cast<int>(enable / step);
        const double t = k * step;
        const double vin = std::min(c.top, 4.116 + t * slope);
        if (reg >= c.threshold && enable > 1e5)
            enable = std::max(t, c.timer) + c.delay;
        const bool on = t + 1e-10 >= enable;
        const double load = on ? idle : 0;
        const double ramp = std::min(1., c.residual + (t + .5 * step) / ss);
        // Bound output current at low voltage to avoid infinite output
        // current at zero. In boost use available power at the prior sample.
        const double budget = c.ceiling * ramp;
        const double available = c.efficiency * budget * vin / std::max(reg, vin);
        const double predicted = reg + available * step / c.bank;
        // Solve the two capacitor updates together with a forward-only switch.
        // Clamp the regulator at target and do not source unneeded current.
        double branch = 0;
        if (on) {
            const double sink = rail - load * step / insert;
            const double joint = (predicted - sink) / (step / insert + step / c.bank + path);
            const double held = (target - sink) / (step / insert + path);
            branch = std::clamp(std::min(joint, held), 0., c.limit);
        }
        const double source = std::min(available, branch + (target - reg) * c.bank / step);
        const double next = reg + (source - branch) * step / c.bank;
        rail += (branch - load) * step / insert;
        delivered += source * step;
        used += load * step;
        const double input = source * (reg + next) / (2 * c.efficiency * vin);
        const double total = base + input + (vin < c.top ? charging : 0);
        out.peak = std::max(out.peak, total);

        reg = next;
        highest = std::max(highest, reg);
        out.sag = std::max(out.sag, highest - reg);
        assert(reg >= -1e-8 && rail >= -1e-8 && reg <= target + 1e-8);
        assert(std::abs(delivered - used - reg * c.bank - rail * insert) < 1e-6);
        if (on)
            out.minAfter = std::min(out.minAfter, reg);
        // Stop crediting success if U15 could drop out. Keep integrating to
        // expose the stress. No simulated restart after an uncertain crossing.
        out.uv |= enable < 1e5 && t >= c.timer && reg < c.threshold;
        limiting = branch >= c.limit - 1e-6 ? limiting + step : 0;
        out.longest = std::max(out.longest, limiting);
        auto track = [&](double v, double& crossed) {
            if (v < 4.356)
                crossed = 0;
            else if (!crossed)
                crossed = begin + t + step;
        };
        track(reg, out.regAt);
        track(rail, out.insertAt);
        if (reg >= target - 1e-6 && rail > target - .01)
            break;
    }
    out.lag = out.regAt - starCross;
    out.incomplete = reg < target - 1e-6 || rail <= target - .01;
    return out;
}
} // namespace

int main() {
    std::puts("star_V,star_ms,bank_uF,ss_nF,iss_uA,input_cap_mA,efficiency,u15_mA,delay_ms,ss_fraction,precharge_V,u15_threshold_V,timer_ms,"
              "peak_mA,reg_ms,insert_ms,lag_ms,limiting_ms,min_reg_after_V,sag_V,flags,fine_flags,peak_diff_mA,time_diff_us");
    for (double top : {4.55, 5.355})
    for (double rise : {10., 21., 58.46})
    for (double bank : {50., 108.})
    for (double cap : {.646, .714, 7.79, 8.61})
    for (double iss : {1., 3.2})
    for (double ceiling : {410., 630., 900., 1268., 1950.})
    for (double efficiency : {.70, .90})
    for (double limit : {230., 305.})
    for (double delay : {0., 3.})
    for (double residual : {0., .5, 1.})
    for (double threshold : {2.35, 2.45})
    for (double precharge : {0., .2, 2.34, 5.17})
    for (double timer : {0., 2.35, 6.6}) {
        if (timer && (cap > 1 || threshold != 2.45))
            continue;
        if (!timer && precharge >= threshold)
            continue;
        if (cap > 1 && (residual != 0 || precharge != 0))
            continue;
        const Case c{top, rise, bank, cap, iss, ceiling, efficiency, limit, delay, residual, precharge, threshold, timer};
        const Result coarse = run(c, .001), fine = run(c, .00025);
        const double dt = std::max(std::abs(coarse.regAt - fine.regAt),
                                   std::abs(coarse.insertAt - fine.insertAt));
        std::printf("%.3f,%.2f,%.0f,%.3f,%.1f,%.0f,%.2f,%.0f,%.0f,%.1f,%.2f,%.2f,%.2f,"
                    "%.3f,%.4f,%.4f,%.4f,%.4f,%.5f,%.5f,%u,%u,%.3f,%.2f\n",
                    top,rise,bank,cap,iss,ceiling,efficiency,limit,delay,residual,precharge,threshold,timer,
                    fine.peak,fine.regAt,fine.insertAt,fine.lag,fine.longest,fine.minAfter,fine.sag,
                    coarse.flags(),fine.flags(),std::abs(coarse.peak-fine.peak),dt*1000);
    }
}
