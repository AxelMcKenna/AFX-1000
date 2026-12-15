#pragma once
#include "panel.hpp"
#include <algorithm>
#include <cstddef>

namespace panel {
// Foreground only. TI SNVSC36A tables 7-7 and 7-8, SNVU786 section 2.2.
// Shared active-low SS and parallel load. Only Shift0 drives the host MISO.
class Matrix {
    Frame frame{};
    unsigned next = 6;
    template<class Bus>
    static bool write(Bus& bus, unsigned address, const uint8_t* bytes, unsigned count) {
        if (count > 36) return false;
        uint8_t tx[38]{},rx[38]{};
        tx[0]=uint8_t(address>>2);
        tx[1]=uint8_t((address<<6)|0x20);
        std::copy_n(bytes,count,tx+2);
        bus.select(true);
        const bool ok=bus.exchange(tx,rx,count+2);
        bus.select(false);
        return ok;
    }
  public:
    template<class Bus> bool init(Bus& bus) {
        next=6;
        bus.select(false);
        bus.wait(1000);
        auto reg=[&](unsigned address,uint8_t value){ return write(bus,address,&value,1); };
        if (!reg(0,1)) return false;
        bus.wait(200);
        if (!reg(0xa9,0xff)) return false;
        bus.wait(1000);
        if (!reg(0,1)) return false;
        bus.wait(200);
        // Six scan lines, mode 3, 125 kHz, linear, 0.5 us blank.
        // 15 mA peak, 127/127 color and 255/255 dot current.
        if (!reg(1,0x34) || !reg(2,8)) return false;
        uint8_t groups[3]={127,127,127};
        if (!write(bus,9,groups,3)) return false;
        uint8_t enable[3]={255,255,0},current[18]{},black[36]{};
        std::fill_n(current,16,255);
        for(unsigned row=0;row<6;row++){
            if(!write(bus,0x43+3*row,enable,3) ||
               !write(bus,0x100+18*row,current,18) ||
               !write(bus,0x200+36*row,black,36)) return false;
        }
        bus.sync();
        return true;
    }
    template<class Bus> bool read(Bus& bus, uint32_t& keys) {
        // Read of Chip_en provides clocks with SS low. LP5866 MISO is NC.
        uint8_t bytes[5]{},ignored[5]{};
        bus.select(true);
        bool ok=bus.exchange(bytes,ignored,3);
        bus.select(false);
        std::array<uint8_t,5> input{};
        return ok && bus.exchange(bytes,input.data(),5) && decode(input,keys);
    }
    bool queue(const Lights& leds) {
        if(next!=6) return false;
        frame=encode(leds);
        next=0;
        return true;
    }
    template<class Bus> bool service(Bus& bus) {
        if(next==6) return true;
        if(!write(bus,0x200+36*next,frame.data()+2+36*next,36)) {
            next=6; // Never latch an incomplete frame.
            return false;
        }
        if(++next==6) bus.sync();
        return true;
    }
};
}
