// Host check of the cardless C09 boot order with the target arena size.
#include "rmx/Engine.h"
#include "rmx/FixedArena.h"
#include <cassert>
#include <cstdio>
#include <memory>
int main() {
    constexpr size_t bytes=60u*1024*1024;
    auto storage=std::make_unique<std::byte[]>(bytes);
    rmx::FixedArena arena(storage.get(),bytes);
    auto previous=std::pmr::set_default_resource(&arena);
    {
        rmx::Engine engine;
        auto bank=rmx::makeFactoryBank(48000,true);
        engine.setBank(&bank);
        engine.prepare(48000,128);
        auto check=[](const auto& sample) {
            assert(sample.rate==48000 && !sample.frames.empty());
            float peak=0;
            for(const auto& frame:sample.frames) {
                assert(std::isfinite(frame.l) && std::isfinite(frame.r));
                peak=std::max(peak,std::max(std::abs(frame.l),std::abs(frame.r)));
            }
            assert(peak>.001f);
        };
        for(auto& slot:bank.slots) check(slot);
        for(auto& slot:bank.internal) check(slot);
        std::printf("16 bank slots and 4 internal pads, %zu / %zu arena bytes\n",arena.used(),bytes);
    }
    std::pmr::set_default_resource(previous);
}
