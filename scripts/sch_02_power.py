import sys
sys.path.insert(0, '/home/claude/scripts')
from sheets import *
import schemdraw, schemdraw.elements as elm
from matplotlib.patches import Rectangle

OUT = '/home/claude/project/circuits/'
fig, ax, fg, bg = sheet('HV POWER PATH & ISOLATED LLC POWER STAGE', 2, 7, 'LEV-ADP-E-002')
ax2 = fig.add_axes([0.035, 0.30, 0.93, 0.62])
d = schemdraw.Drawing(canvas=ax2)
d.config(fontsize=7.5, lw=1.1, unit=3)
HV = '#c92a2a'; LV = '#1864ab'

def L(p0, p1, color='black', lw=1.1):
    d.add(elm.Line().at(p0).to(p1).color(color).linewidth(lw))
def dot(p):
    d.add(elm.Dot().at(p))
def txt(p, s, **kw):
    d.add(elm.Label().at(p).label(s, **kw))

YT, YB, YPE = 24, 0, -6
# ---------------- J1 CCS2 inlet
for y, n in ((YT, 'DC+'), (YB, 'DC−'), (YPE, 'PE')):
    d.add(elm.Dot(open=True).at((0, y)))
    txt((-1.6, y), n, fontsize=7.5)
# ---------------- input fuse & precharge
d.add(elm.Fuse().at((0, YT)).to((4.5, YT)).label('F1\n20 A 1000 VDC\n828 series 10×38', loc='top', fontsize=6.3).color(HV))
L((4.5, YT), (6, YT), HV); dot((6, YT))
L((6, YT), (6, 29), HV)
d.add(elm.Switch().at((6, 29)).to((9.5, 29)).label('K3  precharge\nOmron G9KJ', loc='top', fontsize=6.3))
d.add(elm.Resistor().at((9.5, 29)).to((13, 29)).label('Rpre 100 Ω\n35 W TO-220', loc='top', fontsize=6.3))
L((13, 29), (13, YT), HV); dot((13, YT))
L((6, YT), (7.6, YT), HV)
d.add(elm.Switch().at((7.6, YT)).to((10.9, YT)).label('K1  FTR-E1\n30 A 450 VDC', loc='bottom', fontsize=6.3))
L((10.9, YT), (13, YT), HV)
L((0, YB), (7.6, YB), HV)
d.add(elm.Switch().at((7.6, YB)).to((10.9, YB)).label('K2  FTR-E1\n30 A 450 VDC', loc='bottom', fontsize=6.3))
L((10.9, YB), (13, YB), HV); dot((13, YB))
# VIN sense (inlet side)
dot((3, YB))
d.add(elm.Resistor().at((5.2, YT)).to((5.2, 15)).label('R1 4×1 MΩ', loc='bottom', fontsize=6))
dot((5.2, YT))
d.add(elm.Resistor().at((5.2, 15)).to((5.2, 9)).label('R2 2 kΩ', loc='bottom', fontsize=6))
L((5.2, 9), (5.2, 6)); L((5.2, 6), (3, 6)); L((3, 6), (3, YB))
dot((5.2, 15)); L((5.2, 15), (2.0, 15))
txt((1.1, 16.4), 'VIN → U1\nAMC3330', fontsize=6, color='#5f3dc4')
# ---------------- EMI filter
d.add(elm.Capacitor().at((14.5, YT)).to((14.5, YB)).label('CX1\n0.47 µF\nX2 630 V', loc='bottom', fontsize=6))
dot((14.5, YT)); dot((14.5, YB))
L((13, YT), (16, YT), HV); L((13, YB), (16, YB), HV)
d.add(elm.Inductor2(loops=3).at((16, YT)).to((20, YT)).label('L1a', loc='top', fontsize=6.5).color(HV))
d.add(elm.Inductor2(loops=3).at((16, YB)).to((20, YB)).label('L1b', loc='bottom', fontsize=6.5).color(HV))
ax_rect = ((15.6, -1.3), 4.8, 26.6)
d.add(elm.Dot(radius=0.12).at((16.4, YT + 0.6))); d.add(elm.Dot(radius=0.12).at((16.4, YB + 0.6)))
txt((18, 12), 'L1\nCM choke\n2 × 1 mH\n20 A\nnano-\ncrystalline', fontsize=6, color='#495057')
L((20, YT), (23, YT), HV); L((20, YB), (23, YB), HV)
d.add(elm.Capacitor().at((21.3, YT)).to((21.3, YB)).label('CX2\n0.47 µF', loc='bottom', fontsize=6))
dot((21.3, YT)); dot((21.3, YB))
# Y caps to chassis
dot((22.6, YT)); d.add(elm.Capacitor().at((22.6, YT)).to((22.6, 27.5)).label('CY1 2.2 nF Y2', loc='bottom', fontsize=5.6))
d.add(elm.GroundChassis().at((22.6, 27.5)).up())
dot((22.6, YB)); d.add(elm.Capacitor().at((22.6, YB)).to((22.6, -3.0)).label('CY2', loc='bottom', fontsize=5.6))
d.add(elm.GroundChassis().at((22.6, -3.0)))
# ---------------- DC link
L((23, YT), (35, YT), HV); L((23, YB), (35, YB), HV)
for x, n in ((23.6, 'C1'), (25.3, 'C2')):
    dot((x, YT)); dot((x, YB))
    d.add(elm.Capacitor().at((x, YT)).to((x, YB)).label(n + '\n15µ', loc='bottom', fontsize=5.6))
dot((27.2, YT)); dot((27.2, YB))
d.add(elm.Resistor().at((27.2, YT)).to((27.2, YB)).label('Rbl\n1.4M', loc='bottom', fontsize=5.6))
# active DC-link discharge: Rdis + Q9, gate from photovoltaic driver U9 (no isolated supply needed)
XD = 29.6
dot((XD, YT)); dot((XD, YB))
d.add(elm.Resistor().at((XD, YT)).to((XD, 17.0)).label('Rdis', loc='bottom', fontsize=5.4))
L((XD, 17.0), (XD, 14.0))
q9 = d.add(elm.NFet().right().anchor('drain').at((XD, 14.0)).reverse())
L(q9.source, (XD, YB))
L(q9.gate, (q9.gate[0] - 0.3, q9.gate[1]), '#5f3dc4')
txt((q9.gate[0] - 0.1, q9.gate[1] + 1.0), 'DIS', fontsize=5.0, color='#5f3dc4')
txt((XD + 0.75, q9.gate[1] - 1.6), 'Q9', fontsize=5.6)
# VDC sense
dot((31.2, YT)); d.add(elm.Resistor().at((31.2, YT)).to((31.2, 15)).label('R3 4M', loc='bottom', fontsize=5.6))
d.add(elm.Resistor().at((31.2, 15)).to((31.2, 9)).label('R4 2k', loc='bottom', fontsize=5.6))
L((31.2, 9), (31.2, YB)); dot((31.2, YB))
dot((31.2, 15)); L((31.2, 15), (32.6, 15)); txt((32.4, 16.4), 'VDC→U2', fontsize=5.6, color='#5f3dc4')
# ---------------- half-bridge
X_HB = 35
L((X_HB, YT), (X_HB, 21)); dot((X_HB, YT))
q1 = d.add(elm.NFet().right().anchor('drain').at((X_HB, 21)).reverse().label('Q1', loc='right', fontsize=7))
L(q1.source, (X_HB, 12))
dot((X_HB, 12))
q2 = d.add(elm.NFet().right().anchor('drain').at((X_HB, 7.5)).reverse().label('Q2', loc='right', fontsize=7))
L((X_HB, 12), (X_HB, 7.5)); L(q2.source, (X_HB, YB)); dot((X_HB, YB))
txt((q1.gate[0] - 1.6, q1.gate[1]), 'HO', fontsize=6.5, color='#5f3dc4'); L(q1.gate, (q1.gate[0] - 0.9, q1.gate[1]), '#5f3dc4')
txt((q2.gate[0] - 1.6, q2.gate[1]), 'LO', fontsize=6.5, color='#5f3dc4'); L(q2.gate, (q2.gate[0] - 0.9, q2.gate[1]), '#5f3dc4')
txt((38.6, 19.6), 'IPW60R018CFD7\n600 V 18 mΩ', fontsize=5.6)
txt((38.6, 5.6), 'IPW60R018CFD7', fontsize=5.6)
txt((35.8, 12.9), 'SW', fontsize=6, color='#495057')
# ---------------- resonant tank
d.add(elm.Capacitor().at((X_HB, 12)).to((38.2, 12)).label('Cr 470 nF\n(2×235 nF split)', loc='bottom', fontsize=5.8))
d.add(elm.Inductor2(loops=3).at((38.2, 12)).to((41.2, 12)).label('Lr 10.5 µH', loc='top', fontsize=5.8))
L((41.2, 12), (42, 12))
T = d.add(elm.Transformer(t1=9, t2=5, core=True).right().anchor('p1').at((42, 12)).label('T1 ‖ T2  PQ35/28\nNp:Ns = 14:4', loc='bottom', fontsize=6))
L(T.p2, (T.p2[0], YB)); dot((T.p2[0], YB))
L((X_HB, YB), (T.p2[0], YB), HV)
# isolation barrier
iso_x = T.p1[0] + 0.5
d.add(elm.Line().at((iso_x, -8.5)).to((iso_x, 31)).linestyle('--').color('#2b8a3e').linewidth(1.4))
txt((iso_x, 32.2), 'REINFORCED ISOLATION 4 kVrms', fontsize=6.4, color='#2b8a3e')
txt((iso_x - 4.5, -8.0), 'PRIMARY  (CCS side, 200–420 V)', fontsize=6, color=HV)
txt((iso_x + 4.8, -8.0), 'SECONDARY (LEV side, 30–60 V)', fontsize=6, color=LV)
# ---------------- synchronous rectifier
YO = 24
XA, XB = 48, 52.5
for X, nm_t, nm_b in ((XA, 'Q3', 'Q5'), (XB, 'Q4', 'Q6')):
    L((X, YO), (X, 21)); dot((X, YO))
    qa = d.add(elm.NFet().right().anchor('drain').at((X, 21)).reverse().label(nm_t, loc='right', fontsize=6.5))
    L(qa.source, (X, 12)) if X == XA else L(qa.source, (X, 9.6))
    qb = d.add(elm.NFet().right().anchor('drain').at((X, 7.0)).reverse().label(nm_b, loc='right', fontsize=6.5))
    L((X, 12) if X == XA else (X, 9.6), (X, 7.0)); L(qb.source, (X, YB)); dot((X, YB))
    for q in (qa, qb):
        L(q.gate, (q.gate[0] - 0.7, q.gate[1]), '#5f3dc4')
dot((XA, 12)); dot((XB, 9.6))
L(T.s1, (46.5, T.s1[1])); L((46.5, T.s1[1]), (46.5, 12)); L((46.5, 12), (XA, 12))
L(T.s2, (T.s2[0] + 1.0, T.s2[1])); L((T.s2[0] + 1.0, T.s2[1]), (T.s2[0] + 1.0, 9.6)); L((T.s2[0] + 1.0, 9.6), (XB, 9.6))
txt((50.3, 27.2), 'Q3–Q6: each 6 × BSC037N08NS5 in parallel\n(80 V, 3.7 mΩ, SuperSO8) — 24 pcs', fontsize=5.8)
txt((50.3, -3.2), 'SR gates ← 2× 2EDF7275F (MCU2)', fontsize=5.8, color='#5f3dc4')
L((XA, YO), (XB, YO), LV)
L((XB, YO), (57, YO), LV)
L((T.s2[0] + 1.0, YB), (XA, YB), LV); L((XA, YB), (57, YB), LV)
txt((T.s2[0] + 0.0, YB - 1.0), '', fontsize=5)
# ---------------- output filter & sense
for x, n in ((55.2, 'C30–37\n8×680µF\n63 V'),):
    dot((x, YO)); dot((x, YB))
    d.add(elm.Capacitor(polar=True).at((x, YO)).to((x, YB)).label(n, loc='bottom', fontsize=6))
d.add(elm.Inductor2(loops=2).at((57, YO)).to((60, YO)).label('L2 1 µH 70 A', loc='top', fontsize=6).color(LV))
d.add(elm.Resistor().at((57, YB)).to((60, YB)).label('RS 100 µΩ\nshunt', loc='bottom', fontsize=6).color(LV))
txt((58.5, 3.3), 'Kelvin → U3\nAMC3302 (IOUT)', fontsize=5.6, color='#5f3dc4')
dot((61.2, YO)); dot((61.2, YB))
L((60, YO), (63, YO), LV); L((60, YB), (79, YB), LV)
d.add(elm.Capacitor().at((61.2, YO)).to((61.2, YB)).label('C38–49\n12×10µF\nMLCC', loc='bottom', fontsize=5.8))
# VOUT sense
dot((63.6, YO)); d.add(elm.Resistor().at((63.6, YO)).to((63.6, 15)).label('R5 200k', loc='bottom', fontsize=5.6))
d.add(elm.Resistor().at((63.6, 15)).to((63.6, 9)).label('R6 3.3k', loc='bottom', fontsize=5.6))
L((63.6, 9), (63.6, YB)); dot((63.6, YB)); dot((63.6, 15)); L((63.6, 15), (65.0, 15)); txt((65.8, 16.3), 'VOUT', fontsize=5.8, color='#5f3dc4')
# ---------------- SSR back-to-back
L((63, YO), (64, YO), LV)
txt((67.0, 27.2), 'back-to-back 4× IPT015N10N5\n(TOLL) + 2ED4820-EM driver', fontsize=5.6)
L((64, YO), (69.5, YO), LV)
d.add(elm.Switch().at((65.3, YO)).to((68.5, YO)).label('Q7/Q8 SSR', loc='bottom', fontsize=6))
# fuse F2
L((69.5, YO), (70.5, YO), LV)
d.add(elm.Fuse().at((70.5, YO)).to((74, YO)).label('F2 80 A\n≥125 VDC', loc='top', fontsize=6).color(LV))
L((74, YO), (79, YO), LV)
# IMD (insulation monitor)
dot((76, YO)); dot((76, YB))
d.add(elm.Resistor().at((76, YO)).to((76, 16)).label('1 MΩ', loc='bottom', fontsize=5.6))
d.add(elm.Switch().at((76, 16)).to((76, 13)).label('PhotoMOS', loc='bottom', fontsize=5.4))
L((76, 13), (77.4, 13)); d.add(elm.GroundChassis().at((77.4, 13)).right())
d.add(elm.Resistor().at((76, YB)).to((76, 8)).label('1 MΩ', loc='top', fontsize=5.6))
d.add(elm.Switch().at((76, 8)).to((76, 11)).label('', loc='bottom'))
L((76, 11), (76, 13))
txt((73.2, 12.6), 'IMD', fontsize=6.2, color='#5f3dc4')
# J2 Type 6
for y, n in ((YO, 'DC+'), (YB, 'DC−'), (YPE, 'PE')):
    d.add(elm.Dot(open=True).at((79, y)))
    txt((80.6, y), n, fontsize=7.5)
# PE through-connection
L((0, YPE), (79, YPE), '#2b8a3e', 1.4)
d.add(elm.GroundChassis().at((39, YPE)))
txt((20, YPE - 1.2), 'PE (CCS2 inlet PE ⇄ chassis ⇄ Type 6 PE)  6 mm² green-yellow', fontsize=6, color='#2b8a3e')
d.draw(show=False)
bb = d.get_bbox()
ax2.set_xlim(bb.xmin - 2.5, bb.xmax + 1.5); ax2.set_ylim(bb.ymin - 1.0, bb.ymax + 1.0); ax2.set_aspect('equal'); ax2.axis('off')
# connector boxes & region labels on ax2
from matplotlib.patches import Rectangle as R
ax2.add_patch(R((-2.9, -7.3), 2.2, 33.2, fill=False, ec='black', lw=1.1))
ax2.text(-1.8, 27.0, 'J1\nCCS2\nINLET', ha='center', fontsize=6.6, weight='bold')
ax2.add_patch(R((79.7, -7.3), 2.2, 33.2, fill=False, ec='black', lw=1.1))
ax2.text(80.8, 27.0, 'J2\nTYPE 6\nHEAD', ha='center', fontsize=6.6, weight='bold')
ax2.add_patch(R((15.6, -1.4), 4.8, 26.8, fill=False, ec='#495057', lw=0.8, ls='--'))
for x, t in ((6.5, 'INPUT PROTECTION\n& PRECHARGE'), (18.5, 'EMI FILTER'), (27, 'DC-LINK'), (35.5, 'LLC HALF-BRIDGE'), (40, ''), (50.2, 'SYNCHRONOUS RECTIFIER'), (59, 'OUTPUT FILTER\n& SENSE'), (71.5, 'SSR · FUSE · IMD')):
    if t:
        ax2.text(x, 35.3, t, ha='center', fontsize=6.8, weight='bold', color='#343a40')

# ---------------- notes & table (main ax)
notes = [
    'OPERATION: K1/K2 open during CableCheck (charger isolation test). At PreCharge the charger ramps to EVTargetVoltage with ≤2 A; K3 closes first → C1/C2 charge',
    'through Rpre (τ = 3 ms); K1/K2 close when |VIN − VDC| < 10 V, then K3 opens. LLC soft-start ramps VOUT to battery voltage ±1 V before the SSR closes.',
    'Bus target = 7 × VOUT (LLC at resonance, fr ≈ 72 kHz, ZVS). Iout ≤ 60 A, Pout ≤ 3.3 kW. Output OVP 61 V hardware comparator; OCP 75 A (shunt) < 2 µs → gate kill.',
    'Weld check per pole at stop: ① K1 open/K2 closed, Q9 discharges C1/C2 (τ ≈ 40 ms) — VDC must fall while VIN holds; ② K2 open/K3 closed — VDC must not follow VIN.',
    'Q9/Rdis then hold VDC < 20 V before unlock (passive Rbl ‖ R3 as back-up, τ ≈ 31 s). Q9 on-time capped at 1 s per session. SSR stuck-on check: VOUT vs pack voltage.',
    'Y-capacitance kept ≤ 2×2.2 nF on CCS side so the charger IMD (IEC 61851-23) sees correct insulation. IMD on output: alternate PhotoMOS legs, R_iso ≥ 100 Ω/V.',
]
ax.text(14, 84, 'NOTES', fontsize=7.5, weight='bold', color=fg)
for i, t in enumerate(notes):
    ax.text(14, 79 - i * 4.4, t, fontsize=6.0, color=fg)
rows = [('F1', '20 A / 1000 VDC 10×38', 'Littelfuse 828 series'), ('K1, K2', '30 A / 450 VDC SPST-NO, 12 V coil', 'FCL FTR-E1 series'), ('K3 + Rpre', 'precharge relay + 100 Ω 35 W', 'Omron G9KJ + TO-220 thick-film'),
        ('L1', 'CM choke 2×1 mH 20 A', 'nanocrystalline toroid'), ('C1, C2', '15 µF 600 VDC film', 'TDK B3277x / KEMET C4AQ'), ('Q1, Q2', '600 V 18 mΩ CoolMOS CFD7', 'Infineon IPW60R018CFD7'),
        ('Lr / Cr', '10.5 µH / 470 nF (split)', 'PQ35 half core / MKP 1 kV'), ('T1‖T2', 'PQ35/28, 14:4, 4 kV', 'DMR95/N97 ferrite, Litz'), ('Q3–Q6', '24× 80 V 3.7 mΩ', 'Infineon BSC037N08NS5'),
        ('Q7, Q8', '4× 100 V 1.5 mΩ TOLL', 'Infineon IPT015N10N5 + 2ED4820-EM'), ('RS', '100 µΩ shunt', 'Isabellenhütte BVR class'), ('F2', '80 A ≥125 VDC', 'Eaton Bussmann ELV-class'),
        ('Q9 + Rdis', 'active discharge 600 V / 1.32 kΩ', 'IPD60R1K0CE + 4× CRCW2512-HP'), ('U9', 'photovoltaic MOSFET driver', 'Vishay VOM1271')]
x0, y0 = 14, 50
ax.text(x0, y0 + 2, 'MAIN POWER COMPONENTS', fontsize=7.5, weight='bold', color=fg)
for i, (a, b, c) in enumerate(rows):
    col = i // 7; r = i % 7
    xx = x0 + col * 108; yy = y0 - 4 - r * 4.8
    ax.text(xx, yy, a, fontsize=6.0, weight='bold', color=fg)
    ax.text(xx + 16, yy, b, fontsize=6.0, color=fg)
    ax.text(xx + 58, yy, c, fontsize=6.0, color='#495057')
save(fig, OUT + 'E-002_power_path_LLC')
print('ok')
