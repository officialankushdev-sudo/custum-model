"""Build + render one part of the Ads Potato short.

  blender -b -P scripts/build.py -- --part 1 --stills --pct 50
  blender -b -P scripts/build.py -- --part 1 --anim --pct 100

Stills go to stills/partN_shotX.png, animation frames to renders/partN/.
Each build also writes edit/sfx_partN.json (sound-effect cue times)."""
import bpy, sys, os, math, json, argparse, time
from mathutils import Vector

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import importlib
import potato_lib as P
import potato_char as PC
import props as PR
for m in (P, PC, PR):
    importlib.reload(m)

ROOT = P.ROOT
EDIT = os.path.join(ROOT, "edit")
TIM = json.load(open(os.path.join(EDIT, "timings.json")))
PART_FRAMES = int(round(TIM["part_len"] * P.FPS))  # 315


def mouth_cues(part):
    return json.load(open(os.path.join(EDIT, f"mouth_part{part}.json")))["mouthCues"]


def line_t(part, idx):
    return TIM["parts"][str(part)]["lines"][idx]


def chunk_t(part, word):
    for ln in TIM["parts"][str(part)]["lines"]:
        for c in ln["chunks"]:
            if word.lower() in c["text"].lower():
                return c["start"]
    raise KeyError(word)


class Shots:
    def __init__(self, sc):
        self.sc, self.items, self.sfx = sc, [], []

    def add(self, sid, f0, f1, cam, still, desc):
        if not any(m.frame == f0 for m in self.sc.timeline_markers):
            P.bind_camera(self.sc, cam, f0)
        self.items.append({"id": sid, "f0": f0, "f1": f1, "still": still, "desc": desc})

    def cue(self, name, frame, gain_db=0.0):
        self.sfx.append({"sfx": name, "t": round((frame - 1) / P.FPS, 3), "gain_db": gain_db})


def text_mat(col):
    return P.toon("Txt_" + col, col, shadow="#B94444" if col == "coral" else "#B08A3A", mid="#E8564B" if col == "coral" else "#EDB848", aov=False)


# =========================================================== PART 1: the throw
def part1(sc):
    S = Shots(sc)
    PR.kitchen()
    so, fo = P.light_setup()
    pot = PC.Potato()
    pot.arms_hidden(1)
    rig = pot.rig
    rig.rotation_mode = "XYZ"

    # ---- left hand (open, palm up) tosses
    lh = PR.cartoon_hand("HandL", side=-1, pose="open", sleeve="sky")
    PR.orient(lh, fingers=(0.85, 0.1, 0.45), palm=(0.15, -0.1, 1.0))
    lh.scale = (1.25, 1.25, 1.25)
    path = [(1, (-6.2, -1.4, -1.2)), (16, (-2.6, -1.4, 1.3)), (24, (-2.5, -1.4, 1.0)), (34, (-2.0, -1.4, 2.6)),
            (40, (-2.3, -1.4, 2.2)), (64, (-7.0, -1.6, -1.4))]
    for f, l in path:
        P.key(lh, "location", f, Vector(l))
    # ---- right hand + knife
    rh = PR.cartoon_hand("HandR", side=1, pose="grip", sleeve="coral")
    rh.scale = (0.92, 0.92, 0.92)
    kn = PR.knife()
    kn.parent = rh
    kn.location = (-0.05, -0.27, 1.2)
    kn.rotation_euler = (0, math.radians(-90), 0)
    rh.rotation_mode = "XYZ"
    PT = Vector((0.55, -1.0, 6.75))  # apex / hover position of the potato

    def hand_for_tip(tip, theta_deg):
        th = math.radians(theta_deg)
        k = 0.92
        off = Vector((6.35 * k * math.sin(th), -0.37 * k, 6.35 * k * math.cos(th)))
        return tip - off

    P.key(rh, "location", 1, Vector((9.5, -1.6, 1.0)));  P.key(rh, "rotation_euler", 1, Vector((0, math.radians(-8), 0)))
    P.key(rh, "location", 8, Vector((9.5, -1.6, 1.0)))
    P.key(rh, "location", 40, Vector((3.0, -1.2, 1.9)));  P.key(rh, "rotation_euler", 40, Vector((0, math.radians(-12), 0)))
    P.key(rh, "location", 92, Vector((3.4, -1.2, 2.5)));  P.key(rh, "rotation_euler", 92, Vector((0, math.radians(-18), 0)))
    # slow-motion swing toward the potato (shot 2) -> freeze 2 cm away (shot 3)
    tip_freeze = PT + Vector((1.2, 0.0, 0.08))
    P.key(rh, "location", 100, hand_for_tip(PT + Vector((3.2, 0, 3.4)), -35))
    P.key(rh, "rotation_euler", 100, Vector((0, math.radians(-35), 0)))
    P.key(rh, "location", 133, hand_for_tip(tip_freeze, -80)); P.key(rh, "rotation_euler", 133, Vector((0, math.radians(-80), 0)))
    P.key(rh, "location", 152, hand_for_tip(tip_freeze, -80)); P.key(rh, "rotation_euler", 152, Vector((0, math.radians(-80), 0)))
    # knife slowly backs away while the potato talks (shot 4)
    P.key(rh, "location", 236, hand_for_tip(tip_freeze + Vector((2.6, 0.3, -0.6)), -70))
    P.key(rh, "rotation_euler", 236, Vector((0, math.radians(-70), 0)))
    P.key(rh, "location", 250, hand_for_tip(tip_freeze + Vector((7.0, 0.3, -2.0)), -60))

    # ---- potato trajectory
    hold = Vector((0.25, 0.1, 1.45))  # potato sits on the open palm
    P.key(rig, "location", 1, Vector(path[0][1]) + hold)
    for f, l in path[1:4]:
        P.key(rig, "location", f, Vector(l) + hold)
    rel = Vector(path[3][1]) + hold
    # ballistic arc from release (f34) to apex (f88)
    for i in range(1, 11):
        f = 34 + i * 5.4
        u = i / 10
        pos = rel.lerp(PT, u)
        pos.z = rel.z + (PT.z - rel.z) * (1 - (1 - u) ** 2)
        P.key(rig, "location", int(round(f)), pos)
    P.key(rig, "location", 135, PT + Vector((0, 0, 0.12)))  # slow-mo drift up
    P.key(rig, "location", 150, PT + Vector((0, 0, 0.12)))  # freeze
    pot.bob(156, 240, PT + Vector((0, 0, 0.12)), amp=0.05, period=30)
    # fall + land on the cutting board (shot 5)
    land = Vector((0.0, -1.0, 1.17))
    P.key(rig, "location", 244, PT + Vector((0, 0, 0.3)))
    P.key(rig, "location", 258, land)
    # spin: yaw ends facing camera exactly at the freeze
    for f, r in ((1, (0, 0, 0)), (34, (0, 0, 0)), (88, (0.5, 0.25, -5.1)), (134, (0.0, 0, -2 * math.pi)),
                 (240, (0, 0, -2 * math.pi)), (250, (0.12, 0, -2 * math.pi - 0.25)), (258, (0, 0, -2 * math.pi))):
        P.key(rig, "rotation_euler", f, Vector(r))
    fc_rot = rig.animation_data.action.fcurves
    for fc in fc_rot:
        if fc.data_path == "location":
            for kp in fc.keyframe_points:
                if 244 <= kp.co.x <= 258:
                    kp.interpolation = "QUAD"; kp.easing = "EASE_IN"
    pot.squash(258, amt=0.2, dur=10)

    # ---- face acting
    pot.eye("Blink", 1, 1.0); pot.eye("Blink", 136, 1.0); pot.eye("Blink", 138, 0.0)   # asleep -> snap open
    pot.eye("Wide", 1, 0.0); pot.eye("Wide", 136, 0.0); pot.eye("Wide", 138, 1.0)
    pot.eye("Wide", 150, 1.0); pot.eye("Wide", 168, 0.35); pot.eye("Wide", 225, 0.35); pot.eye("Wide", 229, 0.9)
    pot.eye("Wide", 244, 0.9); pot.eye("Wide", 262, 0.0)
    pot.mouth_pose(1, Flat=0.6); pot.mouth_pose(136, Flat=0.6); pot.mouth_pose(139, O=1.0); pot.mouth_pose(150, O=0.9)
    pot.lip_sync(mouth_cues(1), 1, t0=5.0)
    pot.mouth_pose(262, A=0.0); pot.mouth_pose(270, E=0.5)  # happy grin after landing
    pot.brows_set(1, 0.0); pot.brows_set(136, 0.0); pot.brows_set(139, 0.12, 0.0); pot.brows_set(168, 0.06, -0.15)
    pot.brows_set(226, 0.06, -0.15); pot.brows_set(230, 0.1, 0.25); pot.brows_set(262, 0.04, 0.0)
    pot.blink(198)
    pot.arms_pop(266)
    for side in (-1, 1):
        pot.arm_pose(1, side, -30)
        pot.arm_pose(270, side, -30)
        pot.arm_pose(280, side, 55)  # ta-da!
        pot.arm_pose(300, side, 40)
    shock = PR.burst_lines("Shock", 3, r=1.5)
    shock.parent = rig
    shock.location = (0.4, -0.2, 0.3)
    P.visible_between(shock, 138, 150)

    # ---- "EMPTY?" + outline heart
    t_empty = P.sec(line_t(1, 2)["start"])
    em = P.text("EmptyWord", "EMPTY?", font="CaveatBrush-Regular.ttf", size=0.8, loc=(0.0, -1.3, 8.72),
                rot=(math.radians(90), 0, math.radians(-4)), mat=text_mat("coral"), extrude=0.06)
    P.pop_in(em, t_empty, dur=8)
    ht = PR.heart("EmptyHeart", s=0.44, filled=0.0, line_w=0.09)
    ht.location = (1.95, -1.3, 8.72)
    ht.rotation_euler = (0, math.radians(-12), 0)
    P.pop_in(ht, t_empty + 4, dur=8)
    P.visible_between(em, t_empty - 1, 241)
    P.visible_between(ht, t_empty + 3, 241)

    # ---- title card (shot 5)
    tm = P.toon("TitleCoral", "coral", shadow="#B94444", mid="#E8564B", aov=False)
    title = P.text("Title", "ADS POTATO", font="LuckiestGuy-Regular.ttf", size=1.0, loc=(0, -2.5, 8.15), mat=tm, extrude=0.12)
    strip = P.poly_mesh("TitleStrip", [(-2.6, -0.36), (2.55, -0.4), (2.62, 0.36), (-2.52, 0.4)], depth=0.04,
                        mat=P.toon("StripM", "butter", shadow="#B08A3A", mid="#EDB848"), loc=(0, -2.4, 6.6))
    sub = P.text("Subtitle", "CASE FILES #01", font="LuckiestGuy-Regular.ttf", size=0.5, loc=(0, -2.5, 6.58),
                 mat=P.flat("SubInk", "#3A2A1F", 1.0), extrude=0.0, lines=False)
    dots = [P.uv_sphere(f"TitleDot{i}", 0.09, 12, 8, loc=(x, -2.5, 7.45), mat=P.flat("DotM", "#3A2A1F", 1.0), lines=False) for i, x in enumerate((-2.75, 2.75))]
    ul = P.curve_line("Underline", [(-2.45 + 4.9 * i / 20, -2.55, 7.45 + 0.05 * math.sin(i * 0.9)) for i in range(21)], bevel=0.045,
                      mat=P.flat("ULm", "#3A2A1F", 1.0))
    bpy.context.view_layer.update()
    sw = sub.dimensions.x
    cx = sw / 2 - sw * 1.45 / 14
    circ = P.curve_line("Doodle", [(cx + 0.62 * math.cos(a), -2.6, 6.6 + 0.36 * math.sin(a) + 0.03 * math.sin(5 * a))
                                   for a in [math.radians(-30 + k * 13) for k in range(31)]], bevel=0.035, mat=P.flat("DoodleM", "#F05A4F", 1.0))
    for i, (x, z) in enumerate(((-2.95, 9.0), (3.0, 8.7), (-2.85, 6.1))):
        sp = P.curve_line(f"Spark{i}", [(x - 0.25, -2.5, z), (x + 0.25, -2.5, z)], bevel=0.04, mat=P.flat("DoodleM2", "#3A2A1F", 1.0))
        sp2 = P.curve_line(f"SparkV{i}", [(x, -2.5, z - 0.25), (x, -2.5, z + 0.25)], bevel=0.04, mat=P.flat("DoodleM2", "#3A2A1F", 1.0))
        for o in (sp, sp2):
            P.pop_in(o, 262 + i * 3, dur=6)
            P.visible_between(o, 260, 400)
    for o, f in ((title, 244), (strip, 250), (sub, 251)):
        P.pop_in(o, f, dur=8)
        P.visible_between(o, f - 1, 400)
    for d in dots:
        P.visible_between(d, 252, 400)
    for o, f0 in ((ul, 254), (circ, 262)):
        o.data.bevel_factor_end = 0.0; o.data.keyframe_insert("bevel_factor_end", frame=f0)
        o.data.bevel_factor_end = 1.0; o.data.keyframe_insert("bevel_factor_end", frame=f0 + 10)
        P.visible_between(o, f0, 400)

    # ---- cameras (every shot drifts)
    c1, t1 = P.camera("Cam1", (0.6, -12.5, 2.6), (0, 0, 2.4), 35)
    P.cam_move(c1, t1, 1, 90, (-0.3, -12.6, 2.7), (0.3, -11.8, 5.4), (-0.6, 0, 2.6), (0.6, 0, 5.8))
    c2, t2 = P.camera("Cam2", (-1.5, -9, 7.2), PT, 35)
    P.cam_move(c2, t2, 90, 135, (-1.8, -9.2, 7.6), (-0.9, -8.6, 7.2), PT + Vector((0.9, 0, 0.2)), PT + Vector((0.9, 0, 0.1)))
    c3, t3 = P.camera("Cam3", (0.4, -6.3, 6.9), PT, 35)
    P.cam_move(c3, t3, 135, 150, (0.85, -7.0, 6.95), (0.95, -6.7, 6.95), PT + Vector((0.45, 0, 0.1)), PT + Vector((0.5, 0, 0.1)))
    c4, t4 = P.camera("Cam4", (0.2, -6.4, 7.6), PT, 35)
    P.cam_move(c4, t4, 150, 241, (0.45, -8.8, 6.6), (0.65, -8.4, 6.55), PT + Vector((0.0, 0, -0.2)), PT + Vector((0.05, 0, -0.2)))
    c5, t5 = P.camera("Cam5", (0, -15, 5), (0, 0, 4.6), 35)
    P.cam_move(c5, t5, 241, 315, (-0.3, -12.6, 4.2), (0.2, -11.8, 4.4), (0, 0, 4.1), (0, 0, 4.3))

    S.add("shot1", 1, 89, c1, 38, "Kitchen; hands enter, left hand tosses the potato")
    S.add("shot2", 90, 134, c2, 118, "Slow-mo spin, knife swings in")
    S.add("shot3", 135, 149, c3, 142, "FREEZE: knife 2 cm away, eyes snap wide")
    S.add("shot4", 150, 240, c4, 238, "Close-up: 'Wait! Why do AI ads feel so empty?'")
    S.add("shot5", 241, 315, c5, 300, "Title card, potato lands, arms pop out")
    S.cue("toss_swoosh", 32); S.cue("knife_whoosh", 100); S.cue("record_scratch", 135)
    S.cue("pop", t_empty, -3); S.cue("pop", t_empty + 4, -6); S.cue("title_whoosh", 243, -4)
    S.cue("land_thump", 258); S.cue("pop", 266, -4); S.cue("pop", 269, -6)
    return S


# ----------------------------------------------------------- shared helpers
GROUND = 0.95   # rig z when standing on the counter
BOARD = 1.17    # rig z when standing on the cutting board


def place(o, f, loc, cut=False, rot_z=None):
    """Keyframe a location; cut=True makes it jump (constant) from the previous key."""
    if cut:
        prev = Vector(o.location)
        P.key(o, "location", f - 1, prev, interp="CONSTANT")
    P.key(o, "location", f, Vector(loc))
    if rot_z is not None:
        o.rotation_mode = "XYZ"
        if cut:
            P.key(o, "rotation_euler", f - 1, Vector(o.rotation_euler), interp="CONSTANT")
        P.key(o, "rotation_euler", f, Vector((0, 0, math.radians(rot_z))))


def turn(o, f, yaw=0.0, tilt=0.0):
    o.rotation_mode = "XYZ"
    P.key(o, "rotation_euler", f, Vector((0, math.radians(tilt), math.radians(yaw))))


def standing_potato(arms_rest=-35):
    pot = PC.Potato()
    for side in (-1, 1):
        pot.arm_pose(1, side, arms_rest)
    return pot


def stand_idle(pot, f0, f1, loc, amp=0.03, period=40):
    """Tiny breathing bob so the character is never frozen."""
    pot.bob(f0, f1, loc, amp=amp, period=period)


def credit_of(clip):
    return {"coke": "Ad: The Coca-Cola Company", "cadbury": "Ad: Cadbury / Ogilvy"}[clip]


# =========================================================== PART 2: Coke experiment
def part2(sc):
    S = Shots(sc)
    PR.kitchen(board=(-1.5, -0.6))
    P.light_setup()
    pot = standing_potato()
    rig = pot.rig
    PL = Vector((-1.45, -0.9, BOARD))
    rig.location = PL
    tv = PR.crt_tv("TV", os.path.join(P.ASSETS, "tv_coke_2024.png"), "coke_ai_2024.mp4", credit_of("coke"))
    tv.location = (1.95, 0.3, 0.0)
    tv.scale = (0.85, 0.85, 0.85)
    tv.rotation_euler = (0, 0, math.radians(-8))
    card, cards = PR.flip_card("Year")
    card.location = (1.35, -0.2, 3.22)
    card.rotation_euler = (0, 0, math.radians(-6))

    # potato: glance at TV, back to camera, react; shrug at the end
    stand_idle(pot, 1, 210, PL)
    turn(rig, 1, 28); turn(rig, 40, 28); turn(rig, 52, 0)
    pot.eye("LookR", 1, 1.0); pot.eye("LookR", 40, 1.0); pot.eye("LookR", 50, 0.0)
    pot.lip_sync(mouth_cues(2), 1)
    pot.idle_blinks(1, 150, every=70, seed=2)
    f_creepy = P.sec(chunk_t(2, "creepy"))
    f_fake = P.sec(line_t(2, 3)["start"])
    f_soul = P.sec(line_t(2, 4)["start"])
    pot.brows_set(1, 0.0); pot.brows_set(f_creepy - 4, 0.0); pot.brows_set(f_creepy, -0.03, -0.3)  # frown
    pot.eye("Wide", f_creepy - 2, 0.0); pot.eye("Wide", f_creepy + 3, 0.4); pot.eye("Wide", f_soul + 10, 0.0)
    for side in (-1, 1):
        pot.arm_pose(f_creepy - 3, side, -35)
    pot.arm_pose(f_creepy + 4, 1, 20, 0)  # points up at the clippings
    pot.arm_pose(f_soul + 14, 1, -35)

    for i, (word, f, loc, rz, sd) in enumerate((("creepy", f_creepy, (-1.15, -0.6, 4.55), 8, 1),
                                                ("fake", f_fake, (2.15, -0.6, 5.35), -9, 2),
                                                ("soulless", f_soul, (-0.35, -0.6, 6.15), -4, 3))):
        c = PR.clipping(f"Clip{word}", word, w=2.1 if word != "soulless" else 2.6, h=0.9, seed=sd)
        c.location = loc
        c.rotation_euler = (0, math.radians(rz), 0)
        P.pop_in(c, f, dur=7, overshoot=1.25)
        P.visible_between(c, f - 1, 214)
        S.cue("pop", f, -2)
        # little wobble while hanging there
        P.key(c, "rotation_euler", f + 20, Vector((0, math.radians(rz + 2.5), 0)))
        P.key(c, "rotation_euler", f + 50, Vector((0, math.radians(rz - 1.5), 0)))

    # year flip + shrug (shot 2b)
    f_then = P.sec(line_t(2, 5)["start"])
    PR.flip(cards, f_then + 2, dur=8)
    S.cue("card_flip", f_then + 2)
    f_nothing = P.sec(line_t(2, 6)["start"])
    stand_idle(pot, 214, f_nothing, PL, amp=0.02)
    P.key(rig, "location", f_nothing + 2, PL)
    P.key(rig, "location", f_nothing + 9, PL + Vector((0, 0, 0.22)))  # shoulders up!
    P.key(rig, "location", f_nothing + 30, PL + Vector((0, 0, 0.18)))
    P.key(rig, "location", f_nothing + 40, PL)
    turn(rig, f_nothing + 2, 0, 0); turn(rig, f_nothing + 9, -6, 9); turn(rig, f_nothing + 32, -6, 9); turn(rig, f_nothing + 42, 0, 0)
    for side in (-1, 1):
        pot.arm_pose(f_nothing + 2, side, -35)
        pot.arm_pose(f_nothing + 9, side, 60, -25)
        pot.arm_pose(f_nothing + 32, side, 55, -25)
        pot.arm_pose(f_nothing + 42, side, -35)
    pot.brows_set(f_nothing + 2, 0.0, 0.0); pot.brows_set(f_nothing + 9, 0.1, 0.3); pot.brows_set(f_nothing + 40, 0.03, 0.15)
    pot.eye("Blink", f_nothing + 4, 0.0); pot.eye("Blink", f_nothing + 9, 0.45); pot.eye("Blink", f_nothing + 36, 0.45); pot.eye("Blink", f_nothing + 42, 0.0)
    S.cue("shrug_boing", f_nothing + 6, -6)

    c1, t1 = P.camera("Cam2a", (0.4, -11, 6.0), (0.4, 0, 2.2))
    P.cam_move(c1, t1, 1, 213, (0.1, -11.3, 6.0), (0.5, -10.6, 5.8), (0.35, 0, 2.3), (0.45, 0, 2.25))
    c2, t2 = P.camera("Cam2b", (0, -8, 5), (0, 0, 2))
    P.cam_move(c2, t2, 214, 315, (-0.2, -8.6, 4.9), (0.15, -8.0, 4.7), (0.0, 0, 1.8), (0.1, 0, 1.85))
    S.add("shot2a", 1, 213, c1, 200, "Potato + CRT TV (COKE AI AD 2024 placeholder); clippings pop: creepy / fake / soulless")
    S.add("shot2b", 214, 315, c2, 280, "'2024' flips to '2025'; potato shrugs: 'People still felt nothing.'")
    S.cue("tv_hum", 1, -18)
    return S


# =========================================================== PART 3: why it happens
def part3(sc):
    S = Shots(sc)
    PR.kitchen(board=(-1.5, -0.6))
    sun, fill = P.light_setup()
    pot = standing_potato()
    rig = pot.rig
    t_l1 = line_t(3, 1)["start"]; t_l2 = line_t(3, 2)["start"]
    f_b, f_c = P.sec(t_l1) - 2, P.sec(t_l2) - 2   # shot boundaries follow the voice
    # ---- 3a: memory chart
    chart, wr, wa, lr, la = PR.chart_board()
    chart.location = (-0.35, -0.5, 4.05)
    P.visible_between(chart, 1, f_b)
    chart.rotation_euler = (0, math.radians(-2), 0)
    for crv, f0, f1 in ((wr, 10, 50), (wa, 30, 62)):
        crv.data.bevel_factor_end = 0.0; crv.data.keyframe_insert("bevel_factor_end", frame=f0)
        crv.data.bevel_factor_end = 1.0; crv.data.keyframe_insert("bevel_factor_end", frame=f1)
    P.pop_in(lr, 44, dur=7); P.pop_in(la, 62, dur=7)
    S.cue("scribble", 10, -8); S.cue("pop", 44, -6); S.cue("pop", 62, -6)
    # tall wave keeps pulsing, flat wave does not
    for f in range(50, f_b, 12):
        wr.scale = (1, 1, 1.0 if (f // 12) % 2 else 1.12); wr.keyframe_insert("scale", frame=f)
    PA = Vector((2.0, -0.9, GROUND))
    place(rig, 1, PA)
    stand_idle(pot, 1, f_b - 1, PA)
    turn(rig, 1, 18)
    pot.arm_pose(1, -1, -35); pot.arm_pose(1, 1, -35)
    pot.arm_pose(14, -1, -35); pot.arm_pose(22, -1, 70, -10)  # points at the chart
    pot.eye("LookL", 1, 0.8); pot.eye("LookL", 60, 0.8); pot.eye("LookL", 68, 0.0)
    f_weak = P.sec(chunk_t(3, "weaker"))
    pot.brows_set(1, 0.0); pot.brows_set(f_weak - 3, 0.02, 0.0); pot.brows_set(f_weak + 2, -0.02, -0.3)
    # ---- 3b: warm family photo
    PB = Vector((-0.9, -0.9, BOARD))
    place(rig, f_b, PB, cut=True, rot_z=0)
    stand_idle(pot, f_b, f_c - 1, PB, amp=0.025)
    photo = PR.photo_frame()
    photo.location = (0.75, -1.75, 2.35)
    photo.rotation_euler = (math.radians(4), math.radians(-6), math.radians(-14))
    photo.scale = (0.72, 0.72, 0.72)
    P.visible_between(photo, f_b, f_c)
    P.pop_in(photo, f_b + 2, dur=8, final_scale=(0.72, 0.72, 0.72))
    pot.arm_pose(f_b, -1, -35); pot.arm_pose(f_b, 1, 10, -40)
    pot.arm_pose(f_b + 6, 1, 25, -50)
    pot.eye("LookR", f_b, 1.0); pot.eye("LookR", f_b + 50, 1.0); pot.eye("LookR", f_b + 58, 0.0)
    pot.eye("Wide", f_b, 0.0)
    pot.brows_set(f_b, 0.06, 0.25)
    # lighting turns warmer
    for f, col, e in ((f_b, "#FFE7C4", 4.2), (f_b + 30, "#FFB866", 4.8), (f_c - 1, "#FFB866", 4.8), (f_c, "#FFE7C4", 4.2)):
        sun.data.color = P.C(col)[:3]; sun.data.keyframe_insert("color", frame=f)
        sun.data.energy = e; sun.data.keyframe_insert("energy", frame=f)
    wbg = sc.world.node_tree.nodes["Background"]
    for f, col in ((f_b, "#FFE9D2"), (f_b + 30, "#FFC98A"), (f_c - 1, "#FFC98A"), (f_c, "#FFE9D2")):
        wbg.inputs[0].default_value = P.C(col); wbg.inputs[0].keyframe_insert("default_value", frame=f)
    warm = bpy.data.lights.new("PhotoGlow", "POINT"); warm.energy = 0; warm.color = P.C("#FFB15A")[:3]; warm.shadow_soft_size = 1.0
    wo = bpy.data.objects.new("PhotoGlow", warm); sc.collection.objects.link(wo); P.link(wo, False)
    wo.location = (0.7, -2.8, 2.6)
    for f, e in ((f_b, 0), (f_b + 25, 260), (f_c - 1, 260), (f_c, 0)):
        warm.energy = e; warm.keyframe_insert("energy", frame=f)
    S.cue("warm_shimmer", f_b + 2, -6)
    # ---- 3c: TV 2026 + NO AI stamp
    tv = PR.crt_tv("TV", os.path.join(P.ASSETS, "tv_coke_2026.png"), "coke_2026_live_action.mp4", credit_of("coke"))
    tv.location = (1.95, 0.3, 0.0); tv.scale = (0.85, 0.85, 0.85); tv.rotation_euler = (0, 0, math.radians(-8))
    P.visible_between(tv, f_c, 100000)
    PC_ = Vector((-1.45, -0.9, BOARD))
    place(rig, f_c, PC_, cut=True, rot_z=14)
    stand_idle(pot, f_c, 315, PC_)
    pot.arm_pose(f_c, -1, -35); pot.arm_pose(f_c, 1, 15, 0)
    pot.eye("LookR", f_c, 0.0)
    pot.brows_set(f_c, 0.04, 0.0)
    f_real = P.sec(chunk_t(3, "real people"))
    st = PR.stamp()
    st.location = (1.75, -1.55, 1.9)
    st.rotation_euler = (0, math.radians(-12), math.radians(-8))
    st.scale = (1.0, 1.0, 1.0)
    P.key(st, "scale", f_real - 6, Vector((3.0, 3.0, 3.0)))
    P.key(st, "scale", f_real, Vector((0.92, 0.92, 0.92)))
    P.key(st, "scale", f_real + 3, Vector((1.0, 1.0, 1.0)))
    P.visible_between(st, f_real - 6, 400)
    S.cue("stamp_slam", f_real)
    pot.eye("Wide", f_real - 1, 0.0); pot.eye("Wide", f_real + 2, 0.8); pot.eye("Wide", f_real + 25, 0.0)
    pot.mouth_pose(1)
    pot.lip_sync(mouth_cues(3), 1)
    pot.idle_blinks(1, f_b, every=60, seed=3)
    pot.idle_blinks(f_c, 300, every=55, seed=4)
    turn(rig, f_real + 20, 0); pot.wink(f_real + 30, hold=8)

    c1, t1 = P.camera("Cam3a", (0.4, -12, 6), (0.6, 0, 3))
    P.cam_move(c1, t1, 1, f_b - 1, (0.2, -11.6, 4.6), (0.5, -11.0, 4.5), (0.45, 0, 2.05), (0.5, 0, 2.1))
    c2, t2 = P.camera("Cam3b", (0, -8, 4), (0, 0, 2))
    P.cam_move(c2, t2, f_b, f_c - 1, (-0.6, -7.9, 3.4), (0.0, -7.4, 3.3), (-0.05, 0, 1.75), (0.0, 0, 1.8))
    c3, t3 = P.camera("Cam3c", (0, -12, 6.6), (0.4, 0, 1.8))
    P.cam_move(c3, t3, f_c, 315, (0.6, -10.6, 5.9), (0.15, -10.0, 5.7), (0.3, 0, 2.15), (0.3, 0, 2.2))
    S.add("shot3a", 1, f_b - 1, c1, f_b - 8, "Memory chart: tall coral wave 'real ads' vs flat grey 'AI ads'")
    S.add("shot3b", f_b, f_c - 1, c2, f_c - 20, "Potato holds the glowing family photo; light turns warm")
    S.add("shot3c", f_c, 315, c3, f_real + 12, "TV: COKE 2026 LIVE-ACTION placeholder; NO AI stamp slams")
    return S


# =========================================================== PART 4: answer + CTA
SPLIT_X = 60.0   # second set, far from the kitchen


def part4(sc):
    S = Shots(sc)
    PR.kitchen(board=(-1.5, -0.6))
    P.light_setup()
    pot = standing_potato()
    rig = pot.rig
    t = lambda i: line_t(4, i)["start"]
    f_b = P.sec(2.35)                 # map -> TV
    f_c = P.sec(t(3)) - 4             # TV -> split screen ("Coke replaced people")
    f_d = P.sec(t(5)) - 3             # split -> CTA ("Coke or Cadbury")
    # ---- 4a: India map with shop lights (on a paper board in front of the wall)
    MX = -30.0
    board = PR.backdrop("MapBoard", [(0.0, "#9ED3F0"), (0.55, "#CFE7F2"), (1.0, "#F6D9B8")], loc=(MX, 2.0, 4.0), size=(16, 18), axis="Y")
    mp, lights = PR.india_map(width=5.0, n_lights=320)
    mp.location = (MX - 0.15, 1.0, 4.75)
    mp.rotation_euler = (math.radians(90), 0, math.radians(-3))
    import random
    r = random.Random(11)
    order = sorted(lights, key=lambda o: (o.location.x * 0.15 + r.random()))
    for i, o in enumerate(order):
        f = 6 + int(i / len(order) * 55) + r.randint(0, 6)
        P.pop_in(o, f, dur=4, overshoot=1.6)
    for f in range(6, 66, 5):
        S.cue("twinkle", f, -16)
    ground = P.box("MapGround", (14, 8, 8), loc=(MX, -2.0, -4.0), mat=P.toon("MapGroundM", "wood", shadow="#9C6A52", mid="#D8A57E"))
    PA = Vector((MX + 1.55, 0.3, GROUND))
    rig.location = PA
    stand_idle(pot, 1, f_b - 1, PA)
    turn(rig, 1, 20); turn(rig, 40, 20); turn(rig, 50, 0)
    pot.eye("Wide", 1, 0.0); pot.eye("Wide", 8, 0.6); pot.eye("Wide", 50, 0.2)
    pot.eye("LookL", 1, 0.8); pot.eye("LookL", 40, 0.8); pot.eye("LookL", 50, 0.0)
    pot.arm_pose(1, -1, -35); pot.arm_pose(1, 1, -35); pot.arm_pose(12, -1, 65, -10); pot.arm_pose(55, -1, -35)
    # ---- 4b: TV Cadbury + heart fill + trophy
    tv = PR.crt_tv("TV", os.path.join(P.ASSETS, "tv_cadbury.png"), "cadbury_srk_my_ad.mp4", credit_of("cadbury"))
    tv.location = (1.95, 0.3, 0.0); tv.scale = (0.85, 0.85, 0.85); tv.rotation_euler = (0, 0, math.radians(-8))
    PB = Vector((-1.45, -0.9, BOARD))
    place(rig, f_b, PB, cut=True, rot_z=0)
    stand_idle(pot, f_b, f_c - 1, PB)
    hb = PR.heart("BigHeart", s=0.62, filled=0.0, line_w=0.08)
    hb.location = (-1.45, -1.1, 4.05)
    P.visible_between(hb, f_b, f_c)
    P.pop_in(hb, f_b + 3, dur=7)
    f_cannes = P.sec(t(1))
    PR.set_fill(hb, 1, 0.0); PR.set_fill(hb, f_b + 8, 0.0); PR.set_fill(hb, f_cannes + 6, 1.08)
    S.cue("ding", f_cannes + 6)
    tr = PR.trophy()
    tr.location = (0.25, -1.35, 0.12)
    tr.scale = (0.7, 0.7, 0.7)
    P.visible_between(tr, f_cannes - 2, f_c)
    P.pop_in(tr, f_cannes, dur=8, final_scale=(0.7, 0.7, 0.7))
    S.cue("pop", f_cannes, -3); S.cue("sparkle", f_cannes + 2, -8)
    pot.arm_pose(f_b, 1, -35); pot.arm_pose(f_cannes + 2, 1, -35); pot.arm_pose(f_cannes + 8, 1, 30, -20)
    pot.arm_pose(f_b, -1, -35)
    pot.eye("Wide", f_b, 0.0); pot.eye("Wide", f_cannes + 4, 0.5); pot.eye("Wide", f_cannes + 25, 0.0)
    pot.brows_set(f_b, 0.04, 0.2)
    # ---- 4c/4d: split screen set
    X = SPLIT_X
    CZ = 1.45   # camera target height for the split set
    left = PR.backdrop("SplitL", [(0.0, "#C9D1DA"), (1.0, "#8A97A8")], loc=(X - 4.0, 3.0, 2.5), size=(8, 18), axis="Y", noise=0.04)
    right = PR.backdrop("SplitR", [(0.0, "#F6D9B8"), (0.6, "#F9CF86"), (1.0, "#F5C04A")], loc=(X + 4.0, 3.0, 2.5), size=(8, 18), axis="Y", noise=0.04)
    div = P.curve_line("Divider", [(X + 0.04 * math.sin(i * 1.7), 2.9, -6 + i * 0.5) for i in range(37)], bevel=0.05, mat=P.flat("DivM", "#3A2A1F", 1.0))
    floorL = P.box("FloorL", (8, 6, 8), loc=(X - 4, 0, -4.0), mat=P.toon("FloorLM", "#AEB7C2", shadow="#6E7886", mid="#98A2AE"))
    floorR = P.box("FloorR", (8, 6, 8), loc=(X + 4, 0, -4.0), mat=P.toon("FloorRM", "#E9B677", shadow="#A87A5E", mid="#DDA872"))
    ink_m = P.flat("SplitInk", "#3A2A1F", 1.0)
    grey = P.flat("TxtGreyBlue", "#4B5A6B", 1.0)
    coral = P.flat("TxtCoral", "#F05A4F", 1.0)
    cream = P.flat("TxtCream", "#FFF4E2", 1.0)
    f_rep, f_help = P.sec(t(3)), P.sec(t(4))
    cols, cols_extra = [], []
    for side, head, verb, vmat, f0 in ((-1, "COKE:", "REPLACED", grey, f_rep), (1, "CADBURY:", "HELPED", coral, f_help)):
        cx = X + 1.55 * side
        a = P.text(f"Head{side}", head, size=0.46, loc=(cx, 0.6, 5.05), mat=cream, extrude=0.03, lines=False, shadow=True)
        b = P.text(f"Verb{side}", verb, size=0.56, loc=(cx, 0.6, 4.42), mat=vmat, extrude=0.03, lines=False, shadow=True)
        c = P.text(f"People{side}", "people", font="CaveatBrush-Regular.ttf", size=0.6, loc=(cx, 0.6, 3.8), mat=ink_m, extrude=0.0, lines=False)
        h = PR.heart(f"SplitHeart{side}", s=0.42, filled=0.0 if side < 0 else 1.0, outline_col="#8E98A6" if side < 0 else "coral",
                     line_w=0.08)
        h.location = (cx, 0.5, 2.95)
        for k, o in enumerate((a, b, c, h)):
            P.pop_in(o, f0 + k * 3, dur=7)
        S.cue("pop", f0, -4)
        cols.append(h)
        cols_extra.append(c)
    PR.set_fill(cols[1], 1, 1.0)
    f_d_ = f_d
    for h in cols + cols_extra:  # hearts + "people" make room for the buttons
        P.key(h, "scale", f_d_ - 1, Vector((1, 1, 1)))
        P.key(h, "scale", f_d_ + 4, Vector((0.001, 0.001, 0.001)))
    PS = Vector((X, -0.6, GROUND))
    place(rig, f_c, PS, cut=True, rot_z=0)
    stand_idle(pot, f_c, 315, PS)
    turn(rig, f_rep, 0); turn(rig, f_rep + 5, -24); turn(rig, f_help - 2, -24); turn(rig, f_help + 4, 24); turn(rig, f_d - 2, 24); turn(rig, f_d + 4, 0)
    pot.brows_set(f_c, 0.0); pot.brows_set(f_rep + 3, -0.03, -0.3); pot.brows_set(f_help, -0.03, -0.3); pot.brows_set(f_help + 4, 0.08, 0.25)
    pot.eye("LookL", f_rep, 0.0); pot.eye("LookL", f_rep + 5, 1.0); pot.eye("LookL", f_help, 1.0); pot.eye("LookL", f_help + 3, 0.0)
    pot.eye("LookR", f_help, 0.0); pot.eye("LookR", f_help + 4, 1.0); pot.eye("LookR", f_d, 1.0); pot.eye("LookR", f_d + 4, 0.0)
    pot.arm_pose(f_c, -1, -35); pot.arm_pose(f_c, 1, -35)
    pot.arm_pose(f_rep + 2, -1, -35); pot.arm_pose(f_rep + 7, -1, 25, -15); pot.arm_pose(f_help, -1, -35)
    pot.arm_pose(f_help + 2, 1, -35); pot.arm_pose(f_help + 7, 1, 25, -15); pot.arm_pose(f_d, 1, -35)
    # CTA: buttons + wink
    for i, (lbl, col, x) in enumerate((("COKE", "#8E949E", X - 1.35), ("CADBURY", "coral", X + 1.35))):
        bt = PR.button(f"Btn{lbl}", lbl, col=col, w=2.4, h=0.82)
        bt.location = (x, -0.2, 3.35)
        P.visible_between(bt, f_d + 2 + i * 4, 400)
        P.pop_in(bt, f_d + 3 + i * 4, dur=7, overshoot=1.25)
        S.cue("button_pop", f_d + 3 + i * 4, -3)
    f_wink = P.sec(t(5) + 1.25)
    pot.wink(f_wink, hold=9)
    turn(rig, f_wink - 3, 0, 0); turn(rig, f_wink + 2, 0, -8); turn(rig, f_wink + 14, 0, 0)
    pot.brows_set(f_wink - 2, 0.03, 0.0); pot.brows_set(f_wink + 2, 0.08, 0.3)
    S.cue("wink_ding", f_wink + 1, -4)
    # end: iris to paper with the empty heart (loops to the start)
    f_end = 304
    iris = P.uv_sphere("Iris", 1.0, 48, 4, loc=(X, -4.2, CZ), scale=(0.001, 0.001, 0.001), mat=P.flat("IrisM", "#FFF4E2", 1.0), lines=False)
    P.key(iris, "scale", f_end - 5, Vector((0.001, 0.001, 0.001)))
    P.key(iris, "scale", f_end + 1, Vector((7, 0.05, 7)))
    he = PR.heart("EndHeart", s=0.62, filled=0.0, line_w=0.09)
    he.location = (X, -4.6, CZ + 0.1)
    P.visible_between(he, f_end, 400)
    P.pop_in(he, f_end + 1, dur=6)
    S.cue("pop", f_end + 1, -4)
    pot.lip_sync(mouth_cues(4), 1)
    pot.idle_blinks(1, f_wink - 10, every=65, seed=5)

    c1, t1 = P.camera("Cam4a", (MX, -11, 5.4), (MX, 0, 3.4))
    P.cam_move(c1, t1, 1, f_b - 1, (MX - 0.3, -11.4, 4.6), (MX + 0.2, -10.6, 4.4), (MX + 0.1, 0, 2.2), (MX + 0.2, 0, 2.3))
    c2, t2 = P.camera("Cam4b", (0.4, -12.5, 6.8), (0.4, 0, 1.8))
    P.cam_move(c2, t2, f_b, f_c - 1, (0.1, -11.2, 6.0), (0.5, -10.6, 5.8), (0.3, 0, 2.3), (0.4, 0, 2.25))
    c3, t3 = P.camera("Cam4c", (X, -10.5, CZ + 0.6), (X, 0, CZ))
    P.cam_move(c3, t3, f_c, f_d - 1, (X - 0.15, -10.9, CZ + 0.7), (X + 0.15, -10.4, CZ + 0.65), (X, 0, CZ), (X, 0, CZ + 0.05))
    c4, t4 = P.camera("Cam4d", (X, -9.5, CZ + 0.6), (X, 0, CZ))
    P.cam_move(c4, t4, f_d, 315, (X + 0.1, -10.4, CZ + 0.65), (X - 0.05, -9.7, CZ + 0.6), (X, 0, CZ + 0.05), (X, 0, CZ))
    S.add("shot4a", 1, f_b - 1, c1, f_b - 6, "Map of India: hundreds of shop lights pop on")
    S.add("shot4b", f_b, f_c - 1, c2, f_c - 6, "TV: CADBURY SRK-MY-AD placeholder; heart fills coral; trophy")
    S.add("shot4c", f_c, f_d - 1, c3, f_d - 6, "Split screen: COKE replaced people / CADBURY helped people")
    S.add("shot4d", f_d, 315, c4, f_wink + 6, "Wink + [COKE] [CADBURY] buttons")
    S.add("shot4e", f_end, 315, c4, 312, "Last frame: the empty heart again (loops to the start)")
    S.sfx.append({"sfx": "note", "t": 0, "gain_db": 0})
    S.sfx.pop()
    return S


PARTS = {1: part1, 2: part2, 3: part3, 4: part4}


def layout_report(sc, sid):
    """Print screen height (% from top) of the potato's eyes/mouth and of visible text."""
    from bpy_extras.object_utils import world_to_camera_view
    cam = sc.camera
    dg = bpy.context.evaluated_depsgraph_get()
    out = []
    for o in sc.objects:
        if o.hide_render or not (o.name in ("Eyes", "Mouth") or o.type == "FONT"):
            continue
        if o.type == "FONT" and o.name.endswith("Shadow"):
            continue
        oe = o.evaluated_get(dg)
        bb = [oe.matrix_world @ Vector(c) for c in oe.bound_box]
        if not bb:
            continue
        ys = [world_to_camera_view(sc, cam, c) for c in bb]
        if all(v.z < 0 for v in ys):
            continue
        top = 100 * (1 - max(v.y for v in ys)); bot = 100 * (1 - min(v.y for v in ys))
        xl = 100 * min(v.x for v in ys); xr = 100 * max(v.x for v in ys)
        if bot < 0 or top > 100 or xr < 0 or xl > 100:
            continue
        out.append(f"{o.name}:{top:.0f}-{bot:.0f}%y x{xl:.0f}-{xr:.0f}%")
    print(f"LAYOUT {sid}: " + " | ".join(out), flush=True)


def main():
    argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    ap = argparse.ArgumentParser()
    ap.add_argument("--part", type=int, required=True)
    ap.add_argument("--stills", action="store_true")
    ap.add_argument("--anim", action="store_true")
    ap.add_argument("--pct", type=int, default=50)
    ap.add_argument("--samples", type=int, default=8)
    ap.add_argument("--only", default="")
    ap.add_argument("--frames", default="")  # e.g. 1-120
    ap.add_argument("--save", action="store_true")
    a = ap.parse_args(argv)

    sc = P.reset()
    P.setup_render(sc, a.pct, a.samples)
    sc.frame_start, sc.frame_end = 1, PART_FRAMES
    S = PARTS[a.part](sc)
    P.setup_compositor(sc)
    json.dump(S.sfx, open(os.path.join(EDIT, f"sfx_part{a.part}.json"), "w"), indent=1)
    json.dump(S.items, open(os.path.join(EDIT, f"shots_part{a.part}.json"), "w"), indent=1)
    if a.save:
        bpy.ops.wm.save_as_mainfile(filepath=os.path.join(ROOT, "renders", f"part{a.part}.blend"))
    if a.stills:
        os.makedirs(os.path.join(ROOT, "stills"), exist_ok=True)
        for it in S.items:
            if a.only and it["id"] not in a.only.split(","):
                continue
            sc.frame_set(it["still"])
            layout_report(sc, it["id"])
            sc.render.filepath = os.path.join(ROOT, "stills", f"part{a.part}_{it['id']}.png")
            t = time.time()
            bpy.ops.render.render(write_still=True)
            print(f"STILL part{a.part} {it['id']} frame {it['still']} {time.time()-t:.1f}s", flush=True)
    if a.anim:
        out = os.environ.get("OUT_DIR") or os.path.join(ROOT, "renders", f"part{a.part}")
        os.makedirs(out, exist_ok=True)
        if a.frames:
            f0, f1 = map(int, a.frames.split("-"))
            sc.frame_start, sc.frame_end = f0, f1
        sc.render.filepath = os.path.join(out, "f_")
        sc.render.use_overwrite = False
        sc.render.use_placeholder = True
        t = time.time()

        def tick(scn, d=None):
            print(f"FRAME {scn.frame_current} {time.time()-t:.0f}s", flush=True)
        bpy.app.handlers.render_post.append(tick)
        bpy.ops.render.render(animation=True)


if __name__ == "__main__":
    main()
