"""Sets and props for Ads Potato (all original, stylised; no logos)."""
import bpy, bmesh, math, os, random, json
from mathutils import Vector
import potato_lib as P

CLIPS = os.path.join(P.ROOT, "clips")


# ------------------------------------------------------------------ kitchen
def kitchen(wall_y=7.0, board=(-0.2, -0.2), props=True):
    objs = []
    wood = P.toon("CounterWood", "wood", shadow="#9C6A52", mid="#D8A57E")
    top = P.box("CounterTop", (30, 12, 0.5), loc=(0, 1.0, -0.25), mat=wood, bevel=0.06, lines=True)
    front = P.box("CounterFront", (30, 0.4, 6), loc=(0, -5.2, -3.4),
                  mat=P.toon("Cabinet", "#9ED3F0", shadow="#7A97B8", mid="#A9CDE6"), lines=True)
    # wall: peach -> butter painted gradient, with a soft tile grid
    wall = P.plane("Wall", 40, 24, loc=(0, wall_y, 8), mat=_tiles(), lines=False)
    # window with sky gradient
    win_mat = P.gradient_mat("WindowSky", [(0.0, "#FFE3B3"), (0.45, "#BFE6F7"), (1.0, "#8FCBEF")], "Y")
    win = P.plane("WindowSky", 6.5, 6.0, loc=(-3.2, wall_y - 0.05, 7.5), mat=win_mat, lines=False)
    frame_mat = P.toon("WinFrame", "cream", shadow="#C7A98F", mid="#EBDCCB")
    for nm, sz, lc in (("WinTop", (7.2, 0.3, 0.35), (-3.2, wall_y - 0.2, 10.6)),
                       ("WinBot", (7.6, 0.8, 0.35), (-3.2, wall_y - 0.4, 4.4)),
                       ("WinL", (0.35, 0.3, 6.4), (-6.55, wall_y - 0.2, 7.5)),
                       ("WinR", (0.35, 0.3, 6.4), (0.15, wall_y - 0.2, 7.5)),
                       ("WinMid", (0.2, 0.25, 6.0), (-3.2, wall_y - 0.2, 7.5))):
        P.box(nm, sz, loc=lc, mat=frame_mat, bevel=0.04)
    # sun disc + soft clouds in the window
    P.uv_sphere("SunDisc", 0.9, 24, 12, loc=(-4.6, wall_y - 0.1, 9.3), scale=(1, 0.05, 1),
                mat=P.flat("SunDiscM", "#FFF1B8", 1.1), lines=False)
    for cx, cz, s in ((-2.0, 8.6, 1.0), (-5.2, 6.6, 0.7)):
        for dx, dz, r in ((0, 0, 0.55), (0.55, 0.1, 0.45), (-0.55, -0.05, 0.42)):
            P.uv_sphere("Cloud", r * s, 16, 8, loc=(cx + dx * s, wall_y - 0.12, cz + dz * s), scale=(1, 0.05, 0.75),
                        mat=P.flat("CloudM", "#FFFFFF", 1.0), lines=False)
    # shelf + jars + plant
    shelf = P.box("Shelf", (7, 1.2, 0.25), loc=(5.0, wall_y - 0.6, 8.2), mat=wood, bevel=0.03)
    jar_cols = ["coral", "butter", "mint"]
    for i, x in enumerate((3.2, 4.6, 6.0)):
        h = 1.2 + 0.3 * (i % 2)
        P.cylinder(f"Jar{i}", 0.5, h, loc=(x, wall_y - 0.7, 8.33 + h / 2),
                   mat=P.toon(f"JarM{i}", jar_cols[i], shadow="#B07A7A", mid="#E8C9B8"), verts=24)
        P.cylinder(f"Lid{i}", 0.53, 0.18, loc=(x, wall_y - 0.7, 8.33 + h + 0.09),
                   mat=P.toon("LidM", "cream", shadow="#B89C88", mid="#E9DCCF"), verts=24)
    # cutting board, mug, utensil pot on counter
    P.box("Board", (4.2, 2.6, 0.22), loc=(board[0], board[1], 0.11), mat=P.toon("BoardM", "#E7B57A", shadow="#A87A5E", mid="#DDB08A"), bevel=0.08)
    P.cylinder("Mug", 0.55, 1.1, loc=(5.2, 2.4, 0.55), mat=P.toon("MugM", "coral", shadow="#A3474B", mid="#E05A55"), verts=24)
    P.cylinder("Pot", 0.6, 1.4, loc=(-5.4, 3.0, 0.7), mat=P.toon("PotM", "sky", shadow="#6F8FB0", mid="#93C3E3"), verts=24)
    for i, a in enumerate((-12, 4, 16)):
        P.cylinder(f"Spoon{i}", 0.07, 2.4, loc=(-5.4 + 0.15 * i - 0.15, 3.0, 2.0), rot=(0, math.radians(a), 0),
                   mat=P.toon("SpoonM", "wood_dk", shadow="#7A4E33", mid="#A8703F"), verts=10)
    return top


def _tiles():
    m = bpy.data.materials.new("WallTiles")
    m.use_nodes = True
    nt = m.node_tree; nt.nodes.clear()
    N, L = nt.nodes, nt.links
    out = N.new("ShaderNodeOutputMaterial")
    tc = N.new("ShaderNodeTexCoord")
    sep = N.new("ShaderNodeSeparateXYZ"); L.new(tc.outputs["Generated"], sep.inputs[0])
    grad = P._ramp(nt, [(0.0, P.C("#F6D9B8")), (0.55, P.C("#F8DDB0")), (1.0, P.C("#F5C977"))], "EASE")
    L.new(sep.outputs[1], grad.inputs[0])
    br = N.new("ShaderNodeTexBrick")
    br.inputs["Scale"].default_value = 1.0
    br.inputs["Mortar Size"].default_value = 0.004
    br.inputs["Brick Width"].default_value = 0.025
    br.inputs["Row Height"].default_value = 0.0417
    br.offset = 0.0
    br.inputs["Color1"].default_value = (1, 1, 1, 1); br.inputs["Color2"].default_value = (0.985, 0.985, 0.985, 1)
    br.inputs["Mortar"].default_value = (0.93, 0.885, 0.85, 1)
    L.new(tc.outputs["Generated"], br.inputs["Vector"])
    mul = N.new("ShaderNodeMix"); mul.data_type = "RGBA"; mul.blend_type = "MULTIPLY"; mul.inputs[0].default_value = 1
    L.new(grad.outputs[0], mul.inputs[6]); L.new(br.outputs[0], mul.inputs[7])
    em = N.new("ShaderNodeEmission"); L.new(mul.outputs[2], em.inputs[0]); L.new(em.outputs[0], out.inputs[0])
    return m


def backdrop(name, stops, loc=(0, 10, 6), size=(40, 30), axis="Y", noise=0.06):
    return P.plane(name, size[0], size[1], loc=loc, mat=P.gradient_mat(name + "M", stops, axis, noise), lines=False)


# ------------------------------------------------------------------ hands
def cartoon_hand(name, side=-1, pose="open", sleeve="coral"):
    """Stylised cartoon hand.
    open: palm faces local -Y, fingers +Z, sleeve runs off along -Z.
    grip: a fist round a vertical handle (local Z), sleeve runs off along +X*side."""
    skin = P.toon("HandSkin", "#F7BE96", shadow="#C98577", mid="#EFAE8E")
    sl_m = P.toon(name + "SleeveM", sleeve, shadow="#9E4747" if sleeve == "coral" else "#6F8FB0",
                  mid="#DB5550" if sleeve == "coral" else "#93C3E3")
    cuff_m = P.toon("Cuff", "cream", shadow="#C3A58E", mid="#EBDCCB")
    root = P.empty(name)
    parts = []
    if pose == "open":
        parts.append(P.uv_sphere(name + "Palm", 0.7, 32, 16, loc=(0, 0, 0.55), scale=(1.0, 0.55, 0.95), mat=skin))
        parts.append(P.cylinder(name + "Cuff", 0.62, 0.5, loc=(0, 0, -0.15), mat=cuff_m, verts=28))
        parts.append(P.cylinder(name + "Sleeve", 0.78, 9.0, loc=(0, 0, -4.9), mat=sl_m, verts=28))
        for i, (x, ln, ang) in enumerate(((-0.42, 0.62, -8), (-0.14, 0.75, -2), (0.14, 0.72, 3), (0.42, 0.58, 9))):
            f = P.capsule(f"{name}F{i}", 0.15, ln, mat=skin)
            f.location = (x, -0.02, 1.1)
            f.rotation_euler = (math.radians(-22), math.radians(ang), 0)
            parts.append(f)
        th = P.capsule(f"{name}Th", 0.16, 0.6, mat=skin)
        th.location = (0.55 * -side, -0.1, 0.45)
        th.rotation_euler = (math.radians(-25), math.radians(60 * -side), 0)
        parts.append(th)
    else:
        parts.append(P.uv_sphere(name + "Palm", 0.66, 32, 16, loc=(0.25 * side, 0.05, 0.55), scale=(0.9, 0.8, 0.95), mat=skin))
        for i, z in enumerate((0.98, 0.7, 0.42, 0.14)):
            f = P.capsule(f"{name}F{i}", 0.16, 0.78, mat=skin)
            f.rotation_euler = (0, math.radians(-90 * side), 0)
            f.location = (0.4 * side, -0.42, z)
            parts.append(f)
        th = P.capsule(f"{name}Th", 0.17, 0.7, mat=skin)
        th.rotation_euler = (0, math.radians(-90 * side), math.radians(-25 * side))
        th.location = (0.45 * side, -0.25, 1.2)
        parts.append(th)
        parts.append(P.cylinder(name + "Cuff", 0.6, 0.5, loc=(1.0 * side, 0.05, 0.55), rot=(0, math.radians(90), 0), mat=cuff_m, verts=28))
        parts.append(P.cylinder(name + "Sleeve", 0.76, 9.0, loc=(5.7 * side, 0.05, 0.55), rot=(0, math.radians(90), 0), mat=sl_m, verts=28))
    for o in parts:
        o.parent = root
    return root


def orient(obj, fingers, palm):
    """Rotate obj so local +Z points along `fingers` and local -Y along `palm`."""
    from mathutils import Matrix
    z = Vector(fingers).normalized()
    y = -Vector(palm)
    y = (y - z * y.dot(z)).normalized()
    x = y.cross(z)
    m = Matrix((x, y, z)).transposed()
    obj.rotation_mode = "XYZ"
    obj.rotation_euler = m.to_euler()


def knife(name="Knife"):
    """Chef knife: blade along +X from origin (handle end at origin, along -X)."""
    root = P.empty(name)
    steel = P.toon("Steel", "#C4D3E0", shadow="#6E8196", mid="#9FB2C4", steps=(0.2, 0.5))
    pts = [(0, -0.36), (3.4, -0.36), (4.3, -0.12), (4.75, 0.42), (0.0, 0.5)]
    # curved belly
    blade_pts = [(0.0, 0.5), (0.0, -0.36)]
    for i in range(1, 21):
        t = i / 20
        x = 4.75 * t
        y = -0.36 + 0.78 * max(0, (t - 0.62) / 0.38) ** 2.2
        blade_pts.append((x, y))
    blade_pts += [(4.4, 0.47), (2.0, 0.53)]
    bl = P.poly_mesh(name + "Blade", blade_pts, depth=0.07, mat=steel, loc=(0.35, 0.035, 0))
    bl.parent = root
    # shine stripe (no lines)
    sh = P.poly_mesh(name + "Shine", [(0.6, 0.22), (3.7, 0.18), (3.9, 0.3), (0.6, 0.34)], depth=0.075,
                     mat=P.flat("Shine", "#FFFFFF", 1.0), loc=(0.35, 0.04, 0), lines=False)
    sh.parent = root
    wood = P.toon("Handle", "#5B3A2A", shadow="#3A2418", mid="#4F3224")
    hd = P.box(name + "Handle", (2.1, 0.3, 0.62), loc=(-0.75, 0, 0.06), mat=wood, bevel=0.12)
    hd.parent = root
    bol = P.box(name + "Bolster", (0.3, 0.34, 0.82), loc=(0.32, 0, 0.07), mat=steel, bevel=0.06)
    bol.parent = root
    for x in (-1.3, -0.75, -0.2):
        r = P.cylinder(name + "Rivet", 0.07, 0.34, loc=(x, 0, 0.08), rot=(math.radians(90), 0, 0),
                       mat=P.flat("Rivet", "#E6EEF5", 1.0), verts=12, lines=False)
        r.parent = root
    return root


# ------------------------------------------------------------------ TV
def crt_tv(name="TV", screen_img=None, clip_name=None, credit=None):
    """Chunky retro CRT on little legs. Screen = placeholder image; if
    clips/<clip_name> exists it is used instead (drop-in replacement).
    SCREEN_MODE=green renders a pure chroma-green screen for keying in an NLE;
    SCREEN_MODE=placeholder_only ignores clips/ and always shows the placeholder."""
    root = P.empty(name)
    body = P.box(name + "Body", (4.2, 3.0, 3.4), loc=(0, 0, 2.05), mat=P.toon("TVBody", "tvbody", shadow="#A95744", mid="#E07E56"), bevel=0.42, segs=5)
    body.parent = root
    bezel = P.box(name + "Bezel", (3.5, 0.3, 2.7), loc=(-0.25, -1.45, 2.1), mat=P.toon("Bezel", "#3B3330", shadow="#211B19", mid="#302A27", aov=False), bevel=0.3, segs=4)
    bezel.parent = root
    # screen
    mode = os.environ.get("SCREEN_MODE", "placeholder")
    clip_path = os.path.join(CLIPS, clip_name) if clip_name else None
    if mode == "green":
        mat = P.flat("ScreenGreen", (0, 1, 0, 1), 1.0)
    elif mode != "placeholder_only" and clip_path and os.path.exists(clip_path):
        mat, tex = P.image_mat("Screen_" + clip_name, clip_path, 1.0, movie=True)
        man = os.path.join(P.ROOT, "edit", "clips.json")
        if os.path.exists(man) and clip_name in json.load(open(man)):
            tex.image_user.frame_start = json.load(open(man))[clip_name]["start_frame"]
        tex.image_user.frame_offset = 0
    else:
        mat, _ = P.image_mat("Screen_" + (clip_name or "ph"), screen_img, 1.0)
    scr = P.plane(name + "Screen", 3.0, 2.25, loc=(-0.25, -1.62, 2.1), mat=mat, lines=False)
    scr.parent = root
    # glass glint (thin, no lines)
    gl = P.poly_mesh(name + "Glint", [(-1.35, 0.7), (-0.9, 1.0), (-0.6, 1.0), (-1.35, 0.4)], depth=0.01,
                     mat=P.flat("Glint", "#FFFFFF", 1.0, alpha=0.55), loc=(-0.25, -1.64, 2.1), lines=False)
    gl.parent = root
    # knobs + speaker grille on the right
    for z in (2.9, 2.1):
        k = P.cylinder(name + "Knob", 0.2, 0.2, loc=(1.75, -1.55, z), rot=(math.radians(90), 0, 0),
                       mat=P.toon("Knob", "cream", shadow="#B89C88", mid="#E9DCCF"), verts=20)
        k.parent = root
    for i in range(4):
        g = P.box(name + "Grille", (0.42, 0.1, 0.05), loc=(1.75, -1.55, 1.25 + i * 0.16), mat=P.toon("Grille", "#7A3A2C", aov=False))
        g.parent = root
    # legs + antenna
    for x in (-1.5, 1.5):
        for y in (-0.9, 0.9):
            lg = P.cylinder(name + "Leg", 0.09, 0.5, loc=(x, y, 0.25), mat=P.toon("Leg", "#5B3A2A", aov=False), verts=10)
            lg.parent = root
    for a in (-28, 24):
        an = P.cylinder(name + "Ant", 0.04, 2.4, loc=(0.4 + 0.5 * math.sin(math.radians(a)), 0.4, 3.75 + 1.1 * math.cos(math.radians(a))),
                        rot=(0, math.radians(a), 0), mat=P.toon("Ant", "#3B3330", aov=False), verts=8)
        an.parent = root
        tip = P.uv_sphere(name + "AntTip", 0.11, 12, 8, loc=(0.4 + 1.1 * math.sin(math.radians(a)) * 2.0, 0.4, 3.75 + 2.4 * math.cos(math.radians(a))),
                          mat=P.toon("AntTip", "coral", aov=False))
        tip.parent = root
    if credit:
        ct = P.text(name + "Credit", credit, font="MPLUSRounded1c-ExtraBold.ttf", size=0.2,
                    loc=(-0.25, -1.62, 0.55), mat=P.flat("CreditM", "#FFF4E2", 1.0), extrude=0.0, lines=False)
        ct.parent = root
    root["screen"] = scr.name
    return root


# ------------------------------------------------------------------ icons
def heart_pts(n=64, s=1.0):
    pts = []
    for i in range(n):
        t = 2 * math.pi * i / n
        x = 16 * math.sin(t) ** 3
        y = 13 * math.cos(t) - 5 * math.cos(2 * t) - 2 * math.cos(3 * t) - math.cos(4 * t)
        pts.append((x / 16 * s, y / 16 * s))
    return pts


def heart(name, s=1.0, filled=0.0, outline_col="coral", fill_col="coral", line_w=0.07):
    """Outline heart (bevelled curve) + fill mesh whose coral fill level is
    animatable via root['fill'] driver -> material mask from the bottom up."""
    root = P.empty(name)
    pts = heart_pts(72, s)
    ol = P.curve_line(name + "Outline", [(x, 0, y) for x, y in pts], bevel=line_w * s,
                      mat=P.toon(name + "OutlineM", outline_col, shadow="#B94444", mid="#E05A55", aov=False), lines=True, cyclic=True)
    ol.parent = root
    # fill
    m = bpy.data.materials.new(name + "FillM")
    m.use_nodes = True
    nt = m.node_tree; nt.nodes.clear()
    N, L = nt.nodes, nt.links
    out = N.new("ShaderNodeOutputMaterial")
    tc = N.new("ShaderNodeTexCoord")
    sep = N.new("ShaderNodeSeparateXYZ"); L.new(tc.outputs["Generated"], sep.inputs[0])
    val = N.new("ShaderNodeValue"); val.name = "FillLevel"; val.outputs[0].default_value = filled
    # wavy fill line
    wv = N.new("ShaderNodeTexWave"); wv.inputs["Scale"].default_value = 2.0; wv.inputs["Distortion"].default_value = 0
    L.new(tc.outputs["Generated"], wv.inputs[0])
    wm = N.new("ShaderNodeMath"); wm.operation = "MULTIPLY_ADD"; wm.inputs[1].default_value = 0.04
    L.new(wv.outputs[1], wm.inputs[0]); L.new(sep.outputs[1], wm.inputs[2])  # generated Y (local mesh Y = up)
    lt = N.new("ShaderNodeMath"); lt.operation = "LESS_THAN"
    L.new(wm.outputs[0], lt.inputs[0]); L.new(val.outputs[0], lt.inputs[1])
    em = N.new("ShaderNodeEmission"); em.inputs[0].default_value = P.C(fill_col)
    tr = N.new("ShaderNodeBsdfTransparent")
    mx = N.new("ShaderNodeMixShader")
    L.new(lt.outputs[0], mx.inputs[0]); L.new(tr.outputs[0], mx.inputs[1]); L.new(em.outputs[0], mx.inputs[2])
    L.new(mx.outputs[0], out.inputs[0])
    m.surface_render_method = "BLENDED"
    fill = P.poly_mesh(name + "Fill", [(x * 0.97, y * 0.97) for x, y in pts], depth=0.01, mat=m, lines=False, loc=(0, 0.03, 0))
    fill.parent = root
    root["fill_mat"] = m.name
    return root


def set_fill(heart_root, frame, level):
    m = bpy.data.materials[heart_root["fill_mat"]]
    v = m.node_tree.nodes["FillLevel"].outputs[0]
    v.default_value = level
    v.keyframe_insert("default_value", frame=frame)


def clipping(name, word, w=2.6, h=1.0, seed=0, font="SpecialElite-Regular.ttf", paper="#FFF8EA", ink="#2B211A"):
    """Torn newspaper clipping with a word on it."""
    r = random.Random(seed)
    root = P.empty(name)
    pts = []
    n = 14
    for i in range(n):  # top edge
        pts.append((-w / 2 + w * i / (n - 1), h / 2 + r.uniform(-0.05, 0.05)))
    for i in range(1, 6):
        pts.append((w / 2 + r.uniform(-0.05, 0.05), h / 2 - h * i / 6))
    for i in range(n - 1, -1, -1):
        pts.append((-w / 2 + w * i / (n - 1), -h / 2 + r.uniform(-0.05, 0.05)))
    for i in range(5, 0, -1):
        pts.append((-w / 2 + r.uniform(-0.05, 0.05), -h / 2 + h * i / 6))
    pm = P.poly_mesh(name + "Paper", pts, depth=0.03, mat=P.toon("ClipPaper", paper, shadow="#C9B89E", mid="#EFE3CF"), loc=(0, 0, 0))
    pm.parent = root
    # faint newsprint lines
    for k in range(3):
        y = -h / 2 + 0.14 + k * 0.08
        ln = P.plane(name + f"Print{k}", w * 0.8, 0.025, loc=(0, -0.02, y), mat=P.flat("Print", "#CDBFA8", 1.0), lines=False)
        ln.parent = root
    t = P.text(name + "Word", word, font=font, size=h * 0.55, loc=(0, -0.045, 0.08), mat=P.flat("InkM", ink, 1.0), extrude=0.0, lines=False)
    t.parent = root
    # tape
    tp = P.plane(name + "Tape", 0.7, 0.25, loc=(0, -0.05, h / 2), rot=(math.radians(90), math.radians(8), 0),
                 mat=P.flat("Tape", "#F5E6A8", 1.0, alpha=0.75), lines=False)
    tp.parent = root
    return root


def trophy(name="Trophy"):
    root = P.empty(name)
    gold = P.toon("Gold", "gold", shadow="#B07A1E", mid="#E2A52C", steps=(0.2, 0.5))
    cup_me = bpy.data.meshes.new(name + "Cup")
    bm = bmesh.new()
    prof = [(0.0, 0.0), (0.22, 0.0), (0.22, 0.08), (0.08, 0.12), (0.08, 0.45), (0.2, 0.55), (0.55, 0.85), (0.62, 1.4), (0.56, 1.42)]
    ring = []
    seg = 32
    for (r, z) in prof:
        ring.append([bm.verts.new((r * math.cos(2 * math.pi * k / seg), r * math.sin(2 * math.pi * k / seg), z)) for k in range(seg)])
    for a, b in zip(ring[:-1], ring[1:]):
        for k in range(seg):
            bm.faces.new((a[k], a[(k + 1) % seg], b[(k + 1) % seg], b[k]))
    bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-4)
    bm.to_mesh(cup_me); bm.free()
    for p in cup_me.polygons:
        p.use_smooth = True
    cup = P.new_obj(name + "Cup", cup_me, True)
    P.add_mat(cup, gold)
    cup.parent = root
    base = P.box(name + "Base", (0.7, 0.7, 0.25), loc=(0, 0, -0.1), mat=P.toon("TrophyBase", "#5B3A2A", aov=False), bevel=0.05)
    base.parent = root
    for side in (-1, 1):
        hd = bpy.data.curves.new(name + "Handle", "CURVE")
        hd.dimensions = "3D"; hd.bevel_depth = 0.05
        sp = hd.splines.new("POLY"); sp.points.add(5)
        for i, p in enumerate(sp.points):
            a = math.pi * (i / 5)
            p.co = (side * (0.55 + 0.28 * math.sin(a)), 0, 1.3 - 0.45 * (i / 5), 1)
        ho = bpy.data.objects.new(name + "HandleO", hd)
        bpy.context.scene.collection.objects.link(ho); P.link(ho, True)
        hd.materials.append(gold)
        ho.parent = root
    star = P.poly_mesh(name + "Star", [(0.18 * (1 if k % 2 == 0 else 0.45) * math.sin(math.pi * k / 5),
                                       0.18 * (1 if k % 2 == 0 else 0.45) * math.cos(math.pi * k / 5)) for k in range(10)],
                       depth=0.03, mat=P.flat("StarM", "#FFF4C2", 1.0), loc=(0, -0.62, 1.05), lines=False)
    star.parent = root
    return root


def button(name, label, col="coral", txt_col="white", w=2.6, h=0.9):
    root = P.empty(name)
    b = P.box(name + "Pill", (w, 0.35, h), loc=(0, 0, 0), mat=P.toon(name + "M", col, shadow="#B04A45" if col == "coral" else "#6D6F78", mid="#E05A55" if col == "coral" else "#8E949E"), bevel=h * 0.48, segs=6)
    b.parent = root
    sh = P.box(name + "Shadow", (w, 0.3, h), loc=(0.06, 0.1, -0.1), mat=P.flat("BtnShadow", "#3A2A1F", 1.0), bevel=h * 0.48, segs=6, lines=False)
    sh.parent = root
    t = P.text(name + "Label", label, font="LuckiestGuy-Regular.ttf", size=h * 0.5, loc=(0, -0.2, -0.02),
               mat=P.flat(name + "TxtM", txt_col, 1.0), extrude=0.02, lines=False)
    t.parent = root
    return root


def burst_lines(name, n=3, r=1.6, mat=None):
    """Cartoon surprise marks around the head."""
    root = P.empty(name)
    mat = mat or P.flat("BurstM", "#3A2A1F", 1.0)
    for i in range(n):
        a = math.radians(60 + i * 30)
        c = P.curve_line(f"{name}{i}", [(r * math.cos(a), 0, r * math.sin(a)), ((r + 0.5) * math.cos(a), 0, (r + 0.5) * math.sin(a))],
                         bevel=0.05, mat=mat, lines=False)
        c.parent = root
    return root


def flip_card(name, a="2024", b="2025"):
    """Desk flip-card: card A flips away, card B flips in (animate with flip())."""
    root = P.empty(name)
    stand = P.box(name + "Stand", (1.7, 0.6, 0.18), loc=(0, 0, 0.09), mat=P.toon("StandM", "#5B3A2A", aov=False), bevel=0.05)
    stand.parent = root
    paper = P.toon("CardPaper", "cream", shadow="#C9B89E", mid="#EFE3CF")
    cards = []
    for i, txt in enumerate((a, b)):
        piv = P.empty(f"{name}Piv{i}", (0, 0, 0.62))
        piv.parent = root
        c = P.box(f"{name}Card{i}", (1.5, 0.08, 0.9), loc=(0, 0, 0), mat=paper, bevel=0.06)
        c.parent = piv
        t = P.text(f"{name}Txt{i}", txt, font="LuckiestGuy-Regular.ttf", size=0.64, loc=(0, -0.06, -0.03),
                   mat=P.flat("CardInk" + str(i), "#F05A4F" if i else "#3A2A1F", 1.0), extrude=0.0, lines=False)
        t.parent = piv
        cards.append(piv)
    cards[1].rotation_euler = (math.radians(90), 0, 0)
    return root, cards


def flip(cards, f0, dur=8):
    a, b = cards
    P.visible_between(a, 1, f0 + dur // 2)
    P.visible_between(b, f0 + dur // 2, 100000)
    P.key(a, "rotation_euler", f0, Vector((0, 0, 0)))
    P.key(a, "rotation_euler", f0 + dur // 2, Vector((math.radians(-90), 0, 0)))
    P.key(b, "rotation_euler", f0 + dur // 2, Vector((math.radians(90), 0, 0)))
    P.key(b, "rotation_euler", f0 + dur, Vector((math.radians(-8), 0, 0)))
    P.key(b, "rotation_euler", f0 + dur + 3, Vector((0, 0, 0)))


def chart_board(name="Chart"):
    """Paper chart: coral 'real ads' wave vs flat grey 'AI ads' wave (draw-on curves)."""
    root = P.empty(name)
    paper = P.poly_mesh(name + "Paper", [(-2.9, -1.9), (2.95, -1.95), (2.9, 1.95), (-2.95, 1.9)], depth=0.05,
                        mat=P.toon("ChartPaper", "#FFF8EA", shadow="#C9B89E", mid="#EFE3CF"), loc=(0, 0, 0))
    paper.parent = root
    for k, (x, z) in enumerate(((-2.6, 1.7), (2.6, 1.7))):
        pin = P.uv_sphere(f"{name}Pin{k}", 0.12, 16, 8, loc=(x, -0.12, z), mat=P.toon("PinM", "coral", aov=False))
        pin.parent = root
    ttl = P.text(name + "Title", "MEMORY SIGNAL", font="LuckiestGuy-Regular.ttf", size=0.42, loc=(0, -0.08, 1.45),
                 mat=P.flat("ChartInk", "#3A2A1F", 1.0), extrude=0.0, lines=False)
    ttl.parent = root
    # axes
    for pts in ([(-2.5, -0.06, -1.6), (-2.5, -0.06, 1.1)], [(-2.5, -0.06, -1.6), (2.6, -0.06, -1.6)]):
        ax = P.curve_line(name + "Axis", pts, bevel=0.025, mat=P.flat("AxisM", "#8A7A6A", 1.0))
        ax.parent = root
    real = [(-2.3 + 4.4 * i / 120, -0.1, 0.35 + 0.62 * math.sin(i / 120 * 2 * math.pi * 3.2) * (0.75 + 0.25 * math.sin(i * 0.21)))
            for i in range(121)]
    ai = [(-2.3 + 4.4 * i / 120, -0.1, -0.95 + 0.06 * math.sin(i / 120 * 2 * math.pi * 3.2)) for i in range(121)]
    wr = P.curve_line(name + "WaveReal", real, bevel=0.07, mat=P.flat("WaveCoral", "#F05A4F", 1.0), lines=True)
    wa = P.curve_line(name + "WaveAI", ai, bevel=0.06, mat=P.flat("WaveGrey", "#9AA3AD", 1.0), lines=True)
    for w in (wr, wa):
        w.parent = root
    lr = P.text(name + "LblReal", "real ads", font="CaveatBrush-Regular.ttf", size=0.42, loc=(1.6, -0.1, 1.08),
                mat=P.flat("LblCoral", "#F05A4F", 1.0), extrude=0.0, lines=False)
    la = P.text(name + "LblAI", "AI ads", font="CaveatBrush-Regular.ttf", size=0.42, loc=(1.75, -0.1, -0.6),
                mat=P.flat("LblGrey", "#7F8893", 1.0), extrude=0.0, lines=False)
    for l in (lr, la):
        l.parent = root
    return root, wr, wa, lr, la


def photo_frame(name="Photo"):
    root = P.empty(name)
    fr = P.box(name + "Frame", (2.2, 0.14, 1.75), loc=(0, 0, 0), mat=P.toon("PhotoFrameM", "#B5743F", shadow="#7A4E33", mid="#A8703F"), bevel=0.06)
    fr.parent = root
    m, _ = P.image_mat("FamilyPhoto", os.path.join(P.ASSETS, "family_photo.png"), 1.0)
    ph = P.plane(name + "Img", 1.9, 1.44, loc=(0, -0.08, 0), mat=m)
    ph.parent = root
    # glow: layered translucent warm rings behind the photo
    for k, (sc, a) in enumerate(((1.35, 0.30), (1.75, 0.18), (2.2, 0.10))):
        g = P.uv_sphere(f"{name}Glow{k}", sc, 40, 4, loc=(0, 0.15 + 0.03 * k, 0), scale=(1, 0.01, 0.85),
                        mat=P.flat(f"GlowM{k}", "#FFD27A", 1.4, alpha=a), lines=False)
        g.parent = root
    return root


def stamp(name="Stamp", label="NO AI"):
    root = P.empty(name)
    ink = P.flat("StampInk", "#E8463C", 1.0)
    back = P.uv_sphere(name + "Back", 1.0, 48, 4, loc=(0, 0.06, 0), scale=(1.5, 0.01, 0.66),
                       mat=P.flat("StampPaper", "#FFF4E2", 1.0, alpha=0.92), lines=False)
    back.parent = root
    ring = P.curve_line(name + "Ring", [(1.45 * math.cos(a) * (1 if abs(math.cos(a)) < 0.9 else 1), -0.0,
                                         0.62 * math.sin(a)) for a in [2 * math.pi * k / 48 for k in range(48)]],
                        bevel=0.07, mat=ink, lines=False, cyclic=True)
    ring.parent = root
    ring2 = P.curve_line(name + "Ring2", [(1.3 * math.cos(a), -0.0, 0.5 * math.sin(a)) for a in [2 * math.pi * k / 48 for k in range(48)]],
                         bevel=0.03, mat=ink, lines=False, cyclic=True)
    ring2.parent = root
    t = P.text(name + "Txt", label, font="LuckiestGuy-Regular.ttf", size=0.66, loc=(0, -0.02, -0.02), mat=ink, extrude=0.03, lines=False)
    t.parent = root
    return root


def india_map(name="IndiaMap", width=5.2, n_lights=320, seed=3):
    """Extruded India outline (Natural Earth, India point-of-view boundaries)
    plus glowing 'shop light' dots sampled inside it."""
    data = json.load(open(os.path.join(P.ASSETS, "india_outline.json")))["ring"]
    xs = [p[0] for p in data]; ys = [p[1] for p in data]
    cx, cy = (min(xs) + max(xs)) / 2, (min(ys) + max(ys)) / 2
    sc = width / (max(xs) - min(xs))
    pts = [((x - cx) * sc, (y - cy) * sc) for x, y in data]
    if abs(pts[0][0] - pts[-1][0]) < 1e-6 and abs(pts[0][1] - pts[-1][1]) < 1e-6:
        pts = pts[:-1]
    root = P.empty(name)
    m = P.poly_mesh(name + "Land", pts, depth=0.12, mat=P.toon("MapLand", "butter", shadow="#B08A3A", mid="#EDB848"), loc=(0, 0, 0), rot=(0, 0, 0))
    m.parent = root

    def inside(x, y):
        c = False
        j = len(pts) - 1
        for i in range(len(pts)):
            xi, yi = pts[i]; xj, yj = pts[j]
            if ((yi > y) != (yj > y)) and (x < (xj - xi) * (y - yi) / (yj - yi + 1e-12) + xi):
                c = not c
            j = i
        return c
    r = random.Random(seed)
    W = width / 2
    H = (max(ys) - min(ys)) * sc / 2
    lights = []
    core = P.flat("ShopLight", "#FFF3B0", 1.6)
    halo = P.flat("ShopHalo", "#FFB13B", 1.3, alpha=0.45)
    # a few "city" clusters to make the spread feel organic
    clusters = [(-0.25, 0.9), (0.55, 0.15), (-0.9, -0.1), (0.2, -1.2), (1.6, 0.6), (-0.4, 0.2), (0.9, -0.6)]
    while len(lights) < n_lights:
        if r.random() < 0.55:
            ccx, ccy = r.choice(clusters)
            x, y = r.gauss(ccx, 0.42), r.gauss(ccy, 0.42)
        else:
            x, y = r.uniform(-W, W), r.uniform(-H, H)
        if not inside(x, y):
            continue
        me = bpy.data.meshes.new("Light")
        bm = bmesh.new()
        rr = r.uniform(0.035, 0.06)
        bmesh.ops.create_circle(bm, cap_ends=True, segments=10, radius=rr)
        res = bmesh.ops.create_circle(bm, cap_ends=True, segments=14, radius=rr * 2.8)
        for v in res["verts"]:
            v.co.z -= 0.01
        for f in bm.faces:
            f.material_index = 1 if f.calc_area() > 3.2 * rr * rr else 0
        bm.to_mesh(me); bm.free()
        o = P.new_obj("ShopLight", me, False)
        o.data.materials.append(core); o.data.materials.append(halo)
        o.location = (x, y, 0.14)
        o.parent = root
        lights.append(o)
    root.rotation_euler = (math.radians(90), 0, 0)
    return root, lights
