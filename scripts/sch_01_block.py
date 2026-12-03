import sys
sys.path.insert(0, '/home/claude/scripts')
from sheets import *

OUT = '/home/claude/project/circuits/'
fig, ax, fg, bg = sheet('SYSTEM BLOCK DIAGRAM — POWER & SIGNAL FLOW', 1, 7, 'LEV-ADP-E-001')

HV = '#d9480f'; LV = '#1864ab'; DATA = '#5f3dc4'; ISO = '#2b8a3e'; AUX = '#868e96'
# legend
lx, ly = 150, 30
ax.text(lx, ly + 22, 'LEGEND', fontsize=7, weight='bold', color=fg)
for i, (c, t, ls) in enumerate([(HV, 'HV DC power 200–420 V (CCS side)', '-'), (LV, 'LV DC power 30–60 V (LEV side)', '-'), (DATA, 'Communication (PLC / CAN / SPI)', '-'), (AUX, 'Aux 12 V / 5 V / 3.3 V & control', '--')]):
    ax.plot([lx, lx + 12], [ly + 16 - i * 5, ly + 16 - i * 5], color=c, lw=2.4 if i < 2 else 1.3, ls=ls)
    ax.text(lx + 14, ly + 16 - i * 5, t, fontsize=6, va='center', color=fg)
ax.plot([lx, lx + 12], [ly - 6, ly - 6], color=ISO, lw=1.3, ls=':')
ax.text(lx + 14, ly - 6, 'Galvanic isolation barrier (reinforced)', fontsize=6, va='center', color=fg)

# ---- external
box(ax, 14, 205, 46, 62, 'CCS2 DC\nFAST CHARGER\n(EVSE)\n\n150–1000 V DC\nDIN 70121 /\nISO 15118-2\nIsolation monitor', fc='#fff4e6', ec=HV, fs=6.6, bold=False)
box(ax, 362, 205, 44, 62, 'OLA S1\nSCOOTER\n(LEV)\n\nType 6 inlet\n14S Li-ion\n35–58.8 V\nBMS (CAN)', fc='#e7f5ff', ec=LV, fs=6.6)

# ---- inlet
box(ax, 70, 196, 34, 80, 'CCS2 INLET\n(A01–A08)\nIEC 62196-3\n\nDC+  DC−\nPE  CP  PP\n\nPT1000 ×2\nLock actuator', fc='#f8f9fa', ec=fg, fs=6.2)
# ---- HV junction
box(ax, 114, 214, 50, 54, 'HV INPUT JUNCTION (B)\n\nF1 20 A 1000 VDC\nK3 + Rpre 100 Ω (precharge)\nK1 / K2 30 A 450 VDC\nEMI: CM choke + X/Y caps\nVin / Vdc sense (AMC3330)', fc='#fff4e6', ec=HV, fs=6.0)
# ---- LLC
box(ax, 174, 206, 92, 70, '', fc='#fff9db', ec=fg, fs=6)
ax.text(220, 272, 'ISOLATED LLC DC-DC (C)  3.3 kW, η≈97.5 %', ha='center', fontsize=7, weight='bold', color=fg)
box(ax, 178, 222, 26, 40, 'DC-link\n2×15 µF\n\nHalf-bridge\nQ1/Q2\nIPW60R018\nCFD7', fc='#fff4e6', ec=HV, fs=5.6)
box(ax, 207, 222, 22, 40, 'Lr 10.5 µH\nCr 470 nF\n\nT1‖T2\nPQ35/28\n14 : 4', fc='#fff9db', ec=fg, fs=5.6)
box(ax, 232, 222, 30, 40, 'Sync. rect.\n24× BSC037N08\n\nCout 8×680 µF\nL 1 µH\nShunt 100 µΩ', fc='#e7f5ff', ec=LV, fs=5.6)
ax.plot([230.5, 230.5], [208, 268], color=ISO, lw=1.8, ls=':')
ax.text(231.2, 209, 'ISOLATION 4 kV (T1/T2)', fontsize=4.5, color=ISO, rotation=90, va='bottom')
# ---- output
box(ax, 276, 214, 44, 54, 'OUTPUT PROTECTION (C)\n\nSSR: 4× IPT015N10N5\n(back-to-back)\n2ED4820-EM driver\nF2 80 A fuse\nIMD (insulation check)', fc='#e7f5ff', ec=LV, fs=6.0)
box(ax, 328, 196, 28, 80, 'TYPE 6\nCONNECTOR\nHEAD (H)\n\nDC+ DC−\nPE CP PP\nCAN-H/L\n\nNTC ×2\nLatch S3\nLock\nsolenoid', fc='#f8f9fa', ec=fg, fs=5.8)

# power arrows
for (x0, x1, y, c) in [(60, 70, 246, HV), (104, 114, 246, HV), (164, 178, 246, HV), (262, 276, 246, LV), (320, 328, 246, LV), (356, 362, 246, LV)]:
    arrow(ax, (x0, y), (x1, y), color=c, lw=2.6, ms=12)
for (x0, x1, y, c) in [(60, 70, 238, HV), (104, 114, 238, HV), (164, 178, 238, HV), (262, 276, 238, LV), (320, 328, 238, LV), (356, 362, 238, LV)]:
    ax.plot([x0, x1], [y, y], color=c, lw=2.6)
ax.text(65, 249, 'DC+', fontsize=4.8, ha='center', color=HV); ax.text(65, 234.5, 'DC−', fontsize=4.8, ha='center', color=HV)
ax.text(359, 249, 'DC+', fontsize=4.8, ha='center', color=LV); ax.text(359, 234.5, 'DC−', fontsize=4.8, ha='center', color=LV)

# ---- control electronics
box(ax, 70, 92, 140, 92, '', fc='#f3f0ff', ec=DATA)
ax.text(140, 180, 'CHARGE CONTROL UNIT — CCU (E01–E10)', ha='center', fontsize=7.2, weight='bold', color=DATA)
box(ax, 74, 140, 40, 34, 'CCS EV-SIDE\nINTERFACE\nCP: D + 2.74 kΩ (B)\n+1.3 kΩ / S2 (C)\nPP: 330 Ω → 5 V\nPWM duty capture', fc='white', ec=DATA, fs=5.5)
box(ax, 74, 100, 40, 34, 'PLC MODEM\nQCA7005\nHomePlug GreenPHY\n2–30 MHz OFDM\ncoupling: 1 nF+150 Ω\n+ CL4532 xfmr', fc='white', ec=DATA, fs=5.5)
box(ax, 120, 112, 46, 58, 'MCU1  STM32G474RE\n\n• SLAC / SDP / TCP\n• DIN 70121 & ISO 15118-2\n  EXI codec (EV role)\n• IS 17017-25 EVSE role\n• Bridge logic & limits\n• Safety supervisor\n• Logging / HMI', fc='white', ec=DATA, fs=5.5)
box(ax, 120, 96, 46, 13, 'Drivers: DRV8874 (lock)\nNCV8402×3 (K1–K3), VNQ7050', fc='white', ec=AUX, fs=5.2, tc='#343a40')
box(ax, 170, 140, 36, 34, 'LEV EVSE-SIDE\nINTERFACE\nISO1042 iso-CAN\nCP source 12 V/1 kΩ\nPP / S3 sense\nNTC ×2, solenoid', fc='white', ec=DATA, fs=5.5)
box(ax, 170, 100, 36, 34, 'HMI\nOLED 128×64\nSTART/STOP\nRGB status ring\nbuzzer, USB-C DFU', fc='white', ec=AUX, fs=5.5, tc='#343a40')
# MCU2
box(ax, 226, 120, 66, 50, 'POWER CONTROLLER — MCU2\nSTM32G474 (HRTIM 184 ps)\n\n• LLC frequency control 45–250 kHz\n• CC / CV loops, soft-start\n• SR timing, burst mode\n• OCP/OVP < 2 µs (comparators)\n• Bus-voltage tracking target', fc='#fff9db', ec=fg, fs=5.5)
box(ax, 226, 96, 66, 18, 'Gate drive: 2EDS8265H (reinforced)\n2× 2EDF7275F (SR)  •  SN6505B iso-supplies\nSense: AMC3330 (Vbus), AMC3302 (Iout)', fc='white', ec=AUX, fs=5.0, tc='#343a40')
# aux power
box(ax, 300, 92, 104, 92, '', fc='#f1f3f5', ec=AUX)
ax.text(352, 180, 'AUX POWER (G04–G08, E08)', ha='center', fontsize=7.2, weight='bold', color='#495057')
box(ax, 304, 140, 46, 34, 'AUX BATTERY\n2S1P 21700\n7.2 V 5 Ah 36 Wh\nS-8252 protection', fc='white', ec=AUX, fs=5.5, tc='#343a40')
box(ax, 354, 140, 46, 34, 'CHARGING SOURCES\nUSB-C 5 V (BQ25887)\nOutput bus 30–60 V\n→ LM5164 buck', fc='white', ec=AUX, fs=5.5, tc='#343a40')
box(ax, 304, 100, 96, 34, 'RAILS:  LM5157 boost → +12 V (relays, lock, solenoid, fans, CP)\nLMR38020 → +5 V (PP pull-up, LEDs)   TLV757P → +3.3 V (MCUs, QCA7005)\nWake: PP-detect / button / USB → TPS22918 load switch → power latch', fc='white', ec=AUX, fs=5.3, tc='#343a40')

# signal lines
def sig(pts, c=DATA, ls='-', lw=1.1, label=None, lp=None, arrow_end=True):
    poly(ax, pts, color=c, lw=lw, ls=ls, arrow_end=arrow_end, ms=7)
    if label:
        ax.text(lp[0], lp[1], label, fontsize=5, color=c, ha='center', va='center', bbox=dict(fc='white', ec='none', pad=0.5))
# CP/PP from inlet to CCU
sig([(37, 205), (37, 190), (87, 190), (87, 174)], label='CP / PP / PE  (PWM 5 % + PLC)', lp=(60, 190))
sig([(87, 196), (87, 185), (97, 185), (97, 174)], c=AUX, ls='--', label='PT1000, lock', lp=(108, 186))
sig([(94, 140), (94, 134)], c=DATA)
sig([(114, 117), (120, 125)], c=DATA, label='SPI', lp=(116, 121))
sig([(114, 157), (120, 155)], c=DATA)
sig([(166, 157), (170, 157)], c=DATA)
sig([(166, 120), (170, 117)], c=AUX, ls='--')
# internal CAN to MCU2
sig([(166, 130), (210, 130), (210, 145), (226, 145)], c=DATA, label='internal FDCAN 1 Mb/s', lp=(196, 133))
# MCU2 to LLC
sig([(259, 170), (259, 206)], c=AUX, ls='--', label='PWM / gate drive', lp=(268, 190))
sig([(244, 206), (244, 170)], c=AUX, ls='--', label='V/I sense', lp=(236, 190))
# HV junction control
sig([(140, 174), (140, 214)], c=AUX, ls='--', label='K1–K3 coils, Vin/Vdc', lp=(152, 196))
# LEV interface to head
sig([(188, 174), (188, 188), (342, 188), (342, 196)], c=DATA, label='CAN-H/L, CP, PP, S3, NTC, solenoid', lp=(300, 188))
sig([(342, 205), (342, 196)], c=DATA, arrow_end=False)
sig([(384, 205), (384, 192), (342, 192)], c=DATA, label='CAN ↔ Ola BMS', lp=(372, 196))
# SSR control
sig([(292, 160), (298, 160), (298, 214)], c=AUX, ls='--')
# aux power distribution
sig([(304, 157), (296, 157), (296, 92), (140, 92), (140, 96)], c=AUX, ls='--', lw=1.0)
sig([(377, 214), (377, 205)], c=AUX, ls='--', arrow_end=False)

# notes
notes = [
    'WHY ACTIVE: CCS2 chargers regulate 150/200–1000 V; Ola S1 pack is 35–58.8 V (14S). A passive pin adapter cannot work — an isolated DC-DC and',
    'two protocol stacks are mandatory. The adapter is an EV to the charger (DIN 70121/ISO 15118 over PLC) and a DC EVSE to the scooter (IS 17017-25 over CAN).',
    'BUS-VOLTAGE TRACKING: MCU1 requests EVTargetVoltage ≈ 7 × V_battery (248–414 V) so the LLC always runs near resonance (gain ≈ 1, ZVS, max η).',
    'Fast CC/CV regulation is done by MCU2 via LLC frequency; the charger only supplies the slowly-moving bus voltage and a current limit with +10 % margin.',
    'AUX BATTERY is required because no DC power exists until after SLAC → CableCheck → PreCharge; the pack is topped up from the output bus during charging.',
]
for i, t in enumerate(notes):
    ax.text(14, 84 - i * 5.2, t, fontsize=6.0, color=fg)
ax.text(14, 89.5, 'DESIGN NOTES', fontsize=7, weight='bold', color=fg)
save(fig, OUT + 'E-001_system_block_diagram')
print('ok')
