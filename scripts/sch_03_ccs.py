import sys
sys.path.insert(0, '/home/claude/scripts')
from sheets import *
OUT = '/home/claude/project/circuits/'
fig, ax, fg, bg = sheet('CCS2 EV-SIDE INTERFACE CIRCUITS', 3, 7, 'LEV-ADP-E-003')
P = '#5f3dc4'

def mk(d, elm):
    def L(a, b, c='black'):
        d.add(elm.Line().at(a).to(b).color(c))
    def dot(p):
        d.add(elm.Dot().at(p))
    def lab(p, t, fs=6, c='black'):
        d.add(elm.Label().at(p).label(t, fontsize=fs, color=c))
    return L, dot, lab

# ------------------------------------------------------------- panel 1: CP + PLC coupling
def cp(d, elm, ax2):
    L, dot, lab = mk(d, elm)
    d.add(elm.Dot(open=True).at((0, 10))); lab((-1.5, 10), 'CP\n(J1)', 7)
    d.add(elm.Dot(open=True).at((0, 0))); lab((-1.5, 0), 'PE', 7)
    L((0, 0), (17, 0))
    L((0, 10), (2, 10)); dot((2, 10))
    d.add(elm.Zener().at((2, 10)).to((2, 0)).label('D10\nSMBJ15CA', loc='bottom', fontsize=5.8))
    d.add(elm.Resistor().at((2, 10)).to((5.5, 10)).label('R10 22 Ω', loc='top', fontsize=5.8))
    dot((5.5, 10))
    d.add(elm.Diode().at((5.5, 10)).to((9, 10)).label('D11 ES1D', loc='top', fontsize=5.8))
    dot((9, 10))
    d.add(elm.Resistor().at((9, 10)).to((9, 0)).label('R11 2.74 kΩ\n(state B)', loc='bottom', fontsize=5.8))
    L((9, 10), (13, 10))
    d.add(elm.Resistor().at((13, 10)).to((13, 5)).label('R12\n1.3 kΩ', loc='bottom', fontsize=5.8))
    q = d.add(elm.NFet().right().anchor('drain').at((13, 5)).reverse())
    lab((14.4, 4.0), 'Q11\n2N7002\n(S2)', 5.8)
    L(q.source, (13, 0)); dot((13, 0)); dot((9, 0)); dot((2, 0))
    L(q.gate, (q.gate[0] - 1.0, q.gate[1]), P); lab((q.gate[0] - 1.6, q.gate[1] - 1.0), 'STATE_C', 5.6, P)
    # CP sense
    L((5.5, 10), (5.5, 13)); d.add(elm.Resistor().at((5.5, 13)).to((10, 13)).label('R13 100k', loc='top', fontsize=5.8))
    dot((10, 13)); d.add(elm.Resistor().at((10, 13)).to((10, 17)).label('R14 33k\nto +1V65 ref', loc='bottom', fontsize=5.8))
    L((10, 13), (12, 13)); lab((15.2, 13.2), 'CP_SENSE → ADC1_IN2\n+ TLV1805 → TIM2_CH1\n(±12 V, 1 kHz duty)', 5.8, P)
    # PLC coupling
    L((2, 10), (2, 18.5))
    d.add(elm.Capacitor().at((2, 18.5)).to((2, 21.5)).label('C20 1 nF\n1 kV C0G', loc='bottom', fontsize=5.8))
    d.add(elm.Resistor().at((2, 21.5)).to((5.5, 21.5)).label('R20 150 Ω', loc='top', fontsize=5.8))
    t = d.add(elm.Transformer(t1=4, t2=4).right().anchor('p1').at((7, 21.5)))
    lab((7.5, 23.6), 'T20 CL4532A-201', 5.8)
    L((5.5, 21.5), t.p1)
    L(t.p2, (t.p2[0] - 0.8, t.p2[1])); L((t.p2[0] - 0.8, t.p2[1]), (t.p2[0] - 0.8, 17.5)); d.add(elm.Ground().at((t.p2[0] - 0.8, 17.5)))
    L(t.s1, (t.s1[0] + 1.5, t.s1[1])); L(t.s2, (t.s2[0] + 1.5, t.s2[1]))
    lab((t.s1[0] + 6.2, (t.s1[1] + t.s2[1]) / 2), 'band-pass 1.8 µH /\n1.5 nF / 220 pF + BAV99\n→ QCA7005 TX± / RX±', 5.8, P)

# ------------------------------------------------------------- panel 2: QCA7005 + MCU1
def qca(d, elm, ax2):
    L, dot, lab = mk(d, elm)
    names_q = ['SPI_CLK', 'SPI_DI', 'SPI_DO', 'SPI_CS_L', 'INT', 'RESET_L']
    names_m = ['PA5 SCK', 'PA7 MOSI', 'PA6 MISO', 'PA4 CS', 'PB0 INT', 'PB1 RST']
    q = ic_box(d, elm, 0, 0, 12, 16, left=['TXOUT_P', 'TXOUT_N', 'RXIN_P', 'RXIN_N', 'XTAL_IN', 'XTAL_OUT', 'VDD 3V3', 'GND'], right=names_q, title='U20\nQCA7005\nHomePlug\nGreen PHY', pitch=1.6)
    m = ic_box(d, elm, 24, -6, 19, 28, left=names_m + ['PA11 FDCAN1_RX', 'PA12 FDCAN1_TX', 'PB12 FDCAN2_RX', 'PB13 FDCAN2_TX', 'PB6 I2C1_SCL', 'PB7 I2C1_SDA'],
               right=['PB4 STATE_C', 'PA2 CP_SENSE', 'PA0 TIM2 CP_PWM', 'PA3 PP_ADC', 'PC0 PT1000_1', 'PC1 PT1000_2', 'PB8 LOCK_IN1', 'PB9 LOCK_IN2', 'PC9 LOCK_FB',
                      'PC6 K1', 'PC7 K2', 'PC8 K3', 'PA8 WS2812'], title='U10  MCU1\nSTM32G474RET6\nM4F 170 MHz', pitch=1.6, tfs=6.6)
    for i, (a, b) in enumerate(zip(names_q, names_m)):
        pa = q[a]; pb = m[b]
        mid = 21.5 - i * 0.55
        L(pa, (mid, pa[1])); L((mid, pa[1]), (mid, pb[1])); L((mid, pb[1]), pb)
    for nm in ['TXOUT_P', 'TXOUT_N', 'RXIN_P', 'RXIN_N']:
        L(q[nm], (q[nm][0] - 1.5, q[nm][1]))
    lab((q['TXOUT_P'][0] - 4.2, (q['TXOUT_P'][1] + q['RXIN_N'][1]) / 2), 'to T20\ncoupler\n(panel ①)', 5.6, P)
    L(q['XTAL_IN'], (q['XTAL_IN'][0] - 1.4, q['XTAL_IN'][1])); L(q['XTAL_OUT'], (q['XTAL_OUT'][0] - 1.4, q['XTAL_OUT'][1]))
    d.add(elm.Crystal().at((q['XTAL_IN'][0] - 1.4, q['XTAL_IN'][1])).to((q['XTAL_OUT'][0] - 1.4, q['XTAL_OUT'][1])).label('Y20\n25 MHz', loc='bottom', fontsize=5.6))
    lab((4.5, -2.4), 'U21 W25Q16 SPI flash (QCA firmware + PIB/NMK)', 5.6)
    lab((33.5, -8.6), 'SWD (Tag-Connect) · USB-C DFU · 8 MHz HSE', 5.6)
    for nm in ['PA11 FDCAN1_RX', 'PA12 FDCAN1_TX']:
        L(m[nm], (m[nm][0] - 1.5, m[nm][1]))
    lab((m['PA11 FDCAN1_RX'][0] - 3.6, m['PA11 FDCAN1_RX'][1] - 0.8), 'ISO1042 →\nType 6 CAN', 5.6, P)
    for nm in ['PB12 FDCAN2_RX', 'PB13 FDCAN2_TX']:
        L(m[nm], (m[nm][0] - 1.5, m[nm][1]))
    lab((m['PB12 FDCAN2_RX'][0] - 3.6, m['PB12 FDCAN2_RX'][1] - 0.8), 'TCAN1044 →\nMCU2 link', 5.6, P)

# ------------------------------------------------------------- panel 3: PP + PT1000
def pp(d, elm, ax2):
    L, dot, lab = mk(d, elm)
    d.add(elm.Vdd().at((3, 14)).label('+5 V', fontsize=6.5))
    d.add(elm.Resistor().at((3, 14)).to((3, 9)).label('R30 330 Ω', loc='bottom', fontsize=5.8))
    dot((3, 9)); L((3, 9), (0, 9)); d.add(elm.Dot(open=True).at((0, 9))); lab((-1.4, 9), 'PP\n(J1)', 7)
    L((3, 9), (6, 9)); d.add(elm.Resistor().at((6, 9)).to((10, 9)).label('R31 10k', loc='top', fontsize=5.8))
    dot((10, 9)); d.add(elm.Resistor().at((10, 9)).to((10, 4)).label('R32 20k', loc='bottom', fontsize=5.8)); d.add(elm.Ground().at((10, 4)))
    L((10, 9), (12, 9)); lab((14.4, 9.3), 'PP_ADC (PA3)\nCCS2 plug Rc ≈ 1.5 kΩ\n→ 4.1 V → 2.7 V ADC', 5.8, P)
    d.add(elm.Resistor().at((0, 9)).to((0, 4)).label('Rc in\ncharger\nplug', loc='top', fontsize=5.6).linestyle('--'))
    d.add(elm.Ground().at((0, 4)))
    for i, (x, n) in enumerate(((22, 'PT1000_1'), (30, 'PT1000_2'))):
        d.add(elm.Vdd().at((x, 14)).label('+3V3_A', fontsize=6))
        d.add(elm.Resistor().at((x, 14)).to((x, 9)).label('R4%d 1 kΩ 0.1%%' % i, loc='bottom', fontsize=5.6))
        dot((x, 9))
        d.add(elm.Thermistor().at((x, 9)).to((x, 4)).label('RT%d\nPt1000\nDC%s pin' % (i + 1, '+' if i == 0 else '−'), loc='bottom', fontsize=5.6))
        d.add(elm.Ground().at((x, 4)))
        L((x, 9), (x + 2.2, 9)); lab((x + 2.6, 10.3), n, 5.8, P)
    lab((26, 1.2), 'Derate 90 °C · stop 105 °C (each DC pin)', 5.8)

# ------------------------------------------------------------- panel 4: lock + contactors
def lock(d, elm, ax2):
    L, dot, lab = mk(d, elm)
    drv = ic_box(d, elm, 0, 0, 6, 6.5, left=['IN1', 'IN2', 'IPROPI', 'nFAULT'], right=['OUT1', 'OUT2'], top=['VM'], bottom=['GND'], title='U30\nDRV8874', pitch=1.3)
    o1, o2 = drv['OUT1'], drv['OUT2']
    L(o1, (o1[0] + 2.5, o1[1])); L(o2, (o2[0] + 2.5, o2[1]))
    d.add(elm.Motor().at((o1[0] + 2.5, o1[1])).to((o2[0] + 2.5, o2[1])).label('M inlet lock', loc='bottom', fontsize=5.8))
    d.add(elm.Vdd().at(drv['VM']).label('+12 V', fontsize=6))
    d.add(elm.Ground().at(drv['GND']))
    for k, t in (('IN1', 'PB8'), ('IN2', 'PB9'), ('IPROPI', 'PC2 ADC'), ('nFAULT', 'PC3')):
        lab((drv[k][0] - 1.9, drv[k][1]), t, 5.6, P)
    lab((o1[0] + 2.6, o2[1] - 2.6), 'lock feedback SW → PC9', 5.6, P)
    # contactors
    for i, (x, n) in enumerate(((13, 'K1'), (18, 'K2'), (23, 'K3'))):
        d.add(elm.Vdd().at((x, 7)).label('+12 V_SW', fontsize=5.6))
        d.add(elm.Inductor2(loops=2).at((x, 7)).to((x, 3.5)).label(n + '\ncoil', loc='bottom', fontsize=5.6))
        dot((x, 3.5))
        d.add(elm.Diode().at((x - 1.4, 3.5)).to((x - 1.4, 7)))
        L((x, 3.5), (x - 1.4, 3.5)); L((x - 1.4, 7), (x, 7))
        q = d.add(elm.NFet().right().anchor('drain').at((x, 3.5)).reverse())
        L(q.source, (x, 0)); d.add(elm.Ground().at((x, 0)))
        L(q.gate, (q.gate[0] - 0.8, q.gate[1]), P)
        lab((x + 1.6, 2.4), 'NCV\n8402', 5.4)
    lab((18, 9.6), 'Coil enable: +12 V_SW via high-side switch (2nd shut-off path,\nHW interlock from E-stop and OVP comparator). Economiser PWM 20 kHz after 100 ms.', 5.6)

panel(fig, ax, (12, 160, 196, 124), '① CONTROL PILOT (EV side) & PLC COUPLING — IEC 61851-1 Annex A / ISO 15118-3', cp)
panel(fig, ax, (212, 160, 196, 124), '② PLC MODEM ↔ MCU1 (SPI) — DIN 70121 / ISO 15118-2 stack', qca)
panel(fig, ax, (12, 50, 140, 106), '③ PROXIMITY PILOT & DC-PIN TEMPERATURE (PT1000)', pp)
panel(fig, ax, (156, 50, 172, 106), '④ INLET LOCK ACTUATOR & HV CONTACTOR DRIVERS', lock)
notes = ['CP STATES SEEN BY CHARGER: A = 12 V (unplugged) → B = 9 V (R11 2.74 kΩ + D11) → C = 6 V (Q11 adds R12 1.3 kΩ ⇒ 882 Ω). 5 % PWM = digital communication required.',
         'SLAC (ISO 15118-3) runs over the same CP/PE pair via the 1 nF + 150 Ω coupler — keep C20/R20 within 10 mm of J1, guard ring to PE.',
         'Charger plug PP: CCS2 vehicle connector has Rc ≈ 1.5 kΩ PP→PE; adapter reads PP to confirm plug presence before SLAC and to wake from sleep.',
         'Lock: DIN 70121 requires inlet locked before CableCheck; lock status verified by feedback switch + motor current signature (IPROPI).']
ax.text(14, 44, 'NOTES', fontsize=7.4, weight='bold', color=fg)
for i, t in enumerate(notes):
    ax.text(14, 39 - i * 5.2, t, fontsize=5.9, color=fg)
ax.text(334, 150, 'NET LEGEND', fontsize=7, weight='bold', color=fg)
for i, t in enumerate(['purple = MCU1 signal', '+5 V / +3V3_A / +12 V aux rails', 'PE = chassis = analog GND ref.', '(E-005 for full MCU pin map)']):
    ax.text(334, 144 - i * 5, t, fontsize=5.8, color=fg)
save(fig, OUT + 'E-003_ccs_ev_side_interface')
print('ok')
