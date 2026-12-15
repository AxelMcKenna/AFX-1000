#include "Insert.h"
#include "Strip.h"
#include "ConnectionMode.h"
#include <cassert>
#include <limits>

int main() {
    using namespace afx::c07;
    Insert dsp;
    float l[] = {.1f, -.2f}, r[] = {-.1f, .1f};
    assert(dsp.inspect(l,r,2) && dsp.finish(l,r,2));
    assert(l[0]==.1f*c07Trim[0][0] && r[0]==-.1f*c07Trim[0][1]);
    assert(!dsp.nearLimit());
    dsp.range(true);
    float a=.15f,b=.1f;
    assert(dsp.finish(&a,&b,1));
    assert(a==.15f*c07Trim[1][0] && b==.1f*c07Trim[1][1]);
    a=-2; b=1;
    assert(dsp.finish(&a,&b,1));
    assert(dsp.nearLimit() && std::abs(a+.94f)<1e-6);
    assert(std::abs(b+.5f*a*c07Trim[1][1]/c07Trim[1][0])<1e-6);
    for(int i=0;i<48000;i++) {
        a=b=.1f;
        assert(dsp.finish(&a,&b,1));
    }
    assert(!dsp.nearLimit() && std::abs(a-.1f*c07Trim[1][0])<.0001f);
    a=.91f;
    assert(dsp.inspect(&a,&b,1));
    a=b=0;
    assert(dsp.finish(&a,&b,1) && dsp.nearLimit());
    b=std::numeric_limits<float>::quiet_NaN();
    assert(!dsp.inspect(&a,&b,1) && !dsp.finish(&a,&b,1));

    rmx::embedded::ConnectionMode range;
    assert(!range.update(true,0).driveSendReturn);
    assert(!range.update(true,8).ready);
    assert(!range.update(true,27).driveSendReturn);
    assert(range.update(true,28).driveSendReturn && !range.update(true,57).ready);
    assert(range.update(true,58).ready && !range.update(false,59).ready);

    uint8_t reg[256]{};
    auto wr=[&](uint8_t addr,uint8_t offset,std::initializer_list<uint8_t> bytes) {
        assert(addr==0x5a && bytes.size()<=8);
        for(auto v:bytes) reg[offset++]=v;
        return true;
    };
    auto rd=[&](uint8_t addr,uint8_t offset,uint8_t* data,uint16_t count) {
        assert(addr==0x5a && count==1);
        *data=reg[offset];
        return true;
    };
    auto delay=[](unsigned){};
    assert(!prepareStrip(wr,rd,delay));
    reg[0x5d]=0x24;
    assert(prepareStrip(wr,rd,delay));
    assert(reg[0x5e]==0x88 && reg[0x50]==6);
    rmx::embedded::Touch touch;
    uint8_t sample[38]{};
    assert(!stripPosition(sample,touch));
    for(int i=0;i<8;i++) {
        sample[0x1e + i]=150;
        sample[4+i*2]=88;
        sample[5+i*2]=2;
    }
    assert(stripPosition(sample,touch) && !touch.active);
    sample[10]=sample[12]=55;
    assert(stripPosition(sample,touch) && touch.active && touch.position==.5f);
    sample[2]=1;
    assert(!stripPosition(sample,touch));
}
