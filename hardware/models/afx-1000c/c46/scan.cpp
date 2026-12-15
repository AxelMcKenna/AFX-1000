// Host only. Exercise the feedback and row encoder used by the C44 profile.
// LP5866, nominal 15 mA per sink for 8 us, blank 0.5 us, six rows.
#include "../c09/firmware/Controls.h"
#include "../c09/firmware/panel.hpp"
#include <cassert>
#include <cmath>
#include <complex>
#include <fstream>
#include <iomanip>
#include <iostream>
#include <sstream>
#include <memory>
#include <numbers>
#include <numeric>

namespace {
using rmx::Param;
using rmx::hardware::Button;
std::ostringstream report;
using Rows = std::array<int, 6>;

Rows occupancy(const panel::Lights& lamps) {
    const auto frame = panel::encode(lamps);
    Rows rows{};
    for (unsigned row = 0; row < 6; ++row) {
        for (unsigned sink = 0; sink < 18; ++sink) {
            const unsigned offset = 2 + row * 36 + sink * 2;
            const unsigned value = frame[offset] + 256 * frame[offset + 1];
            assert(value == 0 || (value == 65535 && sink < 16));
            rows[row] += value != 0;
        }
    }
    return rows;
}

struct Pattern {
    Rows rows{};
    int bpm{}, in{}, out{};
    double mean() const {
        return 15. * 8 / 51 * std::accumulate(rows.begin(), rows.end(), 0);
    }
    double fundamental() const {
        // RMS of the first Fourier component of six rectangular pulses.
        constexpr auto pi = std::numbers::pi;
        std::complex<double> sum{};
        for (size_t i = 0; i < rows.size(); ++i)
            sum += std::polar(double(rows[i]), 2 * pi * i / 6);
        return std::abs(sum) * std::sqrt(2.) * 15 * std::sin(pi * 8 / 51) / pi;
    }
    void print(const char* mode, const char* metric) const {
        report << mode << ',' << metric << ',' << bpm << ',' << in << ',' << out;
        for (int row : rows) report << ',' << row;
        report << ',' << 15 * *std::max_element(rows.begin(), rows.end()) << ','
               << std::fixed << std::setprecision(3) << mean() << ',' << fundamental() << '\n';
    }
};

float level(int segments) {
    // One dB above the threshold for the requested top segment.
    return segments ? std::pow(10.f, (2 * segments - 39) / 20.f) : 0.f;
}

void exercise(bool busy) {
    auto engine = std::make_unique<rmx::Engine>();
    afx::c09::Controls controls(*engine);
    auto& params = engine->params;
    if (busy) {
        for (Button b : {Button::Pad0, Button::Pad1, Button::Pad2, Button::Pad3})
            controls.button(b, true, 975);
        for (Param p : {Param::SceneOn, Param::SceneDepth, Param::IsolateOn, Param::Overdub,
                        Param::XHold, Param::XSource, Param::SampleSource})
            params.set(p, 1);
    }
    params.set(Param::AutoTempo, 1);
    params.set(Param::Quantize, 1);
    params.set(Param::SceneSource, 2);
    Pattern most{}, strongest{}, moderate{};
    const char* mode = busy ? "active" : "basic";
    for (int bpm = 40; bpm <= 240; ++bpm) {
        engine->meters.tempo = bpm;
        for (int i = 0; i <= 20; ++i) {
            engine->meters.input = level(i);
            for (int j = 0; j <= 20; ++j) {
                engine->meters.output = level(j);
                const auto lamps = controls.feedback(1000);
                assert(std::count(lamps.begin() + 25, lamps.begin() + 45, 4095) == i);
                assert(std::count(lamps.begin() + 45, lamps.begin() + 65, 4095) == j);
                Pattern p{occupancy(lamps), bpm, i, j};
                if (p.mean() > most.mean()) most = p;
                if (p.fundamental() > strongest.fundamental() + 1e-9) strongest = p;
                if (bpm >= 110 && bpm <= 140 && i <= 15 && j <= 15 &&
                    p.fundamental() > moderate.fundamental() + 1e-9) moderate = p;
                if (bpm == 120 && i == 0 && j == 0) p.print(mode, "idle_meters");
            }
        }
    }
    assert(strongest.fundamental() > most.fundamental());
    most.print(mode, "max_average");
    strongest.print(mode, "max_scan");
    moderate.print(mode, "moderate_scan");
}
} // namespace

int main(int argc, char** argv) {
    report << "controls,selection,bpm,input_segments,output_segments,row0,row1,row2,row3,row4,row5,"
              "peak_mA,mean_mA,scan_rms_mA\n";
    Pattern all{{16, 16, 16, 16, 16, 16}};
    assert(std::abs(all.mean() - 225.88235) < 0.00001 && all.fundamental() < 1e-9);
    exercise(false);
    exercise(true);
    std::cout << report.str();
    if (argc == 2) {
        std::ifstream file(argv[1]);
        std::ostringstream expected;
        expected << file.rdbuf();
        if (!file || expected.str() != report.str()) return 1;
    }
    return argc > 2 ? 2 : 0;
}
