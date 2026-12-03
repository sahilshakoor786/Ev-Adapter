/*
 * sim_session.c — host simulation of a full charging session through bridge.c
 * Plant: CCS charger (voltage source, tracks EVTargetVoltage), K1/K2/K3 + Rpre + C1/C2 DC-link with Q9/Rdis,
 *        LLC (first-order), Ola S1 pack (OCV + Rint).
 * Build:  gcc -O2 -Wall -o sim sim_session.c bridge.c -lm
 * Run:    ./sim            normal session 20 % -> 80 %
 *         ./sim weld_k1    K1 welded (fault injection)
 *         ./sim weld_k2    K2 welded (fault injection)
 */
#include <stdio.h>
#include <string.h>
#include <math.h>
#include "bridge.h"

#define C_DC   30e-6      /* C1 + C2                 */
#define R_DIS  1320.0     /* 4 x 330 ohm             */
#define R_PRE  100.0
#define R_BLEED 1.04e6    /* Rbl || (R3 + R4)        */

int main(int argc, char **argv)
{
    bool weld_k1 = argc > 1 && !strcmp(argv[1], "weld_k1");
    bool weld_k2 = argc > 1 && !strcmp(argv[1], "weld_k2");
    bridge_t b; bridge_init(&b);
    br_inputs_t in = {0}; br_outputs_t o = {0};
    double soc = (weld_k1 || weld_k2) ? 74.0 : 20.0, cap_wh = 4000.0;
    #define OCV(s) (14.0 * (3.30 + 0.0090 * (s)))       /* 46.2 V @ 0 %, 58.8 V @ 100 % (linearised) */
    double r_int = 0.045, v_dc = 0, v_out = 0, i_out = 0, v_charger = 0, e_wh = 0, e_dis = 0;
    in.v_bat_max = 58.8f; in.evse_v_min = 150; in.evse_v_max = 1000; in.evse_i_max = 100; in.evse_p_max = 30000;
    in.t_pin_ccs_max = 35; in.t_pin_lev_max = 35; in.t_power_max = 45; in.r_iso_ohm_per_v = 5000;
    br_state_t last = ST__COUNT; bool last_dis = false;
    const uint32_t dt = 10; const double dts = dt / 1000.0;
    if (weld_k1 || weld_k2) printf("*** fault injection: %s welded ***\n", weld_k1 ? "K1" : "K2");
    for (uint32_t t = 0; t < 4u * 3600u * 1000u; t += dt) {
        double vbat = OCV(soc) + r_int * i_out;
        /* ---------- scripted world ---------- */
        in.lev_latched = t > 1000;
        in.bms_alive = t > 1500;
        in.v_bat = (float)vbat; in.soc = (float)soc;
        in.i_bms_req = soc < 75 ? 100.0f : (float)(100.0 * (80 - soc) / 5.0);   /* taper toward 80 % target */
        in.bms_charge_request = t > 1500 && in.i_bms_req > 2.0f;                /* terminate below 2 A     */
        in.ccs_plugged = t > 5000 && !(b.state == ST_DONE && b.t_in_state_ms > 3000);
        in.cp_duty_pct = t > 5500 ? 5 : 100;
        in.slac_matched = t > 8500;
        in.session_ok = t > 14000;                                               /* incl. RFID / app auth   */
        in.inlet_locked_fb = o.inlet_lock;
        in.evse_cablecheck_done = b.state == ST_CABLECHECK && b.t_in_state_ms > 5000;
        in.ms_since_plc = 50;
        /* ---------- charger ---------- */
        double vt = o.ev_target_v;
        if (b.state == ST_CABLECHECK) v_charger = 500;                           /* isolation test, K1/K2 open */
        else if (o.power_delivery_stop || vt <= 0) v_charger *= exp(-dts / 0.25); /* charger output discharge  */
        else v_charger += (vt - v_charger) * (dt / 150.0);
        in.evse_precharge_reached = vt > 0 && fabs(v_charger - vt) < 5;
        in.v_in = (float)v_charger;
        /* ---------- DC-link: K1 (DC+), K2 (DC-), K3+Rpre parallel to K1, Q9/Rdis, passive bleed ---------- */
        bool k1 = o.k1 || weld_k1, k2 = o.k2 || weld_k2, k3 = o.k3;
        double g_dis = (o.dc_discharge ? 1.0 / R_DIS : 0) + 1.0 / R_BLEED;
        if (k1 && k2) {
            v_dc = v_charger;                                                     /* hard-tied to the charger */
        } else {
            double i_in = (k3 && k2) ? (v_charger - v_dc) / R_PRE : 0;
            v_dc += (i_in - v_dc * g_dis) * dts / C_DC * 0.1;                     /* 1 ms sub-steps x10 */
            for (int k = 1; k < 10; k++) { i_in = (k3 && k2) ? (v_charger - v_dc) / R_PRE : 0; v_dc += (i_in - v_dc * g_dis) * dts / C_DC * 0.1; }
        }
        if (o.dc_discharge) e_dis += v_dc * v_dc / R_DIS * dts;
        in.v_dc = (float)v_dc;
        /* ---------- LLC + output ---------- */
        if (o.llc_enable && v_dc > 200) {
            double v_ref = o.ssr_enable && in.bms_contactor_closed ? vbat : o.v_out_ref;
            v_out += (v_ref - v_out) * 0.2;
            double i_target = (o.ssr_enable && in.bms_contactor_closed) ? o.i_out_ref : 0;
            i_out += (i_target - i_out) * 0.05;
        } else { v_out *= 0.98; i_out *= 0.5; }
        if (!o.ssr_enable) i_out = 0;
        in.v_out = (float)v_out; in.i_out = (float)i_out;
        in.bms_contactor_closed = o.tell_bms_ready && in.bms_charge_request;
        in.weld_detect_done = b.state == ST_WELD_CHECK && o.power_delivery_stop && v_charger < 60;
        double p = i_out * vbat;
        e_wh += p * dt / 3.6e6; soc += p * dt / 3.6e6 / cap_wh * 100.0;

        bridge_step(&b, &in, &o, dt);
        bool print = o.state != last || o.dc_discharge != last_dis || (b.state == ST_CHARGING && t % 600000 == 0)
                     || (b.state == ST_WELD_CHECK && (b.t_in_state_ms == 140 || b.t_in_state_ms == 220));
        if (print) {
            printf("t=%8.2fs %-11s %-8s SOC=%5.1f%% Vbat=%5.1f Vin=%6.1f Vdc=%6.1f Vout=%5.1f Iout=%5.1f TgtV=%6.1f TgtI=%5.2f K3K1K2=%d%d%d SSR=%d DIS=%d\n",
                   t / 1000.0, bridge_state_name(o.state), bridge_fault_name(o.fault), soc, vbat, v_charger, v_dc, v_out, i_out,
                   o.ev_target_v, o.ev_target_i, o.k3, o.k1, o.k2, o.ssr_enable, o.dc_discharge);
            last = o.state; last_dis = o.dc_discharge;
        }
        if ((b.state == ST_IDLE && t > 60000) || (b.state == ST_SAFE_STATE && b.t_in_state_ms > 3000)) break;
    }
    printf("\nEnergy to pack %.2f kWh, final SOC %.1f %% | discharge energy in Rdis %.2f J, Q9 on-time %u ms | weld test: K1 %s, K2 %s%s\n",
           e_wh / 1000.0, soc, e_dis, b.dis_ms, b.k1_ok ? "OK" : "WELDED", b.k2_ok ? "OK" : "WELDED", b.weld_inconclusive ? " (inconclusive)" : "");
    printf("Bus target check: Vout 35 V -> %.0f V, 51.8 V -> %.0f V, 58.8 V -> %.0f V\n", bridge_bus_target(35), bridge_bus_target(51.8f), bridge_bus_target(58.8f));
    return 0;
}
