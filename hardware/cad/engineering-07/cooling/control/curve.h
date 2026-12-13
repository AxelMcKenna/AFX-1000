#ifndef AFX_COOLING_CURVE_H
#define AFX_COOLING_CURVE_H

#include "health.h"

/* Host policy for a future independent speed actuator. Never drives POWER_RUN.
   One call per 10 ms monitor step. The P06 load switches must stay on. */
typedef struct {
    uint8_t demand;
    uint8_t cool_ticks;
} cooling_state;

static inline uint8_t cooling_step(cooling_state *s, bool actuator_verified,
                                   const ph_state *health, uint16_t adc_l, uint16_t adc_r,
                                   uint16_t period_l, uint16_t period_r) {
    uint16_t hot = adc_l < adc_r ? adc_l : adc_r;
    uint16_t slow = period_l > period_r ? period_l : period_r;
    /* Existing 203AT-2 table and nominal 20k pull-up. Lower counts are hotter.
       Aim for 6250 rpm below 40 C, rising to full command by 50 C.
       The older trip and tach limits are independent and remain unchanged. */
    if (!actuator_verified || health->mode != PH_RUNNING || health->fault ||
        adc_l >= PH_ADC_OPEN || adc_r >= PH_ADC_OPEN || hot <= 271 ||
        period_l < PH_PERIOD_MIN || period_r < PH_PERIOD_MIN || slow >= 620 ||
        s->demand < 90 || s->demand > 100) {
        s->cool_ticks = 0;
        return s->demand = 100;
    }
    uint16_t target = hot >= 356 ? 600 : 536 + (hot - 271) * 64 / 85;
    if (slow > target + 8) {
        s->cool_ticks = 0;
        if (s->demand < 100) ++s->demand;
    } else if (slow + 8 < target && s->demand > 90) {
        if (++s->cool_ticks >= 100) {
            --s->demand;
            s->cool_ticks = 0;
        }
    } else {
        s->cool_ticks = 0;
    }
    return s->demand;
}
#endif
