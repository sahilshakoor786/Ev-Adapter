/*
 * llc_ctrl.h — MCU2 (STM32G474, HRTIM) LLC output regulator: CC/CV by switching frequency, burst at light load.
 * Tank (E-002/E-005): Lr 10.5 uH, Cr 470 nF, Lm 70 uH, n = 14:4  ->  fr = 71.6 kHz, Ln = 6.67.
 * Rev A, 2026-11-05. Reference code, not certified.
 */
#ifndef LLC_CTRL_H
#define LLC_CTRL_H
#include <stdbool.h>
#include <stdint.h>

#define LLC_F_MIN_HZ     45000.0f     /* below fr: boost region, capacitive-mode guard ~42 kHz at full load */
#define LLC_F_MAX_HZ     250000.0f    /* above: burst mode                                           */
#define LLC_F_SOFT_HZ    240000.0f    /* soft-start begins near max frequency                        */
#define LLC_HRTIM_HZ     5.44e9f      /* 170 MHz x 32 (HRTIM DLL)                                    */
#define LLC_DEADTIME_NS  160u
#define LLC_OVP_V        61.0f        /* also hardware comparator COMP1 -> HRTIM fault                */
#define LLC_OCP_A        75.0f        /* also hardware comparator COMP3                              */

typedef struct { float kp, ki, integ, lo, hi; } llc_pi_t;

typedef struct {
    llc_pi_t pi_v, pi_i;
    float    f_sw;          /* commanded frequency                          */
    float    i_ref_ramped;  /* slew-limited current reference               */
    bool     burst_off;     /* true while a burst-mode pause is active      */
    bool     tripped;       /* latched OVP/OCP                              */
} llc_ctrl_t;

void     llc_init(llc_ctrl_t *c);
/* Call at 20 kHz from the ADC end-of-conversion ISR. Returns the switching frequency (0 = gates off). */
float    llc_step(llc_ctrl_t *c, bool enable, float v_ref, float i_ref, float v_out, float i_out, float dt);
uint32_t llc_period_ticks(float f_sw);   /* HRTIM PERxR value for the half-bridge timer */

#endif
