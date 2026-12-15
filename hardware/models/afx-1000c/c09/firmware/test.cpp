#include "panel.hpp"
#include <cassert>
#include <cstdio>
#include <random>

int main(){
    using namespace panel;
    for(int x=1;x<=4095;x++) assert(expand(x)>expand(x-1));
    assert(!expand(0) && expand(4095)==65535 && expand(5000)==65535);
    std::puts("id,sw,cs");
    bool used[108]{};
    for (unsigned id=0;id<96;++id) {
        auto s=slot(id);
        assert(s<108 && !used[s]);
        used[s]=true;
        std::printf("%u,%u,%u\n",id,s/18,s%18);
        Lights sample{};
        sample[id]=0xabc;
        auto frame=encode(sample);
        assert(frame[0]==0x80 && frame[1]==0x20);
        for (unsigned i=0;i<108;++i)
            assert((frame[2+2*i]|(frame[3+2*i]<<8))==(i==s?0xabca:0));
    }
    auto check=[](uint32_t mask){
        // Model the simultaneous capture and 40 serial clocks. D7 is first out.
        uint64_t chain=0x5a;
        for(int i=31;i>=0;--i)chain=(chain<<1) | ((~mask>>i)&1);
        std::array<uint8_t,5> b{};
        for(int i=0;i<40;++i){b[i/8]=uint8_t((b[i/8]<<1)|(chain&1));chain>>=1;}
        uint32_t result=0;
        assert(decode(b,result) && result==mask);
        for(unsigned n=0;n<8;++n){
            auto bad=b;
            bad[4]^=1u<<n;
            assert(!decode(bad,result));
        }
    };
    check(0);check(0xffffffff);
    for (int i=0;i<32;++i) check(1u<<i);
    std::mt19937 random(19);
    for(int i=0;i<100000;++i) check(random());
}
