import sys
sys.path.insert(0, '/home/claude/scripts')
from sheets import *
OUT = '/home/claude/project/circuits/'
fig, ax, fg, bg = sheet('CONTROLLERS, LLC CONTROL LOOP & PIN ALLOCATION', 5, 7, 'LEV-ADP-E-005')
P = '#5f3dc4'

def tbl(x, y, title, rows, colw=(28, 62), fs=5.6, lh=4.15):
    ax.text(x, y, title, fontsize=7.2, weight='bold', color=fg)
    ax.plot([x, x + sum(colw)], [y - 1.8, y - 1.8], color=fg, lw=0.6)
    for i, r in enumerate(rows):
        yy = y - 5.2 - i * lh
        ax.text(x, yy, r[0], fontsize=fs, color=P, weight='bold')
        ax.text(x + colw[0], yy, r[1], fontsize=fs, color=fg)
        if i % 2 == 0:
            ax.add_patch(Rectangle((x - 0.8, yy - 1.9), sum(colw) + 1.6, lh, fc='#f1f3f5', ec='none', zorder=0))

mcu1 = [('PA5/6/7, PA4', 'SPI1 → QCA7005 (SCK, MISO, MOSI, CS)'), ('PB0 / PB1', 'QCA7005 INT (EXTI) / RESET'), ('PA0 (TIM2_CH1)', 'CP PWM capture via TLV1805 comparator'),
        ('PA2 (ADC1)', 'CP_SENSE amplitude (state A/B/C/E/F)'), ('PB4', 'STATE_C → Q11 (1.3 kΩ switch S2)'), ('PA3 (ADC1)', 'PP_ADC (CCS2 plug Rc)'), ('PC0 / PC1', 'PT1000 DC+ / DC− (ADC2)'),
        ('PB8 / PB9 / PC2 / PC3', 'DRV8874 IN1 / IN2 / IPROPI / nFAULT'), ('PC9', 'Inlet lock feedback switch'), ('PC6 / PC7 / PC8', 'K1 / K2 / K3 coil drivers (NCV8402)'),
        ('PA11 / PA12', 'FDCAN1 → ISO1042 → Type 6 CAN (Ola BMS)'), ('PB12 / PB13', 'FDCAN2 → internal link to MCU2 (1 Mbit/s)'), ('PB14 / PA4*', 'CP_EN (Type 6 CP source) / PP_MON'),
        ('PC4 / PC5', 'NTC DC+ / DC− in head'), ('PC10 / PC11 / PC12', 'Latch S3b / solenoid drive / solenoid Hall'), ('PD0 / PD1 / PD2', 'IMD_P / IMD_N / OUT_EN'),
        ('PB6 / PB7', 'I²C1 → OLED + BQ25887 + fuel gauge'), ('PA8', 'WS2812B status ring (TIM1 DMA)'), ('PA15', 'START/STOP button (EXTI, wake)'), ('PA13 / PA14', 'SWD debug')]
mcu2 = [('HRTIM A1 / A2', 'Q1 / Q2 gate (2EDS8265H), 45–250 kHz, 120 ns DT'), ('HRTIM B1 / B2', 'SR leg A (2EDF7275F #1)'), ('HRTIM C1 / C2', 'SR leg B (2EDF7275F #2)'),
        ('PA0 (ADC1)', 'VBUS (AMC3330 → OPAMP1 diff-to-SE)'), ('PA1 (ADC1)', 'VOUT divider 200k / 3.3k'), ('PA2 (ADC2)', 'IOUT (AMC3302, shunt 100 µΩ)'),
        ('PB0 / PB1 / PB2', 'NTC transformer / heatsink / SR spreader'), ('COMP1 + DAC', 'OVP 61 V → HRTIM FLT1 (< 1 µs)'), ('COMP2 + DAC', 'OCP 75 A → HRTIM FLT2'),
        ('COMP3', 'Primary current (CT) cycle-by-cycle limit'), ('PB12 / PB13', 'FDCAN2 ↔ MCU1'), ('PC6 / PC7', 'Fan PWM 25 kHz ×2'), ('PC8 / PC9', 'Fan tach ×2'), ('PD2', 'PWR_OK → SSR AND gate')]
tbl(14, 278, 'MCU1  STM32G474RET6 — PROTOCOL BRIDGE & SAFETY (CCU board E02)', mcu1)
tbl(112, 278, 'MCU2  STM32G474RET6 — LLC POWER CONTROL (LLC board C15)', mcu2, colw=(26, 74))

# control loop block diagram (right half)
x0, y0 = 222, 196
ax.text(x0, 278, 'LLC CONTROL LOOP (MCU2) & BUS-VOLTAGE TRACKING (MCU1)', fontsize=7.2, weight='bold', color=fg)
def b(x, y, w, h, t, fc='#fff'):
    box(ax, x, y, w, h, t, fc=fc, ec='#343a40', fs=5.6)
b(224, 248, 34, 18, 'BMS request\n(CAN)\nI_req, V_max', '#e7f5ff')
b(266, 248, 30, 18, 'min( I_req,\n60 A, P/V, T-derate )\n→ I_ref', '#fff9db')
b(304, 248, 30, 18, 'CV clamp\nV_ref = V_max\n(58.8 V)', '#fff9db')
b(342, 248, 30, 18, 'PI (CC) ⊕ PI (CV)\nmin-select\n10 kHz loop', '#f3f0ff')
b(380, 248, 26, 18, 'VCO\nf_sw 45–250 kHz\nHRTIM', '#f3f0ff')
for (xa, xb) in ((258, 266), (296, 304), (334, 342), (372, 380)):
    arrow(ax, (xa, 257), (xb, 257), color='#343a40', ms=7)
b(342, 218, 30, 18, 'LLC plant\nT1‖T2 14:4\nSR + Cout', '#fff4e6')
arrow(ax, (393, 248), (393, 236), color='#343a40', ms=7); poly(ax, [(393, 236), (393, 227), (372, 227)], color='#343a40', arrow_end=True, ms=7)
poly(ax, [(342, 227), (330, 227), (330, 240), (357, 240), (357, 248)], color='#5f3dc4', arrow_end=True, ms=7)
ax.text(318, 233, 'I_out, V_out\n(AMC3302, divider)', fontsize=5.4, color=P)
b(224, 214, 66, 24, 'MCU1: bus-voltage tracking (slow, 4 Hz)\nEVTargetVoltage = clamp(7 · V_out + 6 V, 210, 420 V)\nEVTargetCurrent = 1.10 · P_out / (η · V_bus)\n→ LLC stays at f ≈ f_r (72 kHz) → ZVS, peak η', '#f8f9fa')
poly(ax, [(290, 226), (342, 226)], color='#d9480f', arrow_end=False)
ax.text(296, 221.5, 'V_bus from CCS charger', fontsize=5.4, color='#d9480f')
ax.text(224, 207, 'Fast loops (MCU2): CC/CV via switching frequency, soft-start 0 → V_bat in 200 ms, burst mode < 5 % load.', fontsize=5.6, color=fg)
ax.text(224, 202, 'Slow loop (MCU1): moves the charger set-point so the LLC gain ≈ 1 over the whole 35–58.8 V battery window.', fontsize=5.6, color=fg)

# timing / protection table
prot = [('OVP output', '61.0 V', 'COMP1 → HRTIM fault', '< 1 µs', 'latched, report BMS + CCS stop'),
        ('OCP output', '75 A', 'COMP2 (shunt)', '< 2 µs', 'gate kill, retry ×3'),
        ('Primary OC', '30 A pk', 'COMP3 (CT)', 'cycle', 'pulse limit'),
        ('Bus UV / OV', '< 200 / > 440 V', 'ADC', '1 ms', 'ramp down, CCS stop'),
        ('Over-temp', 'Tx 120 °C / HS 95 °C', 'NTC', '100 ms', 'derate 50 %→0'),
        ('DC pin temp', '90 / 105 °C', 'PT1000 / NTC', '100 ms', 'derate / stop'),
        ('CAN / PLC loss', '300 ms / 2 s', 'timers', '—', 'controlled stop'),
        ('Insulation', '< 100 Ω/V', 'IMD', '1 s', 'stop, fault code'),
        ('E-stop / latch', 'button / S3', 'GPIO + HW', '< 10 ms', 'I → 0, SSR off')]
x, y = 222, 190
ax.text(x, y, 'PROTECTION MATRIX', fontsize=7.2, weight='bold', color=fg)
hdr = ('Fault', 'Threshold', 'Detection', 'Speed', 'Action')
cw = (30, 34, 34, 18, 70)
for j, h in enumerate(hdr):
    ax.text(x + sum(cw[:j]), y - 6, h, fontsize=5.8, weight='bold', color=fg)
for i, r in enumerate(prot):
    yy = y - 11 - i * 4.4
    if i % 2 == 0:
        ax.add_patch(Rectangle((x - 0.8, yy - 2.0), sum(cw), 4.4, fc='#f1f3f5', ec='none', zorder=0))
    for j, c in enumerate(r):
        ax.text(x + sum(cw[:j]), yy, c, fontsize=5.6, color=fg)
ax.text(14, 176, 'FIRMWARE PARTITION', fontsize=7.2, weight='bold', color=fg)
fw = ['MCU1: FreeRTOS · lwIP-free minimal IPv6/TCP (from ccs32clara/OpenV2G) · EXI codec (DIN 70121, ISO 15118-2) · SLAC state machine · IS 17017-25 EVSE stack ·',
      '          bridge/limits task (100 ms) · safety supervisor (independent watchdog, 2-channel output enable) · logger (SPI flash ring buffer) · OLED/HMI · USB DFU bootloader.',
      'MCU2: bare-metal control ISR @ 100 kHz-equivalent HRTIM events · 10 kHz CC/CV PI loops · protections in hardware comparators · FDCAN status 10 ms frames to MCU1.',
      'Reference stack: ccs32clara (GPL-3.0, STM32 + QCA7005, proven on Alpitronic/ABB chargers) — licence must be respected or stack re-implemented.']
for i, t in enumerate(fw):
    ax.text(14, 170 - i * 5.0, t, fontsize=5.8, color=fg)

# ---------------- LLC FHA gain curves
import numpy as np
axg = fig.add_axes([28/420, 52/297, 175/420, 52/297])
Lr, Cr, Lm, n = 10.5e-6, 470e-9, 70e-6, 3.5
fr = 1 / (2 * np.pi * np.sqrt(Lr * Cr)); lam = Lr / Lm; Z0 = np.sqrt(Lr / Cr)
fn = np.linspace(0.45, 3.2, 600)
for Vo, Io, c in ((58.8, 6, '#adb5bd'), (58.8, 20, '#74c0fc'), (51.8, 60, '#1c7ed6'), (35, 60, '#d9480f')):
    Rl = Vo / Io; Rac = 8 * n * n * Rl / np.pi ** 2; Q = Z0 / Rac
    M = 1 / np.sqrt((1 + lam - lam / fn ** 2) ** 2 + (Q * (fn - 1 / fn)) ** 2)
    axg.plot(fn * fr / 1e3, M, color=c, lw=1.3, label=f'{Vo:.0f} V / {Io} A  (Q={Q:.2f})')
axg.axvline(fr / 1e3, color='#2b8a3e', lw=0.8, ls='--'); axg.text(fr / 1e3 + 2, 1.42, f'f_r = {fr/1e3:.1f} kHz', fontsize=6, color='#2b8a3e')
axg.axhline(1.0, color='#495057', lw=0.6, ls=':')
axg.fill_between([fr / 1e3 * 0.93, fr / 1e3 * 1.08], 0, 1.6, color='#d3f9d8', alpha=0.6, lw=0)
axg.text(fr / 1e3 * 1.1, 0.25, 'operating window with\nbus-voltage tracking', fontsize=5.6, color='#2b8a3e')
axg.set_xlim(35, 230); axg.set_ylim(0, 1.6)
axg.set_xlabel('switching frequency  [kHz]', fontsize=6.5); axg.set_ylabel('LLC gain  M = 2n·Vout / Vbus', fontsize=6.5)
axg.tick_params(labelsize=6); axg.grid(alpha=0.25)
axg.legend(fontsize=5.6, loc='upper right', frameon=False)
ax.text(14, 112, f'LLC GAIN (FHA): Lr 10.5 µH · Cr 470 nF · Lm 70 µH · n = 14:4  →  Z0 = {Z0:.2f} Ω', fontsize=7.0, weight='bold', color=fg)

# ---------------- loss budget
axl = fig.add_axes([248/420, 52/297, 150/420, 64/297])
items = [('SR MOSFETs (24×)', 27), ('T1‖T2 copper + core', 29), ('Lr + Cr', 10), ('Primary MOSFETs (ZVS)', 12), ('Output filter, shunt, SSR, F2', 14),
         ('Input fuse, K1/K2, EMI choke', 6), ('Cables, pins, busbars', 6), ('Aux: fans, relays, MCUs, PLC', 16)]
names = [a for a, b in items][::-1]; vals = [b for a, b in items][::-1]
axl.barh(names, vals, color=['#868e96', '#adb5bd', '#ced4da', '#1c7ed6', '#d9480f', '#f08c00', '#fab005', '#5f3dc4'][::-1])
for i, v in enumerate(vals):
    axl.text(v + 0.6, i, f'{v} W', va='center', fontsize=6)
axl.set_xlim(0, 36); axl.tick_params(labelsize=6); axl.set_xlabel('loss at 3.3 kW out  [W]', fontsize=6.5)
axl.spines['top'].set_visible(False); axl.spines['right'].set_visible(False)
tot = sum(vals)
ax.text(222, 131, f'LOSS BUDGET @ 3.3 kW, 55 V / 60 A:  total ≈ {tot} W  →  η_system ≈ {3300/(3300+tot)*100:.1f} %  (LLC stage alone ≈ 97.5 %)', fontsize=7.0, weight='bold', color=fg)
ax.text(222, 125.5, 'Heatsink: Rth(s-a) ≤ 0.35 K/W with 2× 40 mm fans (2 × 9 CFM) → ΔT ≈ 30 K above 45 °C ambient for ~80 W into the sink.', fontsize=5.8, color=fg)

save(fig, OUT + 'E-005_controllers_pinmap')
print('ok')
