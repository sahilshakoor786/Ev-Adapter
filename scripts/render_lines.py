"""Freestyle line-art renders for blueprints.
python3 render_lines.py -- <blend> <outdir> <view> [explode] [section]
Writes <outdir>/<name>.png (RGBA lines only) and <name>.json (camera mapping + projected part centres)."""
import sys, math, json
import bpy, bmesh
from mathutils import Vector, Matrix

args = sys.argv[sys.argv.index('--') + 1:]
BLEND, OUT, VIEW = args[0], args[1], args[2]
EXPLODE = float(args[3]) if len(args) > 3 else 0.0
SECTION = (args[4] == 'section') if len(args) > 4 else False
bpy.ops.wm.open_mainfile(filepath=BLEND)
sc = bpy.context.scene
sc.animation_data_clear()
sc['explode'] = EXPLODE
sc.frame_set(1)
bpy.context.view_layer.update()

# views: name -> (direction, centre(x,z or x,y), ortho_scale mm, res px)
VIEWS = {
    'front':  dict(d=(0, -1, 0), c=(0, 0, 214), s=480, res=(2000, 2000)),
    'side':   dict(d=(1, 0, 0), c=(0, 0, 214), s=480, res=(2000, 2000)),
    'rear':   dict(d=(0, 1, 0), c=(0, 0, 214), s=480, res=(2000, 2000)),
    'bottom': dict(d=(0, 0, -1), c=(0, 0, -10), s=200, res=(2000, 2000)),
    'top':    dict(d=(0, 0, 1), c=(0, 0, 440), s=200, res=(2000, 2000)),
    'iso':    dict(d=(1, -1.3, 0.8), c=(0, 0, 214), s=520, res=(2000, 2000)),
    'exploded': dict(d=(1.7, -0.62, 0.3), c=None, s=None, res=(2000, 2600)),
    'section': dict(d=(0, -1, 0), c=(0, 0, 214), s=480, res=(2000, 2000)),
    'head':   dict(d=(1, -0.0001, 0), c=(0, 0, 395), s=110, res=(2000, 2000)),
}
V = VIEWS[VIEW]
meshes = [o for o in bpy.data.objects if o.type == 'MESH']
for o in bpy.data.objects:
    if o.type == 'LIGHT':
        o.hide_render = True

# ---------------------------------------------------------------- optional section: bisect everything at y = 0, keep y >= 0
if SECTION:
    secmat = bpy.data.materials.new('SECTION_CUT')
    secmat.diffuse_color = (1, 0.2, 0.2, 1)
    dg = bpy.context.evaluated_depsgraph_get()
    for o in meshes:
        oe = o.evaluated_get(dg)
        me = bpy.data.meshes.new_from_object(oe)
        me.transform(oe.matrix_world)
        bm = bmesh.new(); bm.from_mesh(me)
        ys = [v.co.y for v in bm.verts]
        if not ys:
            continue
        if max(ys) < 0:
            o.hide_render = True
            bm.free(); continue
        if min(ys) < 0:
            geom = list(bm.verts) + list(bm.edges) + list(bm.faces)
            r = bmesh.ops.bisect_plane(bm, geom=geom, plane_co=(0, 0, 0), plane_no=(0, 1, 0), clear_inner=True)
            cut = [e for e in r['geom_cut'] if isinstance(e, bmesh.types.BMEdge)]
            if cut:
                try:
                    f = bmesh.ops.triangle_fill(bm, use_beauty=False, use_dissolve=False, edges=cut, normal=Vector((0, -1, 0)))
                    nm = len(me.materials)
                    me.materials.append(secmat)
                    for face in f['geom']:
                        if isinstance(face, bmesh.types.BMFace):
                            face.material_index = nm
                except Exception as ex:
                    print('fill fail', o.name, ex)
        bm.to_mesh(me); bm.free()
        # replace object data, reset transform & drivers
        o.animation_data_clear()
        o.data = me
        o.matrix_world = Matrix.Identity(4)

# ---------------------------------------------------------------- render setup: Cycles 1 spp, holdout surfaces, freestyle white lines
r = sc.render
r.engine = 'CYCLES'
sc.cycles.samples = 1
sc.cycles.use_denoising = False
r.film_transparent = True
r.resolution_x, r.resolution_y = V['res']
r.use_freestyle = True
r.line_thickness_mode = 'ABSOLUTE'
r.line_thickness = 1.6
vl = bpy.context.view_layer
vl.use_freestyle = True
fs = vl.freestyle_settings
fs.crease_angle = math.radians(140)
fs.use_smoothness = True
for ls in list(fs.linesets):
    fs.linesets.remove(ls)
ls = fs.linesets.new('lines')
ls.select_by_visibility = True
ls.visibility = 'VISIBLE'
ls.select_by_edge_types = True
ls.select_silhouette = True
ls.select_border = True
ls.select_crease = True
ls.select_external_contour = True
ls.select_material_boundary = SECTION
lst = ls.linestyle
lst.color = (1, 1, 1)
lst.thickness = 1.6
lst.chaining = 'PLAIN'
# holdout override: surfaces invisible, only lines
hold = bpy.data.materials.new('HOLD')
hold.use_nodes = True
nt = hold.node_tree
for n in list(nt.nodes):
    nt.nodes.remove(n)
outn = nt.nodes.new('ShaderNodeOutputMaterial')
h = nt.nodes.new('ShaderNodeHoldout')
nt.links.new(h.outputs[0], outn.inputs[0])
if SECTION:
    # section cut faces: emissive fill so they can be hatched; others holdout
    emi = bpy.data.materials['SECTION_CUT']
    emi.use_nodes = True
    ent = emi.node_tree
    for n in list(ent.nodes):
        ent.nodes.remove(n)
    o2 = ent.nodes.new('ShaderNodeOutputMaterial'); em = ent.nodes.new('ShaderNodeEmission')
    em.inputs['Color'].default_value = (0.35, 0.65, 1.0, 1); em.inputs['Strength'].default_value = 1.0
    ent.links.new(em.outputs[0], o2.inputs[0])
    for m in bpy.data.materials:
        if m.name not in ('SECTION_CUT', 'HOLD') and m.users:
            m.use_nodes = True
            t = m.node_tree
            for n in list(t.nodes):
                t.nodes.remove(n)
            oo = t.nodes.new('ShaderNodeOutputMaterial'); hh = t.nodes.new('ShaderNodeHoldout')
            t.links.new(hh.outputs[0], oo.inputs[0])
else:
    vl.material_override = hold
sc.view_settings.view_transform = 'Standard'

# ---------------------------------------------------------------- camera
cam = sc.camera
cam.data.type = 'ORTHO'
cam.data.clip_start = 1
cam.data.clip_end = 20000
d = Vector(V['d']).normalized()
dg = bpy.context.evaluated_depsgraph_get()
vis = [o for o in bpy.data.objects if o.type == 'MESH' and not o.hide_render]
pts = []
for o in vis:
    oe = o.evaluated_get(dg)
    pts += [oe.matrix_world @ Vector(c) for c in oe.bound_box]
if V['c'] is None:
    mn = Vector([min(p[i] for p in pts) for i in range(3)]); mx = Vector([max(p[i] for p in pts) for i in range(3)])
    ctr = (mn + mx) / 2
else:
    ctr = Vector(V['c'])
if abs(d.z) > 0.99:
    rot = Matrix.Rotation(0, 4, 'X') if d.z > 0 else Matrix.Rotation(math.pi, 4, 'X')
    rot3 = rot.to_3x3()
else:
    rot3 = (-d).to_track_quat('-Z', 'Y').to_matrix()
cam.rotation_euler = rot3.to_euler()
cam.location = ctr + d * 3000
bpy.context.view_layer.update()
aspect = r.resolution_x / r.resolution_y
if V['s'] is None:
    Minv = cam.matrix_world.inverted()
    xs = [(Minv @ p).x for p in pts]; ys = [(Minv @ p).y for p in pts]
    w = max(xs) - min(xs); hh = max(ys) - min(ys)
    scale = (max(w, hh * aspect) if aspect >= 1 else max(w / aspect, hh)) / 0.94
    cam.location = cam.location + rot3 @ Vector(((max(xs) + min(xs)) / 2, (max(ys) + min(ys)) / 2, 0))
else:
    scale = V['s']
cam.data.ortho_scale = scale
bpy.context.view_layer.update()
name = VIEW + ('_x%.1f' % EXPLODE if EXPLODE else '')
r.filepath = f'{OUT}/{name}.png'
bpy.ops.render.render(write_still=True)

# mapping info + projected part centres
Minv = cam.matrix_world.inverted()
W, H = r.resolution_x, r.resolution_y
mm_per_px = scale / max(W, H)
def proj(p):
    q = Minv @ Vector(p)
    return (W / 2 + q.x / mm_per_px, H / 2 - q.y / mm_per_px)
info = dict(view=VIEW, explode=EXPLODE, ortho_scale=scale, res=[W, H], mm_per_px=mm_per_px,
            cam_right=list(rot3 @ Vector((1, 0, 0))), cam_up=list(rot3 @ Vector((0, 1, 0))), cam_loc=list(cam.location), parts={})
dg = bpy.context.evaluated_depsgraph_get()
for o in bpy.data.objects:
    if o.type != 'MESH' or 'item' not in o:
        continue
    oe = o.evaluated_get(dg)
    bb = [oe.matrix_world @ Vector(c) for c in oe.bound_box]
    c = sum(bb, Vector()) / 8
    pp = [proj(p) for p in bb]
    info['parts'][o.name] = dict(item=o['item'], centre_px=proj(c), bbox_px=[min(p[0] for p in pp), min(p[1] for p in pp), max(p[0] for p in pp), max(p[1] for p in pp)],
                                 hidden=o.hide_render)
info['origin_px_of_world0'] = proj((0, 0, 0))
json.dump(info, open(f'{OUT}/{name}.json', 'w'), indent=1)
print('LINES', name)
