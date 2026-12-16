// Cold-start sensitivity only. ms, mA, V, uF. No semiconductor macro models.
#include "../../c52/startup/converter.hpp"
#include <cstdio>
#include <cstdlib>
#include <initializer_list>
#ifdef NDEBUG
#error Run with charge assertions enabled
#endif

namespace {
constexpr double trip = 3334. / (1.30 * 1.002) * .88;
constexpr double remote = 65.12, target = 5.17, launch = 42.02;
struct Case {
    int mode; // 0 = existing connection, 1 = sense STAR5, 2 = sense REG5, 3 = share REG_EN
    double enable, knee, top, ramp, starCap, seedCap, regCap, fold, ceiling, eta, swLimit, swDelay;
    double resistance, threshold, hold, blank, rate;
};
struct Result {
    const char* status = "timeout";
    double exit = -1, connect = -1, at4 = -1, after4 = 10, regAt = -1, insertAt = -1, starAt = -1;
    double minVana = 10, loss = 0, switchLoss = 0, peakFeed = 0, peakFold = 0, peakSettled = 0;
    double firstDip = -1;
};

Result run(const Case& c, double dt, bool trace) {
    Result r;
    const double slew = c.top / c.ramp, alpha = -std::expm1(-dt / .010);
    double star = 0, vana = 0, seed = 0, reg = 0, rail = 0, swAt = 1e6;
    double qStar = 0, qReg = 0, qSeed = 0, senseAt = -1;
    bool enabled = false, settled = false;
    for (int i = 0; i * dt < 80; ++i) {
        const double now = i * dt, t = now + dt;
        enabled |= vana >= c.enable;
        if (enabled && vana < 3.400) { r.status = "u4_reset"; break; }
        if (enabled && star < 1.8) { r.status = "vin"; break; }
        // With common enable both inputs switch on the U18 event. Include
        // the zero-delay case, as the inputs need not have identical thresholds.
        const double sense = c.mode == 3 ? (enabled ? 5. : 0.) : c.mode == 2 ? reg : star;
        if (sense >= c.threshold && senseAt < 0) senseAt = now;
        if (senseAt >= 0 && sense < c.hold) { r.status = "switch_reset"; break; }
        const bool connected = senseAt >= 0 && now >= senseAt + c.blank;
        if (connected && r.connect < 0) r.connect = now;
        const double divider = c.mode == 2 ? reg / (43 * .985) : 0.;
        const auto [valid, branch, load, source, next, draw] =
            converter::advance(c, t, dt, star, reg, rail, enabled, swAt, target, remote, divider);
        if (!valid) { r.status = "branch"; break; }

        // Implicit Seed capacitor with a current sink that saturates at 851.36 mA.
        // Solve first for a tracking STAR5 and then (if needed) at fixed eFuse current.
        // In the latter case the bus contributes an extra dt/C in series. CT caps
        // the drive independently. The Seed input diode cannot discharge into STAR5.
        const double cmd = c.mode ? std::max(0., t - senseAt - c.blank) / c.rate : 10.;
        const double a = dt / c.seedCap, b = dt / c.starCap, g = 851.36 / c.knee;
        auto feed = [&](double vin, double z) {
            if (!connected) return 0.;
            const double res = c.resistance + z;
            const double linear = (vin * (1 + a * g) - seed) / (res * (1 + a * g) + a);
            const double saturated = (vin - seed + a * 851.36) / (res + a);
            return std::max(0., std::min(linear, saturated));
        };
        // 30 mA display, 20.15 mA local. Additional 0.25 mA for switch and divider.
        const double other = (50.15 + (c.mode ? .25 : 0.)) * std::min(1., star / c.knee);
        const double limit = trip * (star < 1.9 ? c.fold : 1.);
        const double goal = std::min(c.top, star + dt * slew);
        const double capped = feed(cmd, 0);
        double j = std::min(capped, feed(goal, 0));
        const double wanted = draw + other + j + (goal - star) / b;
        if (star < 1.9) r.peakFold = std::max(r.peakFold, wanted);
        if (settled) r.peakSettled = std::max(r.peakSettled, wanted);
        if (settled && wanted > trip) { r.status = "breaker"; break; }
        const double pass = std::min(wanted, limit);
        if (wanted > limit)
            j = std::min(capped, feed(star + b * (pass - draw - other), b));
        const double v = star + b * (pass - draw - other - j);
        const double vin = std::max((seed + a * j) / (1 + a * g), seed + a * (j - 851.36));
        const double sink = std::min(851.36, vin * g);
        assert(std::abs(j - std::min(capped, feed(v, 0))) < 1e-6);
        if (connected) assert(std::abs(j - std::max(0., (std::min(cmd, v) - vin) / c.resistance)) < 1e-6);
        r.peakFeed = std::max(r.peakFeed, j);
        r.loss += std::max(0., c.top - (v + star) / 2) * pass * .001 * dt;
        if (c.mode) r.switchLoss += std::max(0., v - vin) * j * .001 * dt;
        rail += dt * (branch - load) / remote;
        qStar += dt * (pass - draw - other - j);
        qSeed += dt * (j - sink);
        qReg += dt * (source - load - divider);
        vana += alpha * ((star + v) / 2 - vana);
        if (enabled) r.minVana = std::min(r.minVana, vana);
        star = v;
        seed = vin;
        reg = next;
        assert(std::abs(qStar - star * c.starCap) < 1e-6);
        assert(std::abs(qSeed - seed * c.seedCap) < 1e-6);
        assert(std::abs(qReg - reg * c.regCap - rail * remote) < 1e-6);
        assert(star >= 0 && star < c.top + 1e-8 && rail >= 0 && reg >= 0 && reg < target + 1e-8);
        if (trace && i % 5 == 0)
            std::printf("%.6f,%.6f,%.6f,%.6f,%.6f,%.6f,%.3f,%.3f,%.3f\n",
                        t, star, vana, reg, rail, seed, pass, draw, j);
        settled |= star >= c.top - 1e-8;
        if (star >= 1.9 && r.exit < 0) r.exit = t;
        if (star >= 4.50 && r.starAt < 0) r.starAt = t;
        if (reg >= 4.356 && r.regAt < 0) r.regAt = t;
        if (rail >= 4.356 && r.insertAt < 0) r.insertAt = t;
        if (seed >= 4.0 && r.at4 < 0) r.at4 = t;
        if (r.at4 >= 0) {
            r.after4 = std::min(r.after4, seed);
            if (seed < 4.0 && r.firstDip < 0) r.firstDip = t;
        }
        if (settled && rail >= 4.9 && reg >= target - 1e-6 && r.at4 >= 0 &&
            seed >= c.top - c.resistance * 851.36 - 1e-5) {
            r.status = (r.regAt + launch > 110 || r.insertAt + launch > 116 ||
                        r.regAt - r.starAt > 10) ? "late" : r.firstDip >= 0 ? "dip" : "clear";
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
    if (witness) std::puts("ms,star,vana,reg,insert,seed,mA,u4_mA,j4_mA");
    else std::puts("id,mode,enable,knee,top,ramp,bus,regCap,fold,wind,wait,corner,status,exit,connect,at4,minAfter4,reg,insert,star,minVana,loss_mJ,path_mJ,peakFeed,peakFold,peakSettled,dip");
    int id = 0;
    for (int mode : {0,1,2,3})
    for (double start : {4.05, 4.30})
    for (double knee : {1.7, 3.3})
    for (double top : {4.55, 5.355})
    for (double ramp : {10., 21., 58.46})
    for (int big : {0,1})
    for (double cap : {50.,108.})
    for (double fold : {.4, .6})
    for (double wind : {1600.,2000.})
    for (double wait : {0.,3.})
    for (int corner = 0; corner < (mode ? 8 : 2); ++corner) {
        ++id;
        if (witness && id != witness) continue;
        const double bus = big ? 624.12 : 408.;
        const double blank = mode == 3 ? ((corner & 2) ? .9 : 0.) : ((corner & 4) ? .9 : .1);
        const Case c{mode,start,knee,top,ramp,bus+(mode ? (big ? 1.2 : .8) : 0),
                     big ? 12.12 : 10.1,cap,fold,wind,wind==1600 ? .9 : .7,305.,wait,
                     ((corner & 1) ? .00010 : .000060) + (mode ? ((corner & 1) ? .00004 : .000014) : 0),
                     mode ? ((corner & 2) ? 3.32 : 2.72) : 0,mode ? ((corner & 2) ? 2.84 : 2.69) : 0,
                     mode ? blank : 0,(corner & 4) ? .74 : .185};
        const auto r = run(c,dt,witness);
        if (witness) return 0;
        std::printf("%d,%d,%g,%g,%g,%g,%g,%g,%g,%g,%g,%d,%s,%.4f,%.4f,%.4f,%.6f,%.4f,%.4f,%.4f,%.6f,%.5f,%.5f,%.4f,%.4f,%.4f,%.4f\n",
                    id,mode,start,knee,top,ramp,bus,cap,fold,wind,wait,corner,r.status,r.exit,r.connect,
                    r.at4,r.after4,r.regAt,r.insertAt,r.starAt,r.minVana,r.loss,r.switchLoss,r.peakFeed,
                    r.peakFold,r.peakSettled,r.firstDip);
    }
    assert(!witness);
}
