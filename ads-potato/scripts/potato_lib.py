"""Ads Potato - shared Blender (bpy) toolkit.

Style: toon shading (Diffuse -> Shader to RGB -> constant 3-step ramp),
Freestyle pencil lines (Sketchy chaining + Perlin + Spatial noise),
compositor paper grain + cross-hatching in toon-shadow areas (via AOV).
"""
import bpy, bmesh, math, os, json, random
from mathutils import Vector, Matrix, Euler, noise

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ASSETS = os.path.join(ROOT, "assets")
FONTS = os.path.join(ASSETS, "fonts")
FPS = 30


# --------------------------------------------------------------- colour utils
def srgb(h, a=1.0):
    """'#RRGGBB' -> linear RGBA tuple."""
    h = h.lstrip("#")
    out = []
    for i in (0, 2, 4):
        c = int(h[i:i + 2], 16) / 255
        out.append(c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4)
    return (*out, a)


PAL = {
    "peach": "#F6D9B8", "sky": "#9ED3F0", "butter": "#F5C04A", "coral": "#F05A4F",
    "line": "#3A2A1F", "cream": "#FFF4E2", "mint": "#8FD3A8", "leaf": "#5DBB4A",
    "leaf_dk": "#3F8F3A", "wood": "#D99A5B", "wood_dk": "#B5743F", "steel": "#C9D6E0",
    "skin": "#F2B48C", "grey": "#9AA3AD", "greyblue": "#7F8FA3", "pink": "#FF8FA3",
    "white": "#FFFFFF", "ink": "#2B211A", "gold": "#F2B632", "tvbody": "#F08A5D",
}


def C(name, a=1.0):
    return srgb(PAL.get(name, name), a)


# -------------------------------------------------------------- scene / render
def reset():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    for c in list(bpy.data.collections):
        bpy.data.collections.remove(c)
    sc = bpy.context.scene
    for name in ("Lines", "NoLines"):
        col = bpy.data.collections.new(name)
        sc.collection.children.link(col)
    return sc


def col(name):
    return bpy.data.collections[name]


def link(obj, lines=True):
    for c in obj.users_collection:
        c.objects.unlink(obj)
    col("Lines" if lines else "NoLines").objects.link(obj)
    return obj


def setup_render(sc, pct=100, samples=8):
    sc.render.engine = "BLENDER_EEVEE_NEXT"
    sc.render.resolution_x, sc.render.resolution_y = 1080, 1920
    sc.render.resolution_percentage = pct
    sc.render.fps = FPS
    sc.eevee.taa_render_samples = samples
    sc.eevee.use_shadows = True
    sc.eevee.shadow_ray_count = 1
    sc.eevee.shadow_step_count = 4
    sc.view_settings.view_transform = "Standard"
    sc.view_settings.look = "None"
    sc.render.film_transparent = False
    sc.render.image_settings.file_format = "PNG"
    sc.render.image_settings.color_mode = "RGB"
    # world: soft warm ambient (backgrounds are real geometry)
    w = bpy.data.worlds.new("World")
    sc.world = w
    w.use_nodes = True
    bg = w.node_tree.nodes["Background"]
    bg.inputs[0].default_value = C("#FFE9D2")
    bg.inputs[1].default_value = 0.2
    setup_freestyle(sc)
    setup_aov(sc)


def setup_freestyle(sc):
    sc.render.use_freestyle = True
    sc.render.line_thickness_mode = "ABSOLUTE"
    sc.render.line_thickness = 1.0
    vl = sc.view_layers[0]
    vl.use_freestyle = True
    fs = vl.freestyle_settings
    fs.crease_angle = math.radians(128)
    fs.use_smoothness = True
    for ls in list(fs.linesets):
        fs.linesets.remove(ls)
    ls = fs.linesets.new("Pencil")
    ls.select_by_visibility = True
    ls.visibility = "VISIBLE"
    ls.select_by_edge_types = True
    ls.select_silhouette = True
    ls.select_border = True
    ls.select_crease = True
    ls.select_external_contour = True
    ls.select_by_collection = True
    ls.collection = col("Lines")
    ls.collection_negation = "INCLUSIVE"
    st = ls.linestyle
    st.name = "PencilBrown"
    st.color = C("line")[:3]
    st.thickness = 3.2
    st.thickness_position = "CENTER"
    st.caps = "ROUND"
    st.chaining = "SKETCHY"
    st.rounds = 2
    st.use_chain_count = False
    pn = st.geometry_modifiers.new("Perlin", "PERLIN_NOISE_1D")
    pn.frequency, pn.amplitude, pn.octaves = 9.0, 1.6, 2
    sn = st.geometry_modifiers.new("Spatial", "SPATIAL_NOISE")
    sn.amplitude, sn.scale, sn.octaves = 1.3, 22.0, 2
    sn.smooth = True
    tn = st.thickness_modifiers.new("Pressure", "NOISE")
    tn.amplitude, tn.period = 1.4, 28.0
    tn.blend = "ADD"
    am = st.alpha_modifiers.new("Grain", "NOISE")
    am.amplitude, am.period = 0.25, 9.0
    # "boiling" lines: new pencil wobble every 2 frames (hand-drawn on twos)
    fc = st.driver_add('geometry_modifiers["Perlin"].seed')
    fc.driver.type = "SCRIPTED"
    fc.driver.expression = "floor(frame/2)"
    fc2 = st.driver_add('geometry_modifiers["Perlin"].angle')
    fc2.driver.type = "SCRIPTED"
    fc2.driver.expression = "floor(frame/2)*1.37"


def setup_aov(sc):
    vl = sc.view_layers[0]
    if "shade" not in [a.name for a in vl.aovs]:
        a = vl.aovs.add()
        a.name, a.type = "shade", "VALUE"


def setup_compositor(sc, hatch_strength=0.42, grain_strength=0.22):
    sc.use_nodes = True
    nt = sc.node_tree
    nt.nodes.clear()
    N, L = nt.nodes, nt.links
    rl = N.new("CompositorNodeRLayers"); rl.location = (-900, 0)

    def img(path):
        im = bpy.data.images.load(path, check_existing=True)
        n = N.new("CompositorNodeImage"); n.image = im
        s = N.new("CompositorNodeScale"); s.space = "RENDER_SIZE"; s.frame_method = "STRETCH"
        L.new(n.outputs[0], s.inputs[0])
        return n, s

    hn, hs = img(os.path.join(ASSETS, "hatch.png")); hn.location = (-900, -400); hs.location = (-700, -400)
    gn, gs = img(os.path.join(ASSETS, "paper_grain.png")); gn.location = (-900, -700); gs.location = (-700, -700)
    # hatch: multiply, factor = AOV shade * strength
    fac = N.new("CompositorNodeMath"); fac.operation = "MULTIPLY"; fac.location = (-500, -200)
    fac.inputs[1].default_value = hatch_strength
    L.new(rl.outputs["shade"], fac.inputs[0])
    mh = N.new("CompositorNodeMixRGB"); mh.blend_type = "MULTIPLY"; mh.location = (-300, 0)
    L.new(fac.outputs[0], mh.inputs[0]); L.new(rl.outputs["Image"], mh.inputs[1]); L.new(hs.outputs[0], mh.inputs[2])
    # paper grain: overlay everywhere
    mg = N.new("CompositorNodeMixRGB"); mg.blend_type = "OVERLAY"; mg.location = (-100, 0)
    mg.inputs[0].default_value = grain_strength
    L.new(mh.outputs[0], mg.inputs[1]); L.new(gs.outputs[0], mg.inputs[2])
    # gentle warm vignette-free finish
    out = N.new("CompositorNodeComposite"); out.location = (150, 0)
    L.new(mg.outputs[0], out.inputs[0])


# ------------------------------------------------------------------ materials
def _ramp(nt, stops, interp="CONSTANT"):
    r = nt.nodes.new("ShaderNodeValToRGB")
    r.color_ramp.interpolation = interp
    els = r.color_ramp.elements
    while len(els) < len(stops):
        els.new(0.5)
    for e, (p, c) in zip(els, stops):
        e.position = p
        e.color = c if len(c) == 4 else (*c, 1)
    return r


def toon(name, color="cream", builder=None, shadow="#B48A9A", mid="#E8D2CC",
         steps=(0.2, 0.5), emit_boost=1.0, aov=True, bump=None):
    """Painted toon: Diffuse -> Shader to RGB -> 3-step constant ramp -> x base colour.
    builder(nt) may return a colour socket (procedural base colour).
    bump(nt) may return a normal socket."""
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    nt.nodes.clear()
    N, L = nt.nodes, nt.links
    out = N.new("ShaderNodeOutputMaterial")
    dif = N.new("ShaderNodeBsdfDiffuse")
    dif.inputs[0].default_value = (1, 1, 1, 1)
    if bump:
        L.new(bump(nt), dif.inputs["Normal"])
    s2r = N.new("ShaderNodeShaderToRGB")
    L.new(dif.outputs[0], s2r.inputs[0])
    bw = N.new("ShaderNodeRGBToBW")
    L.new(s2r.outputs[0], bw.inputs[0])
    ramp = _ramp(nt, [(0.0, C(shadow)), (steps[0], C(mid)), (steps[1], (1, 1, 1, 1))])
    L.new(bw.outputs[0], ramp.inputs[0])
    mul = N.new("ShaderNodeMix"); mul.data_type = "RGBA"; mul.blend_type = "MULTIPLY"
    mul.inputs[0].default_value = 1.0
    L.new(ramp.outputs[0], mul.inputs[6])
    if builder:
        L.new(builder(nt), mul.inputs[7])
    else:
        mul.inputs[7].default_value = C(color) if isinstance(color, str) else color
    em = N.new("ShaderNodeEmission")
    em.inputs[1].default_value = emit_boost
    L.new(mul.outputs[2], em.inputs[0])
    L.new(em.outputs[0], out.inputs[0])
    if aov:
        # shade AOV: 1 in deep shadow, 0.45 in mid tone, 0 when lit -> drives hatching
        sr = _ramp(nt, [(0.0, (1, 1, 1, 1)), (steps[0], (0.45, 0.45, 0.45, 1)), (steps[1], (0, 0, 0, 1))])
        L.new(bw.outputs[0], sr.inputs[0])
        ao = N.new("ShaderNodeOutputAOV"); ao.aov_name = "shade"
        L.new(sr.outputs[0], ao.inputs["Value"])
    return m


def flat(name, color, strength=1.0, alpha=None):
    """Unlit emission (backdrops, screens, glows)."""
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    em = nt.nodes.new("ShaderNodeEmission")
    em.inputs[0].default_value = C(color) if isinstance(color, str) else color
    em.inputs[1].default_value = strength
    if alpha is None:
        nt.links.new(em.outputs[0], out.inputs[0])
    else:
        tr = nt.nodes.new("ShaderNodeBsdfTransparent")
        mx = nt.nodes.new("ShaderNodeMixShader")
        mx.inputs[0].default_value = alpha
        nt.links.new(tr.outputs[0], mx.inputs[1]); nt.links.new(em.outputs[0], mx.inputs[2])
        nt.links.new(mx.outputs[0], out.inputs[0])
        m.surface_render_method = "BLENDED"
    return m


def gradient_mat(name, stops, axis="Z", noise_amt=0.0, strength=1.0):
    """Soft painted gradient along an object's generated axis (backgrounds)."""
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    nt.nodes.clear()
    N, L = nt.nodes, nt.links
    out = N.new("ShaderNodeOutputMaterial")
    tc = N.new("ShaderNodeTexCoord")
    sep = N.new("ShaderNodeSeparateXYZ")
    L.new(tc.outputs["Generated"], sep.inputs[0])
    src = sep.outputs[{"X": 0, "Y": 1, "Z": 2}[axis]]
    if noise_amt:
        nz = N.new("ShaderNodeTexNoise"); nz.inputs["Scale"].default_value = 3.0
        L.new(tc.outputs["Generated"], nz.inputs[0])
        add = N.new("ShaderNodeMath"); add.operation = "MULTIPLY_ADD"
        add.inputs[1].default_value = noise_amt
        L.new(nz.outputs[0], add.inputs[0]); L.new(src, add.inputs[2])
        sub = N.new("ShaderNodeMath"); sub.operation = "SUBTRACT"; sub.inputs[1].default_value = noise_amt * 0.5
        L.new(add.outputs[0], sub.inputs[0]); src = sub.outputs[0]
    r = _ramp(nt, [(p, C(c)) for p, c in stops], "EASE")
    L.new(src, r.inputs[0])
    em = N.new("ShaderNodeEmission"); em.inputs[1].default_value = strength
    L.new(r.outputs[0], em.inputs[0]); L.new(em.outputs[0], out.inputs[0])
    return m


def image_mat(name, path, strength=1.0, movie=False):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    tex = nt.nodes.new("ShaderNodeTexImage")
    tex.image = bpy.data.images.load(path, check_existing=True)
    if movie:
        tex.image.source = "MOVIE"
        tex.image_user.use_auto_refresh = True
        tex.image_user.frame_duration = 100000
    tex.extension = "CLIP"
    em = nt.nodes.new("ShaderNodeEmission"); em.inputs[1].default_value = strength
    nt.links.new(tex.outputs[0], em.inputs[0]); nt.links.new(em.outputs[0], out.inputs[0])
    return m, tex


def potato_skin():
    """Realistic-but-colourful potato skin: tan/golden/brown mottling, freckles,
    small dimple 'eyes' and a bump map, all procedural."""
    def builder(nt):
        N, L = nt.nodes, nt.links
        tc = N.new("ShaderNodeTexCoord")
        nz = N.new("ShaderNodeTexNoise")
        nz.inputs["Scale"].default_value = 2.2; nz.inputs["Detail"].default_value = 6
        L.new(tc.outputs["Object"], nz.inputs[0])
        base = _ramp(nt, [(0.30, C("#E2AE62")), (0.50, C("#F0C45A")), (0.72, C("#C98F55"))], "EASE")
        L.new(nz.outputs[0], base.inputs[0])
        # freckles
        vf = N.new("ShaderNodeTexVoronoi"); vf.inputs["Scale"].default_value = 16.0
        vf.inputs["Randomness"].default_value = 1.0
        L.new(tc.outputs["Object"], vf.inputs[0])
        fr = _ramp(nt, [(0.0, (1, 1, 1, 1)), (0.075, (0, 0, 0, 1))], "LINEAR")
        L.new(vf.outputs["Distance"], fr.inputs[0])
        # only some cells get a freckle
        rc = N.new("ShaderNodeSeparateColor"); L.new(vf.outputs["Color"], rc.inputs[0])
        gate = N.new("ShaderNodeMath"); gate.operation = "GREATER_THAN"; gate.inputs[1].default_value = 0.55
        L.new(rc.outputs[0], gate.inputs[0])
        fm = N.new("ShaderNodeMath"); fm.operation = "MULTIPLY"
        L.new(fr.outputs[0], fm.inputs[0]); L.new(gate.outputs[0], fm.inputs[1])
        mf = N.new("ShaderNodeMix"); mf.data_type = "RGBA"
        L.new(fm.outputs[0], mf.inputs[0]); L.new(base.outputs[0], mf.inputs[6])
        mf.inputs[7].default_value = C("#9A6436")
        # potato "eyes" (bigger, sparse dimples)
        ve = N.new("ShaderNodeTexVoronoi"); ve.inputs["Scale"].default_value = 4.5
        L.new(tc.outputs["Object"], ve.inputs[0])
        er = _ramp(nt, [(0.0, (1, 1, 1, 1)), (0.06, (0.6, 0.6, 0.6, 1)), (0.11, (0, 0, 0, 1))], "LINEAR")
        L.new(ve.outputs["Distance"], er.inputs[0])
        me = N.new("ShaderNodeMix"); me.data_type = "RGBA"
        L.new(er.outputs[0], me.inputs[0]); L.new(mf.outputs[2], me.inputs[6])
        me.inputs[7].default_value = C("#A8703F")
        nt["_eyes_dist"] = 1
        return me.outputs[2]

    def bump(nt):
        N, L = nt.nodes, nt.links
        tc = N.new("ShaderNodeTexCoord")
        nz = N.new("ShaderNodeTexNoise"); nz.inputs["Scale"].default_value = 14; nz.inputs["Detail"].default_value = 8
        L.new(tc.outputs["Object"], nz.inputs[0])
        ve = N.new("ShaderNodeTexVoronoi"); ve.inputs["Scale"].default_value = 4.5
        L.new(tc.outputs["Object"], ve.inputs[0])
        cl = N.new("ShaderNodeMath"); cl.operation = "MINIMUM"; cl.inputs[1].default_value = 0.12
        L.new(ve.outputs["Distance"], cl.inputs[0])
        add = N.new("ShaderNodeMath"); add.operation = "MULTIPLY_ADD"; add.inputs[1].default_value = 0.25
        L.new(nz.outputs[0], add.inputs[0]); L.new(cl.outputs[0], add.inputs[2])
        b = N.new("ShaderNodeBump"); b.inputs["Strength"].default_value = 0.22; b.inputs["Distance"].default_value = 0.05
        L.new(add.outputs[0], b.inputs["Height"])
        return b.outputs[0]

    return toon("PotatoSkin", builder=builder, bump=bump, shadow="#B47A6E", mid="#E6C3B0",
                steps=(0.2, 0.5))


# ---------------------------------------------------------------- mesh helpers
def new_obj(name, me, lines=True):
    o = bpy.data.objects.new(name, me)
    bpy.context.scene.collection.objects.link(o)
    return link(o, lines)


def add_mat(o, m):
    o.data.materials.append(m)
    return o


def uv_sphere(name, r=1.0, seg=32, rings=16, loc=(0, 0, 0), scale=(1, 1, 1), mat=None, lines=True, smooth=True):
    me = bpy.data.meshes.new(name)
    bm = bmesh.new()
    bmesh.ops.create_uvsphere(bm, u_segments=seg, v_segments=rings, radius=r)
    bm.to_mesh(me); bm.free()
    if smooth:
        for p in me.polygons:
            p.use_smooth = True
    o = new_obj(name, me, lines)
    o.location, o.scale = loc, scale
    if mat:
        add_mat(o, mat)
    return o


def box(name, size=(1, 1, 1), loc=(0, 0, 0), mat=None, bevel=0.0, lines=True, segs=3):
    me = bpy.data.meshes.new(name)
    bm = bmesh.new()
    bmesh.ops.create_cube(bm, size=1.0)
    for v in bm.verts:
        v.co = Vector((v.co.x * size[0], v.co.y * size[1], v.co.z * size[2]))
    bm.to_mesh(me); bm.free()
    o = new_obj(name, me, lines)
    o.location = loc
    if bevel:
        bv = o.modifiers.new("bevel", "BEVEL"); bv.width = bevel; bv.segments = segs
        bv.limit_method = "NONE"
        for p in me.polygons:
            p.use_smooth = True
        o.data.shade_smooth() if hasattr(o.data, "shade_smooth") else None
    if mat:
        add_mat(o, mat)
    return o


def cylinder(name, r=1, depth=1, loc=(0, 0, 0), rot=(0, 0, 0), mat=None, verts=32, lines=True, smooth=True):
    me = bpy.data.meshes.new(name)
    bm = bmesh.new()
    bmesh.ops.create_cone(bm, cap_ends=True, segments=verts, radius1=r, radius2=r, depth=depth)
    bm.to_mesh(me); bm.free()
    if smooth:
        for p in me.polygons:
            if len(p.vertices) == 4:
                p.use_smooth = True
    o = new_obj(name, me, lines)
    o.location, o.rotation_euler = loc, rot
    if mat:
        add_mat(o, mat)
    return o


def capsule(name, r, length, mat=None, lines=True, seg=20):
    """Capsule along +Z from 0 to length."""
    me = bpy.data.meshes.new(name)
    bm = bmesh.new()
    bmesh.ops.create_uvsphere(bm, u_segments=seg, v_segments=12, radius=r)
    for v in bm.verts:
        if v.co.z > 0:
            v.co.z += length - 2 * r if length > 2 * r else 0
        v.co.z += r
    bm.to_mesh(me); bm.free()
    for p in me.polygons:
        p.use_smooth = True
    o = new_obj(name, me, lines)
    if mat:
        add_mat(o, mat)
    return o


def plane(name, w, h, loc=(0, 0, 0), rot=(math.radians(90), 0, 0), mat=None, lines=False):
    me = bpy.data.meshes.new(name)
    bm = bmesh.new()
    bmesh.ops.create_grid(bm, x_segments=1, y_segments=1, size=0.5)
    for v in bm.verts:
        v.co.x *= w; v.co.y *= h
    bm.to_mesh(me); bm.free()
    me.uv_layers.new(name="UVMap")
    for li, loop in enumerate(me.loops):
        co = me.vertices[loop.vertex_index].co
        me.uv_layers[0].data[li].uv = (co.x / w + 0.5, co.y / h + 0.5)
    o = new_obj(name, me, lines)
    o.location, o.rotation_euler = loc, rot
    if mat:
        add_mat(o, mat)
    return o


def poly_mesh(name, pts2d, depth=0.05, mat=None, lines=True, loc=(0, 0, 0), rot=(math.radians(90), 0, 0)):
    """Extruded 2D polygon (x,y) -> flat solid in local XY, extruded along Z."""
    me = bpy.data.meshes.new(name)
    bm = bmesh.new()
    vs = [bm.verts.new((x, y, 0)) for x, y in pts2d]
    f = bm.faces.new(vs)
    bmesh.ops.triangulate(bm, faces=[f]) if False else None
    r = bmesh.ops.extrude_face_region(bm, geom=[f])
    for v in [e for e in r["geom"] if isinstance(e, bmesh.types.BMVert)]:
        v.co.z += depth
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    bm.to_mesh(me); bm.free()
    o = new_obj(name, me, lines)
    o.location, o.rotation_euler = loc, rot
    if mat:
        add_mat(o, mat)
    return o


def text(name, body, font="LuckiestGuy-Regular.ttf", size=1.0, loc=(0, 0, 0), rot=(math.radians(90), 0, 0),
         mat=None, extrude=0.04, align="CENTER", lines=True, bevel=0.0, spacing=1.0, shadow=False):
    cu = bpy.data.curves.new(name, "FONT")
    cu.body = body
    cu.font = bpy.data.fonts.load(os.path.join(FONTS, font), check_existing=True)
    cu.size = size
    cu.extrude = extrude
    cu.bevel_depth = bevel
    cu.align_x = align
    cu.align_y = "CENTER"
    cu.space_character = spacing
    o = bpy.data.objects.new(name, cu)
    bpy.context.scene.collection.objects.link(o)
    link(o, lines)
    o.location, o.rotation_euler = loc, rot
    if mat:
        cu.materials.append(mat)
    if shadow:  # clean dark drop shadow (legible headline text)
        sh = text(name + "Shadow", body, font, size, (0, 0, 0), (0, 0, 0), flat("TxtShadow", "#3A2A1F", 1.0),
                  0.0, align, False, 0.0, spacing)
        sh.parent = o
        sh.location = (size * 0.045, -size * 0.045, 0.02 + extrude)  # local: right, down, behind
        sh.location = (size * 0.045, -size * 0.05, -extrude - 0.02)
    return o


def curve_line(name, pts, bevel=0.03, mat=None, lines=False, cyclic=False):
    cu = bpy.data.curves.new(name, "CURVE")
    cu.dimensions = "3D"
    cu.bevel_depth = bevel
    cu.bevel_resolution = 3
    cu.use_fill_caps = True
    sp = cu.splines.new("POLY")
    sp.points.add(len(pts) - 1)
    for p, c in zip(sp.points, pts):
        p.co = (*c, 1)
    sp.use_cyclic_u = cyclic
    o = bpy.data.objects.new(name, cu)
    bpy.context.scene.collection.objects.link(o)
    link(o, lines)
    if mat:
        cu.materials.append(mat)
    return o


def parent(child, par, keep=True):
    mw = child.matrix_world.copy()
    child.parent = par
    if keep:
        child.matrix_parent_inverse = par.matrix_world.inverted()
    return child


def empty(name, loc=(0, 0, 0)):
    o = bpy.data.objects.new(name, None)
    bpy.context.scene.collection.objects.link(o)
    link(o, False)
    o.location = loc
    return o


# ------------------------------------------------------------------- keyframes
def key(o, path, frame, value=None, interp=None, index=-1):
    if value is not None:
        if index >= 0:
            getattr(o, path)[index] = value
        else:
            setattr(o, path, value)
    o.keyframe_insert(path, frame=frame, index=index)
    if interp:
        ad = o.animation_data if hasattr(o, "animation_data") and o.animation_data else None
        if ad and ad.action:
            for fc in ad.action.fcurves:
                if fc.data_path == path:
                    for kp in fc.keyframe_points:
                        if abs(kp.co.x - frame) < 0.01:
                            kp.interpolation = interp
                            if interp == "BACK":
                                kp.easing = "EASE_OUT"


def set_interp(o, interp="BEZIER", easing="AUTO"):
    ad = o.animation_data
    if ad and ad.action:
        for fc in ad.action.fcurves:
            for kp in fc.keyframe_points:
                kp.interpolation = interp
                kp.easing = easing


def pop_in(o, frame, final_scale=None, dur=7, overshoot=1.18):
    """Cartoon pop: 0 -> overshoot -> 1."""
    s = Vector(final_scale or o.scale)
    key(o, "scale", frame - 1, Vector((0.001, 0.001, 0.001)))
    key(o, "scale", frame + int(dur * 0.6), s * overshoot)
    key(o, "scale", frame + dur, s)


def hide_until(o, frame, start=1):
    """Hide in render before `frame` (works for parents by hiding children too)."""
    for ob in [o] + list(o.children_recursive):
        ob.hide_render = True
        ob.keyframe_insert("hide_render", frame=start)
        ob.hide_render = False
        ob.keyframe_insert("hide_render", frame=frame)
        ob.hide_viewport = False


def hide_after(o, frame):
    for ob in [o] + list(o.children_recursive):
        ob.hide_render = False
        ob.keyframe_insert("hide_render", frame=frame - 1)
        ob.hide_render = True
        ob.keyframe_insert("hide_render", frame=frame)


def visible_between(o, f0, f1, start=1):
    for ob in [o] + list(o.children_recursive):
        ob.hide_render = True
        ob.keyframe_insert("hide_render", frame=start)
        ob.hide_render = False
        ob.keyframe_insert("hide_render", frame=f0)
        ob.hide_render = True
        ob.keyframe_insert("hide_render", frame=f1)


def sec(t):
    """seconds (part-local) -> frame number (frame 1 == 0.0 s)."""
    return int(round(t * FPS)) + 1


# ------------------------------------------------------------------- camera
def camera(name, loc, target, lens=35):
    cd = bpy.data.cameras.new(name)
    cd.lens = lens
    cd.sensor_fit = "VERTICAL"
    cd.sensor_height = 36
    cd.clip_start = 0.1
    cd.clip_end = 200
    o = bpy.data.objects.new(name, cd)
    bpy.context.scene.collection.objects.link(o)
    link(o, False)
    tgt = empty(name + "_tgt", target)
    tc = o.constraints.new("TRACK_TO")
    tc.target = tgt
    tc.track_axis = "TRACK_NEGATIVE_Z"
    tc.up_axis = "UP_Y"
    o.location = loc
    o["tgt"] = tgt.name
    return o, tgt


def cam_move(cam, tgt, f0, f1, loc0, loc1, t0=None, t1=None, lens0=None, lens1=None):
    key(cam, "location", f0, Vector(loc0))
    key(cam, "location", f1, Vector(loc1))
    if t0 is not None:
        key(tgt, "location", f0, Vector(t0))
        key(tgt, "location", f1, Vector(t1))
    if lens0:
        cam.data.lens = lens0; cam.data.keyframe_insert("lens", frame=f0)
        cam.data.lens = lens1; cam.data.keyframe_insert("lens", frame=f1)
    for ob in (cam, tgt, cam.data):
        if ob.animation_data and ob.animation_data.action:
            for fc in ob.animation_data.action.fcurves:
                for kp in fc.keyframe_points:
                    kp.interpolation = "SINE"
                    kp.easing = "EASE_IN_OUT"


def bind_camera(sc, cam, frame):
    m = sc.timeline_markers.new(cam.name, frame=frame)
    m.camera = cam


def light_setup(sun_rot=(math.radians(58), 0, math.radians(-62)), sun_col="#FFE7C4",
                sun_e=4.2, fill_col="#BFE3FF", fill_e=0.55):
    s = bpy.data.lights.new("Sun", "SUN")
    s.energy = sun_e
    s.color = C(sun_col)[:3]
    s.angle = math.radians(6)
    so = bpy.data.objects.new("Sun", s)
    bpy.context.scene.collection.objects.link(so); link(so, False)
    so.rotation_euler = sun_rot
    f = bpy.data.lights.new("Fill", "SUN")
    f.energy = fill_e
    f.color = C(fill_col)[:3]
    f.use_shadow = False
    fo = bpy.data.objects.new("Fill", f)
    bpy.context.scene.collection.objects.link(fo); link(fo, False)
    fo.rotation_euler = (math.radians(70), 0, math.radians(140))
    return so, fo
