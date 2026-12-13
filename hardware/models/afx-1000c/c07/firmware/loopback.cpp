// Feed synthetic 1 kHz signals through the actual F06 host engine. No hardware I/O.
#include "Insert.h"
#include "rmx/Engine.h"
#include "rmx/SampleReader.h"
#include <cassert>
#include <cstdio>
#include <cstdlib>

int main(int argc, char** argv) {
    assert(argc == 7);
    if (!rmx::sample_reader::initializeTable())
        return 1;
    std::puts("mode,channel,dry_v,wet_v");
    for (int mode = 0; mode < 2; ++mode) {
        const double nominal = std::atof(argv[1 + 3 * mode]);
        const double adc = std::atof(argv[2 + 3 * mode]);
        const double dac = std::atof(argv[3 + 3 * mode]);
        // Exercise both the 1 Vrms reference and 3.6 Vpp interpretation.
        const double fs = mode ? 1. : 3.6 / std::sqrt(8.);
        rmx::Engine engine;
        engine.prepare(48000, 128);
        engine.params.set(rmx::Param::WetOnly, 0.f);
        afx::c07::Insert dsp;
        dsp.range(mode);
        float input[128], output[2][128];
        double sum[2]{};
        for (int block = 0; block < 750; ++block) {
            for (int i = 0; i < 128; ++i)
                input[i] = nominal * adc / fs * std::sin((128 * block + i) * 6.283185307179586 / 48.);
            assert(dsp.inspect(input, input, 128));
            engine.process(input, input, output[0], output[1], 128, {});
            assert(dsp.finish(output[0], output[1], 128));
            assert(!dsp.nearLimit());
            if (block >= 375)
                for (int ch = 0; ch < 2; ++ch)
                    for (auto v : output[ch])
                        sum[ch] += double(v) * v;
        }
        for (int ch = 0; ch < 2; ++ch) {
            // Opposing 1% channel errors, swapped between ranges.
            double wet = std::sqrt(sum[ch] / 24000.) * dac * ((ch ^ mode) ? .99 : 1.01);
            std::printf("%s,%c,%.8f,%.8f\n", mode ? "send" : "master", ch ? 'R' : 'L', nominal, wet);
        }
    }
}
