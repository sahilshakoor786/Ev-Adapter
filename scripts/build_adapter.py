"""
CCS2 -> LEV DC (Type 6 / Ola S1) Active Charging Adapter  --  procedural Blender model
Units: 1 BU = 1 mm.  Axis: +Z = adapter axis (CCS2 face at z=0 facing -Z, Type 6 head at top facing +Z),
-Y = front (display side), +Y = rear (heatsink / vents), +X = latch side.
Run:  python3 build_adapter.py -- <out.blend> <parts.json>
"""
import sys, math, json
sys.path.insert(0, '/home/claude/scripts')
import bpy, bmesh
from mathutils import Vector, Matrix, Euler
from geo import *

args = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else ['/home/claude/project/model/adapter.blend', '/home/claude/project/model/parts.json']
OUT_BLEND, OUT_JSON = args[0], args[1]

# ------------------------------------------------------------------ scene reset
for o in list(bpy.data.objects):
    bpy.data.objects.remove(o)
for c in list(bpy.data.collections):
    bpy.data.collections.remove(c)
for m in list(bpy.data.meshes):
    bpy.data.meshes.remove(m)
sc = bpy.context.scene
sc.unit_settings.system = 'METRIC'
sc.unit_settings.scale_length = 0.001
sc.unit_settings.length_unit = 'MILLIMETERS'
sc['explode'] = 0.0

# ------------------------------------------------------------------ materials
M = dict(
    housing=mat('Housing_PC-ABS_Graphite', (0.045, 0.05, 0.056), rough=0.42, coat=0.2),
    housing_accent=mat('Accent_Orange', (0.95, 0.38, 0.04), rough=0.35),
    tpe=mat('TPE_Grip_Black', (0.018, 0.018, 0.02), rough=0.85),
    inlet=mat('Inlet_PA66GF_Black', (0.035, 0.036, 0.04), rough=0.55),
    insul_white=mat('Insulator_White', (0.82, 0.82, 0.8), rough=0.5),
    insul_grey=mat('Insulator_Grey', (0.35, 0.36, 0.38), rough=0.55),
    silver=mat('Contact_Silver', (0.92, 0.92, 0.9), metallic=1.0, rough=0.18),
    copper=mat('Copper', (0.95, 0.52, 0.32), metallic=1.0, rough=0.28),
    tin=mat('Tin_Leads', (0.78, 0.78, 0.76), metallic=1.0, rough=0.3),
    alu=mat('Aluminium_6061', (0.78, 0.79, 0.8), metallic=1.0, rough=0.38),
    alu_dark=mat('Aluminium_Anodised_Black', (0.06, 0.06, 0.065), metallic=0.8, rough=0.45),
    steel=mat('Steel_Zinc', (0.62, 0.63, 0.64), metallic=1.0, rough=0.32),
    pcb_green=mat('PCB_FR4_Green', (0.03, 0.2, 0.09), rough=0.4),
    pcb_black=mat('PCB_FR4_Black', (0.02, 0.025, 0.03), rough=0.38),
    ic=mat('IC_Mold_Black', (0.03, 0.03, 0.035), rough=0.5),
    ferrite=mat('Ferrite_Core', (0.12, 0.12, 0.13), rough=0.7),
    bobbin=mat('Bobbin_PBT_Beige', (0.75, 0.68, 0.52), rough=0.6),
    film_cap=mat('Film_Cap_Yellow', (0.95, 0.72, 0.1), rough=0.5),
    film_cap_blue=mat('Film_Cap_Blue', (0.08, 0.22, 0.6), rough=0.5),
    ecap=mat('ECap_Sleeve_Blue', (0.05, 0.15, 0.45), rough=0.4),
    ecap_top=mat('ECap_Top_Alu', (0.7, 0.72, 0.75), metallic=0.9, rough=0.3),
    relay=mat('Relay_Case_Black', (0.04, 0.04, 0.045), rough=0.55),
    relay_white=mat('Relay_Case_White', (0.88, 0.88, 0.86), rough=0.5),
    fuse=mat('Fuse_Ceramic', (0.92, 0.9, 0.85), rough=0.6),
    hv_orange=mat('HV_Cable_Orange', (0.95, 0.35, 0.02), rough=0.5),
    red=mat('Cable_Red', (0.7, 0.03, 0.03), rough=0.5),
    black=mat('Cable_Black', (0.02, 0.02, 0.02), rough=0.5),
    grey_cable=mat('Cable_Grey', (0.25, 0.26, 0.28), rough=0.6),
    cell_wrap=mat('Cell_Wrap_Teal', (0.0, 0.42, 0.45), rough=0.35),
    rubber=mat('Silicone_Seal', (0.05, 0.05, 0.05), rough=0.9),
    rubber_red=mat('Silicone_Seal_Red', (0.55, 0.06, 0.04), rough=0.8),
    thermal_pad=mat('Thermal_Pad_Grey', (0.55, 0.57, 0.6), rough=0.9),
    glass=mat('OLED_Glass', (0.01, 0.01, 0.012), rough=0.05),
    lightpipe=mat('LightPipe_Emissive_Cyan', (0.2, 0.85, 0.95), rough=0.2, emit=(0.15, 0.9, 1.0), emit_strength=3.0),
    led=mat('LED_Emissive_Green', (0.1, 1.0, 0.3), emit=(0.1, 1.0, 0.3), emit_strength=4.0),
    fan=mat('Fan_PBT_Black', (0.03, 0.03, 0.03), rough=0.6),
    label=mat('Label_White', (0.9, 0.9, 0.9), rough=0.6),
    gold=mat('Gold_Pads', (0.95, 0.75, 0.3), metallic=1.0, rough=0.25),
)

# OLED UI texture (emissive)
def make_oled_material():
    try:
        from PIL import Image, ImageDraw, ImageFont
        W, H = 256, 128
        im = Image.new('RGB', (W, H), (0, 0, 0))
        d = ImageDraw.Draw(im)
        try:
            f1 = ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf', 30)
            f2 = ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf', 16)
        except Exception:
            f1 = f2 = ImageFont.load_default()
        cyan = (90, 230, 255)
        d.text((8, 4), 'CHARGING', font=f2, fill=cyan)
        d.text((150, 4), 'SOC 63%', font=f2, fill=cyan)
        d.text((8, 30), '3.12 kW', font=f1, fill=(255, 255, 255))
        d.text((8, 74), '52.4 V   59.6 A', font=f2, fill=cyan)
        d.text((8, 100), 'IN 366 V  |  T 41°C', font=f2, fill=(160, 170, 180))
        d.rectangle((150, 30, 248, 62), outline=cyan, width=2)
        d.rectangle((153, 33, 153 + int(92 * 0.63), 59), fill=cyan)
        path = '/home/claude/project/model/oled_ui.png'
        im.save(path)
        img = bpy.data.images.load(path)
        img.pack()
        m = bpy.data.materials.new('OLED_Display_UI')
        m.use_nodes = True
        nt = m.node_tree
        b = nt.nodes['Principled BSDF']
        tex = nt.nodes.new('ShaderNodeTexImage')
        tex.image = img
        nt.links.new(tex.outputs['Color'], b.inputs['Base Color'])
        nt.links.new(tex.outputs['Color'], b.inputs['Emission Color'])
        b.inputs['Emission Strength'].default_value = 2.5
        b.inputs['Roughness'].default_value = 0.1
        m.diffuse_color = (0.1, 0.5, 0.6, 1)
        return m
    except Exception as e:
        print('OLED texture failed', e)
        return M['led']
M['oled'] = make_oled_material()

# ------------------------------------------------------------------ collections
ROOT = coll('CCS2_to_LEV_Adapter')
SUB = {
    'A': ('A_CCS2_Inlet', 'CCS2 Vehicle Inlet Module'),
    'B': ('B_HV_Input_Junction', 'HV Input Junction (fuse, contactors, precharge, EMI)'),
    'C': ('C_LLC_Power_Stage', 'Isolated LLC DC-DC Power Stage 3.3 kW'),
    'D': ('D_Thermal_Chassis', 'Chassis & Thermal Management'),
    'E': ('E_Control_Electronics', 'Charge Control Unit & HMI electronics'),
    'F': ('F_Housing', 'Housing & HMI'),
    'G': ('G_Neck_AuxPower', 'Handle, Aux Battery & Status Ring'),
    'H': ('H_Type6_Connector', 'Type 6 / LEVDC Connector Head'),
    'I': ('I_Harness_Fasteners', 'Wiring Harness & Fasteners'),
}
C = {k: coll(v[0], ROOT) for k, v in SUB.items()}

REG = []

def reg(ob, sub, item, name, pn, desc, ex1, ex2=(0, 0, 0), qty=1, smooth_angle=None, origin=True):
    if origin:
        me = ob.data
        if len(me.vertices):
            xs = [v.co for v in me.vertices]
            mn = Vector((min(v.x for v in xs), min(v.y for v in xs), min(v.z for v in xs)))
            mx = Vector((max(v.x for v in xs), max(v.y for v in xs), max(v.z for v in xs)))
            c = (mn + mx) / 2
            me.transform(Matrix.Translation(-c))
            ob.location = c
    if smooth_angle:
        set_smooth_by_angle(ob, smooth_angle)
    ob['item'] = item
    ob['part_name'] = name
    ob['part_no'] = pn
    ob['description'] = desc
    ob['subsystem'] = SUB[sub][1]
    ob['subsystem_code'] = sub
    ob['qty'] = qty
    ob['ex1'] = list(ex1)
    ob['ex2'] = list(ex2)
    ob['base'] = list(ob.location)
    REG.append(ob)
    return ob

def new_bm():
    return bmesh.new()

# ================================================================== A. CCS2 INLET (z 0..66)
EX_A = (0, 0, -190)
T2 = Vector((15, 0))      # Type 2 section center
DCc = Vector((-28, 0))    # DC section center
T2_PINS = {  # (u along +x, v along y) relative to T2 center; diameter; populated?
    'CP': ((13.9, -8.0), 3.0, True), 'PP': ((13.9, 8.0), 3.0, True),
    'N': ((0.0, -14.0), 6.0, False), 'PE': ((0.0, 0.0), 6.0, True), 'L1': ((0.0, 14.0), 6.0, False),
    'L3': ((-11.2, -8.0), 6.0, False), 'L2': ((-11.2, 8.0), 6.0, False),
}
DC_PINS = {'DC-': (DCc.x, -13.5), 'DC+': (DCc.x, 13.5)}

inlet_outer = superellipse(70, 52, n=6, N=128)
inlet_rear = superellipse(63, 46, n=6, N=128)
t2_cav = d_shape(28.25, 24.5, N=72, dx=T2.x)
dc_cav = stadium(27, 23, N=20, dx=DCc.x, axis='y')
def well(d):
    return 5.5 + d if d > 4 else 4.0 + d
t2_wells = [circle(well(d) / 2, 28, T2.x + u, v) for (u, v), d, pop in T2_PINS.values()]
dc_wells = [circle(8.0, 32, x, y) for x, y in DC_PINS.values()]
latch_notch = rrect(10, 16, 2, dx=47, dy=0)

bm = new_bm()
prism_bm(bm, inlet_outer, 0, 10, holes=[t2_cav, dc_cav, latch_notch])
prism_bm(bm, inlet_outer, 10, 26, holes=[t2_cav, dc_cav])
prism_bm(bm, inlet_outer, 26, 30, holes=[dc_cav] + t2_wells)
prism_bm(bm, inlet_outer, 30, 42, holes=t2_wells + dc_wells)
prism_bm(bm, inlet_outer, 42, 48)
prism_bm(bm, inlet_rear, 48, 64, holes=[circle(3.0, 16, x, y) for x, y in DC_PINS.values()])
# mounting bosses on rear
for sx in (-1, 1):
    for sy in (-1, 1):
        bm_cyl(bm, 5.0, 2.0, (sx * 52, sy * 36, 65), segs=20)
ob = obj_from_bm('A01_Inlet_Housing', bm, C['A'], [M['inlet']])
reg(ob, 'A', 'A01', 'CCS2 vehicle inlet housing (DC-only, IEC 62196-3 config FF)',
    'PA66-GF30 UL94 V-0, moulded', 'Mating face for CCS2 charging connector; Type 2 section (CP, PP, PE populated; L1-L3/N unpopulated) + 2 DC wells; latch pocket for gun hook',
    EX_A, (0, 0, -90), smooth_angle=30)

# contact pins
def pin_mesh(name, x, y, r, z_tip, z_rear, tip_len, coll_, mats):
    bm = new_bm()
    bm_cyl(bm, r, z_rear - (z_tip + tip_len), (x, y, (z_rear + z_tip + tip_len) / 2), segs=24, mat_index=0)
    bm_cyl(bm, r * 0.98, tip_len, (x, y, z_tip + tip_len / 2), segs=24, mat_index=1)          # insulating tip cap
    bm_cyl(bm, r * 1.25, 12, (x, y, z_rear - 6), segs=24, mat_index=0)                       # crimp barrel
    bm_cyl(bm, r * 1.6, 1.2, (x, y, z_rear - 16), segs=24, mat_index=0)                      # retention collar
    return obj_from_bm(name, bm, coll_, mats)

for nm, (x, y) in DC_PINS.items():
    ob = pin_mesh('A02_Pin_' + nm.replace('+', 'pos').replace('-', 'neg'), x, y, 4.0, 8.0, 64.0, 3.0, C['A'], [M['silver'], M['insul_white']])
    reg(ob, 'A', 'A02', 'DC power contact pin Ø8 mm (%s)' % nm, 'CuZn, Ag-plated, Ø8 mm, 80 A', 'DC%s power contact; insulating touch-protection tip; crimp to 6 mm² HV lead' % nm[-1], EX_A, (0, 0, 0), qty=1)
for nm, ((u, v), d, pop) in T2_PINS.items():
    if not pop:
        continue
    zt = 6.0 if nm == 'PE' else 9.0
    ob = pin_mesh('A03_Pin_' + nm, T2.x + u, v, d / 2, zt, 64.0, 2.5, C['A'], [M['silver'], M['insul_white']])
    desc = {'PE': 'Protective earth contact Ø6 mm (first-make / last-break)', 'CP': 'Control Pilot contact Ø3 mm (PWM + HomePlug GreenPHY PLC)', 'PP': 'Proximity Pilot contact Ø3 mm (plug presence, ~1.5 kΩ in CCS2 plug)'}[nm]
    reg(ob, 'A', 'A03', desc, 'CuZn, Ag-plated', desc, EX_A, (0, 0, 0))

# PT1000 sensors clipped on DC pins
for nm, (x, y) in DC_PINS.items():
    bm = new_bm()
    sgn = 1 if y > 0 else -1
    bm_box(bm, (7, 4.5, 9), (x - 7, y, 52), bevel=0.8, mat_index=0)
    bm_tube(bm, 5.4, 4.1, 5, (x, y, 52), segs=24, mat_index=1)
    bm_box(bm, (1.2, 0.6, 9), (x - 7, y + 1, 60.5), mat_index=2)
    bm_box(bm, (1.2, 0.6, 9), (x - 7, y - 1, 60.5), mat_index=2)
    ob = obj_from_bm('A04_PT1000_' + nm.replace('+', 'pos').replace('-', 'neg'), bm, C['A'], [M['insul_white'], M['copper'], M['tin']])
    reg(ob, 'A', 'A04', 'PT1000 temperature sensor on DC contact', 'Pt1000 Class B (IEC 60751), clip-on', 'Monitors DC pin temperature; derate >90 °C, stop >105 °C', EX_A, (-25, 0, 0))

ob = text_mesh('A09_Inlet_Rating_Label', 'CCS2  DC 500 V  25 A', 5.0, Vector((0, -52.4, 24)), (math.pi / 2, 0, 0), C['A'], M['label'], extrude=0.15)
reg(ob, 'A', 'A09', 'Inlet rating marking', 'Laser marking', 'IEC 62196 rating marking', EX_A, (0, 0, -90))
# lock actuator (motor + lock bolt) at +X
bm = new_bm()
bm_box(bm, (18, 30, 22), (53, 0, 75), bevel=2.0, mat_index=0)
bm_cyl(bm, 7, 14, (53, -15 - 7, 77), rot=(math.pi / 2, 0, 0), segs=24, mat_index=1)   # motor can
bm_box(bm, (6, 16, 9), (53, 12, 89), bevel=1, mat_index=0)                              # connector
bm_box(bm, (22, 4, 4), (53, 12, 66), mat_index=0)
ob = obj_from_bm('A05_Inlet_Lock_Actuator', bm, C['A'], [M['relay'], M['steel']])
reg(ob, 'A', 'A05', 'Inlet locking actuator 12 V (motor + feedback switch)', '12 V DC motor actuator, IEC 62196-3 lock', 'Locks CCS2 gun latch during DC charging (DIN 70121 requirement); position feedback to CCU', EX_A, (60, 0, 25))
bm = new_bm()
bm_cyl(bm, 2.5, 58, (47, 0, 35), segs=20)
bm_cyl(bm, 3.5, 3, (47, 0, 64), segs=20)
ob = obj_from_bm('A06_Lock_Bolt', bm, C['A'], [M['steel']])
reg(ob, 'A', 'A06', 'Lock bolt Ø5 mm', 'Stainless steel 1.4305', 'Driven by actuator into latch pocket, blocks gun hook', EX_A, (60, 0, -10))

# inlet radial seal (between inlet and housing skirt)
ob = prism('A07_Inlet_Radial_Seal', superellipse(70.85, 52.85, 6, 128), 43.5, 47.5, C['A'], [M['rubber_red']], holes=[superellipse(70.02, 52.02, 6, 128)])
reg(ob, 'A', 'A07', 'Inlet radial seal', 'Silicone 50 ShA, IP54', 'Seals inlet to housing skirt', EX_A, (0, 0, 70))

# inlet signal connector
bm = new_bm()
bm_box(bm, (20, 10, 12), (52, 30, 70.5), bevel=1, mat_index=0)
for i in range(6):
    bm_box(bm, (1.2, 1.2, 4), (44.5 + i * 3, 30, 63.5), mat_index=1)
ob = obj_from_bm('A08_Inlet_Signal_Connector', bm, C['A'], [M['relay_white'], M['tin']])
reg(ob, 'A', 'A08', 'Inlet signal connector 6-pos', 'TE Micro MATE-N-LOK 6-pos', 'CP, PP, PT1000 ×2, lock motor, lock feedback to CCU', EX_A, (0, 25, 20))

# ================================================================== D. CHASSIS & THERMAL
EX_D = (0, 0, 0)
plate_holes = [stadium(27, 14, 12, DCc.x, 0, 'y'), rrect(22, 12, 2, 52, 30), rrect(20, 34, 3, 53, 0)]
ob = prism('D01_Chassis_Base_Plate', superellipse(66, 48, 6, 128), 66, 70, C['D'], [M['alu']], holes=plate_holes)
reg(ob, 'D', 'D01', 'Chassis base plate 4 mm', 'Al 6061-T6, 4 mm, CNC', 'Structural base; bolts to inlet (4× M4) and carries brackets, HV junction board', (0, 0, -120))

for sx in (-1, 1):
    bm = new_bm()
    prism_bm(bm, rrect(48, 180, 4), -1, 1, holes=[rrect(30, 40, 4, 0, -40), rrect(30, 40, 4, 0, 10), rrect(30, 40, 4, 0, 60)])
    bmesh.ops.transform(bm, matrix=Matrix.Translation((sx * 64, -14, 160)) @ Euler((math.pi / 2, 0, math.pi / 2), 'XYZ').to_matrix().to_4x4(), verts=bm.verts)
    bm_box(bm, (5, 48, 2), (sx * 67.2, -14, 71), mat_index=0)
    ob = obj_from_bm('D02_Side_Bracket_' + ('L' if sx < 0 else 'R'), bm, C['D'], [M['alu']])
    reg(ob, 'D', 'D02', 'Side bracket 2 mm', 'Al 5052, 2 mm sheet, bent', 'Holds LLC board, CCU board and heatsink; ties to base plate', (sx * 70, 0, 0))

# heatsink
bm = new_bm()
bm_box(bm, (116, 6, 126), (0, 14, 171), mat_index=0)
for i in range(19):
    x = -54 + i * 6
    lim = 53 * (1 - (abs(x) / 72) ** 4.5) ** (1 / 4.5) - 3
    top = min(50.0, lim)
    bm_box(bm, (1.6, top - 17, 126), (x, (17 + top) / 2, 171), mat_index=0)
ob = obj_from_bm('D03_Heatsink', bm, C['D'], [M['alu_dark']])
reg(ob, 'D', 'D03', 'Extruded fin heatsink 116×126 mm', 'Al 6063-T5 extrusion, black anodised', 'Cools primary MOSFETs and SR copper spreaders; vertical fin channels, forced air', (0, 120, 0))

# thermal pads
bm = new_bm()
bm_box(bm, (100, 1.4, 56), (0, 10.3, 175), mat_index=0)
bm_box(bm, (44, 1.0, 30), (-35, 10.5, 126), mat_index=0)
ob = obj_from_bm('D04_Thermal_Pads', bm, C['D'], [M['thermal_pad']])
reg(ob, 'D', 'D04', 'Thermal interface pads', 'Gap pad 3 W/mK, 1.0–1.5 mm, 6 kV', 'Electrically isolating thermal path SR plates/MOSFETs → heatsink', (0, 60, 0))

# fans
def fan(name, cx, cy, z0):
    bm = new_bm()
    prism_bm(bm, rrect(40, 40, 3, cx, cy), z0, z0 + 15, holes=[circle(19, 48, cx, cy)] + [circle(1.75, 12, cx + sx * 16, cy + sy * 16) for sx in (-1, 1) for sy in (-1, 1)], mat_index=0)
    bm_cyl(bm, 8.5, 13, (cx, cy, z0 + 7.5), segs=32, mat_index=0)
    for k in range(7):
        a = 2 * math.pi * k / 7
        bm_box(bm, (10, 1.0, 9), (cx + 13 * math.cos(a), cy + 13 * math.sin(a), z0 + 7.5), rot=(0.55, 0, a + math.pi / 2), mat_index=0)
    for k in range(4):
        a = math.pi / 4 + k * math.pi / 2
        bm_box(bm, (17, 2.0, 1.5), (cx + 11 * math.cos(a), cy + 11 * math.sin(a), z0 + 0.75), rot=(0, 0, a), mat_index=0)
    bm_box(bm, (14, 3, 1), (cx, cy - 19, z0 + 14.5), mat_index=1)
    return obj_from_bm(name, bm, C['D'], [M['fan'], M['label']])
for i, sx in enumerate((-1, 1)):
    ob = fan('D05_Fan_%d' % (i + 1), sx * 24, 31, 236)
    reg(ob, 'D', 'D05', 'Axial fan 40×40×15 mm 12 V PWM', '40×40×15 mm, 12 V, 4-wire PWM + tach, IP55', 'Draws air from rear-bottom intake up through heatsink fins, exhausts at shoulder grille', (0, 120, 80), (0, 0, 22))
bm = new_bm()
prism_bm(bm, rrect(96, 40, 6, 0, 30.5), 251.1, 253.1, holes=[circle(19, 40, sx * 24, 31) for sx in (-1, 1)])
ob = obj_from_bm('D06_Fan_Bracket', bm, C['D'], [M['alu']])
reg(ob, 'D', 'D06', 'Fan bracket / air duct plate', 'Al 5052, 2 mm', 'Mounts fans, seals fin channel to fan inlets', (0, 120, 80), (0, 0, 45))

# ================================================================== B. HV INPUT JUNCTION (z 74..104)
EX_B = (0, 0, -60)
hvb_outline = [p for p in superellipse(62, 46, 6, 96) if p[0] < 40.5]
hvb_outline = [(min(x, 40), y) for x, y in superellipse(62, 46, 6, 96)]
ob = prism('B01_HV_Junction_PCB', hvb_outline, 74, 75.6, C['B'], [M['pcb_green']])
reg(ob, 'B', 'B01', 'HV junction PCB (2 oz Cu, 4-layer)', 'FR4 TG170, 2 oz, creepage ≥5 mm @ 500 V', 'Carries input fuse, contactors, precharge, EMI filter, HV sensing dividers', EX_B)
Z0 = 75.65
# fuse F1 10x38 with bolt-down clips
bm = new_bm()
bm_cyl(bm, 5.15, 26, (-34, 0, Z0 + 9), rot=(math.pi / 2, 0, 0), segs=32, mat_index=0)
for sy in (-1, 1):
    bm_cyl(bm, 5.3, 6, (-34, sy * 16, Z0 + 9), rot=(math.pi / 2, 0, 0), segs=32, mat_index=1)
    bm_box(bm, (12, 4, 10), (-34, sy * 21, Z0 + 5), bevel=0.5, mat_index=1)
ob = obj_from_bm('B02_HV_Fuse_F1', bm, C['B'], [M['fuse'], M['copper']])
reg(ob, 'B', 'B02', 'HV input fuse F1 20 A 1000 VDC 10×38 mm', 'Littelfuse 828 series 10×38 mm, 1000 VDC (or Eaton Bussmann EKM10)', 'Short-circuit protection of DC+ input path', EX_B, (0, 0, 25))
# contactors K1, K2 (FCL FTR-E1)
for i, x in enumerate((-4, 18)):
    bm = new_bm()
    bm_box(bm, (20, 32, 26), (x, -24, Z0 + 13), bevel=1.2, mat_index=0)
    bm_box(bm, (14, 20, 0.3), (x, -24, Z0 + 26.15), mat_index=1)
    ob = obj_from_bm('B03_Contactor_K%d' % (i + 1), bm, C['B'], [M['relay'], M['label']])
    reg(ob, 'B', 'B03', 'HV main relay K%d (DC%s) 30 A 450 VDC' % (i + 1, '+' if i == 0 else '−'), 'FCL (Fujitsu) FTR-E1 series, 12 V coil', 'Isolates DC-link from inlet; open during CableCheck, closed after PreCharge', EX_B, (0, 0, 25))
# precharge relay K3 (Omron G9KJ 37.2 x 17 x 25.5)
bm = new_bm()
bm_box(bm, (37.2, 17, 25.5), (2, 24, Z0 + 12.75), bevel=1.0, mat_index=0)
bm_box(bm, (20, 10, 0.3), (2, 24, Z0 + 25.6), mat_index=1)
ob = obj_from_bm('B04_Precharge_Relay_K3', bm, C['B'], [M['relay_white'], M['label']])
reg(ob, 'B', 'B04', 'Precharge relay K3', 'Omron G9KJ (PCB, 1500 VDC precharge type)', 'Connects DC-link via precharge resistor before K1/K2 close', EX_B, (0, 0, 25))
# precharge resistor on mini heatsink
bm = new_bm()
bm_box(bm, (14, 10, 18), (28, 26, Z0 + 9), mat_index=1)
for k in range(5):
    bm_box(bm, (1.2, 10, 18), (22 + k * 3, 32, Z0 + 9), mat_index=1)
bm_box(bm, (10, 4.5, 15), (28, 19.5, Z0 + 10), mat_index=0)
ob = obj_from_bm('B05_Precharge_Resistor', bm, C['B'], [M['ic'], M['alu']])
reg(ob, 'B', 'B05', 'Precharge resistor 100 Ω 35 W (TO-220)', 'Thick-film power resistor TO-220, 100 Ω', 'Limits inrush into 30 µF DC-link: τ = 3 ms, Ipk 4.2 A', EX_B, (0, 0, 25))
# EMI common mode choke
bm = new_bm()
bm_torus(bm, 9, 4.5, (-52, 24, Z0 + 14), rot=(0, math.pi / 2, 0), seg=48, mseg=14, mat_index=0)
for k in range(14):
    a = 2 * math.pi * k / 14
    if abs(math.cos(a)) < 0.3:
        continue
    bm_torus(bm, 5.3, 0.85, (-52, 24 + 9 * math.cos(a), Z0 + 14 + 9 * math.sin(a)), rot=(math.pi / 2, 0, 0), seg=12, mseg=6, mat_index=1)
bm_box(bm, (8, 24, 3), (-52, 24, Z0 + 1.5), mat_index=2)
ob = obj_from_bm('B06_EMI_CM_Choke', bm, C['B'], [M['ferrite'], M['copper'], M['ic']])
reg(ob, 'B', 'B06', 'EMI common-mode choke 2×1 mH 20 A', 'Nanocrystalline toroid CM choke', 'Attenuates conducted emissions back into CCS charger (IEC 61851-21-2)', EX_B, (0, 0, 25))
# X / Y capacitors
bm = new_bm()
for i, x in enumerate((-13, 6)):
    bm_box(bm, (18, 9, 15), (x, 38.5, Z0 + 7.5), bevel=0.6, mat_index=0)
for i, (x, y) in enumerate(((36, -30), (36, -14))):
    bm_cyl(bm, 5, 3, (x, y, Z0 + 9), rot=(0, math.pi / 2, 0), segs=24, mat_index=1)
ob = obj_from_bm('B07_EMI_X_Y_Capacitors', bm, C['B'], [M['film_cap'], M['film_cap_blue']])
reg(ob, 'B', 'B07', 'EMI X-caps 0.47 µF/630 V + Y-caps 2.2 nF Y2', 'MKP X2 film + ceramic Y2', 'Differential and common-mode filtering (Y-cap total kept small for CCS isolation monitor)', EX_B, (0, 0, 25))
# HV sense module (isolated amplifier + divider)
bm = new_bm()
bm_box(bm, (7.5, 10.3, 2.6), (-48, -10, Z0 + 1.3), bevel=0.3, mat_index=0)
bm_box(bm, (7.5, 10.3, 2.6), (-48, -26, Z0 + 1.3), bevel=0.3, mat_index=0)
for k in range(8):
    bm_box(bm, (6.3, 3.1, 0.6), (-32 + (k % 4) * 2.4, -38 + (k // 4) * 8, Z0 + 0.3), rot=(0, 0, math.pi / 2), mat_index=1)
ob = obj_from_bm('B08_HV_Sense_Isolated_Amps', bm, C['B'], [M['ic'], M['insul_grey']])
reg(ob, 'B', 'B08', 'HV voltage sensing (inlet + DC-link)', 'TI AMC3330 isolated amplifier ×2 + 4 MΩ divider strings', 'Inlet & DC-link voltage for PreCharge match and welding detection', EX_B, (0, 0, 25))

# ================================================================== C. LLC POWER STAGE (board x-z plane at y 3.4..5.0)
EX_C = (0, 0, 0)
PCB_Y0, PCB_Y1 = 3.4, 5.0      # front face y0, rear face y1
FRONT = (0, -35, 0)
REAR = (0, 28, 0)
ob = prism('C01_LLC_Main_PCB', rrect(120, 142, 4), -0.8, 0.8, C['C'], [M['pcb_green']], holes=[circle(1.6, 12, sx * 55, sz) for sx in (-1, 1) for sz in (-64, 0, 64)])
ob.data.transform(Euler((math.pi / 2, 0, 0)).to_matrix().to_4x4())
ob.data.transform(Matrix.Translation((0, (PCB_Y0 + PCB_Y1) / 2, 175)))
reg(ob, 'C', 'C01', 'LLC power board (4-layer, 3 oz outer)', 'FR4 TG170, 4L, 3 oz, 120×142 mm', 'Half-bridge LLC primary, transformers, synchronous rectifier, output filter, output SSR', EX_C)

def front_box(bm, sx, sy_h, sz, x, z, bevel=0.5, mi=0):
    bm_box(bm, (sx, sy_h, sz), (x, PCB_Y0 - sy_h / 2, z), bevel=bevel, mat_index=mi)
def rear_box(bm, sx, sy_h, sz, x, z, bevel=0.2, mi=0):
    bm_box(bm, (sx, sy_h, sz), (x, PCB_Y1 + sy_h / 2, z), bevel=bevel, mat_index=mi)

# DC-link film capacitors ×2 (low row)
for i, x in enumerate((-36, 10)):
    bm = new_bm()
    front_box(bm, 42, 22, 30, x, 124, bevel=1.0, mi=0)
    bm_box(bm, (30, 0.3, 12), (x, PCB_Y0 - 22.15, 124), mat_index=1)
    ob = obj_from_bm('C02_DC_Link_Film_Cap_%d' % (i + 1), bm, C['C'], [M['film_cap'], M['label']])
    reg(ob, 'C', 'C02', 'DC-link film capacitor 15 µF / 600 VDC', 'MKP DC-link film, 15 µF 600 V (TDK B3277x / KEMET C4AQ class)', 'Input bus energy storage & ripple current for LLC half-bridge', EX_C, FRONT)
# resonant capacitors Cr (split, 2 × 235 nF)
for i, x in enumerate((44, 52)):
    bm = new_bm()
    front_box(bm, 7, 16, 26, x, 124, bevel=0.6, mi=0)
    ob = obj_from_bm('C03_Resonant_Cap_Cr%d' % (i + 1), bm, C['C'], [M['film_cap_blue']])
    reg(ob, 'C', 'C03', 'Resonant capacitor Cr 235 nF / 1000 V (split)', 'Polypropylene MKP, high-current resonant type', 'Split resonant capacitor; Cr total 470 nF, fr ≈ 72 kHz with Lr 10.5 µH', EX_C, FRONT)

# PQ35/28 transformers T1,T2 and resonant inductor Lr (mid row) — axis along -y
def pq_core(name, x, z, w=35.1, d=32.0, h=28.0, half=False, item='C04', title='', pn='', desc=''):
    bm = new_bm()
    hh = h / 2 if half else h
    y_top = PCB_Y0 - hh
    plate = 5.5
    # bottom plate (near pcb) and top plate
    bm_box(bm, (w, plate, d), (x, PCB_Y0 - 1.5 - plate / 2, z), bevel=0.6, mat_index=0)
    bm_box(bm, (w, plate, d), (x, y_top + plate / 2, z), bevel=0.6, mat_index=0)
    # outer legs (±x)
    for sx in (-1, 1):
        bm_box(bm, (7, hh - 2 * plate, d * 0.62), (x + sx * (w / 2 - 3.5), (PCB_Y0 - 1.5 + y_top) / 2 - 0.75, z), mat_index=0)
    # center post
    bm_cyl(bm, 7.2, hh - 2 * plate, (x, (PCB_Y0 - 1.5 + y_top) / 2 - 0.75, z), rot=(math.pi / 2, 0, 0), segs=32, mat_index=0)
    # bobbin + winding
    wl = hh - 2 * plate - 0.6
    bm_tube(bm, 12.8, 8.0, wl, (x, (PCB_Y0 - 1.5 + y_top) / 2 - 0.75, z), rot=(math.pi / 2, 0, 0), segs=40, mat_index=1)
    bm_tube(bm, 13.6, 12.6, wl + 0.4, (x, (PCB_Y0 - 1.5 + y_top) / 2 - 0.75, z), rot=(math.pi / 2, 0, 0), segs=40, mat_index=2)
    # pins
    for k in range(6):
        bm_box(bm, (0.8, 4, 0.8), (x - 10 + k * 4, PCB_Y0 - 1, z - d / 2 + 1.5), mat_index=3)
    ob = obj_from_bm(name, bm, C['C'], [M['ferrite'], M['copper'], M['bobbin'], M['tin']])
    return ob
for i, x in enumerate((-40, -2)):
    ob = pq_core('C04_LLC_Transformer_T%d' % (i + 1), x, 178)
    reg(ob, 'C', 'C04', 'LLC transformer T%d PQ35/28 (parallel pair)' % (i + 1), 'PQ35/28 ferrite (DMR95/N97), Np:Ns = 14:4, triple-insulated Litz primary, Cu-foil secondary', 'Galvanic isolation (reinforced, 4 kV) & 7:1 voltage step-down at resonance (with half-bridge)', EX_C, FRONT)
ob = pq_core('C05_Resonant_Inductor_Lr', 38, 178, half=True)
reg(ob, 'C', 'C05', 'Resonant inductor Lr 10.5 µH', 'PQ35 half-core, 6 turns Litz 175×0.1 mm', 'Series resonant inductance; sets ZVS & gain curve', EX_C, FRONT)

# primary MOSFETs (rear, TO-247 flat on heatsink)
for i, x in enumerate((-45, -25)):
    bm = new_bm()
    bm_box(bm, (15.9, 5.0, 20.9), (x, 8.1, 124), bevel=0.3, mat_index=0)
    bm_box(bm, (15.9, 1.5, 6), (x, 9.85, 137), mat_index=1)
    bm_cyl(bm, 1.8, 1.6, (x, 9.85, 137), rot=(math.pi / 2, 0, 0), segs=16, mat_index=0)
    for k in (-5.45, 0, 5.45):
        bm_box(bm, (1.2, 0.6, 9), (x + k, 6.2, 109.5), mat_index=1)
    ob = obj_from_bm('C06_Primary_MOSFET_Q%d' % (i + 1), bm, C['C'], [M['ic'], M['tin']])
    reg(ob, 'C', 'C06', 'Primary half-bridge MOSFET Q%d 600 V 18 mΩ' % (i + 1), 'Infineon IPW60R018CFD7 (CoolMOS CFD7, TO-247)', 'LLC half-bridge switch, ZVS, fsw 45–250 kHz', EX_C, REAR)

# SR MOSFET array (rear, SuperSO8) under copper spreaders
bm = new_bm()
for g, gx in enumerate((-38, -14, 14, 38)):
    for k in range(6):
        rear_box(bm, 5.0, 1.0, 6.0, gx + (k % 2) * 7 - 3.5, 158 + (k // 2) * 9, mi=0)
ob = obj_from_bm('C07_SR_MOSFET_Array', bm, C['C'], [M['ic']])
reg(ob, 'C', 'C07', 'Synchronous rectifier MOSFETs ×24 (80 V, 3.7 mΩ)', 'Infineon BSC037N08NS5 (OptiMOS 5, SuperSO8) ×24', 'Full-bridge synchronous rectification of transformer secondaries (6 in parallel per leg)', EX_C, REAR, qty=24)
for i, x0 in enumerate((-26, 26)):
    bm = new_bm()
    bm_box(bm, (46, 3.6, 34), (x0, PCB_Y1 + 1.0 + 1.8, 167), bevel=0.4, mat_index=0)
    ob = obj_from_bm('C08_SR_Copper_Spreader_%d' % (i + 1), bm, C['C'], [M['copper']])
    reg(ob, 'C', 'C08', 'SR copper heat-spreader plate', 'C110 copper 3.6 mm, Ni-plated', 'Spreads SR MOSFET heat into heatsink through gap pad', EX_C, (0, 18, 0))

# output capacitors (8 × 680 µF/63 V Ø12.5×25) — high row, left
bm = new_bm()
for k in range(8):
    x = -52 + (k % 4) * 13.5
    z = 211 + (k // 4) * 14
    bm_cyl(bm, 6.25, 24, (x, PCB_Y0 - 12, z), rot=(math.pi / 2, 0, 0), segs=28, mat_index=0)
    bm_cyl(bm, 5.9, 0.6, (x, PCB_Y0 - 24.2, z), rot=(math.pi / 2, 0, 0), segs=28, mat_index=1)
ob = obj_from_bm('C09_Output_Capacitor_Bank', bm, C['C'], [M['ecap'], M['ecap_top']])
reg(ob, 'C', 'C09', 'Output capacitor bank 8 × 680 µF / 63 V', 'Low-ESR Al-electrolytic 680 µF 63 V Ø12.5×25 ×8 + 10 µF/100 V MLCC ×12', 'Output ripple filtering, hold-up for SSR switching', EX_C, FRONT, qty=8)
# output inductor (drum) + shunt + SSR MOSFETs + fuse + terminals
bm = new_bm()
bm_cyl(bm, 10, 14, (9, PCB_Y0 - 7, 213), rot=(math.pi / 2, 0, 0), segs=32, mat_index=0)
bm_tube(bm, 10.3, 6, 10, (9, PCB_Y0 - 7, 213), rot=(math.pi / 2, 0, 0), segs=32, mat_index=1)
ob = obj_from_bm('C10_Output_Filter_Inductor', bm, C['C'], [M['ferrite'], M['copper']])
reg(ob, 'C', 'C10', 'Output π-filter inductor 1 µH 70 A', 'Shielded power inductor 1 µH, 70 A sat', 'Second-stage output filter (ripple < 1 % to battery)', EX_C, FRONT)
bm = new_bm()
front_box(bm, 15, 3, 4, 20, 233, bevel=0.2, mi=0)
front_box(bm, 6, 3.5, 5, 20, 233, bevel=0.2, mi=1)
ob = obj_from_bm('C11_Output_Current_Shunt', bm, C['C'], [M['copper'], M['ic']])
reg(ob, 'C', 'C11', 'Output current shunt 100 µΩ + isolated amp', 'Isabellenhütte BVR-class 100 µΩ + TI AMC3302', 'Measures output current for CC loop & BMS reporting (6 mV @ 60 A)', EX_C, FRONT)
bm = new_bm()
for k in range(4):
    x = 32 + (k % 2) * 13
    z = 204 + (k // 2) * 14
    front_box(bm, 10, 2.3, 11.7, x, z, bevel=0.2, mi=0)
    front_box(bm, 8, 0.6, 2.2, x, z - 6.6, bevel=0, mi=1)
bm_box(bm, (5, 1.4, 6.2), (40, PCB_Y0 - 0.7, 236), bevel=0.2, mat_index=0)
ob = obj_from_bm('C12_Output_SSR_MOSFETs', bm, C['C'], [M['ic'], M['tin']])
reg(ob, 'C', 'C12', 'Output solid-state disconnect (back-to-back MOSFETs)', 'Infineon IPT015N10N5 (100 V, 1.5 mΩ, TOLL) ×4 + 2ED4820-EM smart high-side driver', 'Opens output to Type 6 pins; reverse blocking; pre-match to battery voltage', EX_C, FRONT, qty=4)
bm = new_bm()
front_box(bm, 26, 10, 9, -6, 238, bevel=1.0, mi=0)
for sx in (-1, 1):
    front_box(bm, 6, 11, 6, -6 + sx * 15.5, 238, bevel=0.3, mi=1)
ob = obj_from_bm('C13_Output_Fuse_F2', bm, C['C'], [M['fuse'], M['copper']])
reg(ob, 'C', 'C13', 'Output fuse F2 80 A 125 VDC (bolt-down)', 'Eaton Bussmann ELV-class EV fuse, 80 A, ≥125 VDC', 'Protects Type 6 output path & cables', EX_C, FRONT)
bm = new_bm()
for x, mi in ((-50, 0), (-36, 1)):
    front_box(bm, 10, 4, 10, x, 240, bevel=0.5, mi=2)
    bm_cyl(bm, 2.5, 10, (x, PCB_Y0 - 9, 240), rot=(math.pi / 2, 0, 0), segs=16, mat_index=mi)
    bm_cyl(bm, 4.6, 3, (x, PCB_Y0 - 6, 240), rot=(math.pi / 2, 0, 0), segs=6, mat_index=mi)
ob = obj_from_bm('C14_Output_Terminals', bm, C['C'], [M['red'], M['black'], M['copper']])
reg(ob, 'C', 'C14', 'Output stud terminals M5 (+ / −)', 'Press-fit M5 studs, 100 A', 'Ring-lug termination of 16 mm² output leads', EX_C, FRONT)
# control/driver section on LLC board (MCU2, gate drivers, SR drivers, aux)
bm = new_bm()
front_box(bm, 10, 1.6, 10, 22, 150, mi=0)                    # MCU2 STM32G474 LQFP64
front_box(bm, 6, 2.5, 10.3, 34, 146, mi=0)                    # 2EDS8265H
front_box(bm, 6, 2.5, 10.3, 42, 146, mi=0)                    # 2EDF7275F
front_box(bm, 6, 2.5, 10.3, 50, 146, mi=0)                    # 2EDF7275F
front_box(bm, 9, 7, 9, 8, 150, mi=1)                          # SN6505 iso transformer
front_box(bm, 4, 1.6, 5, 32, 156, mi=0)                       # AMC3330
ob = obj_from_bm('C15_Power_Controller_and_Drivers', bm, C['C'], [M['ic'], M['bobbin']])
reg(ob, 'C', 'C15', 'Power controller MCU2 + gate drivers', 'ST STM32G474RET6 (HRTIM) + Infineon 2EDS8265H (primary) + 2× 2EDF7275F (SR) + TI SN6505B iso-supply', 'Closed-loop LLC control (CC/CV), SR timing, fast protections (OCP <2 µs)', EX_C, FRONT)
# small passives on LLC board (joined)
bm = new_bm()
import random
random.seed(7)
LLC_KEEP = [(-57, -15, 109, 139), (-11, 31, 109, 139), (40, 56, 110, 138), (-58, 56, 161, 195), (-59, -5, 204, 232), (-1, 19, 203, 223),
            (26, 52, 197, 225), (-22, 11, 232, 244), (-56, -30, 234, 246), (12, 28, 230, 236), (37, 43, 232, 240), (3, 37, 140, 162)]
for k in range(140):
    x = random.uniform(-56, 56)
    z = random.uniform(104, 246)
    if any(a - 1.5 < x < b + 1.5 and c - 1.5 < z < d + 1.5 for a, b, c, d in LLC_KEEP):
        continue
    front_box(bm, random.choice((2, 3.2)), 0.8, random.choice((1.25, 1.6)), x, z, bevel=0, mi=random.choice((0, 1)))
ob = obj_from_bm('C16_LLC_Passives', bm, C['C'], [M['ic'], M['insul_grey']])
reg(ob, 'C', 'C16', 'LLC board passives (R, C, TVS)', 'SMD 0805/1206', 'Snubbers, bootstrap, sense networks, TVS', EX_C, FRONT)

# ================================================================== E. CONTROL ELECTRONICS
EX_E = (0, -120, 0)
CCU_Y0 = -38.6   # front face of CCU board (components face -y)
ob = prism('E01_CCU_PCB', rrect(116, 92, 4), -0.8, 0.8, C['E'], [M['pcb_black']], holes=[circle(1.6, 12, sx * 52, sz) for sx in (-1, 1) for sz in (-40, 40)])
ob.data.transform(Euler((math.pi / 2, 0, 0)).to_matrix().to_4x4())
ob.data.transform(Matrix.Translation((0, CCU_Y0 + 0.8, 154)))
reg(ob, 'E', 'E01', 'Charge Control Unit (CCU) PCB', 'FR4 4-layer 1.6 mm, 116×92 mm, black', 'Protocol bridge: CCS EV-side (PLC) ⇄ LEV EVSE-side (CAN); safety supervisor', EX_E)
def ccu_part(bm, sx, h, sz, x, z, mi=0, bevel=0.2):
    bm_box(bm, (sx, h, sz), (x, CCU_Y0 - h / 2, z), bevel=bevel, mat_index=mi)
E_FRONT = (0, -18, 0)
def ic_with_pins(name, w, h, x, z, n_side, item, title, pn, desc, qfn=False):
    bm = new_bm()
    ccu_part(bm, w, h, w, x, z, mi=0, bevel=0.15)
    if not qfn:
        p = (w - 2) / n_side
        for k in range(n_side):
            o = -w / 2 + 1 + p * (k + 0.5)
            for (dx, dz, sx_, sz_) in ((o, w / 2 + 0.6, 0.25, 1.2), (o, -w / 2 - 0.6, 0.25, 1.2), (w / 2 + 0.6, o, 1.2, 0.25), (-w / 2 - 0.6, o, 1.2, 0.25)):
                bm_box(bm, (sx_, 0.25, sz_), (x + dx, CCU_Y0 - 0.15, z + dz), mat_index=1)
    ob = obj_from_bm(name, bm, C['E'], [M['ic'], M['tin']])
    return reg(ob, 'E', item, title, pn, desc, EX_E, E_FRONT)
ic_with_pins('E02_MCU1_STM32G474', 10, 1.4, -18, 160, 16, 'E02', 'Main controller MCU1 (Cortex-M4F 170 MHz)', 'ST STM32G474RET6 (LQFP64, 512 kB flash, 3× FDCAN)', 'Runs CCS EV stack (SLAC, SDP, DIN 70121 / ISO 15118-2 EXI) + IS 17017-25 EVSE stack + safety state machine')
ic_with_pins('E03_PLC_Modem_QCA7005', 8, 0.9, 16, 168, 17, 'E03', 'HomePlug Green PHY PLC modem', 'Qualcomm QCA7005 (QFN68, SPI) + 25 MHz XTAL + 2 MB SPI flash', 'Power-line communication with CCS charger over CP/PE (SLAC, IPv6/TCP/EXI)', qfn=True)
bm = new_bm()
ccu_part(bm, 4.5, 3.2, 3.2, 32, 168, mi=0)        # coupling transformer CL4532
ccu_part(bm, 3.2, 1.0, 2.5, 26, 176, mi=1)        # crystal
ccu_part(bm, 5, 1.5, 4, 26, 158, mi=2)            # SPI flash
ccu_part(bm, 2, 1, 1.25, 38, 162, mi=3)
ccu_part(bm, 2, 1, 1.25, 38, 174, mi=3)
ob = obj_from_bm('E04_PLC_Coupling_Network', bm, C['E'], [M['ferrite'], M['steel'], M['ic'], M['film_cap']])
reg(ob, 'E', 'E04', 'PLC coupling network', 'CL4532A-201 RF transformer, 1 nF + 150 Ω CP coupling, 1.8 µH/1.5 nF band filter, TVS', 'Injects/receives 2–30 MHz OFDM on control pilot line', EX_E, E_FRONT)
bm = new_bm()
ccu_part(bm, 2.6, 1.1, 3.6, -4, 128, mi=0)     # diode
ccu_part(bm, 3.2, 0.6, 1.6, 2, 124, mi=1)      # 2k74
ccu_part(bm, 3.2, 0.6, 1.6, 2, 130, mi=1)      # 1k3
ccu_part(bm, 2.9, 1.0, 1.3, 8, 127, mi=0)      # MOSFET S2
ccu_part(bm, 3.2, 0.6, 1.6, 2, 136, mi=1)      # PP pull-up 330
ccu_part(bm, 8, 1.7, 6, 14, 131, mi=0)         # TLV1805 comparator / op-amp
ob = obj_from_bm('E05_CP_PP_Interface_EV_Side', bm, C['E'], [M['ic'], M['insul_grey']])
reg(ob, 'E', 'E05', 'CCS-side CP/PP interface (EV emulation)', 'Diode + 2.74 kΩ (state B) + 1.3 kΩ/2N7002 S2 (state C); PP 330 Ω pull-up to 5 V', 'Presents vehicle states B/C to the charger, measures PWM duty & PP resistance', EX_E, E_FRONT)
ic_with_pins('E06_CAN_Iso_ISO1042', 7.5, 2.4, 40, 184, 4, 'E06', 'Isolated CAN-FD transceiver (LEV side)', 'TI ISO1042BQDWVRQ1 (SOIC-8 wide, 5 kV)', 'CAN to Ola BMS via Type 6 CAN-H/CAN-L; galvanically isolated')
bm = new_bm()
ccu_part(bm, 5, 1, 6.5, -42, 126, mi=0)
for k in range(3):
    ccu_part(bm, 6.5, 1.8, 7, -46 + k * 9, 140, mi=0)
ob = obj_from_bm('E07_Lock_and_Contactor_Drivers', bm, C['E'], [M['ic']])
reg(ob, 'E', 'E07', 'Actuator & contactor drivers', 'TI DRV8874-Q1 H-bridge (inlet lock) + onsemi NCV8402 ×3 (K1/K2/K3) + VNQ7050 (solenoid/fans)', 'Drives inlet lock motor, contactor coils, head lock solenoid, fans', EX_E, E_FRONT)
bm = new_bm()
ccu_part(bm, 7, 4.5, 7, 34, 124, mi=1)      # boost inductor
ccu_part(bm, 3, 1, 3, 26, 124, mi=0)
ccu_part(bm, 6, 3.5, 6, 46, 124, mi=1)      # buck inductor
ccu_part(bm, 3, 1, 3, 46, 134, mi=0)
ccu_part(bm, 3, 1.1, 3, 34, 134, mi=0)      # LDO
ccu_part(bm, 5, 1, 5, 40, 142, mi=0)        # BQ25887
ob = obj_from_bm('E08_Aux_Power_Supply', bm, C['E'], [M['ic'], M['ferrite']])
reg(ob, 'E', 'E08', 'Auxiliary power supply', 'TI LM5157 boost 7.2→12 V, LMR38020 buck →5 V, TLV757P LDO 3.3 V, LM5164 (60 V→12 V from output bus), BQ25887 2S charger', '12 V for contactors/fans/CP; 5 V/3.3 V logic; recharges aux battery while charging', EX_E, E_FRONT)
bm = new_bm()
conn = [(-40, 197, 22, 6), (-6, 197, 18, 6), (26, 197, 14, 6), (-54, 160, 6, 18), (54, 150, 6, 22), (54, 118, 6, 12)]
for x, z, w, hgt in conn:
    ccu_part(bm, w, 7, hgt, x, z, mi=0, bevel=0.4)
ob = obj_from_bm('E09_CCU_Connectors', bm, C['E'], [M['relay_white']])
reg(ob, 'E', 'E09', 'CCU connectors (J1–J6)', 'Molex Micro-Fit 3.0 / JST GH', 'J1 inlet signals, J2 Type 6 head harness, J3 LLC link, J4 HMI, J5 aux battery, J6 fans', EX_E, E_FRONT)
bm = new_bm()
random.seed(3)
CCU_KEEP = [(-24.5, -11.5, 153.5, 166.5), (11, 21, 163, 173), (29, 41, 155, 179), (35.5, 44.5, 179.5, 188.5), (-45, -39, 122, 130), (-50, -24, 136, 144),
            (29, 50, 119, 145), (-6, 18, 120, 140), (-52, -28, 193, 201), (-16, 4, 193, 201), (18, 34, 193, 201), (-58, -50, 150, 170), (50, 58, 138, 162), (50, 58, 111, 125)]
for k in range(220):
    x = random.uniform(-54, 54); z = random.uniform(112, 194)
    if any(a - 1.2 < x < b + 1.2 and c - 1.2 < z < d + 1.2 for a, b, c, d in CCU_KEEP):
        continue
    ccu_part(bm, random.choice((1.6, 2.0)), 0.6, random.choice((0.8, 1.25)), x, z, mi=random.choice((0, 1)), bevel=0)
ob = obj_from_bm('E10_CCU_Passives', bm, C['E'], [M['ic'], M['insul_grey']])
reg(ob, 'E', 'E10', 'CCU passives', 'SMD 0603/0805', 'Decoupling, filters, dividers', EX_E, E_FRONT)

# HMI board
EX_HMI = (0, -175, 0)
HMI_Y0 = -48.6
ob = prism('E11_HMI_PCB', rrect(56, 80, 3), -0.8, 0.8, C['E'], [M['pcb_black']])
ob.data.transform(Euler((math.pi / 2, 0, 0)).to_matrix().to_4x4())
ob.data.transform(Matrix.Translation((0, HMI_Y0 + 0.8, 205)))
reg(ob, 'E', 'E11', 'HMI PCB', 'FR4 2-layer 1.0 mm', 'Display, start/stop button, buzzer', EX_HMI)
bm = new_bm()
bm_box(bm, (30, 1.4, 22), (0, HMI_Y0 - 0.7, 232), bevel=0.2, mat_index=0)
ob = obj_from_bm('E12_OLED_Module', bm, C['E'], [M['glass']])
reg(ob, 'E', 'E12', 'OLED display 1.3" 128×64', 'SH1106/SSD1306 128×64 OLED, I²C', 'Shows kW, V, A, SOC, status & fault codes', EX_HMI, (0, -15, 0))
bm = new_bm()
bm_box(bm, (26, 0.2, 13), (0, HMI_Y0 - 1.5, 232), mat_index=0)
ob = obj_from_bm('E12b_OLED_Active_Area', bm, C['E'], [M['oled']])
uv = ob.data.uv_layers.new(name='UVMap')
for poly in ob.data.polygons:
    for li in poly.loop_indices:
        v = ob.data.vertices[ob.data.loops[li].vertex_index].co
        uv.data[li].uv = ((v.x + 13) / 26, (v.z - 225.5) / 13)
reg(ob, 'E', 'E12', 'OLED display 1.3" 128×64 (active area)', 'SH1106/SSD1306 128×64 OLED', 'Display active area', EX_HMI, (0, -15, 0))
bm = new_bm()
bm_box(bm, (12, 4, 12), (0, HMI_Y0 - 2, 186), bevel=0.5, mat_index=0)
bm_box(bm, (5, 1.6, 5), (-18, HMI_Y0 - 0.8, 186), bevel=0.3, mat_index=0)   # buzzer
bm_box(bm, (3, 0.8, 1.5), (16, HMI_Y0 - 0.4, 186), mat_index=1)
ob = obj_from_bm('E13_HMI_Switch_Buzzer', bm, C['E'], [M['ic'], M['led']])
reg(ob, 'E', 'E13', 'Tactile switch + buzzer + LED', '12×12 mm sealed tact switch, 5 mm magnetic buzzer', 'Start / stop / emergency stop request; audible alerts', EX_HMI, (0, -20, 0))

# ================================================================== F. HOUSING (shell split front/rear)
body_sections = [
    (44, (74, 56, 6.0)), (52, (75, 57, 5.6)), (100, (78, 59, 4.8)), (160, (79, 60, 4.6)), (215, (78, 59, 4.6)),
    (250, (75.5, 57, 4.6)), (262, (72.5, 55, 4.4)), (271, (64, 50.5, 3.8)), (280, (52, 45, 3.0)), (288, (40.5, 39.5, 2.3)),
    (295, (36.5, 36.5, 2.0)), (345, (34, 34, 2.0)),
]
N_OUT = 128
secs = [(z, superellipse(a, b, n, N_OUT)) for z, (a, b, n) in body_sections]
bm = new_bm()
shell_loft(bm, secs, 3.0)
# split
def split_half(bm_src, keep_positive):
    bmh = bm_src.copy()
    geom = list(bmh.verts) + list(bmh.edges) + list(bmh.faces)
    r = bmesh.ops.bisect_plane(bmh, geom=geom, plane_co=(0, 0, 0), plane_no=(0, 1 if keep_positive else -1, 0), clear_inner=True)
    cut_edges = [e for e in r['geom_cut'] if isinstance(e, bmesh.types.BMEdge)]
    bmesh.ops.triangle_fill(bmh, use_beauty=True, use_dissolve=False, edges=cut_edges, normal=Vector((0, -1 if keep_positive else 1, 0)))
    bmesh.ops.recalc_face_normals(bmh, faces=bmh.faces)
    return bmh
bm_front = split_half(bm, False)
bm_rear = split_half(bm, True)
bm.free()
front = obj_from_bm('F01_Front_Housing', bm_front, C['F'], [M['housing']])
rear = obj_from_bm('F02_Rear_Housing', bm_rear, C['F'], [M['housing']])

# --- cutters for front housing: OLED window, button hole
cb = new_bm()
bm_box(cb, (32, 20, 24), (0, -58, 232), bevel=2.5)
bm_cyl(cb, 7.2, 20, (0, -58, 186), rot=(math.pi / 2, 0, 0), segs=32)
cut = cutter_from_bm('cut_front', cb, C['F'])
boolean(front, cut)
# --- rear housing: intake vents, exhaust grille, USB-C port
cb = new_bm()
for i in range(13):
    x = -48 + i * 8
    bm_box(cb, (3.4, 30, 20), (x, 60, 104), bevel=1.2)
for i in range(11):
    x = -40 + i * 8
    bm_box(cb, (3.4, 30, 15), (x, 52, 268), rot=(-0.55, 0, 0), bevel=1.2)
bm_box(cb, (10.5, 14, 4.6), (20, 47, 276), rot=(0.55, 0, 0), bevel=1.5)   # USB-C port opening (on shoulder)
cut = cutter_from_bm('cut_rear', cb, C['F'])
boolean(rear, cut)
reg(front, 'F', 'F01', 'Front housing half', 'PC/ABS UL94 5VA, 3 mm wall, textured; IP54 with gasket', 'Front shell with display window and start/stop button aperture', (0, -260, 0), smooth_angle=40)
reg(rear, 'F', 'F02', 'Rear housing half', 'PC/ABS UL94 5VA, 3 mm wall', 'Rear shell with intake louvres (bottom) and exhaust grille (shoulder), USB-C port', (0, 260, 0), smooth_angle=40)

# display window lens + button cap + embossed text
bm = new_bm()
bm_box(bm, (31, 1.6, 23), (0, -59.0, 232), bevel=1.5, mat_index=0)
ob = obj_from_bm('F03_Display_Window', bm, C['F'], [mat('PC_Window_Smoke', (0.1, 0.12, 0.14), rough=0.05, alpha=0.35)])
reg(ob, 'F', 'F03', 'Display window', 'PC 1.5 mm, hard-coated, smoked; adhesive gasket', 'Protects OLED; IP54', (0, -260, 0), (0, -20, 0))
bm = new_bm()
bm_cyl(bm, 7.0, 9, (0, -59, 186), rot=(math.pi / 2, 0, 0), segs=32, mat_index=0)
bm_cyl(bm, 8.5, 1.2, (0, -55.5, 186), rot=(math.pi / 2, 0, 0), segs=32, mat_index=0)
ob = obj_from_bm('F04_Start_Stop_Button', bm, C['F'], [M['housing_accent']])
reg(ob, 'F', 'F04', 'START/STOP button cap', 'Silicone over-moulded cap, orange', 'Start session / stop charging (long press = emergency stop)', (0, -260, 0), (0, -30, 0))
bm = new_bm()
prism_bm(bm, rrect(54, 84, 9, 0, 0), -0.6, 0.6, holes=[rrect(31.5, 23.5, 2.5, 0, 25), circle(7.4, 40, 0, -21)], mat_index=0)
bmesh.ops.transform(bm, matrix=Matrix.Translation((0, -60.3, 207)) @ Euler((math.pi / 2, 0, 0), 'XYZ').to_matrix().to_4x4(), verts=bm.verts)
ob = obj_from_bm('F07_HMI_Bezel', bm, C['F'], [mat('Bezel_Gloss_Black', (0.008, 0.008, 0.01), rough=0.08, coat=0.8)])
reg(ob, 'F', 'F07', 'HMI bezel (IML gloss black)', 'PC in-mould-label 1.2 mm, adhesive-bonded', 'Frames display & START/STOP button; carries status icons', (0, -260, 0), (0, -40, 0))
bm = new_bm()
for i, t in enumerate(('READY', 'CHARGE', 'FAULT')):
    pass
ob = text_mesh('F05_Front_Legend', 'CCS2  >  LEV DC', 6.2, Vector((0, -60.3, 150)), (math.pi / 2, 0, 0), C['F'], M['label'], extrude=0.25)
reg(ob, 'F', 'F05', 'Front legend', 'Pad print / laser marking', 'Product legend', (0, -260, 0))
ob = text_mesh('F06_Front_Legend2', '3.3 kW   200-420 V  >  30-60 V', 3.6, Vector((0, -60.3, 138)), (math.pi / 2, 0, 0), C['F'], M['label'], extrude=0.2)
reg(ob, 'F', 'F06', 'Rating legend', 'Pad print', 'Ratings marking', (0, -260, 0))
# housing screws (rear, 6)
bm = new_bm()
for sx in (-1, 1):
    for z in (70, 160, 240):
        lim = 57.5 * (1 - (66 / 78.5) ** 4.6) ** (1 / 4.6)
        bm_cyl(bm, 2.8, 2.0, (sx * 66, lim + 0.6, z), rot=(math.pi / 2, 0, 0), segs=20, mat_index=0)
        bm_cyl(bm, 1.4, 14, (sx * 66, lim - 7, z), rot=(math.pi / 2, 0, 0), segs=12, mat_index=0)
ob = obj_from_bm('I05_Housing_Screws', bm, C['I'], [M['steel']])
reg(ob, 'I', 'I05', 'Housing screws M3×14 Torx (×6)', 'A2 stainless, Torx T10, thread-forming for plastic', 'Joins rear and front housing halves', (0, 300, 0), qty=6)

# ================================================================== G. NECK: grip, aux battery, LED ring, USB-C
EX_G = (0, 0, 0)
rib = []
NR = 160
for i in range(NR):
    a = 2 * math.pi * i / NR
    r = 39.0 + 1.6 * (0.5 + 0.5 * math.cos(16 * a)) ** 3
    rib.append((r * math.cos(a), r * math.sin(a)))
ob = prism('G01_Grip_Sleeve_TPE', rib, 296, 338, C['G'], [M['tpe']], holes=[circle(36.7, 96)])
reg(ob, 'G', 'G01', 'Grip sleeve (over-moulded TPE)', 'TPE 70 ShA over-mould, 16 ribs', 'Ergonomic, insulating handle; drop protection', (0, 0, 175), smooth_angle=50)
# collar + LED light ring
ob = prism('G02_Status_Light_Ring', circle(36.0, 96), 345.05, 348.45, C['G'], [M['lightpipe']], holes=[circle(31.0, 96)])
reg(ob, 'G', 'G02', 'Status light-pipe ring', 'PMMA light pipe, frosted', 'RGB status: blue=ready, cyan pulse=charging, green=done, red=fault', (0, 0, 228))
bm = new_bm()
prism_bm(bm, circle(31, 64), 338.5, 340, holes=[circle(27, 64)], mat_index=0)
for k in range(8):
    a = 2 * math.pi * k / 8 + 0.2
    bm_box(bm, (3, 3, 1.2), (29 * math.cos(a), 29 * math.sin(a), 340.6), rot=(0, 0, a), mat_index=1)
ob = obj_from_bm('G03_LED_Ring_PCB', bm, C['G'], [M['pcb_black'], M['led']])
reg(ob, 'G', 'G03', 'RGB LED ring PCB (8 × WS2812B-2020)', 'FR4 1.0 mm, 8 × addressable RGB LED', 'Illuminates status light ring', (0, 0, 215))
# aux battery 2S1P 21700 in holder
bm = new_bm()
for sy in (-1, 1):
    bm_cyl(bm, 10.5, 69.5, (12, sy * 11.5, 303), segs=40, mat_index=0)
    bm_cyl(bm, 3.6, 1.2, (12, sy * 11.5, 338.5), segs=24, mat_index=1)
    bm_cyl(bm, 9.6, 0.4, (12, sy * 11.5, 268.1), segs=40, mat_index=1)
ob = obj_from_bm('G04_Aux_Battery_Cells', bm, C['G'], [M['cell_wrap'], M['steel']])
reg(ob, 'G', 'G04', 'Aux battery 2S1P Li-ion 7.2 V 5 Ah (36 Wh)', 'Samsung INR21700-50E ×2', 'Powers CCU, PLC modem, contactor coils and locks BEFORE DC power exists (CCS handshake)', (110, 0, 20), qty=2)
bm = new_bm()
for sy in (-1, 1):
    bm_tube(bm, 11.8, 10.7, 60, (12, sy * 11.5, 303), segs=40, mat_index=0)
bm_box(bm, (4, 46, 1.0), (12, 0, 339.6), mat_index=1)
bm_box(bm, (4, 46, 1.0), (12, 0, 267.0), mat_index=1)
ob = obj_from_bm('G05_Battery_Holder_Strips', bm, C['G'], [M['insul_grey'], M['steel']])
reg(ob, 'G', 'G05', 'Battery holder + nickel strips', 'PC holder, Ni strip 0.15 mm, fish-paper insulators', 'Holds cells; series connection', (110, 0, 20), (0, 0, 0))
bm = new_bm()
prism_bm(bm, rrect(30, 14, 2, 12, 0), 262.5, 264.0, mat_index=0)
bm_box(bm, (5, 5, 1), (8, 0, 264.5), mat_index=1)
bm_box(bm, (3, 3, 1), (18, 3, 264.5), mat_index=1)
ob = obj_from_bm('G06_Battery_Protection_PCB', bm, C['G'], [M['pcb_green'], M['ic']])
reg(ob, 'G', 'G06', '2S protection & fuel-gauge PCB', 'ABLIC S-8252 2-cell protector + dual MOSFET + 3 A PTC', 'Over-charge/discharge/current protection of aux pack', (110, 0, 20), (0, 0, -18))
bm = new_bm()
bm_box(bm, (22, 1.2, 16), (20, 39.4, 271.3), rot=(0.55, 0, 0), mat_index=0)
bm_box(bm, (8.94, 7.35, 3.26), (20, 43.1, 273.6), rot=(0.55, 0, 0), bevel=1.2, mat_index=1)
ob = obj_from_bm('G07_USB_C_Charge_Port', bm, C['G'], [M['pcb_green'], M['steel']])
reg(ob, 'G', 'G07', 'USB-C service/charge port board', 'USB-C 16-pin receptacle IP67 + 5.1 kΩ CC + TVS', 'Recharges aux battery (5 V) & firmware update (USB DFU)', (0, 140, 30))
bm = new_bm()
bm_box(bm, (12, 3, 7), (20, 48.4, 276.6), rot=(0.55, 0, 0), bevel=1.2, mat_index=0)
ob = obj_from_bm('G08_USB_Port_Plug', bm, C['G'], [M['rubber']])
reg(ob, 'G', 'G08', 'USB-C port plug', 'Silicone, tethered', 'Keeps port IP54 when closed', (0, 300, 30))

# ================================================================== H. TYPE 6 CONNECTOR HEAD (z 346..430)
EX_H = (0, 0, 310)
def egg(a_pos, a_neg, b, N=96):
    return superellipse(a_pos, b, n=2.6, N=N, a_neg=a_neg)
head_secs = [
    (348.5, circle(34.2, 96)), (360, circle(34.2, 96)), (372, circle(33.6, 96)), (384, egg(30.5, 31.5, 29.0)),
    (392, egg(26.5, 28.0, 25.5)), (396, egg(25.0, 26.0, 23.5)), (421, egg(25.0, 26.0, 23.5)),
]
bm = new_bm()
shell_loft(bm, head_secs, 2.5)
ob = obj_from_bm('H01_Head_Housing', bm, C['H'], [M['housing']])
# lever channel ears (pivot bracket) part of housing
cb = new_bm(); bm_cyl(cb, 1.6, 8, (32.5, 0, 362), rot=(0, math.pi / 2, 0), segs=16); boolean(ob, cutter_from_bm('cut_head', cb, C['H']))
reg(ob, 'H', 'H01', 'Connector head housing & shroud', 'PA66-GF30 UL94 V-0', 'Type 6 (IS 17017-2-6) vehicle-connector shroud; keyed egg profile', EX_H, (0, 0, 95), smooth_angle=40)
# pin layout (from user mockup, scaled to mm)
H_PINS = {
    'DC+': ((-9.0, 10.0), 5.0, 410.0), 'DC-': ((-9.0, -10.0), 5.0, 410.0),
    'PE': ((0.0, 0.0), 2.0, 412.0), 'PP': ((-15.5, 0.0), 2.0, 408.0), 'CP': ((13.8, 0.0), 2.0, 405.5),
    'CAN-H': ((6.4, 9.2), 2.0, 408.0), 'CAN-L': ((6.4, -9.2), 2.0, 408.0),
}
car_outline = egg(22.2, 23.2, 20.7)
holes = [circle(d / 2 + 0.05, 24, x, y) for (x, y), d, _ in H_PINS.values()]
bm = new_bm()
prism_bm(bm, car_outline, 378, 398, holes=holes, mat_index=0)
for nm, ((x, y), d, zt) in H_PINS.items():
    ro = 6.0 if d > 3 else 3.25
    ri = 3.4 if d > 3 else 1.55
    bm_tube(bm, ro, ri, 15, (x, y, 405.5), segs=32, mat_index=0)
ob = obj_from_bm('H02_Pin_Carrier_Insert', bm, C['H'], [M['insul_grey']])
reg(ob, 'H', 'H02', 'Pin carrier insert with touch-guard sleeves', 'PBT-GF30 UL94 V-0', 'Holds 7 contacts; sleeves give IPXXB finger-safety', EX_H, (0, 0, 0), smooth_angle=30)
for nm, ((x, y), d, zt) in H_PINS.items():
    bm = new_bm()
    r = d / 2
    bm_cyl(bm, r, (zt - 2.5) - 372, (x, y, (zt - 2.5 + 372) / 2), segs=24, mat_index=0)
    bm_cyl(bm, r * 0.98, 2.5, (x, y, zt - 1.25), segs=24, mat_index=1)
    bm_cyl(bm, r * 1.35, 10, (x, y, 368), segs=24, mat_index=0)
    bm_cyl(bm, r * 1.7, 1.0, (x, y, 377), segs=24, mat_index=0)
    ob = obj_from_bm('H03_Pin_' + nm.replace('+', 'pos').replace('-', '_'), bm, C['H'], [M['silver'], M['insul_white']])
    desc = {'DC+': 'DC+ power pin Ø5 mm, 100 A', 'DC-': 'DC− power pin Ø5 mm, 100 A', 'PE': 'Protective earth pin Ø2 mm (longest: first-make/last-break)',
            'PP': 'Proximity pilot pin Ø2 mm', 'CP': 'Control pilot pin Ø2 mm (shortest: last-make/first-break)', 'CAN-H': 'CAN-High pin Ø2 mm', 'CAN-L': 'CAN-Low pin Ø2 mm'}[nm]
    reg(ob, 'H', 'H03' if d > 3 else 'H04', desc, 'CuZn / CuSn6 Ag-plated, staggered mating length', desc, EX_H, (0, 0, -45))
# NTCs on DC pins
bm = new_bm()
for sy in (-1, 1):
    bm_cyl(bm, 1.6, 3.5, (-15, sy * 10, 368), segs=16, mat_index=0)
    bm_box(bm, (1.6, 0.4, 10), (-15, sy * 10 + 0.5, 358), mat_index=1)
ob = obj_from_bm('H05_DC_Pin_NTCs', bm, C['H'], [M['ic'], M['copper']])
reg(ob, 'H', 'H05', 'NTC 10 kΩ sensors on DC pins (×2)', 'NTC 10 kΩ B3435, epoxy bead, clipped to crimp barrel', 'Type 6 contact temperature monitoring (derate/stop)', EX_H, (-40, 0, -20), qty=2)
# latch lever (see-saw) on +X side
bm = new_bm()
p0, p1 = Vector((38.5, 0, 357)), Vector((30.0, 0, 426))
L = (p1 - p0).length
ang = math.atan2(p1.x - p0.x, p1.z - p0.z)
mid = (p0 + p1) / 2
bm_box(bm, (3.5, 10, L), (mid.x, 0, mid.z), rot=(0, ang, 0), bevel=0.8, mat_index=0)
bm_box(bm, (8, 10, 4.5), (26.5, 0, 427.5), rot=(0, ang, 0), bevel=0.8, mat_index=0)      # hook
bm_box(bm, (4, 3, 8), (36.8, 6.5, 378), mat_index=0)
bm_box(bm, (4, 3, 8), (36.8, -6.5, 378), mat_index=0)
ob = obj_from_bm('H06_Latch_Lever', bm, C['H'], [M['steel']])
reg(ob, 'H', 'H06', 'Latch lever with hook (see-saw)', 'Stainless 1.4310 / zinc die-cast, black', 'Hooks the vehicle-inlet latch notch; pressed at rear to release', EX_H, (45, 0, 0))
bm = new_bm()
bm_cyl(bm, 1.5, 22, (36.3, 0, 378), rot=(math.pi / 2, 0, 0), segs=16, mat_index=0)
bm_box(bm, (7, 4, 10), (33.6, 9, 378), bevel=0.6, mat_index=1)
bm_box(bm, (7, 4, 10), (33.6, -9, 378), bevel=0.6, mat_index=1)
ob = obj_from_bm('H07_Pivot_Pin_and_Bracket', bm, C['H'], [M['steel'], M['housing']])
reg(ob, 'H', 'H07', 'Pivot pin Ø3 + bracket ears', 'Stainless dowel Ø3×22 + PA66 ears', 'Latch lever pivot', EX_H, (30, 0, 0))
bm = new_bm()
for k in range(7):
    bm_torus(bm, 2.4, 0.42, (35.4 + k * 0.4, 0, 355.8), rot=(0, math.pi / 2, 0), seg=16, mseg=6, mat_index=0)
ob = obj_from_bm('H08_Latch_Spring', bm, C['H'], [M['steel']])
reg(ob, 'H', 'H08', 'Latch return spring', 'Spring steel compression spring Ø5.2', 'Keeps hook closed', EX_H, (55, 0, -10))
bm = new_bm()
bm_box(bm, (6, 13, 16), (42.0, 0, 361), bevel=1.6, mat_index=0)
ob = obj_from_bm('H09_Release_Button', bm, C['H'], [M['housing_accent']])
reg(ob, 'H', 'H09', 'Latch release button', 'TPE over-mould, orange', 'Thumb press to unlatch (blocked by solenoid during charge)', EX_H, (80, 0, -10))
bm = new_bm()
bm_box(bm, (11, 11, 16), (21, 0, 358), bevel=0.6, mat_index=0)
bm_box(bm, (3, 6, 6), (28, 0, 362), mat_index=0)
bm_cyl(bm, 3.2, 2, (21, 0, 367), segs=20, mat_index=1)
ob = obj_from_bm('H10_Lock_Solenoid', bm, C['H'], [M['steel'], M['copper']])
reg(ob, 'H', 'H10', 'Electromechanical lock solenoid 12 V', '12 V push-pull solenoid, 2 W, with position feedback', 'Blocks latch lever while DC is live (IS 17017 / IEC 62196-6 electromechanical lock)', EX_H, (0, -55, -20))
bm = new_bm()
bm_cyl(bm, 1.2, 6.2, (32.6, 0, 362), rot=(0, math.pi / 2, 0), segs=12, mat_index=0)
ob = obj_from_bm('H11_Solenoid_Plunger', bm, C['H'], [M['steel']])
reg(ob, 'H', 'H11', 'Solenoid lock plunger', 'Stainless Ø2.4', 'Extends under lever rear end to lock', EX_H, (0, -55, -20))
bm = new_bm()
bm_box(bm, (6.5, 12.8, 5.8), (19, -12, 372), bevel=0.3, mat_index=0)
bm_box(bm, (1, 9, 0.6), (22.7, -12, 374), rot=(0, 0.4, 0), mat_index=1)
ob = obj_from_bm('H12_Latch_Microswitch_S3', bm, C['H'], [M['relay'], M['steel']])
reg(ob, 'H', 'H12', 'Latch position microswitch S3', 'Subminiature sealed switch (D2HW class)', 'Detects latch closed/pressed → PP circuit & CCU (stop before unlatch)', EX_H, (0, -50, 0))
ob = prism('H13_Face_Seal', egg(22.3, 23.3, 20.8), 398.05, 400.0, C['H'], [M['rubber']], holes=[egg(20.9, 21.9, 19.4)])
reg(ob, 'H', 'H13', 'Face seal', 'Silicone 40 ShA', 'Seals connector to vehicle inlet (IP54 mated)', EX_H, (0, 0, 55))
bm = new_bm()
for sy in (-1, 1):
    bm_cyl(bm, 2.4, 1.6, (0, sy * 35.2, 360), rot=(math.pi / 2, 0, 0), segs=16, mat_index=0)
ob = obj_from_bm('I06_Head_Screws', bm, C['I'], [M['steel']])
reg(ob, 'I', 'I06', 'Head screws M2.5×10 (×2)', 'A2 stainless Torx', 'Fix head housing to neck core', (0, 0, 310), (0, 0, 95), qty=2)

# ================================================================== I. HARNESS
EX_I = (0, 0, 0)
ob = cable('I01_HV_Input_Lead_DCpos', [(-28, 13.5, 64), (-31, 8, 70), (-40, -8, 78), (-34, -22, 86)], 3.2, C['I'], M['hv_orange'])
reg(ob, 'I', 'I01', 'HV input leads 6 mm² (DC+ / DC−)', 'Silicone HV cable 6 mm², 1000 V, orange', 'Inlet DC pins → fuse / contactors', (0, 0, -120))
ob = cable('I01_HV_Input_Lead_DCneg', [(-28, -13.5, 64), (-26, -16, 70), (-14, -22, 77), (14, -24, 80)], 3.2, C['I'], M['hv_orange'])
reg(ob, 'I', 'I01', 'HV input leads 6 mm² (DC+ / DC−)', 'Silicone HV cable 6 mm², 1000 V, orange', 'Inlet DC pins → fuse / contactors', (0, 0, -120))
bm = new_bm()
for x in (-56, -50):
    bm_box(bm, (4, 1.5, 33), (x, 3.0, 91.5), mat_index=0)
    bm_box(bm, (4, 6, 1.5), (x, 0.5, 75.5), mat_index=0)
ob = obj_from_bm('I02_DC_Link_Busbars', bm, C['I'], [M['copper']])
reg(ob, 'I', 'I02', 'DC-link busbars', 'Cu 4×1.5 mm, Kapton-wrapped', 'HV junction → LLC DC-link', (0, 0, -30))
# output cables 16 mm² (Ø9.5)
ob = cable('I03_Output_Lead_DCpos', [(-50, -6, 240), (-46, -14, 252), (-26, -12, 270), (-17, 10, 292), (-17, 10, 330), (-9, 10, 358), (-9, 10, 364)], 4.6, C['I'], M['red'])
reg(ob, 'I', 'I03', 'Output leads 16 mm² (DC+ red / DC− black)', 'Silicone 16 mm² fine-strand, 150 °C', 'LLC output → Type 6 DC pins (60 A)', (0, 0, 120))
ob = cable('I03_Output_Lead_DCneg', [(-36, -6, 240), (-34, -14, 252), (-24, -16, 270), (-17, -10, 292), (-17, -10, 330), (-9, -10, 358), (-9, -10, 364)], 4.6, C['I'], M['black'])
reg(ob, 'I', 'I03', 'Output leads 16 mm² (DC+ red / DC− black)', 'Silicone 16 mm² fine-strand, 150 °C', 'LLC output → Type 6 DC pins (60 A)', (0, 0, 120))
ob = cable('I04_Signal_Harness_Head', [(-6, -42, 200), (-6, -40, 230), (-4, -30, 262), (-4, -2, 290), (-4, -2, 336), (2, 2, 362), (6, 2, 368)], 2.4, C['I'], M['grey_cable'])
reg(ob, 'I', 'I04', 'Signal harnesses (head 10-core, inlet 6-core, battery, fans)', 'Shielded 10 × 0.35 mm² (CAN twisted pair) + PVC-free sheath', 'CCU J2 → head: CP, PP, CAN-H/L, PE, NTC ×2, solenoid ×2, S3', (0, 0, 120))
ob = cable('I04_Signal_Harness_Inlet', [(52, 30, 77), (59, 8, 92), (58, -30, 104), (48, -47.5, 112), (0, -48, 116), (-48, -46.5, 128), (-54, -43, 152)], 1.8, C['I'], M['grey_cable'])
reg(ob, 'I', 'I04', 'Signal harnesses (head 10-core, inlet 6-core, battery, fans)', 'Shielded 6 × 0.5 mm²', 'Inlet connector → CCU J1', (0, 0, -60))
ob = cable('I04_Battery_Lead', [(12, 0, 262), (30, -20, 256), (54, -40, 230), (54, -42, 152)], 1.5, C['I'], M['red'])
reg(ob, 'I', 'I04', 'Signal harnesses (head 10-core, inlet 6-core, battery, fans)', '2 × 0.75 mm²', 'Aux battery → CCU J5', (0, 0, 60))

# ------------------------------------------------------------------ drivers for explode
def add_drivers(ob):
    b = ob['base']; e1 = ob['ex1']; e2 = ob['ex2']
    for i in range(3):
        fc = ob.driver_add('location', i)
        d = fc.driver
        d.type = 'SCRIPTED'
        v = d.variables.new()
        v.name = 'e'
        v.type = 'SINGLE_PROP'
        v.targets[0].id_type = 'SCENE'
        v.targets[0].id = sc
        v.targets[0].data_path = '["explode"]'
        d.expression = f"{b[i]:.4f}+({e1[i]:.3f})*min(max(2*e,0),1)+({e2[i]:.3f})*min(max(2*e-1,0),1)"
for ob in REG:
    add_drivers(ob)
# keyframe the explode property 0 -> 1 -> 0 over 240 frames
sc.frame_start, sc.frame_end = 1, 240
sc['explode'] = 0.0; sc.keyframe_insert('["explode"]', frame=1)
sc['explode'] = 0.0; sc.keyframe_insert('["explode"]', frame=20)
sc['explode'] = 1.0; sc.keyframe_insert('["explode"]', frame=110)
sc['explode'] = 1.0; sc.keyframe_insert('["explode"]', frame=150)
sc['explode'] = 0.0; sc.keyframe_insert('["explode"]', frame=240)
sc.frame_set(1)
sc['explode'] = 0.0

# ------------------------------------------------------------------ simple lighting + camera for the user
ld = bpy.data.lights.new('Key', 'AREA'); ld.energy = 3.0e6; ld.size = 600
lo = bpy.data.objects.new('Key_Light', ld); ROOT.objects.link(lo); lo.location = (700, -900, 900); lo.rotation_euler = (0.9, 0, 0.65)
ld2 = bpy.data.lights.new('Fill', 'AREA'); ld2.energy = 1.2e6; ld2.size = 800
lo2 = bpy.data.objects.new('Fill_Light', ld2); ROOT.objects.link(lo2); lo2.location = (-900, 400, 500); lo2.rotation_euler = (1.1, 0, -2.2)
cd = bpy.data.cameras.new('Cam'); cd.lens = 60; cd.clip_start = 1; cd.clip_end = 20000
co = bpy.data.objects.new('Camera', cd); ROOT.objects.link(co)
co.location = (900, -1200, 700)
co.rotation_euler = (Vector((0, 0, 210)) - co.location).to_track_quat('-Z', 'Y').to_euler()
sc.camera = co
world = bpy.data.worlds.new('World'); sc.world = world
world.use_nodes = True
world.node_tree.nodes['Background'].inputs['Color'].default_value = (0.82, 0.84, 0.87, 1)
world.node_tree.nodes['Background'].inputs['Strength'].default_value = 0.6

# ------------------------------------------------------------------ notes text block
txt = bpy.data.texts.new('README_Adapter')
txt.write("""CCS2 -> LEV DC (Type 6 / Ola S1) Active Charging Adapter  -  3D model
Units: millimetres (scene unit scale 0.001).  +Z = adapter axis (CCS2 face at Z=0 facing down, Type 6 head at top).
EXPLODE / DISSECT: select the Scene, Object Properties > Custom Properties > 'explode' (0 = assembled, 0.5 = sub-assemblies apart, 1 = every part apart),
or simply scrub the timeline (frames 1-240 animate assemble -> explode -> assemble).
Every part carries custom properties: item, part_name, part_no, description, subsystem.
Collections A..I group the sub-systems; hide/show them in the Outliner to dissect.
""")

# ------------------------------------------------------------------ save + parts json
for ob in REG:
    ob.data.validate()
parts = []
dg = bpy.context.evaluated_depsgraph_get()
for ob in REG:
    bb = [ob.matrix_world @ Vector(c) for c in ob.bound_box]
    parts.append(dict(object=ob.name, item=ob['item'], name=ob['part_name'], part_no=ob['part_no'], description=ob['description'],
                      subsystem=ob['subsystem'], code=ob['subsystem_code'], qty=ob['qty'], ex1=[float(x) for x in ob['ex1']], ex2=[float(x) for x in ob['ex2']], base=[float(x) for x in ob['base']],
                      bbox_min=[float(min(p[i] for p in bb)) for i in range(3)], bbox_max=[float(max(p[i] for p in bb)) for i in range(3)],
                      verts=len(ob.data.vertices), material=ob.data.materials[0].name if ob.data.materials else ''))
for p in parts:
    for k,v in p.items():
        try: json.dumps(v)
        except Exception: print('BAD', p['object'], k, type(v)); p[k]=str(v)
json.dump(parts, open(OUT_JSON, 'w'), indent=1)
bpy.ops.wm.save_as_mainfile(filepath=OUT_BLEND, compress=True)
print('OBJECTS', len(REG), 'VERTS', sum(len(o.data.vertices) for o in REG))
