"""Render views of the adapter model.  python3 render_model.py -- <blend> <outdir> <preset> [engine]"""
import sys, math, json
import bpy
from mathutils import Vector

args = sys.argv[sys.argv.index('--') + 1:]
BLEND, OUT, PRESET = args[0], args[1], args[2]
ENGINE = args[3] if len(args) > 3 else 'WORKBENCH'
RES = int(args[4]) if len(args) > 4 else 1400
SAMPLES = int(args[5]) if len(args) > 5 else 48
bpy.ops.wm.open_mainfile(filepath=BLEND)
sc = bpy.context.scene
sc.animation_data_clear()

def set_explode(v):
    sc['explode'] = v
    sc.frame_set(1)
    bpy.context.view_layer.update()

def setup(engine):
    r = sc.render
    r.resolution_x = RES
    r.resolution_y = int(RES * 0.75)
    r.film_transparent = False
    if engine == 'WORKBENCH':
        r.engine = 'BLENDER_WORKBENCH'
        s = sc.display.shading
        s.light = 'STUDIO'
        s.color_type = 'MATERIAL'
        s.show_cavity = True
        s.cavity_type = 'BOTH'
        s.cavity_ridge_factor = 1.0
        s.cavity_valley_factor = 1.0
        s.show_object_outline = True
        s.object_outline_color = (0.05, 0.05, 0.05)
        s.show_specular_highlight = True
        s.show_shadows = False
        s.background_type = 'VIEWPORT'
        s.background_color = (0.86, 0.88, 0.9)
        sc.display.render_aa = '16'
    else:
        r.engine = 'CYCLES'
        sc.cycles.device = 'CPU'
        sc.cycles.samples = SAMPLES
        sc.cycles.use_denoising = True
        try:
            sc.cycles.denoiser = 'OPENIMAGEDENOISE'
        except Exception:
            pass
        sc.cycles.max_bounces = 6
        sc.view_settings.view_transform = 'AgX'
        sc.view_settings.look = 'AgX - Medium High Contrast'
        r.film_transparent = True
        studio()

def studio():
    # replace lights with a 3-point studio rig, scaled for mm scene
    for o in list(bpy.data.objects):
        if o.type == 'LIGHT':
            bpy.data.objects.remove(o)
    def area(name, loc, energy, size, color=(1, 1, 1)):
        ld = bpy.data.lights.new(name, 'AREA'); ld.energy = energy; ld.size = size; ld.color = color
        lo = bpy.data.objects.new(name, ld); sc.collection.objects.link(lo); lo.location = loc
        lo.rotation_euler = (Vector((0, 0, 200)) - Vector(loc)).to_track_quat('-Z', 'Y').to_euler()
    area('Key', (900, -1300, 1100), 9.0e6, 900)
    area('Fill', (-1400, -700, 400), 2.5e6, 1400, (0.9, 0.95, 1.0))
    area('Rim', (500, 1400, 900), 7.0e6, 600, (1.0, 0.95, 0.9))
    area('Top', (0, 0, 1800), 3.0e6, 1200)
    w = sc.world
    w.node_tree.nodes['Background'].inputs['Color'].default_value = (0.9, 0.92, 0.95, 1)
    w.node_tree.nodes['Background'].inputs['Strength'].default_value = 0.25

def add_floor(z):
    bpy.ops.mesh.primitive_plane_add(size=8000, location=(0, 0, z))
    fl = bpy.context.active_object
    fl.name = 'ShadowCatcher'
    fl.is_shadow_catcher = True
    return fl

def visible_bbox(objs):
    pts = []
    dg = bpy.context.evaluated_depsgraph_get()
    for o in objs:
        oe = o.evaluated_get(dg)
        pts += [oe.matrix_world @ Vector(c) for c in oe.bound_box]
    mn = Vector([min(p[i] for p in pts) for i in range(3)])
    mx = Vector([max(p[i] for p in pts) for i in range(3)])
    return mn, mx, pts

def shoot(name, direction, hide=(), only=None, ortho=False, fill=0.92, up='Z', lens=55, target_shift=(0, 0, 0)):
    objs = []
    for o in bpy.data.objects:
        if o.type != 'MESH' or o.name == 'ShadowCatcher':
            continue
        vis = True
        if only is not None:
            vis = any(o.name.startswith(p) for p in only)
        if any(o.name.startswith(h) for h in hide):
            vis = False
        o.hide_render = not vis
        if vis:
            objs.append(o)
    mn, mx, pts = visible_bbox(objs)
    ctr = (mn + mx) / 2 + Vector(target_shift)
    cam = sc.camera
    d = Vector(direction).normalized()
    cam.data.type = 'ORTHO' if ortho else 'PERSP'
    cam.data.lens = lens
    cam.data.clip_end = 50000
    cam.location = ctr + d * 3000
    if abs(d.z) > 0.99:
        cam.rotation_euler = (0, 0, 0) if d.z > 0 else (math.pi, 0, 0)
    else:
        cam.rotation_euler = (ctr - cam.location).to_track_quat('-Z', 'Y').to_euler()
    bpy.context.view_layer.update()
    # fit: project points into camera space
    M = cam.matrix_world.inverted()
    aspect = sc.render.resolution_x / sc.render.resolution_y
    if ortho:
        xs = [(M @ p).x for p in pts]; ys = [(M @ p).y for p in pts]
        w = max(xs) - min(xs); h = max(ys) - min(ys)
        cam.data.ortho_scale = (max(w, h * aspect) if aspect >= 1 else max(w / aspect, h)) / fill
        cam.location = cam.location + cam.matrix_world.to_3x3() @ Vector(((max(xs) + min(xs)) / 2, (max(ys) + min(ys)) / 2, 0))
    else:
        fovx = 2 * math.atan(36 / 2 / cam.data.lens)
        fovy = 2 * math.atan(math.tan(fovx / 2) / aspect)
        R = max((p - ctr).length for p in pts)
        D = R / math.sin(min(fovx, fovy) / 2)
        rot = (ctr - (ctr + d)).to_track_quat('-Z', 'Y').to_matrix()
        right = rot @ Vector((1, 0, 0)); upv = rot @ Vector((0, 1, 0))
        shift = Vector((0, 0, 0))
        for _ in range(8):
            campos = ctr + shift + d * D
            Minv = (rot.to_4x4()); Minv.translation = campos; Minv = Minv.inverted()
            xs = []; ys = []
            for p in pts:
                q = Minv @ p
                zz = max(-q.z, 1e-3)
                xs.append(q.x / zz / math.tan(fovx / 2)); ys.append(q.y / zz / math.tan(fovy / 2))
            cx = (max(xs) + min(xs)) / 2; cy = (max(ys) + min(ys)) / 2
            ext = max(max(xs) - min(xs), max(ys) - min(ys)) / 2
            ext = max((max(xs) - min(xs)) / 2, (max(ys) - min(ys)) / 2)
            shift += right * cx * D * math.tan(fovx / 2) * 0.9 + upv * cy * D * math.tan(fovy / 2) * 0.9
            D *= ext / fill
        cam.location = ctr + shift + d * D
        cam.rotation_euler = rot.to_euler()
    sc.render.filepath = f"{OUT}/{name}.png"
    bpy.ops.render.render(write_still=True)
    print('RENDERED', name)

setup(ENGINE)
if PRESET == 'preview':
    set_explode(0.0)
    shoot('pv_front_iso', (1.0, -1.6, 0.9))
    shoot('pv_rear_iso', (-1.0, 1.6, 0.6))
    shoot('pv_cutaway', (0.8, -1.6, 0.5), hide=('F01', 'F03', 'F04', 'F05', 'F06', 'E', 'G01'))
    shoot('pv_bottom', (0.3, -0.5, -1.2))
    set_explode(1.0)
    shoot('pv_exploded', (1.7, -0.6, 0.3), ortho=True, fill=0.95)
    set_explode(0.5)
    shoot('pv_exploded_half', (1.7, -0.6, 0.3), ortho=True, fill=0.95)
elif PRESET == 'detail':
    set_explode(0.0)
    shoot('dt_head', (1.2, -1.3, 0.9), only=('H',), lens=70)
    shoot('dt_inlet_face', (0.25, -0.35, -1.0), only=('A',), lens=70)
    shoot('dt_llc_front', (0.2, -1.0, 0.25), only=('C', 'B', 'D01', 'D02', 'D03', 'D05', 'D06', 'I02'), lens=60)
    shoot('dt_llc_rear', (-0.3, 1.0, 0.25), only=('C', 'B', 'D01'), lens=60)
    shoot('dt_ccu', (0.25, -1.0, 0.2), only=('E',), lens=70)
    shoot('dt_neck', (1.0, -0.6, 0.5), only=('G', 'H01', 'I03', 'I04_Signal_Harness_Head'), hide=('G01',), lens=70)
elif PRESET == 'hero':
    set_explode(0.0)
    fl = add_floor(-0.5)
    shoot('hero_assembled', (1.0, -1.7, 0.75), lens=65, fill=0.85)
    shoot('hero_cutaway_ccu', (0.75, -1.7, 0.45), hide=('F01', 'F03', 'F04', 'F05', 'F06', 'F07', 'G01'), lens=65, fill=0.85)
    shoot('hero_cutaway_llc', (0.75, -1.7, 0.45), hide=('F01', 'F03', 'F04', 'F05', 'F06', 'F07', 'G01', 'E'), lens=65, fill=0.85)
    fl.hide_render = True
    set_explode(1.0)
    sc.render.resolution_x, sc.render.resolution_y = int(RES * 0.8), int(RES * 1.1)
    shoot('hero_exploded', (1.7, -0.62, 0.3), ortho=True, fill=0.96)
elif PRESET == 'hero_exploded':
    set_explode(1.0)
    sc.render.resolution_x, sc.render.resolution_y = int(RES * 0.8), int(RES * 1.1)
    shoot('hero_exploded', (1.7, -0.62, 0.3), ortho=True, fill=0.95)
elif PRESET == 'hero_test':
    set_explode(0.0)
    fl = add_floor(-0.5)
    shoot('hero_test', (1.0, -1.7, 0.75), lens=65, fill=0.85)
elif PRESET == 'hero_rear':
    set_explode(0.0)
    fl = add_floor(-0.5)
    shoot('hero_rear', (-1.0, 1.7, 0.55), lens=65, fill=0.85)
elif PRESET.startswith('ortho'):
    # orthographic projections for blueprints: name, direction, up
    set_explode(0.0)
    views = {'front': ((0, -1, 0), 'Z'), 'side': ((1, 0, 0), 'Z'), 'top': ((0, 0, 1), 'Y'), 'bottom': ((0, 0, -1), 'Y'), 'rear': ((0, 1, 0), 'Z')}
    meta = {}
    for vn, (d, up) in views.items():
        shoot('ortho_' + vn, d, ortho=True, up=up, fill=0.9)
        cam = sc.camera
        meta[vn] = dict(ortho_scale=cam.data.ortho_scale, loc=list(cam.location), res=[sc.render.resolution_x, sc.render.resolution_y])
    json.dump(meta, open(f'{OUT}/ortho_meta.json', 'w'), indent=1)
