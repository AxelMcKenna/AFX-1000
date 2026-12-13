#include "Matrix.h"
#include <cassert>
#include <cstring>
struct Mock {
    uint8_t registers[1024]{};
    bool selected=false, fail=false;
    uint8_t check=0x5a;
    unsigned commits=0, writes=0;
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
    panel::Matrix matrix;
    assert(matrix.init(bus) && bus.commits==1);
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
    bus.check=0xff;
    assert(!matrix.read(bus,keys));
    assert(matrix.queue(leds));
    bus.fail=true;
    assert(!matrix.service(bus) && !bus.selected && bus.commits==2);
    assert(!matrix.read(bus,keys) && !bus.selected);
}
