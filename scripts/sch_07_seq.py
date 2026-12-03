import sys
sys.path.insert(0, '/home/claude/scripts')
from sheets import *
OUT = '/home/claude/project/circuits/'
fig, ax, fg, bg = sheet('OPERATING SEQUENCE & CONTROL STATE MACHINE', 7, 7, 'LEV-ADP-E-007')
HV = '#d9480f'; LV = '#1864ab'; P = '#5f3dc4'; A = '#495057'; G = '#2b8a3e'

# swimlanes
lanes = [('CCS2 CHARGER (EVSE)', 44, HV), ('ADAPTER — MCU1 / MCU2', 118, P), ('OLA S1 BMS (LEV)', 192, LV)]
top, bot = 278, 52
for name, x, c in lanes:
    box(ax, x - 24, top - 2, 48, 8, name, fc='#fff', ec=c, fs=6.4, bold=True)
    ax.plot([x, x], [top - 2, bot], color=c, lw=1.0, ls=(0, (4, 3)))
steps = [
    # (y, from_x, to_x, text, color, dt)
    (268, 170, 100, 'Type 6 plugged → latch S3 closed → adapter wakes; solenoid locks; CP source ON', LV, ''),
    (262.5, 170, 100, 'CAN: BMS identifies, V_bat, V_max 58.8 V, I_max, SOC, charge request', LV, '0.5 s'),
    (257, 30, 100, 'CCS2 gun inserted: PP ≈ 1.5 kΩ detected · CP 12 V → 9 V (state B, 2.74 kΩ)', HV, ''),
    (251.5, 30, 100, 'Charger starts 1 kHz PWM, 5 % duty = "digital communication only"', HV, ''),
    (246, 100, 30, 'SLAC: CM_SLAC_PARM → START_ATTEN ×3 → MNBC_SOUND ×10 → ATTEN_CHAR → SLAC_MATCH (NMK)', P, '2–4 s'),
    (240.5, 100, 30, 'SDP (UDP multicast) → TCP → supportedAppProtocol: DIN SPEC 70121 (or ISO 15118-2)', P, '1 s'),
    (235, 100, 30, 'SessionSetup → ServiceDiscovery → PaymentSelection (ExternalPayment) → ContractAuthentication', P, 'user auth'),
    (229.5, 100, 30, 'ChargeParameterDiscovery: EVmax 420 V / 15 A / 3.5 kW ⇄ EVSE min/max; check EVSE_min ≤ 7·V_bat', P, ''),
    (224, 100, 100, 'Lock CCS2 inlet (actuator + feedback) · CP state C (1.3 kΩ added → 6 V)', P, ''),
    (218.5, 30, 100, 'CableCheck: charger isolation test on its DC output (K1/K2 OPEN in adapter)', HV, '3–10 s'),
    (213, 100, 30, 'PreCharge: EVTargetVoltage = 7·V_bat + 6 V (248–420 V), ≤ 2 A', P, ''),
    (207.5, 100, 100, 'K3 + 100 Ω charges DC-link → |VIN−VDC| < 10 V → K1, K2 close → K3 opens', P, '0.1 s'),
    (202, 100, 30, 'PowerDelivery(Start) → charger enables current', P, ''),
    (196.5, 100, 100, 'MCU2: LLC soft-start, V_out → V_bat ± 1 V; SSR (Q7/Q8) closes', P, '0.3 s'),
    (191, 100, 170, 'CAN: "output ready / V_out matched" → BMS closes its contactor', LV, ''),
    (185.5, 170, 100, 'CAN every 100 ms: I_req (CC) / V_max (CV), SOC, temps', LV, 'loop'),
    (180, 100, 30, 'CurrentDemand every 100–250 ms: EVTargetV (tracking) + EVTargetI = 1.1·P/(η·V_bus)', P, 'loop'),
    (174.5, 30, 100, 'EVSEPresentVoltage / Current, status, limits', HV, 'loop'),
    (169, 170, 100, 'Stop: SOC 100 % / user STOP / fault → I_req = 0', LV, ''),
    (163.5, 100, 100, 'MCU2 ramps I_out → 0 (< 100 ms), SSR opens; BMS opens contactor', P, ''),
    (158, 100, 100, 'Weld test (VIN held): K1 open + Q9 → VDC↓ ; K2 open + K3 → VDC low', P, '0.25 s'),
    (157, 100, 30, 'PowerDelivery(Stop) → WeldingDetection (VIN decays, DC-link already < 20 V) → SessionStop', P, '1–3 s'),
    (152.5, 100, 30, 'CP back to state B · inlet unlocked · PLC link closed', P, ''),
    (147, 100, 170, 'Solenoid released at V_out < 5 V → user unlatches Type 6 · OLED "DONE"', LV, ''),
]
XM = {30: 44, 100: 118, 170: 192}
steps = [(266 - i * 9.0, XM[a], XM[b], t, c, dt) for i, (y, a, b, t, c, dt) in enumerate(steps)]
for y, x0, x1, t, c, dt in steps:
    if x0 == x1:
        ax.add_patch(FancyBboxPatch((x0 - 3, y - 1.9), 6, 3.8, boxstyle='round,pad=0,rounding_size=0.8', fc=c, ec=c, alpha=0.25))
        ax.text(x0 + 5, y, t, fontsize=5.6, va='center', color=fg)
    else:
        arrow(ax, (x0, y), (x1, y), color=c, lw=1.0, ms=6)
        tx = 30 + 2 if (x0 == 30 or x1 == 30) and (x0 != 170 and x1 != 170) else 102
        if x0 == 192 or x1 == 192:
            ax.text(120, y + 1.0, t, fontsize=5.5, va='bottom', color=fg)
        else:
            ax.text(46, y + 1.0, t, fontsize=5.5, va='bottom', color=fg)
    if dt:
        ax.text(203, y, dt, fontsize=5.6, color=A, va='center', ha='left', style='italic')
ax.text(203, 272, 'Δt', fontsize=6, color=A, style='italic')
# phase bands
for i0, i1, name in ((0, 3, 'CONNECT'), (4, 7, 'NEGOTIATE'), (8, 14, 'ENERGISE'), (15, 17, 'CHARGE'), (18, 22, 'STOP')):
    y0 = 266 - i0 * 9.0 + 4; y1 = 266 - i1 * 9.0 - 4
    ax.add_patch(Rectangle((13, y1), 4, y0 - y1, fc='#e9ecef', ec='none'))
    ax.text(15, (y0 + y1) / 2, name, fontsize=5.4, rotation=90, va='center', ha='center', color=A, weight='bold')

# ---------------- state machine (right half)
sx = 232
ax.text(sx, 280, 'MCU1 CONTROL STATE MACHINE', fontsize=7.4, weight='bold', color=fg)
S = {
    'SLEEP': (248, 262), 'IDLE': (299, 262), 'LEV_READY': (350, 262), 'CCS_PLUGGED': (393, 262),
    'SLAC': (393, 236), 'SESSION': (350, 236), 'PARAM': (299, 236), 'CABLECHECK': (248, 236),
    'PRECHARGE': (248, 210), 'POWER_UP': (299, 210), 'CHARGING': (350, 210), 'STOPPING': (393, 210),
    'WELD_CHECK': (393, 184), 'DONE': (350, 184), 'FAULT': (299, 184), 'SAFE_STATE': (248, 184),
}
cols = {'FAULT': '#ffe3e3', 'SAFE_STATE': '#ffe3e3', 'CHARGING': '#d3f9d8', 'DONE': '#d3f9d8', 'SLEEP': '#e9ecef'}
for k, (x, y) in S.items():
    box(ax, x - 17, y - 6, 34, 12, k.replace('_', ' '), fc=cols.get(k, '#f3f0ff'), ec=P if k not in ('FAULT', 'SAFE_STATE') else '#c92a2a', fs=6.2, bold=True, tc='#212529')
def tr(a, b, lab='', dy=0, curve=False):
    (x0, y0), (x1, y1) = S[a], S[b]
    if y0 == y1:
        p0 = (x0 + (17 if x1 > x0 else -17), y0 + dy); p1 = (x1 + (-17 if x1 > x0 else 17), y1 + dy)
    else:
        p0 = (x0, y0 + (-6 if y1 < y0 else 6)); p1 = (x1, y1 + (6 if y1 < y0 else -6))
    arrow(ax, p0, p1, color='#343a40', lw=0.9, ms=6)
    if lab:
        ax.text((p0[0] + p1[0]) / 2, (p0[1] + p1[1]) / 2 + 1.4, lab, fontsize=4.9, ha='center', color=A)
tr('SLEEP', 'IDLE', 'wake'); tr('IDLE', 'LEV_READY', 'CAN ok'); tr('LEV_READY', 'CCS_PLUGGED', 'PP+CP B')
tr('CCS_PLUGGED', 'SLAC', '5 % PWM'); tr('SLAC', 'SESSION', 'match'); tr('SESSION', 'PARAM', 'auth ok'); tr('PARAM', 'CABLECHECK', 'lock, C')
tr('CABLECHECK', 'PRECHARGE', 'iso ok'); tr('PRECHARGE', 'POWER_UP', 'K1/K2'); tr('POWER_UP', 'CHARGING', 'SSR on'); tr('CHARGING', 'STOPPING', 'stop req')
tr('STOPPING', 'WELD_CHECK', 'I = 0'); tr('WELD_CHECK', 'DONE', 'no weld'); tr('FAULT', 'SAFE_STATE', 'I→0, open')
ax.text(230, 172, 'Any state → FAULT on: OVP/OCP, temp, IMD, CAN/PLC timeout, lock or weld error, E-stop.', fontsize=5.6, color='#c92a2a')
ax.text(230, 167, 'SAFE_STATE: LLC off · SSR off · K1/K2/K3 open · CP → state B (or E) · locks released only when V < 5 V (both sides).', fontsize=5.6, color=fg)
ax.text(230, 162, 'DONE → IDLE when CCS gun removed; IDLE → SLEEP after 2 min with no connector.', fontsize=5.6, color=fg)

# key numbers
kn = [('Charge time 20→80 % (Ola 4 kWh)', '≈ 49 min (simulated: 60 A CC, then taper) — the same 2.4 kWh needs ≥ 3.2 h at 750 W'),
      ('Time from plug-in to current flow', '≈ 15–30 s (SLAC 3 s, auth, CableCheck 3–10 s, PreCharge < 1 s)'),
      ('Requested bus voltage', '248 V (pack 35 V) … 414 V (pack 58.8 V) — within 150/200–1000 V charger range'),
      ('Input current', '≤ 9 A DC — even 30 kW CCS2 chargers operate far below rating, fully supported')]
ax.text(230, 150, 'KEY OPERATING NUMBERS', fontsize=7.2, weight='bold', color=fg)
for i, (a, b) in enumerate(kn):
    ax.text(230, 144 - i * 6.0, a, fontsize=5.9, weight='bold', color=fg)
    ax.text(230, 141 - i * 6.0, b, fontsize=5.7, color=fg)
save(fig, OUT + 'E-007_sequence_state_machine')
print('ok')
