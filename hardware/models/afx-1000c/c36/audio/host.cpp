// Host-only. Read planar, 128-frame stereo blocks from stdin and emit floats
// before and after the production trim/limiter. No sound device or flash I/O.
#include "Insert.h"
#include "Controls.h"
#include "rmx/SampleReader.h"
#include <cstdio>
#include <cstring>

int main(int argc, char** argv) {
    if (argc != 2 || (std::strcmp(argv[1], "master") && std::strcmp(argv[1], "send")))
        return 1;
    if (!rmx::sample_reader::initializeTable())
        return 2;
    rmx::Engine engine;
    auto bank = rmx::makeFactoryBank(48000, true);
    engine.setBank(&bank);
    engine.prepare(48000, 128);
    afx::c09::Controls controls(engine);
    controls.knob(rmx::hardware::Knob::Input, .5f);
    controls.knob(rmx::hardware::Knob::Output, .5f);
    engine.params.set(rmx::Param::WetOnly, 0.f);
    afx::c07::Insert insert;
    insert.range(!std::strcmp(argv[1], "send"));
    float in[2][128], out[2][128];
    while (const auto n = std::fread(in, 1, sizeof in, stdin)) {
        if (n != sizeof in || !insert.inspect(in[0], in[1], 128))
            return 3;
        engine.process(in[0], in[1], out[0], out[1], 128, {});
        if (std::fwrite(out, 1, sizeof out, stdout) != sizeof out ||
            !insert.finish(out[0], out[1], 128) ||
            std::fwrite(out, 1, sizeof out, stdout) != sizeof out)
            return 4;
        const float hi = insert.nearLimit() ? 1.f : 0.f;
        if (std::fwrite(&hi, sizeof hi, 1, stdout) != 1)
            return 5;
    }
    return std::ferror(stdin) || std::fflush(stdout);
}
