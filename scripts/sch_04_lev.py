import sys
sys.path.insert(0, '/home/claude/scripts')
from sheets import *
OUT = '/home/claude/project/circuits/'
fig, ax, fg, bg = sheet('TYPE 6 (LEV) EVSE-SIDE INTERFACE CIRCUITS', 4, 7, 'LEV-ADP-E-004')
P = '#5f3dc4'; G = '#2b8a3e'

def mk(d, elm):
    def L(a, b, c='black'):
        d.add(elm.Line().at(a).to(b).color(c))
    def dot(p):
        d.add(elm.Dot().at(p))
    def lab(p, t, fs=6, c='black', ha='center'):
        d.add(elm.Label().at(p).label(t, fontsize=fs, color=c, halign=ha))
    return L, dot, lab

# ---------------------------------------------------------- ① isolated CAN
def can(d, elm, ax2):
    L, dot, lab = mk(d, elm)
    u = ic_box(d, elm, 0, 0, 9, 9, left=['TXD', 'RXD', 'VCC1 3V3', 'GND1'], right=['CANH', 'VCC2 5V', 'CANL', 'GND2'], title='', pitch=1.8)
    lab((2.2, 7.9), 'U40 ISO1042', 6.2)
    for k, t in (('TXD', 'PA12 FDCAN1_TX'), ('RXD', 'PA11 FDCAN1_RX')):
        L(u[k], (u[k][0] - 1.0, u[k][1])); lab((u[k][0] - 4.2, u[k][1]), t, 5.8, P)
    # iso barrier line
    d.add(elm.Line().at((4.5, -1.5)).to((4.5, 10.5)).linestyle('--').color(G))
    # CMC + split termination + TVS
    yH, yL = u['CANH'][1], u['CANL'][1]
    L(u['CANH'], (12, yH)); L(u['CANL'], (12, yL))
    d.add(elm.Inductor2(loops=2).at((12, yH)).to((15, yH)).label('L40 CMC\nACT45B-510', loc='top', fontsize=5.6))
    d.add(elm.Inductor2(loops=2).at((12, yL)).to((15, yL)))
    L((15, yH), (22, yH)); L((15, yL), (22, yL))
    dot((16.5, yH)); dot((16.5, yL))
    ym = (yH + yL) / 2
    d.add(elm.Resistor().at((16.5, yH)).to((16.5, ym)).label('60.4 Ω', loc='bottom', fontsize=5.4))
    d.add(elm.Resistor().at((16.5, yL)).to((16.5, ym)).label('60.4 Ω', loc='top', fontsize=5.4))
    dot((16.5, ym)); L((16.5, ym), (17.6, ym)); d.add(elm.Capacitor().at((17.6, ym)).to((17.6, -1.0)).label('4.7 nF', loc='bottom', fontsize=5.4))
    L((17.6, -1.0), (u['GND2'][0], -1.0)); L(u['GND2'], (u['GND2'][0], -1.0))
    dot((20.2, yH)); dot((20.2, yL))
    d.add(elm.Zener().at((20.2, yH)).to((20.2, yH + 2.5)).label('D40 PESD2CAN', loc='bottom', fontsize=5.4))
    d.add(elm.Zener().at((20.2, yL)).to((20.2, yL - 2.5)))
    for y, n in ((yH, 'CAN-H'), (yL, 'CAN-L')):
        d.add(elm.Dot(open=True).at((22, y))); lab((23.8, y), n + '\n(J2)', 6.2)
    L(u['VCC2 5V'], (u['VCC2 5V'][0] + 0.8, u['VCC2 5V'][1]))
    lab((u['VCC2 5V'][0] + 0.6, u['VCC2 5V'][1] - 6.0), 'VCC2: iso 5 V ← U41 UCC12050 (0.5 W)', 5.6, P)
    lab((11.5, -2.8), 'GND2 → J2 PE via 1 MΩ ‖ 10 nF (per IS 17017-25 reference)', 5.6, G)
    lab((4.5, 11.3), 'ISOLATION', 5.6, G)

# ---------------------------------------------------------- ② CP / PP / S3 (EVSE role)
def cppp(d, elm, ax2):
    L, dot, lab = mk(d, elm)
    d.add(elm.Vdd().at((2, 16)).label('+12 V', fontsize=6))
    q = d.add(elm.PFet().right().anchor('source').at((2, 16)).reverse())
    L(q.gate, (q.gate[0] - 1.0, q.gate[1]), P); lab((q.gate[0] - 3.0, q.gate[1]), 'CP_EN\nPB14', 5.6, P)
    d.add(elm.Resistor().at(q.drain).to((2, 8.5)).label('R50 1 kΩ\n1 %', loc='bottom', fontsize=5.8))
    dot((2, 8.5)); L((2, 8.5), (8, 8.5)); d.add(elm.Dot(open=True).at((8, 8.5))); lab((9.6, 8.5), 'CP\n(J2)', 6.4)
    d.add(elm.Resistor().at((2, 8.5)).to((-2.5, 8.5)).label('R51 100k', loc='top', fontsize=5.6))
    dot((-2.5, 8.5)); d.add(elm.Resistor().at((-2.5, 8.5)).to((-2.5, 4.0)).label('R52 22k', loc='bottom', fontsize=5.6)); d.add(elm.Ground().at((-2.5, 4.0)))
    lab((-4.6, 9.8), 'CP_MON → ADC1_IN5', 5.6, P)
    d.add(elm.Resistor().at((8, 8.5)).to((8, 3.5)).label('vehicle-side\nCP load (Ola)', loc='bottom', fontsize=5.4).linestyle('--'))
    d.add(elm.Ground().at((8, 3.5)))
    # PP / S3 network inside the head
    d.add(elm.Vdd().at((15, 16)).label('+5 V', fontsize=6))
    d.add(elm.Resistor().at((15, 16)).to((15, 11)).label('R53 330 Ω', loc='bottom', fontsize=5.6))
    dot((15, 11)); L((15, 11), (20, 11)); d.add(elm.Dot(open=True).at((20, 11))); lab((21.6, 11), 'PP\n(J2)', 6.4)
    L((15, 11), (12.5, 11)); lab((10.6, 12.2), 'PP_MON → PA4', 5.6, P)
    d.add(elm.Resistor().at((20, 11)).to((20, 7.5)).label('R6 150 Ω', loc='bottom', fontsize=5.6))
    dot((20, 7.5))
    d.add(elm.Resistor().at((20, 7.5)).to((20, 3.5)).label('R7 330 Ω', loc='bottom', fontsize=5.6))
    L((20, 7.5), (23, 7.5)); d.add(elm.Switch(nc=True).at((23, 7.5)).to((23, 3.5)).label('S3a latch\n(NC)', loc='bottom', fontsize=5.6))
    L((23, 3.5), (20, 3.5)); dot((20, 3.5)); L((20, 3.5), (20, 2)); d.add(elm.GroundChassis().at((20, 2)))
    lab((21.6, 0.4), 'in head (H12): PP→PE = 150 Ω latched / 480 Ω pressed', 5.4, G)
    d.add(elm.Switch().at((27, 11)).to((27, 7)).label('S3b', loc='bottom', fontsize=5.6))
    d.add(elm.Vdd().at((27, 11)).label('+3V3', fontsize=5.6)); L((27, 7), (29, 7)); lab((30.6, 7.6), 'LATCH_SW\nPC10 (EXTI)', 5.6, P)

# ---------------------------------------------------------- ③ head sensors & solenoid
def head(d, elm, ax2):
    L, dot, lab = mk(d, elm)
    for i, x in enumerate((0, 6)):
        d.add(elm.Vdd().at((x, 12)).label('+3V3_A', fontsize=5.6))
        d.add(elm.Resistor().at((x, 12)).to((x, 7.5)).label('10 kΩ', loc='bottom', fontsize=5.4))
        dot((x, 7.5)); d.add(elm.Thermistor().at((x, 7.5)).to((x, 3)).label('NTC%d\n10k\nDC%s' % (i + 1, '+' if i == 0 else '−'), loc='bottom', fontsize=5.4))
        d.add(elm.Ground().at((x, 3)))
        L((x, 7.5), (x + 1.6, 7.5)); lab((x + 2.4, 8.7), 'PC%d' % (4 + i), 5.6, P)
    u = ic_box(d, elm, 14, 2, 7, 8, left=['IN0', 'IN1', 'IN2', 'CS'], right=['OUT0', 'OUT1', 'OUT2'], top=['VCC 12V'], bottom=['GND'], title='U51\nVNQ7050', pitch=1.6)
    for k, t in (('IN0', 'SOL PC11'), ('IN1', 'FAN1'), ('IN2', 'FAN2'), ('CS', 'ADC')):
        L(u[k], (u[k][0] - 0.8, u[k][1])); lab((u[k][0] - 2.4, u[k][1]), t, 5.4, P)
    L(u['OUT0'], (24, u['OUT0'][1])); dot((24, u['OUT0'][1]))
    d.add(elm.Inductor2(loops=3).at((24, u['OUT0'][1])).to((24, u['OUT0'][1] - 4.5)).label('L-SOL\n12 V 2 W\n(H10)', loc='bottom', fontsize=5.4))
    d.add(elm.Ground().at((24, u['OUT0'][1] - 4.5)))
    d.add(elm.Diode().at((26.2, u['OUT0'][1] - 4.5)).to((26.2, u['OUT0'][1])))
    L((26.2, u['OUT0'][1]), (24, u['OUT0'][1])); L((26.2, u['OUT0'][1] - 4.5), (24, u['OUT0'][1] - 4.5))
    d.add(elm.Vdd().at(u['VCC 12V']).label('+12 V', fontsize=5.6)); d.add(elm.Ground().at(u['GND']))
    lab((25, 11.8), 'solenoid position → PC12 (Hall)', 5.4, P)

# ---------------------------------------------------------- ④ output enable chain & IMD
def outen(d, elm, ax2):
    from schemdraw import logic
    L, dot, lab = mk(d, elm)
    u = ic_box(d, elm, 0, 0, 8, 8, left=['INH', 'EN', 'VBAT', 'GND'], right=['GATE', 'SOURCE', 'VDS sense'], title='U52\n2ED4820-EM', pitch=1.6)
    g = d.add(logic.And(inputs=3).right().anchor('out').at((u['EN'][0] - 0.6, u['EN'][1])))
    L((u['EN'][0] - 0.6, u['EN'][1]), u['EN'])
    for (k, t), dy in zip((('in1', 'OUT_EN (MCU1 PD2)'), ('in2', 'PWR_OK (MCU2)'), ('in3', '/OVP_TRIP (CMP)')), (1.1, 0, -1.1)):
        pt = getattr(g, k)
        L(pt, (pt[0] - 0.8, pt[1]), P); L((pt[0] - 0.8, pt[1]), (pt[0] - 1.4, pt[1] + dy), P); lab((pt[0] - 4.6, pt[1] + dy), t, 5.4, P)
    L(u['GATE'], (11, u['GATE'][1])); L(u['SOURCE'], (11, u['SOURCE'][1]))
    lab((14.4, (u['GATE'][1] + u['SOURCE'][1]) / 2), '→ Q7/Q8 back-to-back\n4× IPT015N10N5 (E-002)', 5.6)
    # IMD switching (PhotoMOS legs)
    for i, (y, t) in enumerate(((5.6, 'IMD_P (PD0)'), (2.2, 'IMD_N (PD1)'))):
        x0 = 24
        L((x0 - 1.6, y), (x0, y), P); lab((x0 - 4.0, y), t, 5.4, P)
        L((x0, y - 0.8), (x0 + 3.2, y - 0.8)); L((x0 + 3.2, y - 0.8), (x0 + 3.2, y + 0.8)); L((x0 + 3.2, y + 0.8), (x0, y + 0.8)); L((x0, y + 0.8), (x0, y - 0.8))
        lab((x0 + 1.6, y), 'PhotoMOS', 5.0)
        L((x0 + 3.2, y), (x0 + 5.0, y)); lab((x0 + 7.4, y), '1 MΩ → DC' + ('+' if i == 0 else '−'), 5.2)
    lab((28.0, 8.4), 'R_iso = Rm·(Vout/ΔV − 1), alternate legs', 5.4)
    lab((9.0, -2.6), 'Hardware AND: SSR conducts only with MCU1 OUT_EN, MCU2 PWR_OK and no OVP trip', 5.4, G)

panel(fig, ax, (12, 162, 198, 122), '① ISOLATED CAN TO OLA BMS (IS 17017-25, 500 kbit/s)', can)
panel(fig, ax, (214, 162, 194, 122), '② CONTROL PILOT SOURCE & PROXIMITY / LATCH (EVSE role)', cppp)
panel(fig, ax, (12, 50, 160, 108), '③ HEAD SENSORS: DC-PIN NTCs & LOCK SOLENOID DRIVER', head)
panel(fig, ax, (176, 50, 232, 108), '④ OUTPUT ENABLE CHAIN (SSR) & INSULATION MONITOR (IMD)', outen)
notes = ['IS 17017-25 is derived from IEC 61851-25 (DC EVSE, protection by electrical separation, ≤120 V). CP/PP resistor values shown follow IEC 61851-1 conventions as a',
         'placeholder — confirm the exact Type 6 values/levels and the CAN message set against IS 17017-25 / IS 17017-2-6 and Ola BMS behaviour before tooling.',
         'Sequence (adapter = EVSE): latch closed (S3) → solenoid lock → CP source ON → wake/handshake on CAN → BMS sends max V/I & SOC → adapter pre-matches VOUT → SSR on.',
         'Fault reaction: CAN timeout 300 ms, BMS stop, NTC > 90 °C, IMD < 100 Ω/V, latch press → ramp I to 0 in < 100 ms, SSR off, solenoid released only when VOUT < 5 V.']
ax.text(14, 44, 'NOTES', fontsize=7.4, weight='bold', color=fg)
for i, t in enumerate(notes):
    ax.text(14, 39 - i * 5.2, t, fontsize=5.9, color=fg)
save(fig, OUT + 'E-004_lev_evse_side_interface')
print('ok')
