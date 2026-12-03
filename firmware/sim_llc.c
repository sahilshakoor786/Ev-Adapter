/*
 * sim_llc.c — closed-loop test of llc_ctrl.c against a first-harmonic (FHA) model of the real tank.
 *   M(fn) = |1 / ( 1 + 1/Ln (1 - 1/fn^2) + j Q (fn - 1/fn) )|,  Vout = M * Vbus / (2 n)
 *   Q = sqrt(Lr/Cr) / Rac,  Rac = 8 n^2 R_load / pi^2
 * Plant: output cap bank 5.44 mF (8 x 680 uF) + 4 x 10 uF, Ola pack = OCV + 45 mOhm (+ cable 6 mOhm).
 * Build: gcc -O2 -Wall -o sim_llc sim_llc.c llc_ctrl.c -lm && ./sim_llc
 */
#include <stdio.h>
#include <math.h>
#include "llc_ctrl.h"
#ifndef M_PI
#define M_PI 3.14159265358979323846
#endif

static const double Lr = 10.5e-6, Cr = 470e-9, Lm = 70e-6, n = 3.5;

static double fha_gain(double f, double r_load)
{
    double fr = 1.0 / (2 * M_PI * sqrt(Lr * Cr)), fn = f / fr, Ln = Lm / Lr;
    double rac = 8 * n * n * r_load / (M_PI * M_PI), Q = sqrt(Lr / Cr) / rac;
    double re = 1 + (1 - 1 / (fn * fn)) / Ln, im = Q * (fn - 1 / fn);
    return 1.0 / sqrt(re * re + im * im);
}

int main(void)
{
    double fr = 1.0 / (2 * M_PI * sqrt(Lr * Cr));
    printf("Tank: fr = %.1f kHz, Ln = %.2f, gain at fr = %.3f (any load)\n", fr / 1e3, Lm / Lr, fha_gain(fr, 1.0));
    printf("HRTIM period at fr: %u ticks\n\n", llc_period_ticks((float)fr));

    llc_ctrl_t c; llc_init(&c);
    const double dt = 50e-6, C_out = 5.48e-3, r_batt = 0.051;
    double v_out = 50.0, ocv = 50.0, v_bus = 2 * n * 50.0 + 6;
    double i_ref = 60, v_ref = 58.8, i_peak = 0, v_peak = 0;
    printf("  time   phase        Vbus    f_sw     M     Vout    Iout\n");
    for (int k = 0; k <= (int)(3.0 / dt); k++) {
        double t = k * dt;
        const char *ph = "CC 60 A";
        if (t >= 1.0) { ocv = 58.55; ph = "CV 58.8 V"; }               /* step: pack near full -> CV takes over */
        if (t >= 2.0) { i_ref = 0; ph = "ramp-down"; }
        /* charger follows EVTargetVoltage = bridge_bus_target(Vout) with ~150 ms response (as in bridge.c) */
        double vb_tgt = 2 * n * v_out + 6; if (vb_tgt < 210) vb_tgt = 210; if (vb_tgt > 420) vb_tgt = 420;
        v_bus += (vb_tgt - v_bus) * dt / 0.150;
        double i_out = (v_out - ocv) / r_batt; if (i_out < 0) i_out = 0;            /* SR blocks reverse */
        float f = llc_step(&c, true, (float)v_ref, (float)i_ref, (float)v_out, (float)i_out, (float)dt);
        double r_eq = i_out > 0.5 ? v_out / i_out : 100.0;
        double v_target = f > 0 ? fha_gain(f, r_eq) * v_bus / (2 * n) : 0;
        /* converter as a source behind ~8 mOhm (SR + transformer), feeding the cap bank */
        double i_conv = f > 0 ? (v_target - v_out) / 0.008 : 0; if (i_conv < 0) i_conv = 0;
        v_out += (i_conv - i_out) * dt / C_out;
        if (t > 0.6 && t < 1.0 && i_out > i_peak) i_peak = i_out;
        if (t > 1.0 && v_out > v_peak) v_peak = v_out;
        if (k % (int)(0.1 / dt) == 0)
            printf("%6.2f s  %-10s %6.1f %7.1fk %6.3f %7.2f %7.1f\n", t, ph, v_bus, f / 1e3, f > 0 ? fha_gain(f, r_eq) : 0, v_out, i_out);
    }
    printf("\nCC: peak %.1f A (limit 60 A, OCP 75 A) | CV: peak %.2f V (limit 58.8 V, OVP 61 V) | tripped=%d\n", i_peak, v_peak, c.tripped);
    return 0;
}
