"""Ads Potato character: lumpy body, glossy cartoon eyes, brows, blush, mouth
with shape keys, two brand leaves, pop-out stubby arms. Faces -Y."""
import bpy, bmesh, math, json
from mathutils import Vector, noise
import potato_lib as P

SX, SY, SZ = 1.0, 0.86, 1.16  # chubby egg proportions


def _body_mesh():
    me = bpy.data.meshes.new("PotatoBody")
    bm = bmesh.new()
    bmesh.ops.create_uvsphere(bm, u_segments=72, v_segments=44, radius=1.0)
    seed = Vector((3.1, 7.7, 1.3))
    for v in bm.verts:
        n = v.co.normalized()
        d = noise.noise(n * 1.25 + seed) * 0.085 + noise.noise(n * 2.9 + seed * 2) * 0.03
        # keep the face area calmer so eyes/mouth sit nicely
        face = max(0.0, -n.y) * max(0.0, 1 - abs(n.z - 0.0) * 1.2) * max(0.0, 1 - abs(n.x) * 1.1)
        d *= 1 - 0.75 * min(1.0, face * 1.6)
        v.co = n * (1 + d)
        v.co.x *= SX; v.co.y *= SY; v.co.z *= SZ
    # slightly flatter bottom so it can stand on the counter
    for v in bm.verts:
        if v.co.z < -0.95:
            v.co.z = -0.95 + (v.co.z + 0.95) * 0.35
    bm.to_mesh(me); bm.free()
    for p in me.polygons:
        p.use_smooth = True
    return me


def _hit(body, x, z, from_front=True):
    """Ray-cast onto the body surface from the front (-Y) at (x, z)."""
    ok, loc, nor, _ = body.ray_cast(Vector((x, -5, z)), Vector((0, 1, 0)))
    assert ok, (x, z)
    return loc, nor


def _hit_top(body, x, y):
    ok, loc, nor, _ = body.ray_cast(Vector((x, y, 5)), Vector((0, 0, -1)))
    assert ok
    return loc, nor


def _mark_no_lines(me):
    for p in me.polygons:
        p.use_freestyle_mark = True


# ------------------------------------------------------------------ eyes
def _build_eyes(body):
    me = bpy.data.meshes.new("Eyes")
    bm = bmesh.new()
    groups = []  # per vertex: (side, part, centre_eye, centre_pupil)
    mats = {"white": 0, "pupil": 1, "hl": 2}
    faces_part = []
    for side in (-1, 1):
        loc, nor = _hit(body, 0.30 * side, 0.22)
        c_eye = loc + nor * 0.035 + Vector((0, 0.06, 0))
        parts = [
            ("white", c_eye, 0.205, (0.92, 0.55, 1.18)),
            ("pupil", c_eye + Vector((0.012 * side, -0.085, -0.035)), 0.118, (1.0, 0.5, 1.12)),
            ("hl", c_eye + Vector((0.05 + 0.012 * side, -0.142, 0.045)), 0.042, (1, 0.5, 1)),
            ("hl", c_eye + Vector((-0.035 + 0.012 * side, -0.14, -0.075)), 0.021, (1, 0.5, 1)),
        ]
        c_pupil = parts[1][1]
        for part, c, r, sc in parts:
            res = bmesh.ops.create_uvsphere(bm, u_segments=28, v_segments=16, radius=r)
            vs = res["verts"]
            for v in vs:
                v.co = Vector((v.co.x * sc[0], v.co.y * sc[1], v.co.z * sc[2])) + c
            fs = {f for v in vs for f in v.link_faces}
            for f in fs:
                f.material_index = mats[part]
                f.smooth = True
            groups.append((vs, side, part, c_eye, c_pupil))
    bm.verts.index_update()
    info = {}
    for vs, side, part, ce, cp in groups:
        for v in vs:
            info[v.index] = (side, part, ce.copy(), cp.copy())
    bm.to_mesh(me); bm.free()
    for p in me.polygons:
        if p.material_index == 2:
            p.use_freestyle_mark = True
    o = P.new_obj("Eyes", me, True)
    P.add_mat(o, P.toon("EyeWhite", "white", shadow="#C9C2D6", mid="#ECE8F2", steps=(0.08, 0.3)))
    P.add_mat(o, P.toon("Pupil", "#2B211A", shadow="#1A120D", mid="#241A14", aov=False))
    P.add_mat(o, P.flat("EyeHL", "white", 1.2))

    base = [v.co.copy() for v in me.vertices]
    o.shape_key_add(name="Basis")

    def mk(name, fn):
        k = o.shape_key_add(name=name, from_mix=False)
        for i, v in enumerate(base):
            k.data[i].co = fn(i, v)
        k.slider_min, k.slider_max = 0, 1
        return k

    def squash(v, ce, up=0.0, amt=0.06):
        d = v - ce
        return ce + Vector((d.x * 1.04, d.y * 0.75, d.z * amt)) + Vector((0, 0, -0.04 + up))

    mk("Blink", lambda i, v: squash(v, info[i][2]))
    mk("Wink", lambda i, v: squash(v, info[i][2], up=0.05, amt=0.07) if info[i][0] == 1 else v)

    def wide(i, v):
        side, part, ce, cp = info[i]
        cp2 = ce + (cp - ce) * 1.25
        if part == "white":
            return ce + (v - ce) * 1.25
        # pupils/highlights: travel with the bigger eye, pupil shrinks (shock)
        return cp2 + (v - cp) * (0.72 if part == "pupil" else 0.9) + Vector((0, -0.02, 0))
    mk("Wide", wide)

    def look(dx):
        def f(i, v):
            side, part, ce, cp = info[i]
            return v + Vector((dx, 0, 0)) if part != "white" else v
        return f
    mk("LookR", look(0.06))
    mk("LookL", look(-0.06))
    return o


# ------------------------------------------------------------------ mouth
MOUTH_SHAPES = {
    # name: (half width, top(s), bottom(s))  s in [-1,1]
    "Basis": (0.13, lambda s: 0.055 * s * s, lambda s: 0.055 * s * s - 0.03 * (1 - s * s)),
    "A": (0.118, lambda s: 0.035 * s * s + 0.018 * math.sqrt(1 - s * s),
          lambda s: 0.035 * s * s - 0.16 * math.sqrt(1 - s * s)),
    "O": (0.068, lambda s: 0.05 * math.sqrt(1 - s * s) - 0.02, lambda s: -0.11 * math.sqrt(1 - s * s) - 0.02),
    "E": (0.14, lambda s: 0.04 * s * s + 0.01 * math.sqrt(1 - s * s),
          lambda s: 0.04 * s * s - 0.07 * math.sqrt(1 - s * s)),
    "Flat": (0.1, lambda s: 0.006 * math.sqrt(1 - s * s), lambda s: -0.006 * math.sqrt(1 - s * s)),
}
NTOP = 26


def _mouth_ring(shape):
    w, top, bot = MOUTH_SHAPES[shape]
    pts = []
    for i in range(NTOP):
        s = -math.cos(math.pi * i / (NTOP - 1))
        pts.append((s * w, top(s)))
    for i in range(NTOP - 2, 0, -1):
        s = -math.cos(math.pi * i / (NTOP - 1))
        pts.append((s * w, bot(s)))
    cy = (top(0) + bot(0)) / 2
    return [(0.0, cy)] + pts


def _build_mouth(body):
    loc, nor = _hit(body, 0.0, -0.24)
    centre = loc + Vector((0, -0.014, 0))
    ring = _mouth_ring("Basis")
    me = bpy.data.meshes.new("Mouth")
    bm = bmesh.new()
    vs = [bm.verts.new((x, 0.75 * x * x, y)) for x, y in ring]
    n = len(ring) - 1
    for i in range(n):
        bm.faces.new((vs[0], vs[1 + i], vs[1 + (i + 1) % n]))
    bm.to_mesh(me); bm.free()
    o = P.new_obj("Mouth", me, True)
    o.location = centre
    P.add_mat(o, P.toon("MouthInside", "#7A2630", shadow="#5A1A22", mid="#6E222B", aov=False))
    o.shape_key_add(name="Basis")
    for name in ("A", "O", "E", "Flat"):
        k = o.shape_key_add(name=name, from_mix=False)
        for i, (x, y) in enumerate(_mouth_ring(name)):
            k.data[i].co = Vector((x, 0.75 * x * x, y))
    # tongue (sits inside, only visible when open)
    t = P.uv_sphere("Tongue", 0.06, 20, 10, loc=centre + Vector((0, 0.03, -0.085)), scale=(1.15, 0.4, 0.55),
                    mat=P.toon("Tongue", "#FF7F8C", shadow="#C95B6A", mid="#EB7180", aov=False), lines=False)
    return o, t


# ------------------------------------------------------------------ leaves
def _leaf_mesh(name, L=0.62, W=0.2):
    me = bpy.data.meshes.new(name)
    bm = bmesh.new()
    nu, nv = 14, 6
    grid = []
    for i in range(nu + 1):
        u = i / nu
        wd = W * math.sin(math.pi * min(1, u * 1.08)) ** 0.75 if u < 0.999 else 0
        row = []
        for j in range(nv + 1):
            v = -1 + 2 * j / nv
            x = v * wd
            y = -abs(v) * wd * 0.35 + 0.18 * u * u  # midrib fold + backwards curl
            z = u * L
            row.append(bm.verts.new((x, y, z)))
        grid.append(row)
    for i in range(nu):
        for j in range(nv):
            bm.faces.new((grid[i][j], grid[i][j + 1], grid[i + 1][j + 1], grid[i + 1][j]))
    bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-4)
    bm.to_mesh(me); bm.free()
    for p in me.polygons:
        p.use_smooth = True
    return me


def _build_leaves(body):
    mat = P.toon("Leaf", "leaf", shadow="#2F6E3A", mid="#4FA347", steps=(0.2, 0.5))
    leaves = []
    top, nor = _hit_top(body, 0.0, 0.05)
    stem = P.cylinder("Stem", 0.035, 0.16, loc=top + Vector((0, 0, 0.05)), mat=mat, verts=12)
    leaves.append(stem)
    for side, ang, s in ((-1, 34, 1.0), (1, -30, 0.86)):
        me = _leaf_mesh(f"Leaf{side}")
        o = P.new_obj(f"Leaf{'L' if side < 0 else 'R'}", me, True)
        sol = o.modifiers.new("solid", "SOLIDIFY"); sol.thickness = 0.025
        o.location = top + Vector((0.02 * side, 0, 0.1))
        o.rotation_euler = (math.radians(-8), math.radians(ang), math.radians(18 * side))
        o.scale = (s, s, s)
        P.add_mat(o, mat)
        leaves.append(o)
    return leaves


# ------------------------------------------------------------------ arms
def _build_arms(body, skin):
    arms = {}
    for side in (-1, 1):
        pivot = P.empty(f"ArmPivot{'L' if side < 0 else 'R'}")
        ok, loc, nor, _ = body.ray_cast(Vector((5 * side, -0.05, -0.2)), Vector((-side, 0, 0)))
        pivot.location = loc - Vector((0.06 * side, 0, 0))
        arm = P.capsule(f"Arm{side}", 0.12, 0.6, mat=skin)
        arm.parent = pivot
        arm.rotation_euler = (0, math.radians(90 * side), 0)
        hand = P.uv_sphere(f"Hand{side}", 0.165, 24, 12, loc=(0.6 * side, 0, 0), mat=skin)
        hand.parent = pivot
        pivot["side"] = side
        arms[side] = pivot
    return arms


# ------------------------------------------------------------------ assemble
class Potato:
    def __init__(self, name="AdsPotato"):
        self.rig = P.empty(name)
        self.body = P.new_obj("Body", _body_mesh(), True)
        self.skin = P.potato_skin()
        P.add_mat(self.body, self.skin)
        self.body.parent = self.rig
        bpy.context.view_layer.update()
        b = self.body
        self.eyes = _build_eyes(b)
        self.mouth, self.tongue = _build_mouth(b)
        self.brows = []
        brow_mat = P.toon("Brow", "#5A3A24", shadow="#3F2818", mid="#4E321F", aov=False)
        for side in (-1, 1):
            loc, nor = _hit(b, 0.31 * side, 0.58)
            pts = [Vector((loc.x + side * dx, loc.y - 0.03 + 0.25 * dx * dx, loc.z + 0.05 - 0.9 * dx * dx * 1.2 + 0.04 * side * dx))
                   for dx in (-0.12, -0.06, 0.0, 0.06, 0.12)]
            br = P.curve_line(f"Brow{side}", [tuple(p) for p in pts], bevel=0.026, mat=brow_mat, lines=True)
            br.data.bevel_resolution = 2
            self.brows.append(br)
        blush = P.toon("Blush", "#FF8FA3", shadow="#F07C95", mid="#FF8FA3", aov=False)
        self.blush = []
        for side in (-1, 1):
            loc, nor = _hit(b, 0.57 * side, -0.07)
            bl = P.uv_sphere(f"Blush{side}", 0.12, 24, 12, loc=loc + nor * 0.004, scale=(1.35, 0.3, 0.8), mat=blush, lines=False)
            bl.rotation_euler = (0, 0, math.atan2(nor.x, -nor.y))
            self.blush.append(bl)
        self.leaves = _build_leaves(b)
        self.arms = _build_arms(b, self.skin)
        for o in [self.eyes, self.mouth, self.tongue] + self.brows + self.blush + self.leaves + list(self.arms.values()):
            o.parent = b
        self.brow_rest = [br.location.copy() for br in self.brows]

    # -------------------------------------------------- animation helpers
    def sk(self, obj, name, frame, value, interp="BEZIER"):
        kb = obj.data.shape_keys.key_blocks[name]
        kb.value = value
        kb.keyframe_insert("value", frame=frame)

    def eye(self, name, frame, value):
        self.sk(self.eyes, name, frame, value)

    def blink(self, frame, dur=4):
        self.eye("Blink", frame - 1, 0)
        self.eye("Blink", frame + dur // 2, 1)
        self.eye("Blink", frame + dur, 0)

    def wink(self, frame, hold=10):
        self.eye("Wink", frame - 1, 0)
        self.eye("Wink", frame + 3, 1)
        self.eye("Wink", frame + 3 + hold, 1)
        self.eye("Wink", frame + 7 + hold, 0)

    def brows_set(self, frame, up=0.0, tilt=0.0):
        for br, rest, side in zip(self.brows, self.brow_rest, (-1, 1)):
            br.location = rest + Vector((0, 0, up))
            br.keyframe_insert("location", frame=frame)
            br.rotation_euler = (0, tilt * side, 0)
            br.keyframe_insert("rotation_euler", frame=frame)

    def mouth_pose(self, frame, **vals):
        for n in ("A", "O", "E", "Flat"):
            self.sk(self.mouth, n, frame, vals.get(n, 0.0))

    def arms_hidden(self, frame=1):
        for a in self.arms.values():
            a.scale = (0.001, 0.001, 0.001)
            a.keyframe_insert("scale", frame=frame)

    def arms_pop(self, frame):
        for i, a in enumerate(self.arms.values()):
            f = frame + i * 3
            a.scale = (0.001, 0.001, 0.001); a.keyframe_insert("scale", frame=f)
            a.scale = (1.35, 1.35, 1.35); a.keyframe_insert("scale", frame=f + 4)
            a.scale = (1, 1, 1); a.keyframe_insert("scale", frame=f + 8)

    def arm_pose(self, frame, side, raise_deg=0.0, fwd_deg=0.0):
        """raise_deg: + lifts the arm up (rotation about the forward axis)."""
        a = self.arms[side]
        a.rotation_euler = (math.radians(fwd_deg), math.radians(-raise_deg * side), 0)
        a.keyframe_insert("rotation_euler", frame=frame)

    def lip_sync(self, cues, frame0, t0=0.0, t1=None, fps=P.FPS):
        """Rhubarb cues (part-local seconds) -> mouth shape keys, frame0 == t=0."""
        MAP = {"A": {"Flat": 0.75}, "B": {"E": 0.45}, "C": {"E": 0.95, "A": 0.15},
               "D": {"A": 1.0}, "E": {"O": 0.7, "A": 0.15}, "F": {"O": 1.0},
               "G": {"Flat": 0.45, "E": 0.3}, "H": {"A": 0.55, "E": 0.2}, "X": {}}
        end = t1 if t1 is not None else cues[-1]["end"]
        prev = {"A": 0, "O": 0, "E": 0, "Flat": 0}
        f = frame0 + int(t0 * fps)
        last = frame0 + int(end * fps)
        while f <= last:
            t = (f - frame0) / fps
            cue = next((c for c in cues if c["start"] <= t < c["end"]), None)
            tgt = MAP.get(cue["value"] if cue else "X", {})
            cur = {}
            for n in prev:
                cur[n] = prev[n] * 0.35 + tgt.get(n, 0.0) * 0.65
                self.sk(self.mouth, n, f, round(cur[n], 3))
            prev = cur
            f += 1
        self.mouth_pose(last + 2)

    def idle_blinks(self, f0, f1, every=75, seed=1):
        import random
        r = random.Random(seed)
        f = f0 + r.randint(10, 40)
        while f < f1 - 6:
            self.blink(f)
            f += every + r.randint(-25, 25)

    def bob(self, f0, f1, base, amp=0.06, period=36):
        f = f0
        i = 0
        while f <= f1:
            self.rig.location = Vector(base) + Vector((0, 0, amp if i % 2 else -amp))
            self.rig.keyframe_insert("location", frame=f)
            f += period // 2
            i += 1

    def squash(self, frame, amt=0.22, dur=8):
        b = self.body
        b.scale = (1, 1, 1); b.keyframe_insert("scale", frame=frame - 1)
        b.scale = (1 + amt, 1 + amt, 1 - amt); b.keyframe_insert("scale", frame=frame + 1)
        b.scale = (1 - amt * 0.4, 1 - amt * 0.4, 1 + amt * 0.45); b.keyframe_insert("scale", frame=frame + dur // 2)
        b.scale = (1, 1, 1); b.keyframe_insert("scale", frame=frame + dur)
