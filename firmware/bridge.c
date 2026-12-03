/*
 * bridge.c — protocol-bridge & safety state machine for the CCS2 -> Type 6 adapter (MCU1).
 * See bridge.h. Called every 10 ms from the main control task.
 */
#include "bridge.h"
#include <math.h>
#include <string.h>

static const char *STATE_NAMES[ST__COUNT] = {
    "SLEEP", "IDLE", "LEV_READY", "CCS_PLUGGED", "SLAC", "SESSION", "PARAM", "CABLECHECK",
    "PRECHARGE", "POWER_UP", "CHARGING", "STOPPING", "WELD_CHECK", "DONE", "FAULT", "SAFE_STATE"};
static const char *FAULT_NAMES[] = {"NONE", "OVP", "OCP", "OVERTEMP", "PIN_TEMP", "CAN_TIMEOUT", "PLC_TIMEOUT",
                                    "ISOLATION", "LOCK", "WELD", "ESTOP", "EVSE_LIMITS", "BMS_REQUEST"};

const char *bridge_state_name(br_state_t s) { return (s < ST__COUNT) ? STATE_NAMES[s] : "?"; }
const char *bridge_fault_name(br_fault_t f) { return FAULT_NAMES[f]; }

static float clampf(float x, float lo, float hi) { return x < lo ? lo : (x > hi ? hi : x); }

/* Bus-voltage tracking: keep the LLC at its resonant point (gain ~= 1).
 * Half-bridge LLC: V_out = M * V_bus / (2 n)  ->  V_bus = 2 n V_out / M, M = 1 at f_r. */
float bridge_bus_target(float v_out)
{
    return clampf(2.0f * BR_N_RATIO * v_out + BR_V_BUS_MARGIN_V, BR_V_BUS_MIN_V, BR_V_BUS_MAX_V);
}

/* Output current reference: the minimum of every limit in the chain. */
float bridge_current_limit(const br_inputs_t *in)
{
    float i = in->i_bms_req;
    i = fminf(i, BR_I_OUT_MAX_A);
    if (in->v_bat > 1.0f) i = fminf(i, BR_P_MAX_W / in->v_bat);
    /* EVSE side power/current limit reflected to the output */
    if (in->evse_p_max > 0.0f && in->v_bat > 1.0f) i = fminf(i, in->evse_p_max * BR_ETA_EST / in->v_bat);
    /* contact temperature derating (linear 90 -> 105 degC) */
    float t = fmaxf(in->t_pin_ccs_max, in->t_pin_lev_max);
    if (t > BR_T_DERATE_C) i *= clampf((BR_T_STOP_C - t) / (BR_T_STOP_C - BR_T_DERATE_C), 0.0f, 1.0f);
    /* power-stage temperature derating (heatsink 95 degC -> 0 at 110 degC) */
    if (in->t_power_max > 95.0f) i *= clampf((110.0f - in->t_power_max) / 15.0f, 0.0f, 1.0f);
    return fmaxf(i, 0.0f);
}

static void go(bridge_t *b, br_state_t s) { b->state = s; b->t_in_state_ms = 0; }

static br_fault_t check_faults(const bridge_t *b, const br_inputs_t *in)
{
    bool live = b->state >= ST_PRECHARGE && b->state <= ST_STOPPING;
    if (in->estop) return FLT_ESTOP;
    if (in->mcu2_fault) return FLT_OVP;
    if (in->t_pin_ccs_max >= BR_T_STOP_C || in->t_pin_lev_max >= BR_T_STOP_C) return FLT_PIN_TEMP;
    if (in->t_power_max >= 120.0f) return FLT_OVERTEMP;
    if (in->v_out > BR_V_OUT_MAX_V + 1.0f) return FLT_OVP;
    if (in->i_out > BR_I_OUT_MAX_A * 1.25f) return FLT_OCP;
    if (b->state >= ST_LEV_READY && b->state <= ST_STOPPING && !in->bms_alive) return FLT_CAN_TIMEOUT;
    if (b->state >= ST_SESSION && b->state <= ST_STOPPING && in->ms_since_plc > BR_PLC_TIMEOUT_MS) return FLT_PLC_TIMEOUT;
    if (live && in->r_iso_ohm_per_v > 0.0f && in->r_iso_ohm_per_v < 100.0f) return FLT_ISOLATION;
    if (b->state >= ST_CABLECHECK && b->state <= ST_STOPPING && !in->inlet_locked_fb) return FLT_LOCK;
    if (b->state >= ST_PRECHARGE && b->state <= ST_STOPPING && !in->lev_latched) return FLT_ESTOP; /* latch pressed under load */
    /* double-weld check: charger applies its isolation-test voltage with K1/K2 commanded open */
    if (b->state == ST_CABLECHECK && in->v_in > 100.0f && in->v_dc > 60.0f) return FLT_WELD;
    return FLT_NONE;
}

void bridge_init(bridge_t *b) { memset(b, 0, sizeof(*b)); b->state = ST_SLEEP; }

void bridge_step(bridge_t *b, const br_inputs_t *in, br_outputs_t *o, uint32_t dt_ms)
{
    b->t_in_state_ms += dt_ms;
    memset(o, 0, sizeof(*o));
    o->ev_max_v = BR_V_BUS_MAX_V;
    o->ev_max_p = BR_P_MAX_W / BR_ETA_EST;
    o->ev_max_i = o->ev_max_p / BR_V_BUS_MIN_V;

    br_fault_t f = check_faults(b, in);
    if (f != FLT_NONE && b->state != ST_FAULT && b->state != ST_SAFE_STATE) { b->fault = f; go(b, ST_FAULT); }

    switch (b->state) {
    case ST_SLEEP:
        if (in->lev_latched || in->ccs_plugged) go(b, ST_IDLE);
        break;
    case ST_IDLE:
        o->lev_lock_solenoid = in->lev_latched;
        o->cp_lev_source = in->lev_latched;
        if (in->lev_latched && in->bms_alive && in->bms_charge_request) go(b, ST_LEV_READY);
        if (!in->lev_latched && !in->ccs_plugged && b->t_in_state_ms > 120000u) go(b, ST_SLEEP);
        break;
    case ST_LEV_READY:
        o->lev_lock_solenoid = o->cp_lev_source = true;
        if (in->ccs_plugged) go(b, ST_CCS_PLUGGED);
        break;
    case ST_CCS_PLUGGED:
        o->lev_lock_solenoid = o->cp_lev_source = true;
        if (in->cp_duty_pct == 5) go(b, ST_SLAC);           /* 5 %: HLC only */
        break;
    case ST_SLAC:
        o->lev_lock_solenoid = o->cp_lev_source = true;
        if (in->slac_matched) go(b, ST_SESSION);
        break;
    case ST_SESSION:
        o->lev_lock_solenoid = o->cp_lev_source = true;
        if (in->session_ok) go(b, ST_PARAM);
        break;
    case ST_PARAM: {
        o->lev_lock_solenoid = o->cp_lev_source = true;
        float vbus = bridge_bus_target(in->v_bat_max);      /* worst-case bus at end of charge */
        if (in->evse_v_min > bridge_bus_target(in->v_bat) || in->evse_v_max < vbus) { b->fault = FLT_EVSE_LIMITS; go(b, ST_FAULT); break; }
        o->inlet_lock = true;
        if (in->inlet_locked_fb) go(b, ST_CABLECHECK);
    } break;
    case ST_CABLECHECK:                                      /* K1/K2 OPEN while the charger tests isolation */
        o->lev_lock_solenoid = o->cp_lev_source = true;
        o->inlet_lock = o->cp_state_c = true;
        o->ev_target_v = bridge_bus_target(in->v_bat);
        if (in->evse_cablecheck_done) go(b, ST_PRECHARGE);
        break;
    case ST_PRECHARGE:
        if (b->t_in_state_ms <= dt_ms) { b->dis_ms = 0; b->k1_ok = b->k2_ok = true; b->weld_inconclusive = false; }
        o->lev_lock_solenoid = o->cp_lev_source = o->inlet_lock = o->cp_state_c = true;
        o->ev_target_v = bridge_bus_target(in->v_bat);
        o->ev_target_i = 2.0f;
        o->k3 = true;
        o->k2 = true;                                        /* DC- closes with K3 so the precharge path is complete */
        if (in->evse_precharge_reached && fabsf(in->v_in - in->v_dc) < BR_PRECHARGE_DV_V) {
            o->k1 = true;
            if (b->t_in_state_ms > 50u) go(b, ST_POWER_UP);  /* K1 settled -> K3 opens in next state */
        }
        break;
    case ST_POWER_UP:
        o->lev_lock_solenoid = o->cp_lev_source = o->inlet_lock = o->cp_state_c = true;
        o->k1 = o->k2 = true;
        o->power_delivery_start = true;
        o->ev_target_v = bridge_bus_target(in->v_bat);
        o->ev_target_i = 2.0f;
        o->llc_enable = true;
        o->v_out_ref = in->v_bat;                            /* pre-match before closing the SSR */
        o->i_out_ref = 1.0f;
        if (fabsf(in->v_out - in->v_bat) < BR_MATCH_DV_V && b->t_in_state_ms > 200u) {
            o->ssr_enable = true;
            o->tell_bms_ready = true;
            if (in->bms_contactor_closed) go(b, ST_CHARGING);
        }
        break;
    case ST_CHARGING: {
        o->lev_lock_solenoid = o->cp_lev_source = o->inlet_lock = o->cp_state_c = true;
        o->k1 = o->k2 = o->llc_enable = o->ssr_enable = o->tell_bms_ready = true;
        float i_ref = bridge_current_limit(in);
        o->i_out_ref = i_ref;
        o->v_out_ref = fminf(in->v_bat_max, BR_V_OUT_MAX_V - 1.0f);
        float v_bus = bridge_bus_target(fmaxf(in->v_out, in->v_bat));
        float p_out = i_ref * fmaxf(in->v_out, in->v_bat);
        b->p_out_w = p_out;
        o->ev_target_v = v_bus;
        o->ev_target_i = clampf(BR_I_IN_MARGIN * p_out / (BR_ETA_EST * v_bus) + 0.3f, 0.5f, in->evse_i_max);
        if (!in->bms_charge_request || in->evse_stop || in->soc >= 100.0f) go(b, ST_STOPPING);
    } break;
    case ST_STOPPING:
        o->lev_lock_solenoid = o->cp_lev_source = o->inlet_lock = o->cp_state_c = true;
        o->k1 = o->k2 = true;
        o->llc_enable = true; o->i_out_ref = 0.0f; o->v_out_ref = in->v_bat;
        o->ev_target_v = bridge_bus_target(in->v_bat); o->ev_target_i = 0.0f;
        if (fabsf(in->i_out) < 0.5f) {                       /* current is zero: open SSR, stop power delivery */
            o->ssr_enable = false; o->llc_enable = false;     /* PowerDelivery(Stop) is sent after the weld test */
            if (b->t_in_state_ms > 100u) go(b, ST_WELD_CHECK);
        } else {
            o->ssr_enable = true;
        }
        break;
    case ST_WELD_CHECK: {
        /* Per-pole contactor test, run while the charger is still in CurrentDemand at 0 A and therefore
         * HOLDING its output voltage (VIN). Only afterwards is PowerDelivery(Stop) sent, so the charger's own
         * WeldingDetection then sees VIN collapse because C1/C2 behind K1/K2 have been actively discharged. */
        uint32_t t = b->t_in_state_ms;
        o->lev_lock_solenoid = o->cp_lev_source = o->inlet_lock = o->cp_state_c = true;
        if (t < 230u) { o->ev_target_v = bridge_bus_target(in->v_bat); o->ev_target_i = 0.0f; }
        if (t < 150u) {
            /* phase 1: K1 open, K2 closed, Q9 discharges C1/C2 -> VDC must fall while VIN holds */
            o->k2 = true;
            bool following = t > 40u && in->v_dc > 0.8f * in->v_in && in->v_in > 100.0f;
            o->dc_discharge = t > 20u && !following;           /* stop early if K1 looks welded: protects Rdis */
            if (t + dt_ms >= 150u) {
                if (in->v_in > 100.0f) b->k1_ok = (in->v_in - in->v_dc) > 0.3f * in->v_in;
                else b->weld_inconclusive = true;
            }
        } else if (t < 230u) {
            /* phase 2: K2 open. If K1 passed, close K3 (+Rpre): VDC must NOT follow VIN.
             * If K1 is welded, DC+ is already tied: discharge again instead; VDC can only fall if K2 is open. */
            if (b->k1_ok) o->k3 = t > 160u;
            else {
                bool following = t > 190u && in->v_dc > 0.8f * in->v_in && in->v_in > 100.0f;
                o->dc_discharge = t > 170u && !following;
            }
            if (t + dt_ms >= 230u) {
                if (in->v_in > 100.0f) b->k2_ok = (in->v_in - in->v_dc) > 0.3f * in->v_in;
                else b->weld_inconclusive = true;
            }
        } else {
            if (!b->k1_ok || !b->k2_ok) { b->fault = FLT_WELD; go(b, ST_FAULT); break; }
            o->power_delivery_stop = true;                    /* -> charger WeldingDetection + SessionStop */
            o->dc_discharge = in->v_dc > BR_DC_SAFE_V;
            if (in->weld_detect_done && in->v_dc < 60.0f && in->v_out < BR_SAFE_UNLOCK_V && in->v_in < 60.0f) go(b, ST_DONE);
        }
    } break;
    case ST_DONE:
        o->dc_discharge = in->v_dc > BR_DC_SAFE_V;
        o->cp_state_c = false;                                /* back to state B */
        o->inlet_lock = false;
        o->lev_lock_solenoid = in->v_out >= BR_SAFE_UNLOCK_V;
        if (!in->ccs_plugged) go(b, ST_IDLE);
        break;
    case ST_FAULT:                                            /* immediate, all paths off */
        o->llc_enable = o->ssr_enable = false;
        o->k1 = o->k2 = o->k3 = false;
        o->power_delivery_stop = true;
        o->dc_discharge = in->v_dc > BR_DC_SAFE_V;
        o->inlet_lock = in->v_in >= 60.0f;
        o->lev_lock_solenoid = in->v_out >= BR_SAFE_UNLOCK_V;
        if (b->t_in_state_ms > 100u) go(b, ST_SAFE_STATE);
        break;
    case ST_SAFE_STATE:
        o->dc_discharge = in->v_dc > BR_DC_SAFE_V;
        o->inlet_lock = in->v_in >= 60.0f;
        o->lev_lock_solenoid = in->v_out >= BR_SAFE_UNLOCK_V;
        if (!in->ccs_plugged && !in->lev_latched && !in->estop) { b->fault = FLT_NONE; go(b, ST_IDLE); }
        break;
    default:
        go(b, ST_SAFE_STATE);
    }
    /* Q9/Rdis are pulse-rated only: never with K1+K2 closed, and within the per-session energy budget */
    if (o->k1 && o->k2) o->dc_discharge = false;
    if (b->dis_ms >= BR_DISCHARGE_MAX_MS) o->dc_discharge = false;
    if (o->dc_discharge) b->dis_ms += dt_ms;
    o->state = b->state;
    o->fault = b->fault;
}
