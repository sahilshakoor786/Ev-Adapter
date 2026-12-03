"""Geometry helpers for the CCS2->LEV adapter model (Blender 5.x, units = mm, 1 BU = 1 mm)."""
import bpy, bmesh, math
from mathutils import Vector, Matrix, Euler

# ------------------------------------------------------------------ materials
MATS = {}

def mat(name, color, metallic=0.0, rough=0.5, emit=None, emit_strength=0.0, alpha=1.0, coat=0.0, transmission=0.0):
    if name in MATS:
        return MATS[name]
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    b = m.node_tree.nodes.get('Principled BSDF')
    b.inputs['Base Color'].default_value = (*color, 1)
    b.inputs['Metallic'].default_value = metallic
    b.inputs['Roughness'].default_value = rough
    if coat:
        b.inputs['Coat Weight'].default_value = coat
    if transmission:
        b.inputs['Transmission Weight'].default_value = transmission
    if emit:
        b.inputs['Emission Color'].default_value = (*emit, 1)
        b.inputs['Emission Strength'].default_value = emit_strength
    if alpha < 1:
        b.inputs['Alpha'].default_value = alpha
        try:
            m.surface_render_method = 'BLENDED'
        except Exception:
            pass
    m.diffuse_color = (*color, alpha)
    m.metallic = metallic
    m.roughness = rough
    MATS[name] = m
    return m

# ------------------------------------------------------------------ collections
def coll(name, parent=None):
    c = bpy.data.collections.get(name)
    if c is None:
        c = bpy.data.collections.new(name)
        (parent or bpy.context.scene.collection).children.link(c)
    return c

# ------------------------------------------------------------------ mesh object creation
def obj_from_bm(name, bm, collection, materials=None):
    me = bpy.data.meshes.new(name)
    bm.normal_update()
    bm.to_mesh(me)
    bm.free()
    ob = bpy.data.objects.new(name, me)
    collection.objects.link(ob)
    for m in (materials or []):
        me.materials.append(m)
    return ob

def _xf(bm, verts, loc=(0, 0, 0), rot=(0, 0, 0), scale=None):
    M = Matrix.Translation(Vector(loc)) @ Euler(rot, 'XYZ').to_matrix().to_4x4()
    if scale:
        M = M @ Matrix.Diagonal((*scale, 1))
    bmesh.ops.transform(bm, matrix=M, verts=verts)

def bm_merge(dst, src, mat_index=None):
    vmap = {}
    for v in src.verts:
        vmap[v] = dst.verts.new(v.co)
    out = []
    for f in src.faces:
        nf = dst.faces.new([vmap[v] for v in f.verts])
        nf.material_index = f.material_index if mat_index is None else mat_index
        nf.smooth = f.smooth
    return list(vmap.values())

def bm_box(bm, size, loc=(0, 0, 0), rot=(0, 0, 0), bevel=0.0, seg=2, mat_index=0):
    t = bmesh.new()
    r = bmesh.ops.create_cube(t, size=1.0)
    bmesh.ops.scale(t, vec=Vector(size), verts=t.verts)
    if bevel > 0:
        bmesh.ops.bevel(t, geom=list(t.edges), offset=min(bevel, min(size) * 0.45), segments=seg,
                        affect='EDGES', profile=0.5, clamp_overlap=True)
        for f in t.faces:
            f.smooth = seg > 1
    _xf(t, t.verts, loc, rot)
    vs = bm_merge(bm, t, mat_index)
    t.free()
    return vs

def bm_cyl(bm, r, h, loc=(0, 0, 0), rot=(0, 0, 0), segs=32, r2=None, mat_index=0, smooth=True):
    res = bmesh.ops.create_cone(bm, cap_ends=True, cap_tris=False, segments=segs,
                                radius1=r, radius2=(r if r2 is None else r2), depth=h)
    vs = res['verts']
    faces = {f for v in vs for f in v.link_faces}
    for f in faces:
        f.material_index = mat_index
        if smooth and len(f.verts) == 4:
            f.smooth = True
    _xf(bm, vs, loc, rot)
    return vs

def bm_torus(bm, R, r, loc=(0, 0, 0), rot=(0, 0, 0), seg=48, mseg=12, mat_index=0):
    verts = []
    rings = []
    for i in range(seg):
        a = 2 * math.pi * i / seg
        ring = []
        for j in range(mseg):
            b = 2 * math.pi * j / mseg
            x = (R + r * math.cos(b)) * math.cos(a)
            y = (R + r * math.cos(b)) * math.sin(a)
            z = r * math.sin(b)
            ring.append(bm.verts.new((x, y, z)))
        rings.append(ring)
    for i in range(seg):
        r1, r2 = rings[i], rings[(i + 1) % seg]
        for j in range(mseg):
            f = bm.faces.new((r1[j], r2[j], r2[(j + 1) % mseg], r1[(j + 1) % mseg]))
            f.material_index = mat_index
            f.smooth = True
    vs = [v for ring in rings for v in ring]
    _xf(bm, vs, loc, rot)
    return vs

def bm_tube(bm, r_out, r_in, h, loc=(0, 0, 0), rot=(0, 0, 0), segs=32, mat_index=0):
    """Hollow cylinder centered at loc, axis Z (before rot)."""
    outer_b, outer_t, inner_b, inner_t = [], [], [], []
    for i in range(segs):
        a = 2 * math.pi * i / segs
        c, s = math.cos(a), math.sin(a)
        outer_b.append(bm.verts.new((r_out * c, r_out * s, -h / 2)))
        outer_t.append(bm.verts.new((r_out * c, r_out * s, h / 2)))
        inner_b.append(bm.verts.new((r_in * c, r_in * s, -h / 2)))
        inner_t.append(bm.verts.new((r_in * c, r_in * s, h / 2)))
    fs = []
    for i in range(segs):
        j = (i + 1) % segs
        fs.append(bm.faces.new((outer_b[i], outer_b[j], outer_t[j], outer_t[i])))
        fs.append(bm.faces.new((inner_b[j], inner_b[i], inner_t[i], inner_t[j])))
        fs.append(bm.faces.new((outer_t[i], outer_t[j], inner_t[j], inner_t[i])))
        fs.append(bm.faces.new((inner_b[i], inner_b[j], outer_b[j], outer_b[i])))
    for f in fs:
        f.material_index = mat_index
    for k in range(0, len(fs), 4):
        fs[k].smooth = True
        fs[k + 1].smooth = True
    vs = outer_b + outer_t + inner_b + inner_t
    _xf(bm, vs, loc, rot)
    return vs

# ------------------------------------------------------------------ 2D outlines
def superellipse(a_pos, b_pos, n=4.0, N=96, a_neg=None, b_neg=None, dx=0.0, dy=0.0, start=0.0):
    a_neg = a_pos if a_neg is None else a_neg
    b_neg = b_pos if b_neg is None else b_neg
    pts = []
    for i in range(N):
        t = start + 2 * math.pi * i / N
        c, s = math.cos(t), math.sin(t)
        x = (abs(c) ** (2.0 / n)) * (a_pos if c >= 0 else a_neg) * (1 if c >= 0 else -1)
        y = (abs(s) ** (2.0 / n)) * (b_pos if s >= 0 else b_neg) * (1 if s >= 0 else -1)
        pts.append((x + dx, y + dy))
    return pts

def circle(r, N=48, dx=0.0, dy=0.0):
    return [(dx + r * math.cos(2 * math.pi * i / N), dy + r * math.sin(2 * math.pi * i / N)) for i in range(N)]

def rrect(w, h, r, dx=0.0, dy=0.0, N_corner=8):
    r = min(r, w / 2 - 1e-3, h / 2 - 1e-3)
    pts = []
    cs = [(w / 2 - r, h / 2 - r, 0), (-w / 2 + r, h / 2 - r, 90), (-w / 2 + r, -h / 2 + r, 180), (w / 2 - r, -h / 2 + r, 270)]
    for cx, cy, a0 in cs:
        for k in range(N_corner + 1):
            a = math.radians(a0 + 90 * k / N_corner)
            pts.append((dx + cx + r * math.cos(a), dy + cy + r * math.sin(a)))
    return pts

def stadium(L, W, N=24, dx=0.0, dy=0.0, axis='x'):
    """Stadium with straight length L (center distance) and width W."""
    r = W / 2
    pts = []
    for k in range(N + 1):
        a = -math.pi / 2 + math.pi * k / N
        pts.append((L / 2 + r * math.cos(a), r * math.sin(a)))
    for k in range(N + 1):
        a = math.pi / 2 + math.pi * k / N
        pts.append((-L / 2 + r * math.cos(a), r * math.sin(a)))
    if axis == 'y':
        pts = [(-y, x) for x, y in pts]
    return [(x + dx, y + dy) for x, y in pts]

def d_shape(R, flat, N=64, dx=0.0, dy=0.0, flat_axis='+x'):
    """Circle of radius R truncated by a flat at distance `flat` from center (on +x)."""
    pts = []
    th = math.acos(flat / R)
    # arc from th to 2pi-th, then flat
    for i in range(N + 1):
        a = th + (2 * math.pi - 2 * th) * i / N
        pts.append((R * math.cos(a), R * math.sin(a)))
    if flat_axis == '-x':
        pts = [(-x, -y) for x, y in pts]
    return [(x + dx, y + dy) for x, y in pts]

# ------------------------------------------------------------------ prism from outlines (with holes) via 2D curve fill
def prism(name, outline, z0, z1, collection, materials, holes=(), bevel=0.0, bevel_res=2, resolution=1):
    cu = bpy.data.curves.new(name + '_crv', 'CURVE')
    cu.dimensions = '2D'
    cu.fill_mode = 'BOTH'
    for loop in [outline] + list(holes):
        sp = cu.splines.new('POLY')
        sp.points.add(len(loop) - 1)
        for i, (x, y) in enumerate(loop):
            sp.points[i].co = (x, y, 0, 1)
        sp.use_cyclic_u = True
    h = z1 - z0
    cu.extrude = max(h / 2 - bevel, 1e-4)
    if bevel > 0:
        cu.bevel_depth = bevel
        cu.bevel_resolution = bevel_res
    tmp = bpy.data.objects.new(name + '_tmp', cu)
    collection.objects.link(tmp)
    dg = bpy.context.evaluated_depsgraph_get()
    me = bpy.data.meshes.new_from_object(tmp.evaluated_get(dg))
    bpy.data.objects.remove(tmp)
    bpy.data.curves.remove(cu)
    me.name = name
    # curve extrude is symmetric around 0 -> shift to [z0, z1]
    me.transform(Matrix.Translation((0, 0, (z0 + z1) / 2)))
    ob = bpy.data.objects.new(name, me)
    collection.objects.link(ob)
    for m in materials:
        me.materials.append(m)
    return ob

def prism_bm(bm, outline, z0, z1, holes=(), mat_index=0):
    """Same as prism but appends into a bmesh (via temporary mesh)."""
    c = bpy.context.scene.collection
    ob = prism('_tmp_prism', outline, z0, z1, c, [], holes)
    me = ob.data
    for p in me.polygons:
        p.material_index = mat_index
    n0 = len(bm.verts)
    bm.from_mesh(me)
    bpy.data.objects.remove(ob)
    bpy.data.meshes.remove(me)
    bm.verts.ensure_lookup_table()
    return bm.verts[n0:]

# ------------------------------------------------------------------ loft between section outlines (same point count)
def loft_bm(bm, sections, cap_bottom=True, cap_top=True, mat_index=0, smooth=True):
    """sections: list of (z, [(x,y),...]) all with same N."""
    rings = []
    for z, pts in sections:
        rings.append([bm.verts.new((x, y, z)) for x, y in pts])
    N = len(rings[0])
    for a, b in zip(rings[:-1], rings[1:]):
        for i in range(N):
            j = (i + 1) % N
            f = bm.faces.new((a[i], a[j], b[j], b[i]))
            f.material_index = mat_index
            f.smooth = smooth
    if cap_bottom:
        f = bm.faces.new(list(reversed(rings[0])))
        f.material_index = mat_index
    if cap_top:
        f = bm.faces.new(rings[-1])
        f.material_index = mat_index
    return [v for r in rings for v in r]

def shell_loft(bm, sections_outer, thickness, mat_index=0):
    """Open-ended shell (tube-like) with wall thickness; sections given as outer outlines; inner offset radially."""
    outer = []
    inner = []
    for z, pts in sections_outer:
        outer.append([bm.verts.new((x, y, z)) for x, y in pts])
        inn = []
        N = len(pts)
        for i, (x, y) in enumerate(pts):
            # inward offset along 2D normal
            x0, y0 = pts[i - 1]
            x1, y1 = pts[(i + 1) % N]
            tx, ty = x1 - x0, y1 - y0
            l = math.hypot(tx, ty) or 1
            nx, ny = ty / l, -tx / l   # outward normal for CCW polygon
            inn.append(bm.verts.new((x - nx * thickness, y - ny * thickness, z)))
        inner.append(inn)
    N = len(outer[0])
    for rings, flip in ((outer, False), (inner, True)):
        for a, b in zip(rings[:-1], rings[1:]):
            for i in range(N):
                j = (i + 1) % N
                q = (a[i], a[j], b[j], b[i])
                f = bm.faces.new(tuple(reversed(q)) if flip else q)
                f.material_index = mat_index
                f.smooth = True
    # end rims
    for rings_o, rings_i, flip in ((outer[0], inner[0], True), (outer[-1], inner[-1], False)):
        for i in range(N):
            j = (i + 1) % N
            q = (rings_o[i], rings_o[j], rings_i[j], rings_i[i])
            f = bm.faces.new(tuple(reversed(q)) if flip else q)
            f.material_index = mat_index
    return [v for r in outer + inner for v in r]

# ------------------------------------------------------------------ curves -> mesh (cables)
def cable(name, points, radius, collection, material, res=12):
    cu = bpy.data.curves.new(name + '_crv', 'CURVE')
    cu.dimensions = '3D'
    cu.bevel_depth = radius
    cu.bevel_resolution = 3
    cu.use_fill_caps = True
    sp = cu.splines.new('BEZIER')
    sp.bezier_points.add(len(points) - 1)
    for i, p in enumerate(points):
        bp = sp.bezier_points[i]
        bp.co = p
        bp.handle_left_type = 'AUTO'
        bp.handle_right_type = 'AUTO'
    cu.resolution_u = res
    tmp = bpy.data.objects.new(name + '_tmp', cu)
    collection.objects.link(tmp)
    dg = bpy.context.evaluated_depsgraph_get()
    me = bpy.data.meshes.new_from_object(tmp.evaluated_get(dg))
    bpy.data.objects.remove(tmp)
    bpy.data.curves.remove(cu)
    me.name = name
    for p in me.polygons:
        p.use_smooth = True
    ob = bpy.data.objects.new(name, me)
    collection.objects.link(ob)
    me.materials.append(material)
    return ob

def text_mesh(name, body, size, loc, rot, collection, material, extrude=0.3, align='CENTER'):
    cu = bpy.data.curves.new(name + '_txt', 'FONT')
    cu.body = body
    cu.size = size
    cu.extrude = extrude
    cu.align_x = align
    cu.align_y = 'CENTER'
    tmp = bpy.data.objects.new(name + '_tmp', cu)
    collection.objects.link(tmp)
    dg = bpy.context.evaluated_depsgraph_get()
    me = bpy.data.meshes.new_from_object(tmp.evaluated_get(dg))
    bpy.data.objects.remove(tmp)
    bpy.data.curves.remove(cu)
    me.name = name
    me.transform(Euler(rot, 'XYZ').to_matrix().to_4x4())
    me.transform(Matrix.Translation(loc))
    ob = bpy.data.objects.new(name, me)
    collection.objects.link(ob)
    me.materials.append(material)
    return ob

# ------------------------------------------------------------------ booleans
def boolean(target, cutter, op='DIFFERENCE', solver='EXACT', remove_cutter=True):
    def run(solv):
        mod = target.modifiers.new('bool', 'BOOLEAN')
        mod.operation = op
        mod.object = cutter
        mod.solver = solv
        if solv == 'EXACT':
            mod.use_self = False
            mod.use_hole_tolerant = True
        dg = bpy.context.evaluated_depsgraph_get()
        me = bpy.data.meshes.new_from_object(target.evaluated_get(dg))
        target.modifiers.remove(mod)
        return me
    me = run(solver)
    if len(me.vertices) == 0:
        bpy.data.meshes.remove(me)
        print('BOOLEAN fallback FLOAT for', target.name)
        me = run('FLOAT')
    if len(me.vertices) == 0:
        bpy.data.meshes.remove(me)
        print('BOOLEAN FAILED for', target.name)
    else:
        old = target.data
        target.data = me
        me.name = old.name
        bpy.data.meshes.remove(old)
    if remove_cutter:
        cm = cutter.data
        bpy.data.objects.remove(cutter)
        if cm.users == 0:
            bpy.data.meshes.remove(cm)
    return target

def cutter_from_bm(name, bm, collection):
    return obj_from_bm(name, bm, collection)

def set_smooth_by_angle(ob, angle_deg=35):
    me = ob.data
    try:
        me.set_sharp_from_angle(angle=math.radians(angle_deg))
        for p in me.polygons:
            p.use_smooth = True
    except Exception:
        pass
