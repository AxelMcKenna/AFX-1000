#include <assert.h>
#include <stdio.h>
#include "curve.h"

int main(void) {
    ph_state h;
    cooling_state s = {0};
    ph_init(&h, 0, false);
    assert(cooling_step(&s, true, &h, 512, 512, 540, 540) == 100);
    for (uint32_t now = 500; now <= 125000; now += 500) {
        ph_edge(&h, 0, now);
        ph_edge(&h, 1, now);
        (void)ph_step(&h, now, 512, 512);
    }
    assert(h.mode == PH_RUNNING);
    for (unsigned i = 0; i < 2000; ++i)
        assert(cooling_step(&s, false, &h, 512, 512, 535, 535) == 100);
    for (unsigned i = 0; i < 1000; ++i)
        assert(cooling_step(&s, true, &h, 512, 512, 535, 535) == 100-(i+1)/100);
    assert(cooling_step(&s, true, &h, 512, 512, 535, 600) == 90);
    assert(cooling_step(&s, true, &h, 512, 295, 535, 600) == 91);
    assert(cooling_step(&s, true, &h, 512, 512, 620, 540) == 100);
    for (unsigned channel = 0; channel < 2; ++channel) {
        for (unsigned a = 0; a < 1024; ++a) {
            s.demand = 90;
            unsigned result = cooling_step(&s, true, &h, channel ? 512 : a,
                                            channel ? a : 512, 560, 560);
            if (a <= 271 || a >= PH_ADC_OPEN) assert(result == 100);
            assert(result >= 90 && result <= 100);
        }
    }
    assert(!ph_step(&h,125500,PH_ADC_HOT,512));
    assert(h.mode == PH_LATCHED && (h.fault & PH_TEMP));
    s.demand = 90;
    assert(cooling_step(&s,true,&h,512,512,540,540)==100);
    assert(!ph_step(&h,126000,512,512));
    puts("Cooling policy and latched shutdown checks passed");
}
