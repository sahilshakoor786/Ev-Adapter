/*
 * llc_ctrl.c — dual-loop (CV outer limit / CC) frequency controller for the half-bridge LLC on MCU2.
 * The two PI loops each produce a "gain demand" u in [0, 1]; the smaller one wins (min-select),
 * so the converter is current-limited until the pack reaches its CV voltage, then voltage-limited.
 * u is mapped to frequency: u = 0 -> f_max (lowest gain), u = 1 -> f_min (highest gain).
 */
#include "llc_ctrl.h"

static float clampf(float x, float lo, float hi) { return x < lo ? lo : (x > hi ? hi : x); }

static float pi_step(llc_pi_t *p, float err, float dt)
{
    float u = p->kp * err + p->integ;
    /* conditional integration (anti-windup): integrate only if not pushing further into a limit */
    if (!((u >= p->hi && err > 0) || (u <= p->lo && err < 0))) p->integ += p->ki * err * dt;
    p->integ = clampf(p->integ, p->lo, p->hi);
    return clampf(p->kp * err + p->integ, p->lo, p->hi);
}

void llc_init(llc_ctrl_t *c)
{
    *c = (llc_ctrl_t){0};
    /* plant near fr (Q ~ 0.5): dI/du ~ 530 A, dV/du ~ 32 V (CV, pack 51 mOhm) -> ~50 Hz CC / ~15 Hz CV bandwidth */
    c->pi_v = (llc_pi_t){.kp = 0.0020f, .ki = 3.0f,  .lo = 0.0f, .hi = 1.0f};
    c->pi_i = (llc_pi_t){.kp = 0.0005f, .ki = 0.6f,  .lo = 0.0f, .hi = 1.0f};
    c->f_sw = LLC_F_SOFT_HZ;
}

float llc_step(llc_ctrl_t *c, bool enable, float v_ref, float i_ref, float v_out, float i_out, float dt)
{
    if (v_out > LLC_OVP_V || i_out > LLC_OCP_A) c->tripped = true;      /* firmware copy of the HW trips */
    if (!enable || c->tripped) {
        c->pi_v.integ = c->pi_i.integ = 0.0f; c->i_ref_ramped = 0.0f; c->f_sw = LLC_F_SOFT_HZ;
        return 0.0f;
    }
    /* current reference slew: 200 A/s (0 -> 60 A in 0.3 s) — keeps the charger's CurrentDemand loop happy */
    float step = 200.0f * dt;
    c->i_ref_ramped += clampf(i_ref - c->i_ref_ramped, -step * 4.0f, step);
    float u_v = pi_step(&c->pi_v, v_ref - v_out, dt);
    float u_i = pi_step(&c->pi_i, c->i_ref_ramped - i_out, dt);
    float u = u_v < u_i ? u_v : u_i;
    /* the losing loop tracks the winner so the hand-over CC -> CV is bumpless */
    if (u_v < u_i) c->pi_i.integ = clampf(u, 0.0f, 1.0f); else c->pi_v.integ = clampf(u, 0.0f, 1.0f);
    c->f_sw = LLC_F_MAX_HZ - u * (LLC_F_MAX_HZ - LLC_F_MIN_HZ);
    /* burst mode: at f_max with output still above target, pause switching (hysteresis 0.3 V) */
    if (c->f_sw >= LLC_F_MAX_HZ - 1.0f && v_out > v_ref + 0.3f) c->burst_off = true;
    else if (v_out < v_ref - 0.1f) c->burst_off = false;
    return c->burst_off ? 0.0f : c->f_sw;
}

uint32_t llc_period_ticks(float f_sw)
{
    if (f_sw <= 0.0f) return 0u;
    return (uint32_t)(LLC_HRTIM_HZ / f_sw + 0.5f);   /* e.g. 72 kHz -> 75 556 ticks (184 ps resolution) */
}
