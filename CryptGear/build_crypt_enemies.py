# Crypt of Ash enemies: models, joint rigs and keyframed animations.
# Run inside Blender. Builds scene "CryptEnemies" (one root empty per enemy, a joint empty per
# body part, meshes parented to their joint) and keys every animation on the timeline
# (markers name each one). export() writes CryptEnemies.glb (rest pose), one KeyframeSequence
# .rbxmx per animation in ../Enemies, and rigs.json (joint pivots, hitbox, hip height) for Studio.
#
# Frames: enemies face +Y, Z up, feet on z=0, 1 unit = 1 stud. Roblox character frame is
# (x, z, -y): faces -Z. Joint empties have identity rest rotation, so a pose is just the
# joint's local rotation/offset, converted with P below.
import bpy, math, os, json, runpy
from mathutils import Vector, Euler, Matrix

G = runpy.run_path(os.path.expanduser("~/Documents/GitHub/DungeonDelver-assets/CryptGear/build_crypt_gear.py"), run_name="lib")
loft, tube, box, sphere, cyl, cone, torus, skull = (G[k] for k in ("loft", "tube", "box", "sphere", "cyl", "cone", "torus", "skull"))
G["PAL"].update({
    "FLESH": (118, 128, 104, 0), "FLESHDARK": (84, 92, 76, 0), "LINEN": (168, 156, 128, 0),
    "HIDE": (92, 84, 98, 0), "HIDEDARK": (58, 52, 64, 0), "CLAW": (40, 36, 34, 0),
})
OUT = os.path.expanduser("~/Documents/GitHub/DungeonDelver-assets/CryptGear")
ANIM_OUT = os.path.expanduser("~/Documents/GitHub/DungeonDelver-assets/Enemies")
SCENE = "CryptEnemies"
FPS = 30
V = Vector

# ------------------------------------------------------------------ rig plumbing
class Rig:
    def __init__(self, name, x):
        self.name, self.x = name, x
        self.joints = {}      # name -> (parent, pivot Vector) in enemy space
        self.objs = {}
        self.anims = []       # (name, length, loop, priority, keys)
        self.root = bpy.data.objects.new(name, None)
        self.root.location = (x, 0, 0)
        G["SC"].collection.objects.link(self.root)
        G["ROOT"] = self.root
        G["emit"].__globals__["ROOT"] = self.root
        G["emit"](box(0.05, 0.05, 0.05), "Origin", "STONE")

    def joint(self, name, parent, pivot):
        pivot = V(pivot)
        self.joints[name] = (parent, pivot)
        e = bpy.data.objects.new(f"{self.name}~{name}", None)
        e.empty_display_size = 0.25
        G["SC"].collection.objects.link(e)
        if parent:
            e.parent = self.objs[parent]
            e.location = pivot - self.joints[parent][1]
        else:
            e.parent = self.root
            e.location = pivot
        e.rotation_mode = "XYZ"
        self.objs[name] = e

    def put(self, j, bm, part, key, loc=(0, 0, 0), rot=(0, 0, 0), scale=(1, 1, 1)):
        G["emit"].__globals__["ROOT"] = self.objs[j]
        return G["emit"](bm, part, key, tuple(V(loc) - self.joints[j][1]), rot, scale)

    def seg(self, j, a, b, r0, r1, key, part="Limb", n=8):
        a, b = V(a), V(b)
        d = b - a
        bm = loft([(0, r0, r0), (d.length * 0.5, (r0 + r1) * 0.55, (r0 + r1) * 0.55), (d.length, r1, r1)], n)
        q = V((0, 0, 1)).rotation_difference(d.normalized()).to_euler()
        return self.put(j, bm, part, key, a, [math.degrees(v) for v in q])

    def ball(self, j, c, r, key, part="Joint", s=(1, 1, 1)):
        return self.put(j, sphere(r * s[0], r * s[1], r * s[2], 10, 6), part, key, c)

    def skull(self, j, loc, s, key, eye, rot=(0, 0, 0)):
        G["emit"].__globals__["ROOT"] = self.objs[j]
        skull("Skull", tuple(V(loc) - self.joints[j][1]), s, key, eye, rot)

    def anim(self, name, length, keys, loop=True, priority=1):
        self.anims.append((name, length, loop, priority, keys))

def biped(r, hip, legx, knee, shoulder, shx, elbow, neck, lean=0.0, spine=None, forw=0.0):
    """Standard humanoid joint layout. lean pushes the upper body forward (+Y)."""
    r.joint("Root", None, (0, 0, hip + 0.1))
    r.joint("Torso", "Root", (0, 0, spine or hip + 0.35))
    r.joint("Head", "Torso", (0, lean + forw, neck))
    for s, n in ((-1, "L"), (1, "R")):
        r.joint("Arm" + n, "Torso", (s * shx, lean * 0.7, shoulder))
        r.joint("Fore" + n, "Arm" + n, (s * (shx + 0.1), lean * 0.7 + 0.15, elbow))
        r.joint("Leg" + n, "Root", (s * legx, 0, hip))
        r.joint("Shin" + n, "Leg" + n, (s * legx * 1.05, 0.08, knee))

def walk_keys(L, swing, knee, arm, bob=0.06, sway=3, extra=None, armbend=-15, asym=1.0):
    """Biped walk cycle as 5 keys; extra(t_index) may add joint poses."""
    keys = []
    for i, ph in enumerate((0, 0.25, 0.5, 0.75, 1.0)):
        s = math.cos(ph * 2 * math.pi)          # +1: right leg forward
        lift = abs(math.sin(ph * 2 * math.pi))
        k = {
            "LegR": (swing * s, 0, 0), "LegL": (-swing * s * asym, 0, 0),
            "ShinR": (-knee * max(0, -s) - knee * 0.3 * lift, 0, 0), "ShinL": (-knee * max(0, s) - knee * 0.3 * lift, 0, 0),
            "ArmR": (-arm * s, 0, 4), "ArmL": (arm * s * asym, 0, -4),
            "ForeR": (-armbend + 8 * s, 0, 0), "ForeL": (-armbend - 8 * s, 0, 0),
            "Root": (0, 0, sway * s, 0, 0, -bob * (1 - lift)),
            "Torso": (0, 0, -sway * s * 0.8),
        }
        if extra:
            for j, v in extra(i, s, lift).items():
                k[j] = v
        keys.append((ph * L, k))
    return keys

# ------------------------------------------------------------------ 1. Grave Shambler (normal)
def shambler(r):
    biped(r, hip=2.35, legx=0.45, knee=1.22, shoulder=3.95, shx=0.95, elbow=2.85, neck=4.15, lean=0.45)
    # pelvis and burial wrappings
    r.put("Root", loft([(1.85, 0.62, 0.42), (2.3, 0.66, 0.46), (2.7, 0.6, 0.42)], 12), "Hips", "LINEN", (0, 0, 0))
    for z in (1.95, 2.2):
        r.put("Root", torus(1, 0.05, 16, 5), "Wrap", "CLOTHWHITE", (0, 0, z), (0, 0, 0), (0.67, 0.47, 1))
    for x in (-0.35, 0.05, 0.4):
        r.put("Root", box(0.28, 0.05, 0.9), "Rag", "LINEN", (x, 0.43, 1.6), (8, 0, x * 20))
    # hunched torso, rotted flesh with linen bands and exposed ribs
    r.put("Torso", loft([(2.6, 0.6, 0.42, 0, 0), (3.1, 0.74, 0.5, 0, 0.08), (3.6, 0.82, 0.55, 0, 0.22), (4.0, 0.72, 0.52, 0, 0.34), (4.2, 0.42, 0.36, 0, 0.42)], 14), "Body", "FLESH")
    for z, y in ((3.0, 0.06), (3.45, 0.16)):
        r.put("Torso", torus(1, 0.07, 18, 5), "Band", "LINEN", (0, y, z), (6, 0, 0), (0.77, 0.53, 1))
    for i in range(4):
        r.put("Torso", box(0.42, 0.1, 0.07, 0.02), "Rib", "BONE", (0.32, 0.62 + i * 0.02, 3.55 + i * 0.13), (0, 0, -12))
    for i in range(5):
        r.put("Torso", sphere(0.1, 0.08, 0.08, 6, 4), "Spine", "FLESHDARK", (0, -0.25 + i * 0.07, 3.0 + i * 0.25))
    r.put("Torso", sphere(0.35, 0.2, 0.3), "Rot", "FLESHDARK", (-0.45, 0.45, 3.3))
    # head: lolling, jaw hanging, soul-green pinprick eyes
    h = (0, 0.75, 4.45)
    r.put("Head", sphere(0.42, 0.45, 0.48), "Skull", "FLESH", h)
    r.put("Head", sphere(0.44, 0.47, 0.3), "Shroud", "LINEN", (0, 0.68, 4.68))
    r.put("Head", box(0.5, 0.38, 0.14, 0.04), "Jaw", "BONEDARK", (0, 0.98, 4.05), (-25, 0, 0))
    for x in (-0.16, 0.16):
        r.put("Head", sphere(0.09, 0.05, 0.08, 8, 4), "Eye", "SOUL", (x, 1.16, 4.48))
    for x in (-0.12, 0.0, 0.12):
        r.put("Head", box(0.06, 0.06, 0.1), "Tooth", "BONE", (x, 1.12, 4.18))
    # arms: long, the right one manacled with a trailing chain
    for s, n in ((-1, "L"), (1, "R")):
        sh, el = V(r.joints["Arm" + n][1]), V(r.joints["Fore" + n][1])
        wr = el + V((s * 0.08, 0.3, -1.05 if n == "L" else -1.3))
        r.seg("Arm" + n, sh, el, 0.24, 0.19, "FLESH", "Upper")
        r.ball("Arm" + n, sh, 0.27, "FLESHDARK", "Shoulder")
        r.seg("Fore" + n, el, wr, 0.18, 0.13, "FLESH", "Fore")
        r.put("Fore" + n, sphere(0.2, 0.15, 0.22), "Hand", "FLESHDARK", wr + V((0, 0, -0.1)))
        for fx in (-0.1, 0.0, 0.1):
            r.put("Fore" + n, cone(0.05, 0.4, 4), "Finger", "FLESHDARK", wr + V((fx, 0.05, -0.2)), (180 + 10, 0, fx * 60))
    wr = V(r.joints["ForeR"][1]) + V((0.08, 0.3, -1.0))
    r.put("ForeR", torus(0.22, 0.07, 12, 5), "Manacle", "RUST", wr, (0, 0, 0))
    for i in range(4):
        r.put("ForeR", torus(0.12, 0.035, 8, 4), "Chain", "RUST", wr + V((0.05, -0.05 * i, -0.2 - i * 0.2)), (0, 90 * (i % 2), 0))
    # legs wrapped in linen, bare feet
    for s, n in ((-1, "L"), (1, "R")):
        hp, kn = V(r.joints["Leg" + n][1]), V(r.joints["Shin" + n][1])
        an = V((kn.x, 0.0, 0.22))
        r.seg("Leg" + n, hp, kn, 0.27, 0.21, "LINEN", "Thigh")
        r.seg("Shin" + n, kn, an, 0.2, 0.15, "FLESH", "Shin")
        r.put("Shin" + n, torus(1, 0.05, 12, 4), "Wrap", "CLOTHWHITE", (kn.x, 0.04, 0.75), (0, 0, 0), (0.19, 0.19, 1))
        r.put("Shin" + n, box(0.4, 0.75, 0.25, 0.08), "Foot", "FLESHDARK", (an.x, 0.25, 0.12))
    # animations: a lurching, uneven shamble
    r.anim("Idle", 2.4, [
        (0.0, {"Torso": (4, 0, 2), "Head": (-6, 0, 10), "ArmR": (6, 0, 4), "ArmL": (2, 0, -4), "ForeR": (-6, 0, 0), "ForeL": (-10, 0, 0)}),
        (1.2, {"Torso": (8, 0, -2, 0, 0, -0.05), "Head": (4, 0, 16), "ArmR": (2, 0, 8), "ArmL": (6, 0, -6), "ForeR": (-12, 0, 0), "ForeL": (-6, 0, 0)}),
        (2.4, {"Torso": (4, 0, 2), "Head": (-6, 0, 10), "ArmR": (6, 0, 4), "ArmL": (2, 0, -4), "ForeR": (-6, 0, 0), "ForeL": (-10, 0, 0)}),
    ], priority=0)
    r.anim("Walk", 1.4, walk_keys(1.4, 26, 40, 14, bob=0.12, sway=7, asym=0.6, armbend=-10,
        extra=lambda i, s, l: {"Head": (-4 * s, 0, 12 + 6 * s), "ArmR": (30 - 8 * s, 0, 6), "ForeR": (-30, 0, 0), "Torso": (6, 0, -6 * s)}))
    r.anim("Attack", 1.2, [
        (0.0, {}),
        (0.4, {"Torso": (-14, 0, 0), "ArmR": (165, 0, -10), "ArmL": (160, 0, 10), "ForeR": (-40, 0, 0), "ForeL": (-40, 0, 0), "Head": (-10, 0, 0)}),
        (0.55, {"Torso": (28, 0, 0, 0, 0.15, -0.15), "ArmR": (60, 0, -6), "ArmL": (55, 0, 6), "ForeR": (-5, 0, 0), "ForeL": (-5, 0, 0), "Head": (14, 0, 0)}),
        (0.8, {"Torso": (22, 0, 0, 0, 0.1, -0.1), "ArmR": (40, 0, -6), "ArmL": (35, 0, 6), "ForeR": (-10, 0, 0), "ForeL": (-10, 0, 0)}),
        (1.2, {}),
    ], loop=False, priority=2)
    return dict(hrp=(2.0, 2.0, 1.2), hip=2.2, walkSpeed=10)

# ------------------------------------------------------------------ 2. Soulfire Archer (ranged)
def bone_limb(r, j, a, b, r0=0.11):
    r.seg(j, a, b, r0, r0 * 0.8, "BONE", "Bone", 6)
    r.ball(j, b, r0 * 1.35, "BONEDARK", "Knob")

def archer(r):
    biped(r, hip=2.75, legx=0.38, knee=1.42, shoulder=4.45, shx=0.85, elbow=3.4, neck=4.8)
    r.put("Root", loft([(2.55, 0.5, 0.28), (2.8, 0.55, 0.3), (2.95, 0.3, 0.2)], 10), "Pelvis", "BONE")
    for i in range(6):
        r.put("Torso", box(0.22, 0.2, 0.18, 0.03), "Vertebra", "BONEDARK", (0, -0.05, 3.15 + i * 0.22))
    for i in range(5):
        z = 3.55 + i * 0.22
        w = 0.62 - abs(i - 2) * 0.06
        r.put("Torso", torus(1, 0.05, 16, 4, arc=0.8), "Rib", "BONE", (0, 0.05, z), (0, 0, 54), (w, 0.38, 1))
    r.put("Torso", box(0.14, 0.08, 0.9), "Sternum", "BONE", (0, 0.42, 3.95))
    r.put("Torso", box(1.8, 0.35, 0.18, 0.05), "Collar", "BONE", (0, 0.0, 4.42))
    # hooded cloak (open at the front) and tattered strips down the back
    r.put("Torso", loft([(4.6, 0.75, 0.5, 0, -0.05), (4.0, 0.85, 0.55, 0, -0.15), (3.0, 0.8, 0.45, 0, -0.3)], 14, phase=math.pi * 0.5), "Mantle", "CLOTHGREEN", (0, 0, 0), (0, 0, 0), (1, 0.5, 1))
    for i, x in enumerate((-0.5, -0.17, 0.17, 0.5)):
        ln = 2.2 + (i % 2) * 0.5
        r.put("Torso", box(0.3, 0.06, ln), "Cloak", "CLOTHGREEN", (x, -0.42, 4.4 - ln / 2), (-6, 0, 0))
    # quiver of soulfire arrows across the back
    r.put("Torso", cyl(0.22, 1.6, 10), "Quiver", "LEATHERDARK", (0.3, -0.5, 4.0), (0, -22, 0))
    for i in range(4):
        r.put("Torso", cone(0.07, 0.35, 4), "Fletch", "SOUL", (0.6 + i * 0.05 - 0.08, -0.5 + (i % 2) * 0.08, 4.85 + i * 0.03), (0, -22, 0))
    r.skull("Head", (0, 0.08, 5.2), 0.95, "BONE", "SOUL")
    r.put("Head", loft([(4.75, 0.55, 0.55, 0, -0.08), (5.4, 0.62, 0.62, 0, -0.1), (5.85, 0.4, 0.42, 0, -0.2), (6.15, 0, 0, 0, -0.45)], 14, cap0=False), "Hood", "CLOTHGREEN", (0, 0, 0), (0, 0, 0), (1, 1, 1))
    r.put("Head", torus(0.56, 0.06, 18, 5), "HoodRim", "CHAR", (0, 0.25, 5.25), (80, 0, 0))
    for s, n in ((-1, "L"), (1, "R")):
        sh, el = V(r.joints["Arm" + n][1]), V(r.joints["Fore" + n][1])
        wr = el + V((0, 0.1, -1.0))
        bone_limb(r, "Arm" + n, sh, el)
        bone_limb(r, "Fore" + n, el, wr, 0.09)
        r.put("Fore" + n, box(0.22, 0.22, 0.3, 0.04), "Hand", "BONEDARK", wr + V((0, 0, -0.15)))
        hp, kn = V(r.joints["Leg" + n][1]), V(r.joints["Shin" + n][1])
        bone_limb(r, "Leg" + n, hp, kn, 0.13)
        bone_limb(r, "Shin" + n, kn, V((kn.x, 0, 0.2)), 0.11)
        r.put("Shin" + n, box(0.32, 0.6, 0.16, 0.04), "Foot", "BONEDARK", (kn.x, 0.2, 0.08))
        r.put("Shin" + n, tube([(0.4, 0.17, 0.17), (1.1, 0.19, 0.19)], 0.04, 10), "Wrap", "LEATHERDARK", (kn.x, 0, 0))
    # bone bow in the left hand; it spans fore-aft at rest so it stands upright when the arm aims
    hand = V(r.joints["ForeL"][1]) + V((0, 0.1, -1.15))
    pts = [hand + V((0, 1.65 * u, 0.5 * u * u)) for u in (-1, -0.66, -0.33, 0, 0.33, 0.66, 1)]
    for a, b in zip(pts, pts[1:]):
        r.seg("ForeL", a, b, 0.09, 0.07, "BONE", "Bow", 6)
    for tip in (pts[0], pts[-1]):
        r.put("ForeL", cone(0.1, 0.3, 4), "BowTip", "BONEDARK", tip, (0, 0, 0))
    r.put("ForeL", box(0.04, 3.3, 0.04), "String", "SOUL", hand + V((0, 0, 0.5)))
    r.put("ForeL", cyl(0.12, 0.5, 8), "Grip", "LEATHER", hand, (90, 0, 0))
    r.anim("Idle", 2.0, [
        (0.0, {"ArmL": (18, 0, -6), "ForeL": (-10, 0, 0), "ArmR": (4, 0, 6), "Head": (0, 0, -4), "Torso": (0, 0, 0)}),
        (1.0, {"ArmL": (22, 0, -6), "ForeL": (-14, 0, 0), "ArmR": (8, 0, 4), "Head": (4, 0, 4), "Torso": (2, 0, 0, 0, 0, -0.04)}),
        (2.0, {"ArmL": (18, 0, -6), "ForeL": (-10, 0, 0), "ArmR": (4, 0, 6), "Head": (0, 0, -4), "Torso": (0, 0, 0)}),
    ], priority=0)
    r.anim("Walk", 1.1, walk_keys(1.1, 28, 45, 12, bob=0.08, sway=4,
        extra=lambda i, s, l: {"ArmL": (22 + 4 * s, 0, -6), "ForeL": (-12, 0, 0)}))
    # draw (0..0.6), hold, release at 0.8 (the arrow leaves on Windup)
    aim = {"Torso": (0, 0, -30), "Head": (0, 0, 26), "ArmL": (88, 0, -4), "ForeL": (2, 0, 0)}
    r.anim("Attack", 1.4, [
        (0.0, {}),
        (0.25, dict(aim, ArmR=(80, 0, 30), ForeR=(-60, 0, 0))),
        (0.6, dict(aim, ArmR=(92, 0, 8), ForeR=(-150, 0, 20), Root=(0, 0, 0, 0, -0.1, 0))),
        (0.78, dict(aim, ArmR=(92, 0, 6), ForeR=(-155, 0, 22), Root=(0, 0, 0, 0, -0.1, 0))),
        (0.86, dict(aim, ArmR=(70, 0, 55), ForeR=(-20, 0, 0), Root=(0, 0, 0, 0, -0.18, 0))),
        (1.4, {}),
    ], loop=False, priority=2)
    return dict(hrp=(2.0, 2.0, 1.0), hip=2.5, walkSpeed=10)

# ------------------------------------------------------------------ 3. Coffin Bearer (spawner)
def bearer(r):
    biped(r, hip=2.3, legx=0.5, knee=1.2, shoulder=3.75, shx=0.95, elbow=2.85, neck=3.9, lean=0.8)
    r.joint("Coffin", "Torso", (0, -0.75, 3.0))
    r.joint("Lid", "Coffin", (-0.85, -1.55, 3.0))
    # long undertaker's coat
    r.put("Root", loft([(0.75, 0.85, 0.7), (1.6, 0.78, 0.62), (2.5, 0.68, 0.5)], 14, cap0=False), "CoatSkirt", "CHAR")
    r.put("Torso", loft([(2.4, 0.68, 0.5, 0, 0.0), (3.0, 0.8, 0.58, 0, 0.25), (3.6, 0.82, 0.6, 0, 0.55), (3.95, 0.55, 0.45, 0, 0.75)], 14), "Coat", "CHAR")
    r.put("Torso", box(1.55, 0.12, 0.18), "Strap", "LEATHER", (0, 0.6, 3.35), (0, 35, 0))
    r.put("Torso", box(1.55, 0.12, 0.18), "Strap", "LEATHER", (0, 0.6, 3.35), (0, -35, 0))
    r.put("Torso", torus(0.1, 0.04, 8, 4), "Buckle", "BRONZE", (0, 0.68, 3.35), (90, 0, 0))
    # head: deep hood, only two soul-lights inside
    hd = V((0, 1.25, 4.05))
    r.put("Head", sphere(0.55, 0.6, 0.6), "Hood", "CLOTHASH", hd + V((0, -0.05, 0.08)))
    r.put("Head", sphere(0.36, 0.2, 0.42), "Shadow", "CHAR", hd + V((0, 0.48, 0.0)))
    for x in (-0.13, 0.13):
        r.put("Head", sphere(0.07, 0.04, 0.05, 8, 4), "Eye", "SOUL", hd + V((x, 0.66, 0.05)))
    r.put("Head", cone(0.5, 0.7, 10), "HoodTip", "CLOTHASH", hd + V((0, -0.35, 0.45)), (-60, 0, 0))
    # the coffin: a six-sided box strapped to the back, lid hinged on its left edge
    prof = [(-0.75, 0), (-0.95, 1.4), (-0.6, 3.8), (0.6, 3.8), (0.95, 1.4), (0.75, 0)]
    def coffin_shape(depth):
        import bmesh
        bm = bmesh.new()
        f = [bm.verts.new((x, y, 0)) for x, y in prof]
        b = [bm.verts.new((x, y, depth)) for x, y in prof]
        bm.faces.new(f[::-1]); bm.faces.new(b)
        for i in range(6):
            bm.faces.new((f[i], f[(i + 1) % 6], b[(i + 1) % 6], b[i]))
        return bm
    # coffin stands on end against the back: local y -> world z, depth -> world -y
    base = V((0, -0.75, 1.3))
    r.put("Coffin", coffin_shape(0.8), "Box", "WOODDARK", base, (90, 0, 0))
    r.put("Lid", coffin_shape(0.14), "Lid", "WOOD", base + V((0, -0.8, 0)), (90, 0, 0))
    r.put("Lid", box(0.12, 0.06, 1.6), "Cross", "BRONZE", base + V((0, -1.72, 2.4)))
    r.put("Lid", box(0.8, 0.06, 0.12), "Cross", "BRONZE", base + V((0, -1.72, 2.75)))
    r.put("Coffin", box(0.55, 0.1, 2.4), "Inside", "SOUL", base + V((0, -1.5, 1.9)))
    for z in (2.0, 3.8):
        r.put("Coffin", box(2.1, 1.1, 0.14), "Band", "ASHIRON", base + V((0, -0.4, z - 1.3)))
    # arms: lantern in the right hand, gnarled left hand
    for s, n in ((-1, "L"), (1, "R")):
        sh, el = V(r.joints["Arm" + n][1]), V(r.joints["Fore" + n][1])
        wr = el + V((0, 0.35, -0.9))
        r.seg("Arm" + n, sh, el, 0.26, 0.22, "CHAR", "Sleeve")
        r.seg("Fore" + n, el, wr, 0.22, 0.17, "CHAR", "Sleeve")
        r.put("Fore" + n, torus(0.2, 0.06, 10, 4), "Cuff", "CLOTHASH", wr, (0, 0, 0))
        r.put("Fore" + n, sphere(0.2, 0.17, 0.24), "Hand", "FLESHDARK", wr + V((0, 0.05, -0.2)))
    lw = V(r.joints["ForeR"][1]) + V((0, 0.42, -1.35))
    r.put("ForeR", box(0.04, 0.04, 0.4), "Bail", "ASHIRON", lw + V((0, 0, 0.0)))
    r.put("ForeR", cyl(0.3, 0.12, 8), "LanternTop", "ASHIRON", lw + V((0, 0, -0.25)))
    r.put("ForeR", cyl(0.22, 0.6, 8), "LanternGlass", "SOUL", lw + V((0, 0, -0.6)))
    for a in range(4):
        r.put("ForeR", box(0.05, 0.05, 0.62), "LanternBar", "ASHIRON", lw + V((0.27 * math.cos(a * math.pi / 2), 0.27 * math.sin(a * math.pi / 2), -0.6)))
    r.put("ForeR", cyl(0.32, 0.1, 8), "LanternBase", "ASHIRON", lw + V((0, 0, -0.95)))
    for s, n in ((-1, "L"), (1, "R")):
        hp, kn = V(r.joints["Leg" + n][1]), V(r.joints["Shin" + n][1])
        r.seg("Leg" + n, hp, kn, 0.28, 0.23, "LEATHERDARK", "Thigh")
        r.seg("Shin" + n, kn, V((kn.x, 0.05, 0.3)), 0.22, 0.2, "LEATHERDARK", "Shin")
        r.put("Shin" + n, box(0.5, 0.85, 0.32, 0.08), "Boot", "LEATHER", (kn.x, 0.2, 0.16))
    r.anim("Idle", 2.6, [
        (0.0, {"Torso": (0, 0, 0), "Head": (0, 0, -6), "ForeR": (-6, 0, 0)}),
        (1.3, {"Torso": (4, 0, 0, 0, 0, -0.06), "Head": (-6, 0, 6), "ForeR": (-14, 0, 0), "Lid": (0, 0, -6)}),
        (2.6, {"Torso": (0, 0, 0), "Head": (0, 0, -6), "ForeR": (-6, 0, 0)}),
    ], priority=0)
    r.anim("Walk", 1.5, walk_keys(1.5, 22, 34, 10, bob=0.1, sway=5,
        extra=lambda i, s, l: {"Coffin": (2 * s, 0, 3 * s), "ForeR": (-20 + 10 * s, 0, 0), "Torso": (4, 0, -4 * s)}))
    r.anim("Attack", 1.0, [
        (0.0, {}),
        (0.3, {"Torso": (-6, 0, 25), "ArmR": (40, 0, 70), "ForeR": (-30, 0, 0)}),
        (0.45, {"Torso": (14, 0, -25), "ArmR": (70, 0, -30), "ForeR": (-10, 0, 0)}),
        (0.65, {"Torso": (10, 0, -20), "ArmR": (55, 0, -25), "ForeR": (-15, 0, 0)}),
        (1.0, {}),
    ], loop=False, priority=2)
    # summon: hunch, swing the coffin round, lid flies open at 0.8
    r.anim("Summon", 1.8, [
        (0.0, {}),
        (0.5, {"Torso": (35, 0, 0, 0, 0, -0.3), "Root": (0, 0, 0, 0, 0, -0.25), "LegR": (30, 0, 0), "ShinR": (-50, 0, 0), "LegL": (20, 0, 0), "ShinL": (-40, 0, 0), "ArmL": (60, 0, 20), "ArmR": (30, 0, 0)}),
        (0.8, {"Torso": (45, 0, 0, 0, 0, -0.35), "Root": (0, 0, 0, 0, 0, -0.3), "LegR": (35, 0, 0), "ShinR": (-55, 0, 0), "LegL": (25, 0, 0), "ShinL": (-45, 0, 0), "Lid": (0, 0, -110), "Coffin": (-10, 0, 0), "ArmL": (40, 0, 40), "Head": (-30, 0, 0)}),
        (1.3, {"Torso": (40, 0, 0, 0, 0, -0.3), "Root": (0, 0, 0, 0, 0, -0.28), "LegR": (32, 0, 0), "ShinR": (-52, 0, 0), "LegL": (22, 0, 0), "ShinL": (-42, 0, 0), "Lid": (0, 0, -100), "Coffin": (-8, 0, 0), "ArmL": (40, 0, 40), "Head": (-24, 0, 0)}),
        (1.8, {}),
    ], loop=False, priority=2)
    return dict(hrp=(2.2, 2.0, 1.6), hip=2.2, walkSpeed=8)

# ------------------------------------------------------------------ 4. Bone Crawler (spawned)
def crawler(r):
    r.joint("Root", None, (0, 0, 0.95))
    r.joint("Head", "Root", (0, 0.2, 1.0))
    r.joint("Jaw", "Head", (0, 0.35, 0.8))
    legs = []
    for s, side in ((-1, "L"), (1, "R")):
        for i, y in enumerate((0.35, 0.0, -0.35)):
            n = f"{side}{i + 1}"
            hip = V((s * 0.38, y, 0.85))
            kn = V((s * 1.05, y * 1.5 + 0.05, 1.35))
            tip = V((s * 1.45, y * 1.9 + 0.1, 0.0))
            r.joint(n, "Root", hip)
            r.joint(n + "b", n, kn)
            legs.append((n, hip, kn, tip))
    r.skull("Head", (0, 0.15, 1.05), 1.15, "BONE", "SOUL")
    r.put("Root", sphere(0.42, 0.5, 0.3), "Spine", "BONEDARK", (0, -0.35, 0.95))
    for i in range(4):
        r.put("Root", cone(0.08, 0.3, 4), "Spike", "BONEDARK", (0, -0.25 - i * 0.17, 1.15 + 0.08 * (i % 2)), (-30, 0, 0))
    r.put("Jaw", box(0.55, 0.3, 0.12, 0.03), "Mandible", "BONEDARK", (0, 0.55, 0.62))
    for x in (-0.22, 0.22):
        r.put("Jaw", cone(0.06, 0.32, 4), "Fang", "BONE", (x, 0.68, 0.62), (180, 0, 0))
    for n, hip, kn, tip in legs:
        r.seg(n, hip, kn, 0.07, 0.06, "BONE", "Leg", 6)
        r.ball(n, kn, 0.09, "BONEDARK", "Knee")
        r.seg(n + "b", kn, tip, 0.06, 0.02, "BONE", "Shin", 6)
    def stride(ph):
        k = {}
        for idx, (n, hip, kn, tip) in enumerate(legs):
            grp = (idx % 2 == 0) == (idx < 3)   # tripod gait
            s = math.cos((ph + (0.5 if grp else 0)) * 2 * math.pi)
            side = -1 if n[0] == "L" else 1
            k[n] = (0, 0, side * -22 * s)
            k[n + "b"] = (0, side * 18 * max(0, s), 0)
        k["Root"] = (0, 0, 0, 0, 0, 0.05 * math.cos(ph * 4 * math.pi))
        return k
    r.anim("Idle", 1.2, [(0.0, {"Jaw": (0, 0, 0)}), (0.6, {"Jaw": (18, 0, 0), "Head": (-6, 0, 0), "L1": (0, 0, 10), "R1": (0, 0, -10)}), (1.2, {"Jaw": (0, 0, 0)})], priority=0)
    r.anim("Walk", 0.4, [(t * 0.4, stride(t)) for t in (0, 0.25, 0.5, 0.75, 1.0)])
    r.anim("Attack", 0.7, [
        (0.0, {}),
        (0.18, {"Root": (-28, 0, 0, 0, -0.2, 0.25), "L1": (0, -40, 30), "R1": (0, 40, -30), "Jaw": (30, 0, 0)}),
        (0.3, {"Root": (12, 0, 0, 0, 0.5, -0.05), "L1": (0, 0, -10), "R1": (0, 0, 10), "Jaw": (-5, 0, 0)}),
        (0.7, {}),
    ], loop=False, priority=2)
    return dict(hrp=(1.6, 1.0, 1.6), hip=0.45, walkSpeed=18)

# ------------------------------------------------------------------ 5. Ossuary Brute (tank)
def brute(r):
    biped(r, hip=3.3, legx=0.85, knee=1.7, shoulder=6.0, shx=1.9, elbow=4.4, neck=6.2, lean=0.5, spine=3.7)
    # massive barrel of fused bone with skulls pushing through, a soulfire core in the ribs
    r.put("Root", loft([(2.8, 1.15, 0.85), (3.4, 1.25, 0.9), (3.9, 1.2, 0.85)], 14), "Hips", "BONEDARK")
    r.put("Torso", loft([(3.6, 1.2, 0.85, 0, 0.0), (4.4, 1.55, 1.05, 0, 0.15), (5.3, 1.75, 1.15, 0, 0.35), (6.0, 1.55, 1.05, 0, 0.45), (6.4, 0.9, 0.7, 0, 0.5)], 16), "Body", "BONEDARK")
    r.put("Torso", sphere(0.6, 0.35, 0.7), "Core", "SOUL", (0, 1.25, 4.9))
    for i in range(4):
        r.put("Torso", torus(1, 0.1, 14, 5, arc=0.42), "Rib", "BONE", (0, 0.95, 4.3 + i * 0.4), (0, 0, 14), (0.85, 0.45, 1))
    for x, z, s in ((-0.9, 5.6, 0.6), (0.95, 5.4, 0.55), (-1.1, 4.3, 0.5), (1.15, 4.0, 0.5), (0.2, 3.9, 0.45)):
        r.skull("Torso", (x, 1.15 + 0.1 * (z > 5), z), s, "BONE", "SOUL")
    for i in range(6):
        r.put("Torso", cone(0.16, 0.6, 5), "Spine", "BONE", (0, -0.85 + i * 0.05, 4.0 + i * 0.4), (-120, 0, 0))
    # gravestone pauldrons
    for s, n in ((-1, "L"), (1, "R")):
        sh = V(r.joints["Arm" + n][1])
        r.put("Arm" + n, box(1.5, 1.6, 0.35, 0.08), "Pauldron", "STONE", sh + V((s * 0.15, 0, 0.55)), (0, s * 18, 0))
        r.put("Arm" + n, box(1.3, 0.3, 1.0, 0.08), "Slab", "STONEDARK", sh + V((s * 0.75, 0, 0.0)), (0, s * 8, 90))
        r.put("Arm" + n, sphere(0.45, 0.3, 0.2), "Moss", "MOSS" if "MOSS" in G["PAL"] else "CLOTHGREEN", sh + V((s * 0.3, 0.5, 0.7)))
    # small sunken head with horns of bone
    h = V((0, 1.05, 6.45))
    r.skull("Head", h, 1.0, "BONE", "SOUL")
    for s in (-1, 1):
        r.put("Head", cone(0.15, 0.8, 6), "Horn", "BONEDARK", h + V((s * 0.4, -0.05, 0.35)), (-20, s * 40, 0))
    # huge arms: bone club fist on the left, tombstone club on the right
    for s, n in ((-1, "L"), (1, "R")):
        sh, el = V(r.joints["Arm" + n][1]), V(r.joints["Fore" + n][1])
        wr = el + V((s * 0.1, 0.35, -1.6))
        r.seg("Arm" + n, sh, el, 0.58, 0.48, "BONEDARK", "Upper", 10)
        r.ball("Arm" + n, el, 0.5, "BONE", "Elbow")
        r.seg("Fore" + n, el, wr, 0.5, 0.56, "BONEDARK", "Fore", 10)
        r.put("Fore" + n, sphere(0.6, 0.55, 0.55), "Fist", "BONE", wr + V((0, 0.05, -0.25)))
        for k in range(3):
            r.put("Fore" + n, torus(0.5, 0.07, 12, 4), "Binding", "ASHIRON", el + (wr - el) * (0.3 + k * 0.2), (0, 0, 0))
    wr = V(r.joints["ForeR"][1]) + V((0.1, 0.35, -1.6))
    r.put("ForeR", box(0.3, 0.3, 1.1), "Haft", "ASHIRON", wr + V((0, 0.6, -0.1)), (90, 0, 0))
    r.put("ForeR", box(2.0, 0.6, 2.6, 0.12), "Tombstone", "STONE", wr + V((0, 1.9, -0.2)), (90, 0, 0))
    r.put("ForeR", cyl(1.0, 0.6, 16), "TombTop", "STONE", wr + V((0, 3.2, -0.2)), (0, 90, 0))
    r.put("ForeR", box(0.2, 0.1, 1.2), "Cross", "STONEDARK", wr + V((0, 2.4, 0.13)), (90, 0, 0))
    r.put("ForeR", box(0.7, 0.1, 0.2), "Cross", "STONEDARK", wr + V((0, 2.7, 0.13)), (90, 0, 0))
    for s, n in ((-1, "L"), (1, "R")):
        hp, kn = V(r.joints["Leg" + n][1]), V(r.joints["Shin" + n][1])
        r.seg("Leg" + n, hp, kn, 0.6, 0.48, "BONEDARK", "Thigh", 10)
        r.seg("Shin" + n, kn, V((kn.x, 0.1, 0.45)), 0.5, 0.42, "BONEDARK", "Shin", 10)
        r.ball("Shin" + n, kn, 0.45, "BONE", "Knee")
        r.put("Shin" + n, box(1.0, 1.4, 0.5, 0.15), "Foot", "BONE", (kn.x, 0.35, 0.25))
    r.anim("Idle", 3.0, [
        (0.0, {"Torso": (0, 0, 0), "ArmR": (8, 0, 6), "ArmL": (6, 0, -8), "Head": (0, 0, 0)}),
        (1.5, {"Torso": (4, 0, 0, 0, 0, 0.1), "ArmR": (10, 0, 10), "ArmL": (4, 0, -12), "Head": (6, 0, 0), "Root": (0, 0, 0, 0, 0, -0.06)}),
        (3.0, {"Torso": (0, 0, 0), "ArmR": (8, 0, 6), "ArmL": (6, 0, -8), "Head": (0, 0, 0)}),
    ], priority=0)
    r.anim("Walk", 1.6, walk_keys(1.6, 22, 30, 10, bob=0.25, sway=6,
        extra=lambda i, s, l: {"ArmR": (14 - 8 * s, 0, 10), "ArmL": (10 + 8 * s, 0, -12), "Torso": (6, 0, -8 * s)}))
    # tombstone raised overhead (0..0.7), crashes down on Windup (0.9)
    r.anim("Attack", 1.8, [
        (0.0, {}),
        (0.7, {"Torso": (-18, 0, -10), "ArmR": (175, 0, -20), "ForeR": (-60, 0, 0), "ArmL": (40, 0, -30), "Head": (-12, 0, 0), "Root": (0, 0, 0, 0, -0.2, 0)}),
        (0.9, {"Torso": (30, 0, 6, 0, 0.3, -0.35), "ArmR": (55, 0, -6), "ForeR": (-5, 0, 0), "ArmL": (20, 0, -20), "Head": (10, 0, 0), "Root": (0, 0, 0, 0, 0.2, -0.3), "LegR": (30, 0, 0), "ShinR": (-40, 0, 0)}),
        (1.3, {"Torso": (26, 0, 4, 0, 0.25, -0.3), "ArmR": (48, 0, -6), "ForeR": (-8, 0, 0), "Root": (0, 0, 0, 0, 0.2, -0.28), "LegR": (28, 0, 0), "ShinR": (-36, 0, 0)}),
        (1.8, {}),
    ], loop=False, priority=2)
    return dict(hrp=(3.6, 3.0, 2.2), hip=3.0, walkSpeed=8)

# ------------------------------------------------------------------ 6. Crypt Stalker (fast)
def stalker(r):
    r.joint("Root", None, (0, -1.1, 2.3))
    r.joint("Chest", "Root", (0, 0.5, 2.45))
    r.joint("Head", "Chest", (0, 1.65, 2.75))
    r.joint("Jaw", "Head", (0, 2.0, 2.55))
    r.joint("Tail", "Root", (0, -1.75, 2.45))
    for s, n in ((-1, "L"), (1, "R")):
        r.joint("F" + n, "Chest", (s * 0.5, 1.05, 2.25))
        r.joint("F" + n + "b", "F" + n, (s * 0.58, 1.25, 1.15))
        r.joint("H" + n, "Root", (s * 0.5, -1.35, 2.2))
        r.joint("H" + n + "b", "H" + n, (s * 0.6, -0.75, 1.25))
    # gaunt, arched body with vertebra spikes
    r.put("Root", loft([(0, 0.55, 0.5), (0.9, 0.5, 0.48), (1.6, 0.42, 0.42)], 12), "Haunch", "HIDE", (0, -1.75, 2.35), (-90, 0, 0))
    r.put("Chest", loft([(0, 0.45, 0.5), (0.8, 0.62, 0.62), (1.4, 0.5, 0.55), (1.65, 0.3, 0.32)], 12), "Chest", "HIDE", (0, 0.0, 2.5), (-84, 0, 0))
    for i in range(4):
        r.put("Chest", torus(1, 0.05, 12, 4, arc=0.45), "Rib", "BONE", (0, 0.5 + i * 0.22, 2.35), (90, 0, 90), (0.62, 0.55, 1))
    for i in range(8):
        j = "Root" if i < 4 else "Chest"
        y = -2.4 + i * 0.45
        r.put(j, cone(0.1, 0.45 + 0.1 * (i % 2), 4), "Spike", "BONE", (0, y + 0.6, 2.88 - abs(i - 5) * 0.04), (-25, 0, 0))
    # long skull-like head, exposed teeth, green eyes
    h = V((0, 2.15, 2.9))
    r.put("Head", loft([(0, 0.34, 0.36), (0.45, 0.3, 0.3), (0.9, 0.16, 0.16)], 10), "Snout", "HIDEDARK", h + V((0, -0.3, 0.0)), (-90, 0, 0))
    r.put("Head", sphere(0.38, 0.42, 0.36), "Skull", "HIDE", h + V((0, -0.35, 0.1)))
    r.put("Head", box(0.5, 0.7, 0.12, 0.04), "Brow", "BONE", h + V((0, 0.0, 0.28)), (-10, 0, 0))
    for x in (-0.2, 0.2):
        r.put("Head", sphere(0.09, 0.06, 0.06, 8, 4), "Eye", "SOUL", h + V((x, -0.05, 0.22)))
        r.put("Head", cone(0.1, 0.35, 4), "Ear", "HIDEDARK", h + V((x * 1.6, -0.55, 0.35)), (-50, x * 60, 0))
    for i in range(4):
        r.put("Head", cone(0.04, 0.16, 3), "Tooth", "BONE", h + V((-0.15 + i * 0.1, 0.35 - abs(i - 1.5) * 0.08, -0.15)), (180, 0, 0))
    r.put("Jaw", loft([(0, 0.25, 0.14), (0.75, 0.12, 0.08)], 8), "Jaw", "HIDEDARK", (0, 1.95, 2.55), (-100, 0, 0))
    for i in range(3):
        r.put("Jaw", cone(0.04, 0.14, 3), "Fang", "BONE", (-0.1 + i * 0.1, 2.35, 2.55))
    # whip of a tail made of vertebrae
    for i in range(6):
        r.put("Tail", sphere(0.15 - i * 0.015, 0.14, 0.13, 8, 5), "Tail", "BONEDARK", (0, -1.8 - i * 0.28, 2.42 - i * 0.12))
    for s, n in ((-1, "L"), (1, "R")):
        for leg, foot, rb in (("F", 0.3, 0.16), ("H", -0.4, 0.2)):
            j, jb = leg + n, leg + n + "b"
            top, kn = V(r.joints[j][1]), V(r.joints[jb][1])
            paw = V((kn.x, kn.y + foot, 0.2))
            r.seg(j, top, kn, rb, rb * 0.7, "HIDE", "Upper", 8)
            r.seg(jb, kn, paw, rb * 0.65, rb * 0.5, "HIDEDARK", "Lower", 8)
            r.put(jb, box(0.35, 0.45, 0.16, 0.05), "Paw", "HIDEDARK", paw + V((0, 0.1, -0.1)))
            for c in (-0.1, 0.0, 0.1):
                r.put(jb, cone(0.04, 0.25, 3), "Claw", "CLAW", paw + V((c, 0.35, -0.14)), (-90, 0, 0))
    def gallop(ph):
        a = math.sin(ph * 2 * math.pi)
        b = math.sin(ph * 2 * math.pi + 0.6)
        return {
            "FL": (40 * a, 0, 0), "FR": (40 * b, 0, 0), "FLb": (-30 * max(0, -a), 0, 0), "FRb": (-30 * max(0, -b), 0, 0),
            "HL": (-40 * a, 0, 0), "HR": (-40 * b, 0, 0), "HLb": (35 * max(0, a), 0, 0), "HRb": (35 * max(0, b), 0, 0),
            "Root": (8 * a, 0, 0, 0, 0, 0.18 * abs(math.cos(ph * 2 * math.pi))), "Chest": (-10 * a, 0, 0),
            "Head": (6 * a, 0, 0), "Tail": (20 * a, 0, 15 * math.cos(ph * 2 * math.pi)),
        }
    r.anim("Idle", 1.6, [
        (0.0, {"Head": (-8, 0, -12), "Tail": (0, 0, 20), "Jaw": (0, 0, 0)}),
        (0.8, {"Head": (-4, 0, 12), "Tail": (0, 0, -20), "Jaw": (12, 0, 0), "Chest": (0, 0, 0, 0, 0, -0.05)}),
        (1.6, {"Head": (-8, 0, -12), "Tail": (0, 0, 20), "Jaw": (0, 0, 0)}),
    ], priority=0)
    r.anim("Walk", 0.5, [(t * 0.5, gallop(t)) for t in (0, 0.25, 0.5, 0.75, 1.0)])
    r.anim("Attack", 0.8, [
        (0.0, {}),
        (0.15, {"Root": (-12, 0, 0, 0, -0.4, -0.3), "Chest": (10, 0, 0), "HL": (30, 0, 0), "HR": (30, 0, 0), "HLb": (-30, 0, 0), "HRb": (-30, 0, 0), "Head": (10, 0, 0), "Jaw": (35, 0, 0)}),
        (0.3, {"Root": (10, 0, 0, 0, 0.9, 0.25), "FL": (70, 0, 0), "FR": (70, 0, 0), "HL": (-40, 0, 0), "HR": (-40, 0, 0), "Head": (-10, 0, 0), "Jaw": (0, 0, 0)}),
        (0.5, {"Root": (0, 0, 0, 0, 0.5, 0), "FL": (20, 0, 0), "FR": (20, 0, 0)}),
        (0.8, {}),
    ], loop=False, priority=2)
    return dict(hrp=(1.6, 1.4, 3.6), hip=1.5, walkSpeed=22)

# ------------------------------------------------------------------ 7. Ash Cantor (commander)
def cantor(r):
    r.joint("Root", None, (0, 0, 2.5))
    r.joint("Torso", "Root", (0, 0, 2.85))
    r.joint("Head", "Torso", (0, 0.05, 4.75))
    for s, n in ((-1, "L"), (1, "R")):
        r.joint("Arm" + n, "Torso", (s * 0.9, 0, 4.4))
        r.joint("Fore" + n, "Arm" + n, (s * 1.0, 0.15, 3.4))
    r.joint("Censer", "ForeR", (1.05, 0.5, 2.4))
    # floor-length robe (it glides), gold-trimmed, red stole
    r.put("Root", loft([(0.15, 1.15, 1.0), (0.9, 0.95, 0.82), (1.9, 0.72, 0.6), (2.95, 0.6, 0.45)], 16, cap0=True), "Robe", "CHAR")
    r.put("Root", torus(1, 0.07, 22, 5), "Hem", "GOLD", (0, 0, 0.18), (0, 0, 0), (1.15, 1.0, 1))
    for x in (-0.28, 0.28):
        r.put("Root", box(0.3, 0.06, 2.4), "Stole", "CLOTHRED", (x, 0.62 - 0.0, 1.5), (-10, 0, 0))
        r.put("Root", box(0.3, 0.07, 0.3), "Sigil", "GOLD", (x, 0.66, 0.7), (-10, 0, 0))
    r.put("Torso", loft([(2.85, 0.6, 0.45), (3.6, 0.78, 0.52), (4.3, 0.85, 0.55), (4.6, 0.45, 0.38)], 14), "Chest", "CHAR")
    r.put("Torso", loft([(4.65, 1.05, 0.7), (4.2, 1.15, 0.75), (3.6, 0.9, 0.62)], 16, cap0=False, cap1=False), "Mantle", "CLOTHRED")
    r.put("Torso", torus(1, 0.06, 18, 5), "Trim", "GOLD", (0, 0, 3.62), (0, 0, 0), (0.92, 0.64, 1))
    r.put("Torso", torus(0.9, 0.12, 18, 5), "Halo", "SOUL", (0, -0.55, 5.1), (90, 0, 0))
    for a in range(8):
        ang = a * math.pi / 4
        r.put("Torso", cone(0.08, 0.35, 4), "HaloSpike", "BONE", (0.9 * math.cos(ang), -0.56, 5.1 + 0.9 * math.sin(ang)), (90 + 0, math.degrees(ang) - 90, 0)).rotation_euler = Euler((0, -ang + math.pi / 2, 0))
    # skull under a tall bone mitre
    r.skull("Head", (0, 0.1, 5.1), 0.95, "BONE", "SOUL")
    r.put("Head", loft([(5.35, 0.42, 0.36), (5.9, 0.38, 0.3), (6.5, 0.12, 0.14)], 10), "Mitre", "BONE", (0, -0.02, 0))
    r.put("Head", box(0.12, 0.08, 1.0), "MitreBand", "GOLD", (0, 0.33, 5.85))
    for s in (-1, 1):
        r.put("Head", cone(0.08, 0.5, 4), "Crown", "BONEDARK", (s * 0.32, 0.05, 5.5), (0, s * 25, 0))
    for s, n in ((-1, "L"), (1, "R")):
        sh, el = V(r.joints["Arm" + n][1]), V(r.joints["Fore" + n][1])
        wr = el + V((0, 0.25, -0.95))
        r.seg("Arm" + n, sh, el, 0.28, 0.32, "CHAR", "Sleeve", 10)
        r.seg("Fore" + n, el, wr, 0.32, 0.42, "CHAR", "Sleeve", 10)
        r.put("Fore" + n, torus(0.4, 0.05, 12, 4), "Cuff", "GOLD", wr, (-14, 0, 0))
        r.put("Fore" + n, box(0.22, 0.22, 0.3, 0.04), "Hand", "BONE", wr + V((0, 0.05, -0.2)))
    # left hand grips a war standard of bone and green cloth
    hl = V(r.joints["ForeL"][1]) + V((0, 0.3, -1.15))
    r.put("ForeL", cyl(0.08, 6.2, 8), "Pole", "BONEDARK", hl + V((0, 0, 1.6)))
    r.put("ForeL", box(1.6, 0.08, 0.12), "Crossbar", "ASHIRON", hl + V((0, 0, 4.4)))
    r.skull("ForeL", hl + V((0, 0.05, 4.85)), 0.6, "BONE", "SOUL")
    for i in range(3):
        r.put("ForeL", box(0.5, 0.05, 2.0 - (i % 2) * 0.5), "Banner", "CLOTHGREEN", hl + V((-0.5 + i * 0.5, 0.05, 3.4 - (i % 2) * 0.25)))
    r.put("ForeL", box(0.6, 0.07, 0.6), "BannerSigil", "SOUL", hl + V((0, 0.1, 3.7)), (0, 45, 0))
    # censer on a chain from the right hand
    c = V(r.joints["Censer"][1])
    for i in range(4):
        r.put("Censer", torus(0.08, 0.025, 8, 4), "Chain", "ASHIRON", c + V((0, 0, -0.15 - i * 0.18)), (0, 90 * (i % 2), 0))
    r.put("Censer", sphere(0.3, 0.3, 0.26), "Censer", "BRONZE", c + V((0, 0, -1.05)))
    r.put("Censer", cone(0.2, 0.3, 8), "Lid", "BRONZE", c + V((0, 0, -0.85)))
    r.put("Censer", sphere(0.18, 0.18, 0.12), "Ember", "SOUL", c + V((0, 0, -1.0)))
    r.anim("Idle", 2.4, [
        (0.0, {"Root": (0, 0, 0, 0, 0, 0.0), "Censer": (20, 0, 0), "ArmL": (10, 0, -4), "Head": (0, 0, 6)}),
        (1.2, {"Root": (0, 0, 0, 0, 0, 0.15), "Censer": (-20, 0, 0), "ArmL": (12, 0, -4), "Head": (4, 0, -6)}),
        (2.4, {"Root": (0, 0, 0, 0, 0, 0.0), "Censer": (20, 0, 0), "ArmL": (10, 0, -4), "Head": (0, 0, 6)}),
    ], priority=0)
    r.anim("Walk", 1.2, [
        (0.0, {"Root": (6, 0, 0, 0, 0, 0.1), "Censer": (30, 0, 0), "ArmL": (12, 0, -4)}),
        (0.6, {"Root": (6, 0, 0, 0, 0, 0.2), "Censer": (-10, 0, 0), "ArmL": (14, 0, -4)}),
        (1.2, {"Root": (6, 0, 0, 0, 0, 0.1), "Censer": (30, 0, 0), "ArmL": (12, 0, -4)}),
    ])
    r.anim("Attack", 1.0, [
        (0.0, {}),
        (0.3, {"Torso": (0, 0, 30), "ArmR": (30, 0, 80), "ForeR": (-40, 0, 0), "Censer": (0, 0, 60)}),
        (0.45, {"Torso": (8, 0, -30), "ArmR": (80, 0, -30), "ForeR": (-5, 0, 0), "Censer": (100, 0, -20)}),
        (0.7, {"Torso": (6, 0, -20), "ArmR": (60, 0, -20), "Censer": (40, 0, 0)}),
        (1.0, {}),
    ], loop=False, priority=2)
    # rallying cry: lift the standard high and whirl the censer
    r.anim("Buff", 1.6, [
        (0.0, {}),
        (0.4, {"ArmL": (150, 0, -10), "ForeL": (-10, 0, 0), "Torso": (-12, 0, 0), "Head": (-20, 0, 0), "ArmR": (90, 0, 40), "Censer": (0, 0, 0)}),
        (0.7, {"ArmL": (160, 0, -10), "ForeL": (-5, 0, 0), "Torso": (-16, 0, 0, 0, 0, 0.3), "Root": (0, 0, 0, 0, 0, 0.35), "Head": (-28, 0, 0), "ArmR": (100, 0, 30), "Censer": (80, 0, 0)}),
        (1.0, {"ArmL": (160, 0, -10), "ForeL": (-5, 0, 0), "Torso": (-16, 0, 0, 0, 0, 0.3), "Root": (0, 0, 0, 0, 0, 0.35), "Head": (-28, 0, 0), "ArmR": (100, 0, 30), "Censer": (-80, 0, 0)}),
        (1.6, {}),
    ], loop=False, priority=2)
    return dict(hrp=(2.0, 2.0, 1.4), hip=2.2, walkSpeed=9)

ENEMIES = [("GraveShambler", shambler), ("SoulfireArcher", archer), ("CoffinBearer", bearer), ("BoneCrawler", crawler),
           ("OssuaryBrute", brute), ("CryptStalker", stalker), ("AshCantor", cantor)]

# ------------------------------------------------------------------ build + keyframes
RIGS = {}

def build():
    sc = bpy.data.scenes.get(SCENE) or bpy.data.scenes.new(SCENE)
    for o in list(sc.objects):
        bpy.data.objects.remove(o, do_unlink=True)
    for a in list(bpy.data.actions):
        if a.name.startswith("CE_"):
            bpy.data.actions.remove(a)
    G["SC"] = sc
    G["emit"].__globals__["SC"] = sc
    G["COUNT"].clear()
    RIGS.clear()
    for i, (name, fn) in enumerate(ENEMIES):
        r = Rig(name, i * 9.0)
        r.info = fn(r)
        RIGS[name] = r
    key_timeline(sc)
    print("enemies:", len(RIGS), "meshes:", len([o for o in sc.objects if o.type == "MESH"]))
    return sc

FLIP_PITCH = {"Root", "Torso", "Head", "Chest", "Jaw"}

def smooth(a, b, f):
    f = 0.5 - 0.5 * math.cos(math.pi * f)
    return [x + (y - x) * f for x, y in zip(a, b)]

def pose_at(r, anim, t):
    """{joint: [rx, ry, rz, dx, dy, dz]} at time t (eased between keys; missing joints rest)."""
    name, length, loop, prio, keys = anim
    # authored convention: +pitch = forward. Upright joints (and jaws) tip forward with -X in Blender.
    keys = [(kt, {j: (( -v[0],) + tuple(v[1:]) if j in FLIP_PITCH else v) for j, v in k.items()}) for kt, k in keys]
    joints = r.joints.keys()
    full = []
    for kt, k in keys:
        full.append((kt, {j: list(k.get(j, (0, 0, 0))) + [0, 0, 0][len(k.get(j, (0, 0, 0))) - 3:] for j in joints}))
    t = max(0.0, min(t, length))
    for (t0, k0), (t1, k1) in zip(full, full[1:]):
        if t0 <= t <= t1:
            f = 0 if t1 == t0 else (t - t0) / (t1 - t0)
            return {j: smooth(k0[j], k1[j], f) for j in joints}
    return full[-1][1]

def key_timeline(sc):
    """Key every animation on the timeline one after another, with a marker per animation."""
    sc.render.fps = FPS
    sc.timeline_markers.clear()
    frame = 1
    longest = {}
    order = ["Idle", "Walk", "Attack", "Summon", "Buff"]
    for an in order:
        span = max((a[1] for r in RIGS.values() for a in r.anims if a[0] == an), default=0)
        if span == 0:
            continue
        sc.timeline_markers.new(an, frame=frame)
        for r in RIGS.values():
            anim = next((a for a in r.anims if a[0] == an), None)
            steps = [k[0] for k in anim[4]] if anim else [0, span]
            for kt in steps:
                p = pose_at(r, anim, kt) if anim else {j: [0] * 6 for j in r.joints}
                f = frame + round(kt * FPS)
                for j, v in p.items():
                    o = r.objs[j]
                    o.rotation_euler = [math.radians(a) for a in v[:3]]
                    base = r.joints[j][1] - (r.joints[r.joints[j][0]][1] if r.joints[j][0] else V((0, 0, 0)))
                    o.location = base + V(v[3:6])
                    o.keyframe_insert("rotation_euler", frame=f)
                    o.keyframe_insert("location", frame=f)
        frame += round(span * FPS) + 15
    sc.frame_start, sc.frame_end = 1, frame
    for r in RIGS.values():
        for j, o in r.objs.items():
            if o.animation_data and o.animation_data.action:
                o.animation_data.action.name = f"CE_{r.name}~{j}"
    sc.frame_set(1)

def rest(sc):
    for r in RIGS.values():
        for j, o in r.objs.items():
            if o.animation_data:
                o.animation_data.action = None
            o.rotation_euler = (0, 0, 0)
            par = r.joints[j][0]
            o.location = r.joints[j][1] - (r.joints[par][1] if par else V((-r.x, 0, 0)) * 0) if par else r.joints[j][1]

def show(name, anim, t):
    """Preview helper: pose one enemy at time t of an animation (drops its keyframes)."""
    r = RIGS[name]
    a = next(a for a in r.anims if a[0] == anim)
    for j, v in pose_at(r, a, t).items():
        o = r.objs[j]
        if o.animation_data:
            o.animation_data.action = None
        o.rotation_euler = [math.radians(x) for x in v[:3]]
        par = r.joints[j][0]
        o.location = r.joints[j][1] - (r.joints[par][1] if par else V((0, 0, 0))) + V(v[3:6])

# ------------------------------------------------------------------ export
P = Matrix(((1, 0, 0), (0, 0, 1), (0, -1, 0)))   # blender enemy space -> Roblox character space

def to_rbx_vec(v):
    return P @ V(v)

def cf_xml(rot, loc):
    m = P @ Euler([math.radians(a) for a in rot]).to_matrix() @ P.transposed()
    t = P @ V(loc)
    vals = [t.x, t.y, t.z] + [m[i][j] for i in range(3) for j in range(3)]
    tags = ["X", "Y", "Z", "R00", "R01", "R02", "R10", "R11", "R12", "R20", "R21", "R22"]
    return "".join(f"<{k}>{v:.6f}</{k}>" for k, v in zip(tags, vals))

def write_anim(r, anim):
    name, length, loop, prio, keys = anim
    kids = {}
    for j, (par, _) in r.joints.items():
        kids.setdefault(par, []).append(j)
    ref = [0]
    def nref():
        ref[0] += 1
        return f"RBX{ref[0]:08X}"
    def pose_xml(j, p):
        inner = "".join(pose_xml(c, p) for c in kids.get(j, []))
        v = p[j]
        return (f'<Item class="Pose" referent="{nref()}"><Properties><string name="Name">{j}</string>'
                f'<CoordinateFrame name="CFrame">{cf_xml(v[:3], v[3:6])}</CoordinateFrame>'
                f'<token name="EasingDirection">0</token><token name="EasingStyle">0</token><float name="Weight">1</float></Properties>{inner}</Item>')
    frames = []
    n = max(1, round(length * FPS / 2))
    for i in range(n + 1):
        t = length * i / n
        p = pose_at(r, anim, t)
        roots = "".join(pose_xml(c, p) for c in kids[None])
        frames.append(f'<Item class="Keyframe" referent="{nref()}"><Properties><string name="Name">Keyframe</string><float name="Time">{t:.4f}</float></Properties>'
                      f'<Item class="Pose" referent="{nref()}"><Properties><string name="Name">HumanoidRootPart</string><CoordinateFrame name="CFrame">{cf_xml((0, 0, 0), (0, 0, 0))}</CoordinateFrame>'
                      f'<token name="EasingDirection">0</token><token name="EasingStyle">0</token><float name="Weight">0</float></Properties>{roots}</Item></Item>')
    xml = (f'<roblox xmlns:xmime="http://www.w3.org/2005/05/xmlmime" version="4"><Item class="KeyframeSequence" referent="{nref()}"><Properties>'
           f'<string name="Name">{r.name}_{name}</string><bool name="Loop">{"true" if loop else "false"}</bool><token name="Priority">{prio}</token></Properties>'
           + "".join(frames) + "</Item></roblox>")
    path = os.path.join(ANIM_OUT, f"{r.name}_{name}.rbxmx")
    with open(path, "w") as f:
        f.write(xml)
    return path

def export(sc):
    os.makedirs(ANIM_OUT, exist_ok=True)
    # rest pose for the mesh export
    for r in RIGS.values():
        for j, o in r.objs.items():
            if o.animation_data:
                o.animation_data.action = None
            o.rotation_euler = (0, 0, 0)
            par = r.joints[j][0]
            o.location = r.joints[j][1] - r.joints[par][1] if par else r.joints[j][1]
    bpy.context.view_layer.update()
    win = bpy.context.window
    prev = win.scene
    win.scene = sc
    try:
        for o in sc.objects:
            o.select_set(True)
        path = os.path.join(OUT, "CryptEnemies.glb")
        bpy.ops.export_scene.gltf(filepath=path, export_format="GLB", use_selection=True, use_active_scene=True, export_apply=True, export_animations=False)
    finally:
        win.scene = prev
    rigs = {}
    files = []
    for r in RIGS.values():
        rigs[r.name] = {
            "joints": [[j, par or "", list(to_rbx_vec(p))] for j, (par, p) in r.joints.items()],
            "hrp": list(r.info["hrp"]), "hip": r.info["hip"], "walkSpeed": r.info["walkSpeed"],
            "anims": [a[0] for a in r.anims],
        }
        for a in r.anims:
            files.append(write_anim(r, a))
    with open(os.path.join(ANIM_OUT, "rigs.json"), "w") as f:
        json.dump(rigs, f)
    # put the keyframes back for scrubbing
    key_timeline(sc)
    print("exported", path, os.path.getsize(path), "anims", len(files))
    return rigs

if __name__ == "__main__":
    export(build())
