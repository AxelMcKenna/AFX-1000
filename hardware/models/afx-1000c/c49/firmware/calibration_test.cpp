#include "AudioTransfer.h"
#include "Calibration.h"
#include "CalibrationGate.h"
#include "ControlRecovery.h"
#include "LeverGate.h"
#include <cstdio>
#include <initializer_list>

using rmx::embedded::Calibration;
using Flash = daisy::QSPIHandle;

static void confirm(Flash& flash, uint16_t home, uint16_t end) {
    Calibration reboot(flash);
    assert(reboot.load() && reboot.ready());
    assert(reboot.position(home) == 0 && reboot.position(end) == 1);
    assert(reboot.plausible(home) && reboot.plausible(end));
    assert(!reboot.plausible((home + 2048) % 4096));
}

static void repairTest() {
    using afx::c49::CalibrationGate;
    constexpr uint32_t chord = CalibrationGate::chord;
    for (unsigned i = 0; i < 16; ++i) {
        CalibrationGate gate{bool(i & 1), bool(i & 2), bool(i & 4), bool(i & 8)};
        assert(gate.dryRequested() == (i == 1));
        for (uint32_t selectors = 0; selectors < 8; ++selectors) {
            const uint32_t keys = chord | (selectors << 29);
            assert(gate.repairAtBoot(keys) == (i == 1 && selectors < 6));
            for (unsigned bit = 0; bit < 29; ++bit)
                assert(!gate.repairAtBoot(keys ^ (1u << bit)));
        }
    }

    Flash f;
    Calibration c(f);
    assert(c.save(0, 438));
    assert(!c.plausible(2000) && !c.plausible(2438));
    CalibrationGate dry{true, false, false, false};
    const bool repair = dry.repairAtBoot(chord);
    rmx::embedded::ControlRecovery recovery;
    auto poll = [&](uint32_t now, uint32_t buttons, bool angleValid) {
        const bool acceptable = angleValid && (repair || c.plausible(2000));
        return recovery.update({now, buttons, true, acceptable, true, true, false, 0, false});
    };
    assert(!poll(0, chord, false).healthy);
    for (uint32_t ms = 1; ms <= 2500; ++ms) {
        const auto state = poll(ms, chord, true);
        assert(state.healthy && !state.releaseAllowed && !state.keys);
    }
    for (uint32_t ms = 2501; ms <= 2507; ++ms)
        assert(!poll(ms, 0, true).keys);
    assert(poll(2508, chord, true).keys == chord);
    assert(f.writes == 1 && f.erases == 1);
    confirm(f, 0, 438);
    assert(c.save(2000, 2438));
    confirm(f, 2000, 2438);
}

static void leverTest() {
    using afx::c49::LeverGate;
    LeverGate lever;
    static_assert(LeverGate::rest == 16 && LeverGate::engage == 20);
    for (int span = 200; span <= 700; ++span) {
        for (int sign : {-1, 1}) {
            Flash flash;
            Calibration c(flash);
            const int home = sign > 0 ? 4040 : 56;
            auto raw = [&](int d) { return uint16_t((home + sign * d + 4096) % 4096); };
            assert(c.save(home, raw(span)) && c.travelCounts() == span);
            auto read = [&](int d) {
                const int counts = c.displacement(raw(d));
                assert(counts == d && lever.home(counts) == (d <= 16));
                return lever.update(counts, c.travelCounts(), true);
            };

            float last = 0;
            for (int d = -16; d <= span; ++d) {
                const float amount = read(d);
                assert(d < 20 ? amount == 0 : amount > last && amount > .015f);
                if (2 * d >= span)
                    assert(amount == c.position(raw(d)));
                last = amount;
            }
            assert(last == 1 && read(span + 1) == 1);
            for (int d = span - 1; d >= 0; --d) {
                const float amount = read(d);
                assert(d <= 16 ? amount == 0 : amount < last && amount > .015f);
                last = amount;
            }
            for (int d : {18, 19, 17, 19, 0, 13, -13, 16})
                assert(read(d) == 0);
            assert(read(20) > 0 && read(17) > 0);
            assert(lever.update(span, span, false) == 0 && read(19) == 0);
            assert(read(20) > 0);
            lever.reset();
            assert(read(18) == 0);
        }
    }
    assert(lever.update(100, 0, true) == 0 && lever.update(100, 701, true) == 0);
}

int main() {
    leverTest();
    std::puts("1002 lever sweeps across zero, home play, hysteresis and reset passed");
    repairTest();
    std::puts("Dry repair gates, held boot chord, invalid angle and shifted magnet passed");
    for (unsigned i = 0; i < 64; ++i) {
        afx::c49::AudioTransfer status{bool(i & 1), bool(i & 2), bool(i & 4),
                                      bool(i & 8), bool(i & 16), bool(i & 32)};
        assert(status.running() == (i == 63));
        assert(status.stopped() == (i == 0));
    }
    Flash original;
    Calibration c(original);
    assert(!c.load() && !c.ready());
    for (uint16_t end : {0, 199, 701, 3897, 3395, 4496})
        assert(!c.save(0, end));
    assert(!c.save(4096, 400) && original.erases == 0 && original.writes == 0);
    assert(c.save(4050, 354)); // positive travel across zero
    assert(c.position(154) == .5f);
    confirm(original, 4050, 354);
    assert(c.save(50, 3746)); // negative travel across zero
    assert(c.position(3946) == .5f);
    confirm(original, 50, 3746);
    assert(original.erases == 2 && original.writes == 2);
    // Slot 0 is newest. A failed save may disturb slot 1 only.
    for (unsigned step = 0; step <= Flash::sector; ++step) {
        Flash f = original;
        Calibration active(f);
        assert(active.load());
        f.erased = step;
        f.failErase = true;
        assert(!active.save(1000, 1500) && f.writes == original.writes);
        assert(std::equal(f.bytes.begin(), f.bytes.begin() + Flash::sector, original.bytes.begin()));
        confirm(f, 50, 3746);
    }
    for (unsigned step = 0; step < 20; ++step) {
        for (bool error : {false, true}) {
            Flash f = original;
            Calibration active(f);
            assert(active.load());
            f.programmed = step;
            f.failProgram = error;
            assert(!active.save(1000, 1500));
            assert(active.position(3946) == .5f);
            confirm(f, 50, 3746);
        }
    }
    // The driver can report an error even after all bytes reached flash.
    // Reject in RAM. A reboot is allowed to recover the complete new record.
    Flash uncertain = original;
    Calibration pending(uncertain);
    assert(pending.load());
    uncertain.failProgram = true;
    assert(!pending.save(1000, 1500) && pending.position(3946) == .5f);
    confirm(uncertain, 1000, 1500);

    // Same valid sequence and CRC, but a different endpoint than requested.
    Flash mismatch = original;
    Calibration verify(mismatch);
    assert(verify.load());
    mismatch.writes = 0;
    mismatch.replaceRead = uncertain.at(Flash::base + Flash::sector);
    assert(!verify.save(1000, 1600) && verify.position(3946) == .5f);

    for (unsigned bit = 0; bit < 160; ++bit) {
        Flash f = original;
        f.bytes[bit / 8] ^= 1u << (bit % 8);
        confirm(f, 4050, 354);
        f.bytes[Flash::sector + bit / 8] ^= 1u << (bit % 8);
        Calibration reboot(f);
        assert(!reboot.load() && !reboot.ready());
    }
    for (int travel : {-700, -200, 200, 700}) {
        Flash f;
        Calibration fixture(f);
        const uint16_t end = (4096 + travel) % 4096;
        assert(fixture.save(0, end));
        confirm(f, 0, end);
    }
    // Independently computed zlib CRC over the first 16 little-endian bytes.
    Calibration::Record wrap{0x524d5843, 1, 4050, UINT32_MAX, 400, 0, 0x0c2f53b7};
    Flash f;
    std::memcpy(f.bytes.data(), &wrap, sizeof(wrap));
    Calibration sequence(f);
    assert(sequence.load() && sequence.save(50, 3746));
    confirm(f, 50, 3746);
    std::puts("64 audio states, 4097 erase cuts, 40 short writes, 160 bit flips, readback and rollover passed");
}
