import sys, json, math
sys.path.insert(0, '/home/claude/scripts')
from sheets import *
import numpy as np
from PIL import Image
from matplotlib.patches import Circle, Polygon, Rectangle as R, FancyBboxPatch

LD = '/home/claude/renders/lines/'
OUT = '/home/claude/project/blueprints/'
PARTS = json.load(open('/home/claude/project/model/parts.json'))
LW = '#ffffff'; DIM = '#9fd3ff'; ACC = '#ffd43b'; SEC = '#4dabf7'
TOTAL = 5

def V(name):
    info = json.load(open(LD + name + '.json'))
    im = np.asarray(Image.open(LD + name + '.png').convert('RGBA')).astype(float) / 255.0
    return info, im

class View:
    def __init__(self, ax, name, anchor, scale, crop_pad=40, tint=None):
        self.info, im = V(name)
        self.ax, self.anchor, self.s = ax, anchor, scale
        i = self.info
        self.mmpp = i['mm_per_px']; W, H = i['res']
        self.right = np.array(i['cam_right']); self.up = np.array(i['cam_up']); self.loc = np.array(i['cam_loc'])
        # crop to content
        a = im[:, :, 3]
        ys, xs = np.where(a > 0.05)
        x0, x1 = max(xs.min() - crop_pad, 0), min(xs.max() + crop_pad, W - 1)
        y0, y1 = max(ys.min() - crop_pad, 0), min(ys.max() + crop_pad, H - 1)
        sub = im[y0:y1 + 1, x0:x1 + 1].copy()
        if tint is not None:
            pass
        # extent in sheet mm
        def px2sheet(px, py):
            u = (px - W / 2) * self.mmpp; v = (H / 2 - py) * self.mmpp
            return anchor[0] + u * scale, anchor[1] + v * scale
        l, t = px2sheet(x0, y0); r_, b = px2sheet(x1 + 1, y1 + 1)
        ax.imshow(sub, extent=(l, r_, b, t), zorder=3, interpolation='antialiased')
        self.ext = (l, r_, b, t)
    def P(self, p):
        d = np.array(p, dtype=float) - self.loc
        return (self.anchor[0] + d.dot(self.right) * self.s, self.anchor[1] + d.dot(self.up) * self.s)
    def px(self, pxy):
        W, H = self.info['res']
        u = (pxy[0] - W / 2) * self.mmpp; v = (H / 2 - pxy[1]) * self.mmpp
        return self.anchor[0] + u * self.s, self.anchor[1] + v * self.s

def dim(ax, p1, p2, off, text, horizontal=None, fs=6.0, color=DIM, ext=True, inside=True):
    p1 = np.array(p1, float); p2 = np.array(p2, float)
    if horizontal is None:
        horizontal = abs(p2[0] - p1[0]) >= abs(p2[1] - p1[1])
    if horizontal:
        y = max(p1[1], p2[1]) + off if off > 0 else min(p1[1], p2[1]) + off
        a, b = (p1[0], y), (p2[0], y)
        if ext:
            ax.plot([p1[0], p1[0]], [p1[1], y + np.sign(off) * 1.5], color=color, lw=0.45, zorder=6)
            ax.plot([p2[0], p2[0]], [p2[1], y + np.sign(off) * 1.5], color=color, lw=0.45, zorder=6)
        ax.annotate('', xy=a, xytext=b, arrowprops=dict(arrowstyle='<|-|>', color=color, lw=0.6, mutation_scale=6, shrinkA=0, shrinkB=0), zorder=6)
        ax.text((a[0] + b[0]) / 2, y + 1.0, text, ha='center', va='bottom', fontsize=fs, color=color, zorder=7)
    else:
        x = max(p1[0], p2[0]) + off if off > 0 else min(p1[0], p2[0]) + off
        a, b = (x, p1[1]), (x, p2[1])
        if ext:
            ax.plot([p1[0], x + np.sign(off) * 1.5], [p1[1], p1[1]], color=color, lw=0.45, zorder=6)
            ax.plot([p2[0], x + np.sign(off) * 1.5], [p2[1], p2[1]], color=color, lw=0.45, zorder=6)
        ax.annotate('', xy=a, xytext=b, arrowprops=dict(arrowstyle='<|-|>', color=color, lw=0.6, mutation_scale=6, shrinkA=0, shrinkB=0), zorder=6)
        ax.text(x - 1.0, (a[1] + b[1]) / 2, text, ha='right', va='center', fontsize=fs, color=color, rotation=90, zorder=7)

def vlabel(ax, x, y, t, sub='', fs=7.5):
    ax.text(x, y, t, ha='center', fontsize=fs, color=LW, weight='bold', zorder=8)
    if sub:
        ax.text(x, y - 4.2, sub, ha='center', fontsize=5.8, color=DIM, zorder=8)

def note(ax, x, y, lines, fs=5.8, title=None, color=LW):
    if title:
        ax.text(x, y, title, fontsize=7, weight='bold', color=color)
        y -= 5
    for i, t in enumerate(lines):
        ax.text(x, y - i * 4.4, t, fontsize=fs, color=color)

def cl(ax, p1, p2, color=DIM):
    ax.plot([p1[0], p2[0]], [p1[1], p2[1]], color=color, lw=0.45, ls=(0, (8, 2, 1.5, 2)), zorder=5)

# =========================================================== M-001 GENERAL ARRANGEMENT
fig, ax, fg, bg = sheet('GENERAL ARRANGEMENT — ORTHOGRAPHIC VIEWS', 1, TOTAL, 'LEV-ADP-M-001', style='blue', scale='1:2')
s = 0.5
fv = View(ax, 'front', (78, 147), s)
vlabel(ax, 78, 22, 'FRONT VIEW', 'scale 1:2')
dim(ax, fv.P((-79, 0, 0)), fv.P((-79, 0, 430.1)), -14, '430', horizontal=False)
dim(ax, fv.P((-79, 0, 44)), fv.P((-79, 0, 262)), -6, '218 (body)', horizontal=False)
dim(ax, fv.P((-79, -60, 262)), fv.P((79, -60, 262)), 18, '158', horizontal=True)
dim(ax, fv.P((-70, 0, 0)), fv.P((70, 0, 0)), -7, '140 (CCS2 inlet)', horizontal=True)
dim(ax, fv.P((-40.6, 0, 296)), fv.P((40.6, 0, 296)), -4, 'Ø81 grip', horizontal=True)
dim(ax, fv.P((-34.2, 0, 421)), fv.P((34.2, 0, 421)), 16, 'Ø68.4 head', horizontal=True)
dim(ax, fv.P((40.1, 0, 348.5)), fv.P((40.1, 0, 430.1)), 10, '81.6', horizontal=False)
cl(ax, fv.P((0, 0, -6)), fv.P((0, 0, 440)))
# section marker A-A
for z in (-4, 436):
    pass
sv = View(ax, 'side', (168, 147), s)
vlabel(ax, 168, 22, 'SIDE VIEW (from latch side, +X)', 'scale 1:2')
dim(ax, sv.P((0, -63.5, 262)), sv.P((0, 60, 262)), 18, '123.5 (incl. button)', horizontal=True)
dim(ax, sv.P((0, -52, 0)), sv.P((0, 52, 0)), -7, '104', horizontal=True)
cl(ax, sv.P((0, 0, -6)), sv.P((0, 0, 440)))
a_top = sv.P((0, 0, 446)); a_bot = sv.P((0, 0, -30))
for (x, y) in (a_top, a_bot):
    ax.text(x - 4, y, 'A', fontsize=8, color=ACC, weight='bold', ha='center', va='center')
    ax.annotate('', xy=(x - 9, y), xytext=(x + 0.5, y), arrowprops=dict(arrowstyle='-|>', color=ACC, lw=1.0, mutation_scale=8))
ax.plot([a_top[0], a_bot[0]], [a_top[1] - 2, a_bot[1] + 2], color=ACC, lw=0.7, ls=(0, (10, 3, 2, 3)), zorder=6)
ax.text(a_bot[0] + 2, a_bot[1] - 5, 'SECTION A–A → M-002', fontsize=5.8, color=ACC)
# bottom view (CCS2 face) and top view
bv = View(ax, 'bottom', (280, 228), s)
vlabel(ax, 280, 192, 'VIEW Z — CCS2 INLET FACE', 'scale 1:2 · detail on M-004')
dim(ax, bv.P((-70, 52, 0)), bv.P((70, 52, 0)), 6, '140', horizontal=True)
dim(ax, bv.P((70, -52, 0)), bv.P((70, 52, 0)), 6, '104', horizontal=False)
tv = View(ax, 'top', (280, 120), s)
vlabel(ax, 280, 82, 'VIEW Y — TYPE 6 HEAD FACE (from top)', 'scale 1:2 · detail on M-004')
iv = View(ax, 'iso', (372, 196), 0.28)
vlabel(ax, 372, 82, 'ISOMETRIC', 'scale ≈ 1:3.6')
note(ax, 330, 76, ['Overall: 158 W × 124 D × 430 L mm', 'Mass (est.): 2.4–2.8 kg', 'Ingress: IP54 (mated)', 'Ambient: −10 … +45 °C',
                   'Input: CCS2 (IEC 62196-3 FF)', 'Output: Type 6 / LEVDC (IS 17017-2-6)'], title='MAIN DATA')
save(fig, OUT + 'M-001_general_arrangement')

# =========================================================== M-002 SECTION & REAR
fig, ax, fg, bg = sheet('SECTION A–A, REAR VIEW & INTERNAL ARRANGEMENT', 2, TOTAL, 'LEV-ADP-M-002', style='blue', scale='1:2')
xv = View(ax, 'section', (95, 147), s)
vlabel(ax, 95, 22, 'SECTION A–A', 'cut on mid-plane Y = 0, looking towards rear · cut faces shaded')
calls = [((0, 0, 412), 'H  Type 6 connector head: 7 contacts, latch lever, lock solenoid, S3, NTC ×2'),
         ((12, 0, 315), 'G  Handle: 2S1P 21700 aux battery (36 Wh), output leads 16 mm², LED ring'),
         ((25, 30, 243), 'D  2 × 40 mm fans exhausting through shoulder grille'),
         ((-40, 0, 200), 'C  LLC power board: T1‖T2 PQ35/28, Lr, output caps, SSR, F2'),
         ((-36, 0, 124), 'C  DC-link film caps · Q1/Q2 on heatsink (rear)'),
         ((0, 20, 88), 'B  HV junction: F1, K1/K2, K3 + Rpre, EMI choke, X/Y caps'),
         ((0, 0, 68), 'D  Chassis base plate (Al 4 mm) + side brackets'),
         ((-28, 0, 30), 'A  CCS2 inlet: DC± Ø8, PE Ø6, CP/PP Ø3, PT1000 ×2, lock actuator')]
for i, (p, t) in enumerate(calls):
    x0, y0 = xv.P(p)
    yy = 268 - i * 27
    ax.plot([x0, 160, 166], [y0, yy, yy], color=ACC, lw=0.5, zorder=8)
    ax.add_patch(Circle((x0, y0), 0.9, color=ACC, zorder=9))
    ax.text(168, yy, t, fontsize=5.8, color=LW, va='center', zorder=9)
rv = View(ax, 'rear', (330, 160), 0.4)
vlabel(ax, 330, 60, 'REAR VIEW', 'scale 1:2.5 · intake louvres (bottom), exhaust grille + USB-C (shoulder)')
note(ax, 168, 86, ['Airflow: rear-bottom louvres → vertical heatsink fin channels → 2 × 40 mm fans → shoulder grille (≈ 18 CFM).',
                   'Creepage/clearance: HV junction ≥ 5 mm @ 500 V (IEC 60664-1, PD2, OVC II); primary–secondary reinforced ≥ 8 mm.',
                   'Sealing: inlet radial seal + housing tongue-groove gasket + display window adhesive → IP54.'], title='NOTES')
save(fig, OUT + 'M-002_section_rear')

# =========================================================== M-003 EXPLODED VIEW + PARTS LIST
fig, ax, fg, bg = sheet('EXPLODED ASSEMBLY & PARTS LIST', 3, TOTAL, 'LEV-ADP-M-003', style='blue', scale='≈1:5')
info = json.load(open(LD + 'exploded_x1.0.json'))
W, H = info['res']
sc_ex = 248 / (H * info['mm_per_px'])
ev = View(ax, 'exploded_x1.0', (98, 154), sc_ex)
# representative object per item: largest bbox
items = {}
for o, d in info['parts'].items():
    if d['hidden']:
        continue
    bb = d['bbox_px']; area = (bb[2] - bb[0]) * (bb[3] - bb[1])
    it = d['item']
    if it not in items or area > items[it][1]:
        items[it] = (o, area, d['centre_px'])
pts = {it: ev.px(v[2]) for it, v in items.items()}
cx = 98
SKIP = {'F05', 'F06', 'A09', 'C16', 'E10'}
its = [it for it in pts if it not in SKIP]
its.sort(key=lambda k: pts[k][0])
half = len(its) // 2
left_set = set(its[:half]); right_set = set(its[half:])
left = sorted(left_set, key=lambda k: -pts[k][1]); right = sorted(right_set, key=lambda k: -pts[k][1])
def rail(lst, x_rail, side):
    n = len(lst)
    if n == 0:
        return
    top, bot = 279, 20
    sp = min(6.0, (top - bot) / max(n - 1, 1))
    pos = [min(max(pts[it][1], bot), top) for it in lst]
    for i in range(1, n):
        if pos[i - 1] - pos[i] < sp:
            pos[i] = pos[i - 1] - sp
    if pos[-1] < bot:
        pos[-1] = bot
        for i in range(n - 2, -1, -1):
            if pos[i] - pos[i + 1] < sp:
                pos[i] = pos[i + 1] + sp
    for it, y in zip(lst, pos):
        px_, py_ = pts[it]
        ax.plot([px_, x_rail + (2.6 if side == 'L' else -2.6)], [py_, y], color=ACC, lw=0.32, zorder=8, alpha=0.85)
        ax.add_patch(Circle((px_, py_), 0.6, color=ACC, zorder=9))
        ax.add_patch(Circle((x_rail, y), 2.6, fc=bg, ec=ACC, lw=0.6, zorder=9))
        ax.text(x_rail, y, it, fontsize=4.2, color=LW, ha='center', va='center', zorder=10, weight='bold')
rail(left, 18, 'L'); rail(right, 182, 'R')
# parts list table
seen = {}
for p in PARTS:
    seen.setdefault(p['item'], {'name': p['name'], 'qty': 0, 'objs': 0, 'pn': p['part_no'], 'code': p['code']})
    seen[p['item']]['objs'] += 1
    seen[p['item']]['qty'] = max(seen[p['item']]['qty'], p['qty'])
qty_override = {'A02': 2, 'A03': 3, 'A04': 2, 'B03': 2, 'C02': 2, 'C03': 2, 'C04': 2, 'C06': 2, 'C08': 2, 'D02': 2, 'D05': 2, 'H03': 2, 'H04': 5, 'I01': 2, 'I03': 2, 'I04': 3, 'E12': 1, 'F05': 1}
rows = sorted(seen.items())
x0, y0 = 196, 281
ax.text(x0, y0, 'PARTS LIST (mechanical + electrical assemblies) — full BOM with part numbers in BOM.xlsx', fontsize=6.6, weight='bold', color=LW)
colx = [(196, 307), (307, 412)]
n_per = math.ceil(len(rows) / 2)
for ci, (xa, xb) in enumerate(colx):
    ax.text(xa, y0 - 5.5, 'ITEM', fontsize=4.9, color=DIM, weight='bold'); ax.text(xa + 8, y0 - 5.5, 'DESCRIPTION', fontsize=4.9, color=DIM, weight='bold'); ax.text(xb - 6, y0 - 5.5, 'QTY', fontsize=4.9, color=DIM, weight='bold')
    for k, (it, d) in enumerate(rows[ci * n_per:(ci + 1) * n_per]):
        yy = y0 - 10 - k * 4.95
        if yy < 48:
            break
        q = qty_override.get(it, d['qty'] if d['qty'] > 1 else d['objs'])
        name = d['name'] if len(d['name']) <= 62 else d['name'][:60] + '…'
        ax.text(xa, yy, it, fontsize=4.7, color=ACC, weight='bold')
        ax.text(xa + 8, yy, name, fontsize=4.5, color=LW)
        ax.text(xb - 4, yy, str(q), fontsize=4.7, color=LW, ha='center')
        ax.plot([xa, xb - 1], [yy - 1.6, yy - 1.6], color='#1d5290', lw=0.4)
note(ax, 196, 53, ['A CCS2 inlet · B HV junction · C LLC power stage · D chassis & thermal · E control electronics',
                   'F housing & HMI · G handle & aux power · H Type 6 head · I harness & fasteners'], fs=5.4)
save(fig, OUT + 'M-003_exploded_parts_list')

# =========================================================== M-004 INTERFACE DETAILS (vector)
fig, ax, fg, bg = sheet('INTERFACE DETAILS — INLET, TYPE 6, LATCH', 4, TOTAL, 'LEV-ADP-M-004', style='blue', scale='1:1 · 1.6:1')
def pathp(pts, close=True, **kw):
    pts = list(pts) + ([pts[0]] if close else [])
    ax.plot([p[0] for p in pts], [p[1] for p in pts], **kw)
def se(a, b, n, N=160, a_neg=None, cx=0, cy=0, sxy=1.0):
    a_neg = a if a_neg is None else a_neg
    out = []
    for i in range(N):
        t = 2 * math.pi * i / N; c, s_ = math.cos(t), math.sin(t)
        x = abs(c) ** (2 / n) * (a if c >= 0 else a_neg) * (1 if c >= 0 else -1)
        y = abs(s_) ** (2 / n) * b * (1 if s_ >= 0 else -1)
        out.append((cx + x * sxy, cy + y * sxy))
    return out
# ---- VIEW Z CCS2 face at 1:1, centre at sheet (95, 185); viewer looks at face from below: map model (x, y) -> sheet (cx + x, cy - y)
CX, CY = 92, 190
M = lambda x, y: (CX + x, CY - y)
pathp([M(x, y) for x, y in se(70, 52, 6)], color=LW, lw=1.0)
th = math.acos(24.5 / 28.25)
t2 = [M(15 + 28.25 * math.cos(th + (2 * math.pi - 2 * th) * i / 100), 28.25 * math.sin(th + (2 * math.pi - 2 * th) * i / 100)) for i in range(101)]
pathp(t2, color=LW, lw=0.9)
# DC stadium (two semicircles R11.5 at (-28, ±13.5), long axis along y)
st = [(-28 + 11.5 * math.cos(a), 13.5 + 11.5 * math.sin(a)) for a in np.linspace(0, math.pi, 40)] + \
     [(-28 + 11.5 * math.cos(a), -13.5 + 11.5 * math.sin(a)) for a in np.linspace(math.pi, 2 * math.pi, 40)]
pathp([M(x, y) for x, y in st], color=LW, lw=0.9)
pins_t2 = {'CP': ((13.9, -8.0), 3.0, True), 'PP': ((13.9, 8.0), 3.0, True), 'N': ((0.0, -14.0), 6.0, False), 'PE': ((0.0, 0.0), 6.0, True),
           'L1': ((0.0, 14.0), 6.0, False), 'L3': ((-11.2, -8.0), 6.0, False), 'L2': ((-11.2, 8.0), 6.0, False)}
for nm, ((u, v), dd, pop) in pins_t2.items():
    x, y = 15 + u, v
    wr = (5.5 + dd if dd > 4 else 4.0 + dd) / 2
    ax.add_patch(Circle(M(x, y), wr, fill=False, ec=LW, lw=0.6))
    ax.add_patch(Circle(M(x, y), dd / 2, fill=pop, fc=SEC if pop else 'none', ec=LW, lw=0.6, ls='-' if pop else ':'))
    ax.text(M(x, y)[0] + wr + 0.6, M(x, y)[1] + 1.6, nm, fontsize=5.6, color=ACC if pop else DIM)
for nm, y in (('DC−', -13.5), ('DC+', 13.5)):
    ax.add_patch(Circle(M(-28, y), 8.0, fill=False, ec=LW, lw=0.6)); ax.add_patch(Circle(M(-28, y), 4.0, fc=SEC, ec=LW, lw=0.6))
    ax.text(M(-28, y)[0] - 13.5, M(-28, y)[1], nm, fontsize=6, color=ACC, va='center')
pathp([M(42, -8), M(52, -8), M(52, 8), M(42, 8)], color=LW, lw=0.8)
ax.text(M(47, 0)[0], M(47, 0)[1], 'latch\npocket', fontsize=4.6, color=DIM, ha='center', va='center')
cl(ax, M(-80, 0), M(80, 0)); cl(ax, M(15, -40), M(15, 40)); cl(ax, M(-28, -40), M(-28, 40))
dim(ax, M(-28, -13.5), M(-28, 13.5), -14, '27', horizontal=False)
dim(ax, M(-28, 13.5), M(15, 13.5), 44, '43', horizontal=True)
dim(ax, M(15 - 28.25, 0), M(15 + 28.25, 0), -36, 'Ø56.5 (Type 2 shroud)', horizontal=True)
dim(ax, M(15, -8), M(15, 8), 0.0, '')
dim(ax, M(-70, -52), M(70, -52), -5, '140', horizontal=True)
dim(ax, M(70, -52), M(70, 52), 6, '104', horizontal=False)
vlabel(ax, CX, 124, 'VIEW Z — CCS2 VEHICLE-INLET FACE (DC-only, config FF)', 'scale 1:1 · pin pitch per IEC 62196-3 — verify against standard sheet before tooling')
tbl = [('DC+ / DC−', 'Ø8.0', '80 A / 500 V', 'power, PT1000 on each'), ('PE', 'Ø6.0', 'fault rated', 'first-make / last-break'), ('CP', 'Ø3.0', '2 A / 30 V', 'PWM + PLC (ISO 15118-3)'),
       ('PP', 'Ø3.0', '2 A / 30 V', 'plug detect (Rc ≈ 1.5 kΩ)'), ('L1–L3, N', '—', 'unpopulated', 'blind wells (DC-only inlet)')]
for i, r in enumerate(tbl):
    for j, c in enumerate(r):
        ax.text(16 + [0, 24, 42, 70][j], 108 - i * 5, c, fontsize=5.6, color=ACC if j == 0 else LW)
# ---- VIEW Y Type 6 face at 2:1, centre (290, 200): mapping model (x, y) -> (cx + 2x, cy + 2y)
TX, TY = 330, 205
TS = 1.6
T = lambda x, y: (TX + TS * x, TY + TS * y)
pathp([T(x, y) for x, y in se(25.0, 23.5, 2.6, a_neg=26.0)], color=LW, lw=1.0)
pathp([T(x, y) for x, y in se(22.5, 21.0, 2.6, a_neg=23.5)], color=LW, lw=0.7)
pathp([T(x, y) for x, y in se(34.2, 34.2, 2.0)], color=DIM, lw=0.5, ls=':')
hp = {'DC+': ((-9.0, 10.0), 5.0), 'DC−': ((-9.0, -10.0), 5.0), 'PE': ((0.0, 0.0), 2.0), 'PP': ((-15.5, 0.0), 2.0), 'CP': ((13.8, 0.0), 2.0), 'CAN-H': ((6.4, 9.2), 2.0), 'CAN-L': ((6.4, -9.2), 2.0)}
for nm, ((x, y), dd) in hp.items():
    ro = 6.0 if dd > 3 else 3.25
    ax.add_patch(Circle(T(x, y), TS * ro, fill=False, ec=LW, lw=0.7))
    ax.add_patch(Circle(T(x, y), TS * (3.4 if dd > 3 else 1.55), fill=False, ec=LW, lw=0.5))
    ax.add_patch(Circle(T(x, y), TS * dd / 2, fc=SEC, ec=LW, lw=0.5))
    ax.text(T(x, y)[0], T(x, y)[1] - TS * ro - 3.2, nm, fontsize=5.6, color=ACC, ha='center')
cl(ax, T(-30, 0), T(30, 0)); cl(ax, T(0, -28), T(0, 28))
dim(ax, T(-9, -10), T(-9, 10), -20, '20', horizontal=False)
dim(ax, T(-26, 0), T(25, 0), -44, '51 (shroud)', horizontal=True)
dim(ax, T(0, -23.5), T(0, 23.5), 46, '47', horizontal=False)
dim(ax, T(-15.5, 0), T(13.8, 0), 44, '29.3', horizontal=True)
vlabel(ax, TX, 128, 'VIEW Y — TYPE 6 (LEVDC) CONNECTOR FACE', 'scale 1.6:1 · layout per user mockup / IS 17017-2-6 — verify dimensions against standard sheet')
tbl2 = [('DC+ / DC−', 'Ø5.0', '100 A / 120 V', 'mating 2nd'), ('PE', 'Ø2.0', '—', 'longest: 1st make'), ('PP', 'Ø2.0', '2 A', 'latch / proximity'),
        ('CAN-H / CAN-L', 'Ø2.0', '2 A', 'IS 17017-25 comms'), ('CP', 'Ø2.0', '2 A', 'shortest: last make')]
for i, r in enumerate(tbl2):
    for j, c in enumerate(r):
        ax.text(262 + [0, 26, 42, 66][j], 108 - i * 5, c, fontsize=5.6, color=ACC if j == 0 else LW)
# latch detail from head render at 1:1
hv = View(ax, 'head', (205, 205), 0.62)
vlabel(ax, 205, 128, 'DETAIL H — LATCH', 'side · scale ≈ 1:1.6')
for (p, t), dy in zip((((40.1, 0, 429), 'hook'), ((36.3, 0, 378), 'pivot Ø3'), ((42, 0, 361), 'release btn'), ((21, 0, 358), 'lock solenoid')), (0, 0, 3, -3)):
    x0, y0 = hv.P(p); y0 += dy
    ax.add_patch(Circle((x0, y0), 0.8, color=ACC, zorder=9))
    ax.plot([x0, 236], [y0, y0], color=ACC, lw=0.4, zorder=8); ax.text(237, y0, t, fontsize=5.0, color=LW, va='center')
note(ax, 16, 74, ['Mating sequence (Type 6 side): PE (412) → DC± (410) → PP/CAN (408) → CP (405.5): CP last-make/first-break so the BMS sees',
                  'disconnection before power pins separate. CCS2 side: PE Ø6 longest; DC pins tips recessed 8 mm (IPXXB).',
                  'All signal/pin dimensions reproduced here are design-intent for the model; production tooling must use the official IEC 62196-3 /',
                  'IS 17017-2-6 standard sheets (gauges, tolerances, latch geometry).'], title='NOTES')
save(fig, OUT + 'M-004_interface_details')

# =========================================================== M-005 ELECTRONICS LAYOUT
fig, ax, fg, bg = sheet('ELECTRONICS PACKAGING & BOARD LAYOUT', 5, TOTAL, 'LEV-ADP-M-005', style='blue', scale='1:1.25')
P = {p['object']: p for p in PARTS}
def board(name_prefix, plane, origin, sc, title, sub, filt, label_items=True, z_order=None):
    ox, oy = origin
    def mp(u, v):
        return ox + u * sc, oy + v * sc
    sel = [p for p in PARTS if any(p['object'].startswith(f) for f in filt)]
    for p in sel:
        mn, mx = p['bbox_min'], p['bbox_max']
        if plane == 'xz':
            u0, u1, v0, v1 = mn[0], mx[0], mn[2], mx[2]
        else:
            u0, u1, v0, v1 = mn[0], mx[0], mn[1], mx[1]
        a = mp(u0, v0); b = mp(u1, v1)
        is_pcb = 'PCB' in p['object']
        if 'Passives' in p['object']:
            continue
        ax.add_patch(R(a, b[0] - a[0], b[1] - a[1], fill=is_pcb, fc='#0e4a8a' if is_pcb else 'none', ec=LW if is_pcb else SEC, lw=1.0 if is_pcb else 0.6, zorder=4 if is_pcb else 5))
        if not is_pcb and label_items:
            ax.text((a[0] + b[0]) / 2, (a[1] + b[1]) / 2, p['item'], fontsize=4.6, color=ACC, ha='center', va='center', zorder=6)
    vlabel(ax, ox + 0 * sc, oy - 8, title, sub, fs=6.8)
# LLC board (x-z), origin so that x=0,z=104 -> sheet
sc_b = 0.8
board('C', 'xz', (75, 60 - 104 * sc_b + 20), sc_b, '', '', [])
def layout(filt, plane, cx, cy, sc, title, sub, zc):
    ox = cx; oy = cy - zc * sc
    def mp(u, v):
        return ox + u * sc, oy + v * sc
    for p in PARTS:
        if not any(p['object'].startswith(f) for f in filt) or 'Passives' in p['object']:
            continue
        mn, mx = p['bbox_min'], p['bbox_max']
        if plane == 'xz':
            u0, u1, v0, v1 = mn[0], mx[0], mn[2], mx[2]
        else:
            u0, u1, v0, v1 = mn[0], mx[0], mn[1], mx[1]
        a = mp(u0, v0); b = mp(u1, v1)
        is_pcb = 'PCB' in p['object']
        ax.add_patch(R(a, b[0] - a[0], b[1] - a[1], fill=is_pcb, fc='#0e4a8a' if is_pcb else 'none', ec=LW if is_pcb else SEC, lw=1.0 if is_pcb else 0.6, zorder=4 if is_pcb else 5))
        if not is_pcb:
            ax.text((a[0] + b[0]) / 2, (a[1] + b[1]) / 2, p['item'], fontsize=4.6, color=ACC, ha='center', va='center', zorder=6)
    return mp
mp = layout(['C01', 'C02', 'C03', 'C04', 'C05', 'C09', 'C10', 'C11', 'C12', 'C13', 'C14', 'C15'], 'xz', 72, 170, 0.8, '', '', 175)
vlabel(ax, 72, 102, 'LLC POWER BOARD C01 — front side', '120 × 142 mm · 4L 3 oz · scale 1:1.25')
dim(ax, mp(-60, 246), mp(60, 246), 4, '120', horizontal=True); dim(ax, mp(60, 104), mp(60, 246), 4, '142', horizontal=False)
mp2 = layout(['C01', 'C06', 'C07', 'C08'], 'xz', 182, 170, 0.8, '', '', 175)
vlabel(ax, 182, 102, 'LLC POWER BOARD — rear side (seen through board)', 'Q1/Q2 TO-247, 24 × SR SuperSO8 under Cu spreaders')
mp3 = layout(['E01', 'E02', 'E03', 'E04', 'E05', 'E06', 'E07', 'E08', 'E09'], 'xz', 290, 220, 0.8, '', '', 154)
vlabel(ax, 290, 176, 'CCU BOARD E01', '116 × 92 mm · 4L · scale 1:1.25')
dim(ax, mp3(-58, 200), mp3(58, 200), 4, '116', horizontal=True); dim(ax, mp3(58, 108), mp3(58, 200), 4, '92', horizontal=False)
mp4 = layout(['E11', 'E12', 'E13'], 'xz', 375, 220, 0.8, '', '', 205)
vlabel(ax, 375, 176, 'HMI BOARD E11', '56 × 80 mm')
mp5 = layout(['B0'], 'xy', 300, 115, 0.8, '', '', 0)
vlabel(ax, 300, 70, 'HV JUNCTION BOARD B01 (top view)', '102 × 92 mm · creepage ≥ 5 mm')
note(ax, 16, 52, ['Item codes refer to M-003 parts list / BOM.xlsx. Outlines are extracted from the 3D model (component envelopes).',
                  'Primary (HV) and secondary (LV) copper separated by ≥ 8 mm slot under T1/T2 (reinforced, IEC 62477-1); SR loop area minimised; Kelvin shunt routing.'], fs=5.6)
save(fig, OUT + 'M-005_electronics_layout')

# merge
from pypdf import PdfWriter
import glob
w = PdfWriter()
for f in sorted(glob.glob(OUT + 'M-00*.pdf')):
    w.append(f)
w.add_metadata({'/Title': 'CCS2 to LEV DC Active Adapter - Mechanical Blueprints', '/Author': 'Sahil Shakoor'})
w.write(OUT + 'Blueprints_M-001_to_M-005.pdf')
print('ok')
