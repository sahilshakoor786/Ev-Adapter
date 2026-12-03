import sys
sys.path.insert(0, '/home/claude/scripts')
from sheets import *
OUT = '/home/claude/project/circuits/'
fig, ax, fg, bg = sheet('AUXILIARY POWER TREE, WAKE LOGIC & POWER BUDGET', 6, 7, 'LEV-ADP-E-006')
A = '#495057'; HV = '#d9480f'; LV = '#1864ab'; P = '#5f3dc4'; G = '#2b8a3e'

def b(x, y, w, h, t, fc='#fff', ec=A, fs=6.0):
    box(ax, x, y, w, h, t, fc=fc, ec=ec, fs=fs, tc='#212529')
# sources
b(16, 236, 46, 30, 'USB-C 5 V / 3 A\n(G07)\nservice charging + DFU', '#e7f5ff', LV)
b(16, 196, 46, 30, 'OUTPUT BUS 30–60 V\n(only while charging)\nfrom LLC secondary', '#e7f5ff', LV)
b(16, 140, 46, 44, 'AUX BATTERY  (G04)\n2S1P Li-ion 21700\nSamsung INR21700-50E ×2\n7.2 V nom (6.0–8.4 V)\n5.0 Ah · 36 Wh', '#fff9db')
# chargers
b(78, 196, 40, 30, 'U60  LM5164\n100 V sync buck\n30–60 V → 5.1 V, 1 A', '#f8f9fa')
b(130, 216, 40, 30, 'U61  TPS2116\npower mux\n(USB ‖ bus-buck)', '#f8f9fa')
b(130, 168, 40, 36, 'U62  BQ25887\n2-cell boost charger\ncell balancing\n1.5 A charge, I²C', '#f8f9fa')
b(78, 140, 40, 30, 'U63  S-8252\n2S protection\n+ dual N-MOSFET\n+ 3 A PTC', '#f8f9fa')
for p0, p1, c in (((62, 251), (130, 236), LV), ((62, 211), (78, 211), LV), ((118, 211), (130, 226), LV), ((150, 216), (150, 204), A), ((130, 180), (118, 160), A), ((62, 160), (78, 160), A)):
    poly(ax, [p0, p1], color=c, lw=1.4, arrow_end=True, ms=8)
# VSYS
b(78, 98, 92, 22, 'VSYS 6.0–8.4 V  ·  U64 TPS22918 load switch (power latch)', '#fff4e6', HV)
poly(ax, [(98, 140), (98, 120)], color=A, lw=1.6, arrow_end=True)
# wake logic
b(16, 92, 50, 34, 'WAKE OR-logic (diode OR + RC)\n• START button (PA15)\n• USB VBUS present\n• CCS2 PP change (plug in)\n• Type 6 latch S3 closed\n+ MCU1 PWR_HOLD', '#f3f0ff', P)
poly(ax, [(66, 109), (78, 109)], color=P, lw=1.2, arrow_end=True)
# rails
rails = [
    (190, 238, 'U65  LM5157 boost\n→ +12 V / 2 A', '+12 V: K1/K2 (0.9 W ea.), K3 coil, lock motor (≤1 A pk), head solenoid (2 W → 0.5 W hold),\nfans 2 × 1 W, CP source (Type 6), gate-drive iso-supplies (SN6505B)'),
    (190, 204, 'U66  LMR38020 buck\n→ +5 V / 1.5 A', '+5 V: PP pull-ups (CCS2 & Type 6), WS2812B ring (8 LEDs), OLED, UCC12050 → iso 5 V (CAN bus side)'),
    (190, 170, 'U67  TLV757P LDO\n5 V → +3.3 V / 1 A', '+3.3 V: MCU1, QCA7005 (I/O + internal 1.2 V SMPS), ISO1042 VCC1, PT1000/NTC refs (+3V3_A via ferrite)'),
    (190, 136, 'LLC board local\n12 V → 3.3 V (MCU2)', 'MCU2, AMC3330/AMC3302 (integrated iso-DC/DC), TCAN1044, comparator refs'),
    (190, 102, 'U68/U69  SN6505B\n+ iso transformers', 'Isolated +15 V for 2EDS8265H (primary HS/LS) · isolated +12 V for 2× 2EDF7275F (SR)'),
]
for x, y, t, desc in rails:
    b(x, y, 44, 26, t, '#f8f9fa')
    ax.text(x + 48, y + 13, desc, fontsize=5.9, va='center', color=fg)
poly(ax, [(170, 109), (180, 109), (180, 251), (190, 251)], color=HV, lw=1.6, arrow_end=True)
for y in (217, 183, 149, 115):
    poly(ax, [(180, y), (190, y)], color=HV, lw=1.4, arrow_end=True)
ax.text(172, 113, 'VSYS', fontsize=6, color=HV)
# power budget table
rows = [('Sleep (unplugged)', '< 60 µA', 'RTC + wake logic only — pack lasts > 1 year'),
        ('Idle / handshake (SLAC → CableCheck)', '≈ 3.8 W', 'MCU1 0.35, QCA7005 0.55, CP/PP 0.2, OLED+ring 0.5, K-coils 0, lock 0.2 avg, solenoid hold 0.5, 12 V/5 V conv. losses 0.9, CAN 0.2, misc 0.4'),
        ('Charging (3.3 kW)', '≈ 16 W', '+ K1/K2 economised 0.9, fans 2.0, gate drivers 1.5, MCU2 + sense 0.6, LEDs, conversion → supplied from OUTPUT BUS via LM5164; battery recharged'),
        ('Worst-case pack drain per session', '≈ 0.6 Wh', '≈ 10 min handshake/authorisation on battery; 36 Wh pack ⇒ > 50 sessions without USB-C top-up')]
x0, y0 = 16, 80
ax.text(x0, y0, 'POWER BUDGET', fontsize=7.4, weight='bold', color=fg)
for i, (a, bb, c) in enumerate(rows):
    yy = y0 - 6 - i * 6.0
    if i % 2 == 0:
        ax.add_patch(Rectangle((x0 - 1, yy - 2.6), 392, 6.0, fc='#f1f3f5', ec='none', zorder=0))
    ax.text(x0, yy, a, fontsize=6.0, weight='bold', color=fg)
    ax.text(x0 + 72, yy, bb, fontsize=6.0, color=P, weight='bold')
    ax.text(x0 + 92, yy, c, fontsize=5.8, color=fg)
ax.text(16, 46, 'WHY A BATTERY: the CCS charger supplies NO power until PreCharge completes; SLAC, TLS-free DIN session, inlet lock, CableCheck and K3/K1/K2 coils all need energy first.', fontsize=6.0, color=fg)
ax.text(16, 41, 'Equivalent commercial CCS→CHAdeMO adapters also carry an internal Li-ion cell for exactly this reason. The pack is recharged from the output bus during every session.', fontsize=6.0, color=fg)
save(fig, OUT + 'E-006_aux_power_tree')
print('ok')
