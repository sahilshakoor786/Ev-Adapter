/*
 * bridge.h — CCS2 -> LEV DC (Type 6) adapter: protocol-bridge & safety state machine (MCU1)
 *
 * This module is hardware-independent. It sits between:
 *   - the CCS EV-side stack (SLAC + DIN SPEC 70121 / ISO 15118-2), e.g. ported from ccs32clara (GPL-3.0),
 *   - the IS 17017-25 EVSE-side stack talking CAN to the scooter BMS,
 *   - MCU2 (LLC power controller) over the internal FDCAN link,
 * and decides every limit that is sent in each direction.
 *
 * Author: Sahil Shakoor (concept) — generated reference implementation, Rev A, 2026-11-05.
 * Status: reference / simulation code. Not certified. Requires HIL testing before any use on live equipment.
 */
#ifndef BRIDGE_H
#define BRIDGE_H
#include <stdint.h>
#include <stdbool.h>

/* ---------------- design limits (see Operating_Points / E-005) ---------------- */
#define BR_P_MAX_W          3300.0f   /* output power limit                      */
#define BR_I_OUT_MAX_A      60.0f     /* output current limit                    */
#define BR_V_OUT_MAX_V      60.0f     /* absolute output limit (pack 58.8 V)     */
#define BR_N_RATIO          3.5f      /* transformer Np:Ns = 14:4                */
#define BR_V_BUS_MIN_V      210.0f    /* lowest bus we ever request              */
#define BR_V_BUS_MAX_V      420.0f    /* K1/K2 rated 450 VDC                      */
#define BR_V_BUS_MARGIN_V   6.0f      /* covers LLC/SR drops at full load        */
#define BR_ETA_EST          0.965f    /* system efficiency estimate              */
#define BR_I_IN_MARGIN      1.10f     /* EVTargetCurrent head-room               */
#define BR_PRECHARGE_DV_V   10.0f     /* |VIN-VDC| to close K1/K2                */
#define BR_MATCH_DV_V       1.0f      /* |VOUT-VBAT| to close the SSR             */
#define BR_SAFE_UNLOCK_V    5.0f      /* locks may release below this voltage    */
#define BR_T_DERATE_C       90.0f     /* contact temperature derating start      */
#define BR_T_STOP_C         105.0f    /* contact temperature stop                */
#define BR_DISCHARGE_MAX_MS 1000u    /* Q9/Rdis pulse budget per session        */
#define BR_DC_SAFE_V        20.0f     /* DC-link considered discharged           */
#define BR_CAN_TIMEOUT_MS   300u
#define BR_PLC_TIMEOUT_MS   2000u

typedef enum {
    ST_SLEEP = 0, ST_IDLE, ST_LEV_READY, ST_CCS_PLUGGED, ST_SLAC, ST_SESSION, ST_PARAM,
    ST_CABLECHECK, ST_PRECHARGE, ST_POWER_UP, ST_CHARGING, ST_STOPPING, ST_WELD_CHECK,
    ST_DONE, ST_FAULT, ST_SAFE_STATE, ST__COUNT
} br_state_t;

typedef enum {
    FLT_NONE = 0, FLT_OVP, FLT_OCP, FLT_OVERTEMP, FLT_PIN_TEMP, FLT_CAN_TIMEOUT, FLT_PLC_TIMEOUT,
    FLT_ISOLATION, FLT_LOCK, FLT_WELD, FLT_ESTOP, FLT_EVSE_LIMITS, FLT_BMS_REQUEST
} br_fault_t;

/* -------- inputs sampled every cycle (filled by drivers / stacks) -------- */
typedef struct {
    /* Type 6 / BMS side */
    bool  lev_latched;          /* S3 closed                                      */
    bool  bms_alive;            /* CAN frames within timeout                      */
    bool  bms_charge_request;
    bool  bms_contactor_closed;
    float v_bat;                /* BMS reported pack voltage                     */
    float v_bat_max;            /* BMS CV target (e.g. 58.8 V)                    */
    float i_bms_req;            /* BMS current request (A)                        */
    float soc;                  /* %                                              */
    /* CCS side */
    bool  ccs_plugged;          /* PP ~1.5 kOhm detected                          */
    uint8_t cp_duty_pct;        /* 5 = digital comm                               */
    bool  slac_matched;
    bool  session_ok;           /* SessionSetup..ContractAuth complete            */
    bool  evse_cablecheck_done;
    bool  evse_precharge_reached;
    float evse_v_min, evse_v_max, evse_i_max, evse_p_max;
    bool  evse_stop;            /* EVSE requested stop / emergency               */
    bool  weld_detect_done;
    /* measurements */
    float v_in;                 /* inlet voltage (before K1/K2)                   */
    float v_dc;                 /* DC-link voltage                                */
    float v_out;                /* LLC output voltage                             */
    float i_out;
    float t_pin_ccs_max;        /* max PT1000                                     */
    float t_pin_lev_max;        /* max NTC in head                                */
    float t_power_max;          /* max of transformer/heatsink/SR NTCs (derate)   */
    float r_iso_ohm_per_v;      /* output insulation monitor                      */
    bool  inlet_locked_fb;
    bool  estop;                /* START/STOP long-press or HW E-stop             */
    bool  mcu2_fault;           /* MCU2 latched OVP/OCP                           */
    uint32_t ms_since_plc;      /* last valid V2G message                         */
} br_inputs_t;

/* -------- outputs computed every cycle -------- */
typedef struct {
    /* CCS side */
    bool  cp_state_c;           /* close S2                                       */
    bool  inlet_lock;
    bool  k3, k1, k2;           /* precharge + main relays                        */
    bool  dc_discharge;         /* Q9 active DC-link discharge (via U9 PV driver)  */
    float ev_target_v;          /* EVTargetVoltage                                */
    float ev_target_i;          /* EVTargetCurrent                                */
    float ev_max_v, ev_max_i, ev_max_p;
    bool  power_delivery_start;
    bool  power_delivery_stop;
    /* MCU2 commands */
    bool  llc_enable;
    float v_out_ref;            /* CV reference                                   */
    float i_out_ref;            /* CC reference                                   */
    /* LEV side */
    bool  lev_lock_solenoid;
    bool  cp_lev_source;
    bool  ssr_enable;           /* OUT_EN to hardware AND gate                    */
    bool  tell_bms_ready;
    /* HMI */
    br_state_t state;
    br_fault_t fault;
} br_outputs_t;

typedef struct {
    br_state_t state;
    br_fault_t fault;
    uint32_t   t_in_state_ms;
    uint32_t   dis_ms;          /* discharge on-time used this session            */
    bool       k1_ok, k2_ok;    /* per-pole weld test results                     */
    bool       weld_inconclusive; /* charger dropped VIN before the test could run */
    float      p_out_w;
} bridge_t;

void        bridge_init(bridge_t *b);
void        bridge_step(bridge_t *b, const br_inputs_t *in, br_outputs_t *out, uint32_t dt_ms);
const char *bridge_state_name(br_state_t s);
const char *bridge_fault_name(br_fault_t f);
float       bridge_bus_target(float v_out);
float       bridge_current_limit(const br_inputs_t *in);

#endif
