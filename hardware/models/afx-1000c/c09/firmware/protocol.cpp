#include "Matrix.h"
#include <cassert>
#include <cstring>
struct Mock {
    uint8_t registers[1024]{};
    bool selected=false, fail=false;
    uint8_t check=0x5a;
    unsigned commits=0, writes=0, rejectWrite=0;
    void wait(unsigned) {}
    void select(bool on) { selected=on; }
    void sync() { assert(!selected); ++commits; }
    bool exchange(uint8_t* tx, uint8_t* rx, unsigned size) {
        if (fail) return false;
        if (!selected) {
            assert(size==5);
            rx[0]=0x7f; rx[1]=rx[2]=0xff; rx[3]=0xfe; rx[4]=check;
        } else if (tx[1]&0x20) {
            unsigned addr = (tx[0]<<2)|(tx[1]>>6);
            if (rejectWrite==writes+1) return false;
            assert(size<=38 && addr+size-2<=1024);
            std::memcpy(registers+addr,tx+2,size-2);
            ++writes;
        } else {
            assert(size==3 && !tx[0] && !tx[1]);
        }
        return true;
    }
};
int main() {
    Mock bus;
    // Simulate a warm controller reset with stale staging bytes. A successful
    // first commit must explicitly program black, even on previously lit rows.
    std::memset(bus.registers,0xa5,sizeof(bus.registers));
    panel::Matrix matrix;
    assert(matrix.init(bus) && bus.commits==1);
    assert(bus.writes==24 && bus.registers[0]==1 && bus.registers[0xa9]==255);
    for (unsigned i=9;i<=11;++i) assert(bus.registers[i]==127);
    // MC stays at its reset setting (15 mA). No implicit write to Dev_config3.
    assert(bus.registers[4]==0xa5);
    for (unsigned i=512;i<512+216;++i) assert(!bus.registers[i]);
    for (unsigned failure=1;failure<=bus.writes;++failure) {
        Mock broken;
        broken.rejectWrite=failure;
        panel::Matrix startup;
        assert(!startup.init(broken) && !broken.selected && !broken.commits);
    }
    assert(bus.registers[1]==0x34 && bus.registers[2]==8);
    for (unsigned y=0;y<6;++y) {
        unsigned start=0x43+3*y;
        assert(bus.registers[start]==255 && bus.registers[start+1]==255 && bus.registers[start+2]==0);
        for(unsigned x=0;x<18;x++) assert(bus.registers[256+18*y+x]==(x<16?255:0));
    }
    panel::Lights leds{};
    for(unsigned i=0;i<96;i++) leds[i]=i*42;
    assert(matrix.queue(leds) && !matrix.queue(leds));
    uint32_t keys=0;
    for(unsigned y=0;y<6;y++){
        assert(matrix.read(bus,keys) && keys==0x80000001u);
        assert(matrix.service(bus) && bus.commits==(y==5?2u:1u));
    }
    const auto frame=panel::encode(leds);
    assert(std::memcmp(bus.registers+512,frame.data()+2,216)==0);
    // Reject an error at any row. A replacement frame must overwrite even
    // the partially transferred bytes before the next VSYNC.
    panel::Lights white{};
    white.fill(4095);
    panel::Lights black{};
    for(unsigned row=0;row<6;++row) {
        const unsigned previous=bus.commits;
        assert(matrix.queue(white));
        bus.rejectWrite=bus.writes+row+1;
        for(unsigned k=0;k<row;++k) assert(matrix.service(bus));
        assert(!matrix.service(bus) && !bus.selected && bus.commits==previous);
        bus.rejectWrite=0;
        assert(matrix.queue(black));
        for(unsigned k=0;k<6;++k) assert(matrix.service(bus));
        assert(bus.commits==previous+1);
        for(unsigned i=512;i<512+216;++i) assert(!bus.registers[i]);
    }
    bus.check=0xff;
    assert(!matrix.read(bus,keys));
    assert(matrix.queue(leds));
    bus.fail=true;
    assert(!matrix.service(bus) && !bus.selected && bus.commits==8);
    assert(!matrix.read(bus,keys) && !bus.selected);
}
