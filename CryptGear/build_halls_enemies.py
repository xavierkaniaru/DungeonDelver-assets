# Sunken Halls enemies: models, joint rigs and keyframed animations (same plumbing as
# build_crypt_enemies.py). Run inside Blender. Builds scene "HallsEnemies"; export() writes
# HallsEnemies.glb (rest pose), ../Enemies/<Enemy>_<Anim>.rbxmx and halls_rigs.json.
#
#   DrownedSailor  walker (most common)        SirenArcher   ranged, throws tide bolts
#   ReefCrab       tank, armored shell front    BloatPuffer   floats, bursts when it dies
#   RiptideLurker  fast, low fish-man           BroodKeeper   spawner (summons Spawnlings)
#   Spawnling      summoned tiny crab           DeepChanter   commander (aura)
import bpy, math, os, json, runpy
from mathutils import Vector

E = runpy.run_path(os.path.expanduser("~/Documents/GitHub/DungeonDelver-assets/CryptGear/build_crypt_enemies.py"), run_name="lib")
G = E["G"]
Rig, biped, walk_keys = E["Rig"], E["biped"], E["walk_keys"]
loft, tube, box, sphere, cyl, cone, torus = (G[k] for k in ("loft", "tube", "box", "sphere", "cyl", "cone", "torus"))
V = Vector
G["PAL"].update({
    "SCALE": (70, 112, 104, 0), "SCALEDARK": (42, 70, 70, 0), "BELLY": (150, 168, 140, 0),
    "CORAL": (226, 112, 86, 0), "CORALDARK": (150, 64, 60, 0), "KELP": (54, 92, 48, 0),
    "PEARL": (232, 228, 214, 0), "BRINE": (32, 60, 92, 0), "SHELL": (196, 170, 128, 0),
    "SHELLDARK": (120, 96, 70, 0), "BARNACLE": (172, 168, 150, 0), "INK": (34, 26, 44, 0),
    "TIDE": (80, 220, 255, 1), "BIO": (120, 255, 200, 1), "SAILCLOTH": (150, 140, 112, 0),
    "PUFF": (196, 178, 110, 0), "PUFFDARK": (120, 104, 60, 0),
})
OUT, ANIM_OUT = E["OUT"], E["ANIM_OUT"]
SCENE = "HallsEnemies"

def fins(r, j, base, n, key, h=0.5, step=0.28, rot=(-20, 0, 0)):
    for i in range(n):
        r.put(j, loft([(0, 0.18, 0.04), (h * 0.7, 0.12, 0.03), (h, 0.0, 0.0)], 6), "Fin", key, base + V((0, -i * step, 0)), rot)

# ------------------------------------------------------------------ 1. Drowned Sailor (walker)
def sailor(r):
    biped(r, hip=2.35, legx=0.42, knee=1.2, shoulder=3.95, shx=0.92, elbow=2.9, neck=4.2, lean=0.35)
    r.put("Root", loft([(1.85, 0.6, 0.42), (2.3, 0.64, 0.45), (2.7, 0.58, 0.42)], 12), "Hips", "SAILCLOTH")
    r.put("Root", torus(1, 0.07, 16, 5), "Belt", "LEATHERDARK", (0, 0, 2.55), (0, 0, 0), (0.64, 0.45, 1))
    r.put("Root", box(0.25, 0.1, 0.22, 0.03), "Buckle", "BRONZE", (0, 0.45, 2.55))
    # bloated, waterlogged torso in a torn striped shirt, barnacles crusting one shoulder
    r.put("Torso", loft([(2.6, 0.58, 0.42, 0, 0), (3.1, 0.74, 0.52, 0, 0.06), (3.6, 0.8, 0.56, 0, 0.16), (4.0, 0.7, 0.5, 0, 0.26), (4.2, 0.4, 0.34, 0, 0.32)], 14), "Body", "SCALE")
    for z in (2.85, 3.25, 3.65):
        r.put("Torso", torus(1, 0.06, 18, 5), "Stripe", "BRINE", (0, 0.06 + (z - 2.85) * 0.18, z), (6, 0, 0), (0.77 + (z - 2.85) * 0.05, 0.55, 1))
    for i, (x, y, z) in enumerate(((0.6, 0.2, 3.9), (0.72, 0.0, 3.7), (0.5, -0.15, 4.0), (0.8, 0.25, 3.55))):
        r.put("Torso", cone(0.12, 0.14, 6), "Barnacle", "BARNACLE", (x, y, z), (0, 50, 0))
    r.put("Torso", box(0.55, 0.06, 0.9), "Kelp", "KELP", (-0.5, 0.45, 3.2), (8, 0, 15))
    # head: swollen, slack jaw, glowing tide-blue eyes, a rotted sailor's cap
    h = V((0, 0.62, 4.5))
    r.put("Head", sphere(0.44, 0.46, 0.48), "Skull", "SCALE", h)
    r.put("Head", box(0.5, 0.36, 0.15, 0.05), "Jaw", "SCALEDARK", h + V((0, 0.2, -0.42)), (-20, 0, 0))
    for x in (-0.16, 0.16):
        r.put("Head", sphere(0.1, 0.05, 0.09, 8, 4), "Eye", "TIDE", h + V((x, 0.42, 0.05)))
    r.put("Head", cyl(0.42, 0.22, 14), "Cap", "BRINE", h + V((0, -0.05, 0.38)))
    r.put("Head", box(0.5, 0.3, 0.05, 0.03), "Brim", "LEATHERDARK", h + V((0, 0.4, 0.3)), (-10, 0, 0))
    for s in (-1, 1):
        r.put("Head", cone(0.08, 0.3, 4), "Gill", "SCALEDARK", h + V((s * 0.42, 0.1, -0.1)), (0, s * 80, 0))
    # arms, the right one ends in a rusted boat hook
    for s, n in ((-1, "L"), (1, "R")):
        sh, el = V(r.joints["Arm" + n][1]), V(r.joints["Fore" + n][1])
        wr = el + V((s * 0.06, 0.3, -1.1))
        r.seg("Arm" + n, sh, el, 0.24, 0.19, "SCALE", "Upper")
        r.ball("Arm" + n, sh, 0.27, "SAILCLOTH", "Shoulder")
        r.seg("Fore" + n, el, wr, 0.18, 0.14, "SCALE", "Fore")
        r.put("Fore" + n, sphere(0.2, 0.16, 0.22), "Hand", "SCALEDARK", wr + V((0, 0, -0.1)))
    wr = V(r.joints["ForeR"][1]) + V((0.06, 0.3, -1.15))
    r.put("ForeR", cyl(0.07, 1.6, 6), "Shaft", "WOODDARK", wr + V((0, 0.35, -0.2)), (70, 0, 0))
    r.put("ForeR", torus(0.28, 0.06, 12, 5, arc=0.6), "Hook", "RUST", wr + V((0, 1.1, 0.15)), (0, 90, 0))
    # legs in torn trousers, bare webbed feet
    for s, n in ((-1, "L"), (1, "R")):
        hp, kn = V(r.joints["Leg" + n][1]), V(r.joints["Shin" + n][1])
        an = V((kn.x, 0.0, 0.22))
        r.seg("Leg" + n, hp, kn, 0.27, 0.22, "SAILCLOTH", "Thigh")
        r.seg("Shin" + n, kn, an, 0.2, 0.15, "SCALE", "Shin")
        r.put("Shin" + n, box(0.42, 0.8, 0.22, 0.08), "Foot", "SCALEDARK", (an.x, 0.28, 0.11))
    r.anim("Idle", 2.6, [
        (0.0, {"Torso": (4, 0, 2), "Head": (-4, 0, 8), "ArmR": (8, 0, 4), "ForeR": (-20, 0, 0), "ArmL": (2, 0, -4)}),
        (1.3, {"Torso": (7, 0, -2, 0, 0, -0.06), "Head": (6, 0, 14), "ArmR": (4, 0, 6), "ForeR": (-26, 0, 0), "ArmL": (6, 0, -6)}),
        (2.6, {"Torso": (4, 0, 2), "Head": (-4, 0, 8), "ArmR": (8, 0, 4), "ForeR": (-20, 0, 0), "ArmL": (2, 0, -4)}),
    ], priority=0)
    r.anim("Walk", 1.4, walk_keys(1.4, 24, 38, 12, bob=0.1, sway=6, asym=0.7, armbend=-12,
        extra=lambda i, s, l: {"Head": (-3 * s, 0, 8 + 4 * s), "ArmR": (20 - 6 * s, 0, 6), "ForeR": (-35, 0, 0)}))
    r.anim("Attack", 1.2, [
        (0.0, {"ArmR": (10, 0, 4), "ForeR": (-30, 0, 0)}),
        (0.45, {"Torso": (-12, 0, 12), "ArmR": (170, 0, -20), "ForeR": (-30, 0, 0), "Head": (-8, 0, 0)}),
        (0.6, {"Torso": (24, 0, -10, 0, 0.15, -0.12), "ArmR": (45, 0, 0), "ForeR": (-5, 0, 0), "Head": (12, 0, 0)}),
        (0.85, {"Torso": (18, 0, -6), "ArmR": (30, 0, 0), "ForeR": (-10, 0, 0)}),
        (1.2, {"ArmR": (10, 0, 4), "ForeR": (-30, 0, 0)}),
    ], loop=False, priority=2)
    return dict(hrp=(2.0, 2.0, 1.2), hip=2.2, walkSpeed=10)

# ------------------------------------------------------------------ 2. Siren Archer (ranged)
def siren(r):
    biped(r, hip=2.7, legx=0.36, knee=1.4, shoulder=4.45, shx=0.8, elbow=3.45, neck=4.85)
    r.put("Root", loft([(2.4, 0.5, 0.32), (2.8, 0.54, 0.36), (3.0, 0.42, 0.3)], 12), "Hips", "SCALEDARK")
    # kelp skirt
    for i in range(10):
        a = i * math.tau / 10
        r.put("Root", box(0.22, 0.05, 1.3 + (i % 3) * 0.2), "Kelp", "KELP", (math.sin(a) * 0.5, math.cos(a) * 0.34, 2.0), (-math.cos(a) * 8, 0, -math.degrees(a)))
    # slender scaled body with a shell bodice and pearl strands
    r.put("Torso", loft([(2.9, 0.44, 0.3), (3.4, 0.5, 0.34), (3.95, 0.58, 0.38), (4.4, 0.5, 0.34), (4.6, 0.3, 0.24)], 14), "Body", "SCALE")
    for s in (-1, 1):
        r.put("Torso", sphere(0.26, 0.16, 0.22, 10, 6), "Shell", "CORAL", (s * 0.24, 0.32, 4.1))
    for i in range(7):
        a = math.radians(-60 + i * 20)
        r.put("Torso", sphere(0.06, n=6, rings=4), "Pearl", "PEARL", (math.sin(a) * 0.45, 0.32 + math.cos(a) * 0.08, 4.45 - abs(i - 3) * 0.05))
    fins(r, "Torso", V((0, -0.3, 4.3)), 4, "CORALDARK", 0.45, 0.0, (-60, 0, 0))
    # head: fish-like, long fin-crest and flowing kelp hair, bioluminescent eyes
    h = V((0, 0.12, 5.25))
    r.put("Head", sphere(0.36, 0.42, 0.44), "Skull", "SCALE", h)
    r.put("Head", loft([(0, 0.2, 0.18), (0.25, 0.14, 0.1), (0.35, 0.04, 0.04)], 8), "Snout", "SCALEDARK", h + V((0, 0.35, -0.1)), (-90, 0, 0))
    for x in (-0.15, 0.15):
        r.put("Head", sphere(0.09, 0.06, 0.08, 8, 4), "Eye", "BIO", h + V((x, 0.33, 0.08)))
    r.put("Head", loft([(0, 0.05, 0.3), (0.5, 0.04, 0.4), (1.0, 0.0, 0.0)], 6), "Crest", "CORAL", h + V((0, -0.1, 0.3)), (-60, 0, 0))
    for i, x in enumerate((-0.3, -0.12, 0.12, 0.3)):
        r.put("Head", box(0.12, 0.05, 1.6 + (i % 2) * 0.4), "Hair", "KELP", h + V((x, -0.3, -0.6)), (-10, 0, x * 20))
    for s, n in ((-1, "L"), (1, "R")):
        sh, el = V(r.joints["Arm" + n][1]), V(r.joints["Fore" + n][1])
        wr = el + V((s * 0.05, 0.2, -0.95))
        r.seg("Arm" + n, sh, el, 0.16, 0.13, "SCALE", "Upper")
        r.seg("Fore" + n, el, wr, 0.12, 0.1, "SCALE", "Fore")
        r.put("Fore" + n, loft([(0, 0.12, 0.03), (0.3, 0.16, 0.03), (0.45, 0.0, 0.0)], 6), "ArmFin", "CORALDARK", el + V((s * 0.15, -0.1, -0.2)), (180, 0, s * 20))
        r.put("Fore" + n, sphere(0.14, 0.1, 0.16), "Hand", "SCALEDARK", wr + V((0, 0, -0.08)))
    # a coral bow held in the left hand
    wr = V(r.joints["ForeL"][1]) + V((-0.05, 0.2, -1.0))
    r.put("ForeL", torus(1.15, 0.07, 18, 5, arc=0.42), "Bow", "CORAL", wr + V((0, 0.35, 0)), (90, 0, 104))
    r.put("ForeL", cyl(0.015, 2.0, 4), "String", "TIDE", wr + V((0, 0.05, 0)), (0, 0, 0))
    for s, n in ((-1, "L"), (1, "R")):
        hp, kn = V(r.joints["Leg" + n][1]), V(r.joints["Shin" + n][1])
        an = V((kn.x, 0.0, 0.2))
        r.seg("Leg" + n, hp, kn, 0.21, 0.17, "SCALE", "Thigh")
        r.seg("Shin" + n, kn, an, 0.16, 0.12, "SCALE", "Shin")
        r.put("Shin" + n, loft([(0, 0.2, 0.05), (0.5, 0.28, 0.04), (0.8, 0.05, 0.02)], 6), "Flipper", "CORALDARK", (an.x, 0.0, 0.08), (-90, 0, 0))
    r.anim("Idle", 2.8, [
        (0.0, {"ArmL": (40, 0, -10), "ForeL": (-20, 0, 0), "Head": (0, 0, -6), "Torso": (0, 0, 3)}),
        (1.4, {"ArmL": (44, 0, -12), "ForeL": (-24, 0, 0), "Head": (-4, 0, 6), "Torso": (0, 0, -3, 0, 0, 0.05)}),
        (2.8, {"ArmL": (40, 0, -10), "ForeL": (-20, 0, 0), "Head": (0, 0, -6), "Torso": (0, 0, 3)}),
    ], priority=0)
    r.anim("Walk", 1.1, walk_keys(1.1, 26, 34, 10, bob=0.06, sway=4, armbend=-12,
        extra=lambda i, s, l: {"ArmL": (40, 0, -10), "ForeL": (-20, 0, 0)}))
    draw = {"Torso": (0, 0, -40), "ArmL": (90, 0, -5), "ForeL": (0, 0, 0), "ArmR": (90, 0, 30), "ForeR": (-120, 0, 0), "Head": (0, 0, 35)}
    r.anim("Attack", 1.3, [
        (0.0, {"ArmL": (40, 0, -10), "ForeL": (-20, 0, 0)}),
        (0.5, draw), (0.75, draw),
        (0.85, dict(draw, ArmR=(80, 0, 10), ForeR=(-10, 0, 0))),
        (1.3, {"ArmL": (40, 0, -10), "ForeL": (-20, 0, 0)}),
    ], loop=False, priority=2)
    return dict(hrp=(1.8, 2.0, 1.2), hip=2.6, walkSpeed=10)

# ------------------------------------------------------------------ 3. Reef Crab (tank, front shell)
def crab(r):
    r.joint("Root", None, (0, 0, 1.7))
    r.joint("ClawL", "Root", (-1.3, 1.2, 1.7))
    r.joint("PincerL", "ClawL", (-1.6, 2.4, 1.6))
    r.joint("ClawR", "Root", (1.3, 1.2, 1.7))
    r.joint("PincerR", "ClawR", (1.6, 2.4, 1.6))
    legs = []
    for s, n in ((-1, "L"), (1, "R")):
        for i, y in enumerate((0.6, 0.0, -0.6)):
            j = f"Leg{n}{i}"
            r.joint(j, "Root", (s * 1.4, y, 1.5))
            legs.append((j, s, y))
    # wide armored carapace crusted with coral and barnacles
    r.put("Root", sphere(1.9, 1.5, 0.85, 20, 10), "Shell", "SHELL", (0, 0, 1.9))
    r.put("Root", sphere(1.7, 1.35, 0.55, 18, 8), "Under", "SHELLDARK", (0, 0, 1.45))
    r.put("Root", box(3.4, 0.25, 0.9, 0.12), "Brow", "SHELLDARK", (0, 1.4, 1.95), (-15, 0, 0))
    for i, (x, y, z, s) in enumerate(((-0.8, 0.2, 2.6, 0.35), (0.6, -0.4, 2.65, 0.45), (0.1, 0.6, 2.6, 0.3), (1.1, 0.4, 2.4, 0.3))):
        r.put("Root", loft([(0, s, s), (s * 1.5, s * 0.7, s * 0.6), (s * 2.2, 0.05, 0.05)], 7), "Coral", "CORAL" if i % 2 else "CORALDARK", (x, y, z), (i * 10 - 15, i * 12 - 10, 0))
    for i in range(7):
        a = i * 0.9
        r.put("Root", cone(0.14, 0.18, 6), "Barnacle", "BARNACLE", (math.cos(a) * 1.3, math.sin(a) * 0.9 - 0.2, 2.45))
    for x in (-0.35, 0.35):
        r.put("Root", cyl(0.06, 0.5, 6), "Stalk", "SHELLDARK", (x, 1.35, 2.3), (-20, 0, 0))
        r.put("Root", sphere(0.12, n=8, rings=4), "Eye", "TIDE", (x, 1.45, 2.58))
    # great claws
    for s, n in ((-1, "L"), (1, "R")):
        a, b = V(r.joints["Claw" + n][1]), V(r.joints["Pincer" + n][1])
        r.seg("Claw" + n, a, b, 0.35, 0.32, "CORALDARK", "Arm", 10)
        r.put("Pincer" + n, sphere(0.65, 0.85, 0.45, 14, 8), "Claw", "CORAL", b + V((0, 0.6, 0)))
        r.put("Pincer" + n, loft([(0, 0.32, 0.2), (0.7, 0.18, 0.12), (1.1, 0.03, 0.03)], 8), "Tip", "CORAL", b + V((s * 0.15, 1.3, 0.15)), (-90, 0, 0))
        r.put("Pincer" + n, loft([(0, 0.22, 0.16), (0.6, 0.12, 0.08), (0.9, 0.03, 0.03)], 8), "Lower", "CORALDARK", b + V((s * 0.1, 1.2, -0.3)), (-80, 0, 0))
    for j, s, y in legs:
        a = V(r.joints[j][1])
        knee = a + V((s * 0.9, y * 0.4, 0.7))
        foot = a + V((s * 1.6, y * 0.6, -1.45))
        r.seg(j, a, knee, 0.16, 0.13, "SHELLDARK", "Upper", 6)
        r.seg(j, knee, foot, 0.13, 0.05, "SHELL", "Lower", 6)
    def scuttle(ph):
        k = {}
        for j, s, y in legs:
            off = (0 if j[-1] in "02" else math.pi) + (0 if s < 0 else math.pi)
            v = math.sin(ph * 2 * math.pi + off)
            k[j] = (0, 0, 18 * v * s)
        k["Root"] = (0, 0, 4 * math.sin(ph * 4 * math.pi), 0, 0, 0.06 * abs(math.sin(ph * 2 * math.pi)))
        k["ClawL"], k["ClawR"] = (0, 0, 6 * math.sin(ph * 2 * math.pi)), (0, 0, -6 * math.sin(ph * 2 * math.pi))
        return k
    r.anim("Idle", 2.0, [
        (0.0, {"ClawL": (0, 0, 0), "ClawR": (0, 0, 0), "PincerL": (0, 0, 0), "PincerR": (0, 0, 0)}),
        (1.0, {"ClawL": (8, 0, 6), "ClawR": (8, 0, -6), "PincerL": (0, 0, 12), "PincerR": (0, 0, -12), "Root": (0, 0, 0, 0, 0, -0.06)}),
        (2.0, {"ClawL": (0, 0, 0), "ClawR": (0, 0, 0), "PincerL": (0, 0, 0), "PincerR": (0, 0, 0)}),
    ], priority=0)
    r.anim("Walk", 0.9, [(t * 0.9, scuttle(t)) for t in (0, 0.25, 0.5, 0.75, 1.0)])
    r.anim("Attack", 1.6, [
        (0.0, {}),
        (0.7, {"ClawL": (-40, 0, -25), "ClawR": (-40, 0, 25), "PincerL": (0, 0, 30), "PincerR": (0, 0, -30), "Root": (-8, 0, 0, 0, -0.3, 0.1)}),
        (0.9, {"ClawL": (35, 0, 15), "ClawR": (35, 0, -15), "PincerL": (0, 0, -10), "PincerR": (0, 0, 10), "Root": (10, 0, 0, 0, 0.5, -0.15)}),
        (1.2, {"ClawL": (25, 0, 10), "ClawR": (25, 0, -10), "Root": (6, 0, 0, 0, 0.3, -0.1)}),
        (1.6, {}),
    ], loop=False, priority=2)
    return dict(hrp=(4.2, 2.4, 3.6), hip=1.6, walkSpeed=8)

# ------------------------------------------------------------------ 4. Bloat Puffer (floats, bursts)
def puffer(r):
    r.joint("Root", None, (0, 0, 3.0))
    r.joint("Tail", "Root", (0, -1.4, 3.0))
    r.joint("FinL", "Root", (-1.2, 0.2, 3.0))
    r.joint("FinR", "Root", (1.2, 0.2, 3.0))
    r.put("Root", sphere(1.35, 1.4, 1.25, 20, 12), "Body", "PUFF", (0, 0, 3.0))
    r.put("Root", sphere(1.1, 1.2, 0.8, 18, 8), "Belly", "PEARL", (0, 0.15, 2.55))
    for i in range(26):
        a = i * 2.4
        z = math.cos(i * 0.7) * 0.9
        rr = math.sqrt(max(0.1, 1 - (z / 1.3) ** 2)) * 1.35
        p = V((math.cos(a) * rr, math.sin(a) * rr, 3.0 + z))
        d = (p - V((0, 0, 3.0))).normalized()
        q = V((0, 0, 1)).rotation_difference(d).to_euler()
        r.put("Root", cone(0.07, 0.4, 4), "Spine", "PUFFDARK", p, [math.degrees(v) for v in q])
    for x in (-0.5, 0.5):
        r.put("Root", sphere(0.28, n=10, rings=6), "Eye", "PEARL", (x, 1.15, 3.4))
        r.put("Root", sphere(0.13, n=8, rings=4), "Pupil", "INK", (x, 1.4, 3.42))
    r.put("Root", torus(0.3, 0.1, 12, 5), "Mouth", "CORALDARK", (0, 1.38, 2.85), (80, 0, 0))
    for i in range(5):
        r.put("Root", sphere(0.16, n=8, rings=4), "Glow", "BIO", (math.cos(i * 1.25) * 0.9, math.sin(i * 1.25) * 0.9 - 0.2, 3.9))
    r.put("Tail", loft([(0, 0.5, 0.1), (0.6, 0.8, 0.06), (0.9, 0.2, 0.02)], 8), "TailFin", "PUFFDARK", (0, -1.4, 3.0), (90, 0, 0))
    for s, n in ((-1, "L"), (1, "R")):
        r.put("Fin" + n, loft([(0, 0.35, 0.05), (0.5, 0.45, 0.04), (0.7, 0.1, 0.02)], 6), "Fin", "PUFFDARK", (s * 1.2, 0.2, 3.0), (0, s * 90, 0))
    def bob(ph, amp=1.0):
        a = math.sin(ph * 2 * math.pi)
        return {"Root": (4 * a, 0, 3 * a, 0, 0, 0.25 * a * amp), "Tail": (0, 0, 25 * a), "FinL": (0, 30 * a, 0), "FinR": (0, -30 * a, 0)}
    r.anim("Idle", 2.0, [(t * 2.0, bob(t)) for t in (0, 0.25, 0.5, 0.75, 1.0)], priority=0)
    r.anim("Walk", 0.8, [(t * 0.8, dict(bob(t, 0.5), Root=(10, 0, 0, 0, 0, 0.12 * math.sin(t * 2 * math.pi)))) for t in (0, 0.25, 0.5, 0.75, 1.0)])
    r.anim("Attack", 1.0, [
        (0.0, {}),
        (0.4, {"Root": (-15, 0, 0, 0, -0.4, 0.2), "Tail": (0, 0, 40), "FinL": (0, 50, 0), "FinR": (0, -50, 0)}),
        (0.55, {"Root": (15, 0, 0, 0, 1.0, -0.3)}),
        (1.0, {}),
    ], loop=False, priority=2)
    return dict(hrp=(2.8, 2.8, 2.8), hip=1.6, walkSpeed=12)

# ------------------------------------------------------------------ 5. Riptide Lurker (fast)
def lurker(r):
    biped(r, hip=1.9, legx=0.42, knee=1.0, shoulder=3.0, shx=0.8, elbow=2.1, neck=3.2, lean=1.0)
    r.put("Root", loft([(1.5, 0.5, 0.36), (1.9, 0.52, 0.4), (2.2, 0.44, 0.36)], 12), "Hips", "SCALEDARK")
    r.put("Root", loft([(0, 0.3, 0.25), (1.0, 0.18, 0.15), (1.8, 0.03, 0.03)], 8), "Tail", "SCALE", (0, -0.3, 1.9), (110, 0, 0))
    r.put("Torso", loft([(2.0, 0.48, 0.38, 0, 0.1), (2.5, 0.56, 0.42, 0, 0.45), (3.0, 0.5, 0.4, 0, 0.85), (3.25, 0.3, 0.28, 0, 1.0)], 12), "Body", "SCALE")
    r.put("Torso", loft([(2.0, 0.42, 0.3, 0, 0.18), (2.9, 0.4, 0.28, 0, 0.9)], 10), "Belly", "BELLY", (0, 0.06, 0))
    fins(r, "Torso", V((0, 0.2, 3.25)), 5, "CORALDARK", 0.55, 0.3, (-30, 0, 0))
    h = V((0, 1.45, 3.4))
    r.put("Head", loft([(0, 0.32, 0.3), (0.5, 0.3, 0.26), (0.95, 0.12, 0.1)], 10), "Head", "SCALE", h + V((0, -0.3, 0)), (-90, 0, 0))
    r.put("Head", loft([(0, 0.28, 0.1), (0.7, 0.14, 0.05)], 8), "Jaw", "SCALEDARK", h + V((0, -0.2, -0.22)), (-95, 0, 0))
    for i in range(6):
        r.put("Head", cone(0.035, 0.16, 3), "Tooth", "PEARL", h + V((-0.18 + i * 0.07, 0.35 - abs(i - 2.5) * 0.06, -0.12)), (180, 0, 0))
    for x in (-0.22, 0.22):
        r.put("Head", sphere(0.09, 0.07, 0.07, 8, 4), "Eye", "BIO", h + V((x, 0.05, 0.15)))
    for s, n in ((-1, "L"), (1, "R")):
        sh, el = V(r.joints["Arm" + n][1]), V(r.joints["Fore" + n][1])
        wr = el + V((s * 0.05, 0.5, -0.8))
        r.seg("Arm" + n, sh, el, 0.17, 0.14, "SCALE", "Upper")
        r.seg("Fore" + n, el, wr, 0.13, 0.1, "SCALE", "Fore")
        for c in (-0.1, 0.0, 0.1):
            r.put("Fore" + n, cone(0.04, 0.42, 3), "Claw", "PEARL", wr + V((c, 0.1, -0.15)), (150, 0, 0))
        hp, kn = V(r.joints["Leg" + n][1]), V(r.joints["Shin" + n][1])
        an = V((kn.x, -0.2, 0.2))
        r.seg("Leg" + n, hp, kn, 0.22, 0.17, "SCALE", "Thigh")
        r.seg("Shin" + n, kn, an, 0.16, 0.12, "SCALEDARK", "Shin")
        r.put("Shin" + n, loft([(0, 0.2, 0.05), (0.5, 0.26, 0.04), (0.7, 0.05, 0.02)], 6), "Flipper", "CORALDARK", (an.x, -0.1, 0.08), (-90, 0, 0))
    r.anim("Idle", 1.6, [
        (0.0, {"Head": (0, 0, -10), "ArmR": (30, 0, 10), "ArmL": (30, 0, -10)}),
        (0.8, {"Head": (6, 0, 12), "ArmR": (36, 0, 12), "ArmL": (36, 0, -12), "Torso": (0, 0, 0, 0, 0, -0.06)}),
        (1.6, {"Head": (0, 0, -10), "ArmR": (30, 0, 10), "ArmL": (30, 0, -10)}),
    ], priority=0)
    r.anim("Walk", 0.6, walk_keys(0.6, 42, 55, 30, bob=0.14, sway=4, armbend=-30,
        extra=lambda i, s, l: {"Torso": (14, 0, -4 * s), "Head": (-10, 0, 0)}))
    r.anim("Attack", 0.8, [
        (0.0, {}),
        (0.2, {"Torso": (-10, 0, 0, 0, -0.2, -0.1), "ArmR": (120, 0, 20), "ArmL": (120, 0, -20), "ForeR": (-40, 0, 0), "ForeL": (-40, 0, 0)}),
        (0.32, {"Torso": (30, 0, 0, 0, 0.5, -0.2), "ArmR": (30, 0, -20), "ArmL": (30, 0, 20), "ForeR": (0, 0, 0), "ForeL": (0, 0, 0), "Head": (10, 0, 0)}),
        (0.55, {"Torso": (20, 0, 0, 0, 0.3, -0.1)}),
        (0.8, {}),
    ], loop=False, priority=2)
    return dict(hrp=(1.6, 1.6, 1.4), hip=1.6, walkSpeed=22)

# ------------------------------------------------------------------ 6. Brood Keeper (spawner)
def keeper(r):
    biped(r, hip=2.5, legx=0.55, knee=1.3, shoulder=4.3, shx=1.15, elbow=3.2, neck=4.55, lean=0.5)
    r.put("Root", loft([(2.0, 0.75, 0.55), (2.5, 0.8, 0.6), (2.9, 0.72, 0.55)], 12), "Hips", "SCALEDARK")
    r.put("Torso", loft([(2.8, 0.75, 0.55, 0, 0), (3.4, 0.95, 0.68, 0, 0.1), (4.0, 0.95, 0.66, 0, 0.25), (4.45, 0.6, 0.45, 0, 0.4)], 14), "Body", "SCALE")
    # a sac of glowing eggs on its back, held by kelp ropes
    r.put("Torso", sphere(1.0, 0.8, 1.1, 16, 10), "Sac", "KELP", (0, -0.85, 3.8))
    for i in range(9):
        a = i * 0.7
        r.put("Torso", sphere(0.2, n=8, rings=5), "Egg", "BIO", (math.cos(a) * 0.65, -1.2 + math.sin(a) * 0.3, 3.4 + (i % 3) * 0.35))
    for x in (-0.55, 0.55):
        r.put("Torso", box(0.12, 0.06, 1.7), "Rope", "KELP", (x, 0.15, 3.7), (0, 0, x * 25))
    h = V((0, 0.85, 4.75))
    r.put("Head", sphere(0.48, 0.5, 0.42), "Head", "SCALE", h)
    for i, x in enumerate((-0.25, 0.0, 0.25)):
        r.put("Head", box(0.08, 0.06, 0.6 - i % 2 * 0.15), "Feeler", "CORALDARK", h + V((x, 0.42, -0.5)), (15, 0, x * 25))
    for x in (-0.18, 0.18):
        r.put("Head", sphere(0.1, 0.06, 0.08, 8, 4), "Eye", "BIO", h + V((x, 0.42, 0.1)))
    r.put("Head", torus(0.5, 0.06, 16, 5), "Gills", "CORAL", h + V((0, -0.05, -0.1)), (0, 0, 0))
    for s, n in ((-1, "L"), (1, "R")):
        sh, el = V(r.joints["Arm" + n][1]), V(r.joints["Fore" + n][1])
        wr = el + V((s * 0.1, 0.35, -1.1))
        r.seg("Arm" + n, sh, el, 0.28, 0.22, "SCALE", "Upper")
        r.ball("Arm" + n, sh, 0.32, "SCALEDARK", "Shoulder")
        r.seg("Fore" + n, el, wr, 0.22, 0.17, "SCALE", "Fore")
        r.put("Fore" + n, sphere(0.26, 0.2, 0.26), "Hand", "SCALEDARK", wr + V((0, 0, -0.12)))
        hp, kn = V(r.joints["Leg" + n][1]), V(r.joints["Shin" + n][1])
        an = V((kn.x, 0.0, 0.22))
        r.seg("Leg" + n, hp, kn, 0.32, 0.26, "SCALE", "Thigh")
        r.seg("Shin" + n, kn, an, 0.24, 0.18, "SCALEDARK", "Shin")
        r.put("Shin" + n, box(0.5, 0.85, 0.25, 0.08), "Foot", "SCALEDARK", (an.x, 0.28, 0.12))
    r.anim("Idle", 2.4, [
        (0.0, {"Torso": (4, 0, 0), "ArmR": (10, 0, 6), "ArmL": (10, 0, -6)}),
        (1.2, {"Torso": (8, 0, 0, 0, 0, -0.06), "ArmR": (14, 0, 8), "ArmL": (14, 0, -8), "Head": (6, 0, 0)}),
        (2.4, {"Torso": (4, 0, 0), "ArmR": (10, 0, 6), "ArmL": (10, 0, -6)}),
    ], priority=0)
    r.anim("Walk", 1.6, walk_keys(1.6, 22, 34, 12, bob=0.12, sway=6, armbend=-12))
    r.anim("Attack", 1.2, [
        (0.0, {}),
        (0.45, {"Torso": (-10, 0, 20), "ArmR": (130, 0, -30), "ForeR": (-50, 0, 0)}),
        (0.6, {"Torso": (20, 0, -20, 0, 0.15, -0.1), "ArmR": (40, 0, 20), "ForeR": (-10, 0, 0)}),
        (1.2, {}),
    ], loop=False, priority=2)
    r.anim("Summon", 1.6, [
        (0.0, {}),
        (0.6, {"Torso": (30, 0, 0, 0, 0, -0.2), "ArmR": (60, 0, 30), "ArmL": (60, 0, -30), "Head": (20, 0, 0)}),
        (0.9, {"Torso": (-10, 0, 0, 0, 0, 0.1), "ArmR": (150, 0, 40), "ArmL": (150, 0, -40), "Head": (-25, 0, 0)}),
        (1.6, {}),
    ], loop=False, priority=2)
    return dict(hrp=(2.4, 2.2, 1.6), hip=2.4, walkSpeed=8)

# ------------------------------------------------------------------ 7. Spawnling (summoned)
def spawnling(r):
    r.joint("Root", None, (0, 0, 0.7))
    for s, n in ((-1, "L"), (1, "R")):
        for i, y in enumerate((0.25, -0.15)):
            r.joint(f"Leg{n}{i}", "Root", (s * 0.5, y, 0.6))
        r.joint("Claw" + n, "Root", (s * 0.45, 0.5, 0.75))
    r.put("Root", sphere(0.7, 0.6, 0.38, 14, 8), "Shell", "CORAL", (0, 0, 0.8))
    r.put("Root", sphere(0.6, 0.5, 0.2, 12, 6), "Under", "PEARL", (0, 0, 0.6))
    for x in (-0.18, 0.18):
        r.put("Root", sphere(0.09, n=8, rings=4), "Eye", "BIO", (x, 0.55, 1.05))
    for s, n in ((-1, "L"), (1, "R")):
        for i, y in enumerate((0.25, -0.15)):
            j = f"Leg{n}{i}"
            a = V(r.joints[j][1])
            r.seg(j, a, a + V((s * 0.5, y * 0.4, -0.55)), 0.06, 0.03, "CORALDARK", "Leg", 5)
        a = V(r.joints["Claw" + n][1])
        r.seg("Claw" + n, a, a + V((s * 0.2, 0.45, 0)), 0.08, 0.07, "CORALDARK", "Arm", 5)
        r.put("Claw" + n, sphere(0.16, 0.24, 0.12, 8, 5), "Pincer", "CORAL", a + V((s * 0.22, 0.6, 0)))
    def sc(ph):
        a = math.sin(ph * 2 * math.pi)
        return {"LegL0": (0, 0, 25 * a), "LegR1": (0, 0, 25 * a), "LegR0": (0, 0, -25 * a), "LegL1": (0, 0, -25 * a), "Root": (0, 0, 6 * a, 0, 0, 0.05 * abs(a))}
    r.anim("Idle", 1.2, [(0.0, {}), (0.6, {"ClawL": (0, 0, 15), "ClawR": (0, 0, -15)}), (1.2, {})], priority=0)
    r.anim("Walk", 0.4, [(t * 0.4, sc(t)) for t in (0, 0.25, 0.5, 0.75, 1.0)])
    r.anim("Attack", 0.7, [
        (0.0, {}),
        (0.25, {"ClawL": (-30, 0, -20), "ClawR": (-30, 0, 20), "Root": (-10, 0, 0)}),
        (0.4, {"ClawL": (25, 0, 10), "ClawR": (25, 0, -10), "Root": (10, 0, 0, 0, 0.3, 0)}),
        (0.7, {}),
    ], loop=False, priority=2)
    return dict(hrp=(1.4, 1.0, 1.4), hip=0.6, walkSpeed=18)

# ------------------------------------------------------------------ 8. Deep Chanter (commander)
def chanter(r):
    biped(r, hip=2.8, legx=0.4, knee=1.45, shoulder=4.6, shx=0.95, elbow=3.55, neck=4.95)
    # flowing robes of sailcloth and kelp
    r.put("Root", loft([(0.2, 0.95, 0.85), (1.2, 0.85, 0.75), (2.4, 0.66, 0.55), (3.0, 0.55, 0.45)], 16), "Robe", "BRINE")
    for i in range(8):
        a = i * math.tau / 8
        r.put("Root", box(0.25, 0.05, 1.6), "Strip", "KELP", (math.sin(a) * 0.88, math.cos(a) * 0.78, 0.9), (-math.cos(a) * 6, 0, -math.degrees(a)))
    r.put("Torso", loft([(2.9, 0.58, 0.44), (3.6, 0.7, 0.5), (4.3, 0.72, 0.5), (4.7, 0.45, 0.36)], 14), "Body", "BRINE")
    r.put("Torso", torus(1, 0.1, 20, 5), "Collar", "PEARL", (0, 0, 4.6), (0, 0, 0), (0.72, 0.52, 1))
    r.put("Torso", sphere(0.22, n=10, rings=6), "Amulet", "TIDE", (0, 0.52, 4.15))
    # head: angler-fish hood with a glowing lure
    h = V((0, 0.2, 5.35))
    r.put("Head", sphere(0.48, 0.52, 0.52), "Head", "SCALEDARK", h)
    r.put("Head", loft([(0, 0.5, 0.5, 0, 0), (0.5, 0.56, 0.56, 0, -0.1), (0.9, 0.4, 0.42, 0, -0.25), (1.2, 0.05, 0.05, 0, -0.5)], 14, cap0=False), "Hood", "BRINE", h + V((0, 0, -0.1)))
    r.put("Head", loft([(0, 0.05, 0.05), (0.8, 0.04, 0.04, 0, 0.4), (1.2, 0.03, 0.03, 0, 0.9)], 6), "Stalk", "SCALEDARK", h + V((0, -0.1, 0.5)))
    r.put("Head", sphere(0.2, n=10, rings=6), "Lure", "BIO", h + V((0, 0.95, 1.55)))
    for x in (-0.18, 0.18):
        r.put("Head", sphere(0.1, 0.06, 0.08, 8, 4), "Eye", "TIDE", h + V((x, 0.46, 0.05)))
    for i in range(5):
        r.put("Head", cone(0.04, 0.2, 3), "Tooth", "PEARL", h + V((-0.16 + i * 0.08, 0.48, -0.25)), (180, 0, 0))
    for s, n in ((-1, "L"), (1, "R")):
        sh, el = V(r.joints["Arm" + n][1]), V(r.joints["Fore" + n][1])
        wr = el + V((s * 0.05, 0.25, -1.0))
        r.seg("Arm" + n, sh, el, 0.26, 0.24, "BRINE", "Sleeve")
        r.seg("Fore" + n, el, wr, 0.24, 0.28, "BRINE", "Cuff")
        r.put("Fore" + n, sphere(0.16, 0.13, 0.18), "Hand", "SCALEDARK", wr + V((0, 0, -0.12)))
        hp, kn = V(r.joints["Leg" + n][1]), V(r.joints["Shin" + n][1])
        r.seg("Leg" + n, hp, kn, 0.2, 0.17, "SCALEDARK", "Thigh")
        r.seg("Shin" + n, kn, V((kn.x, 0, 0.2)), 0.16, 0.12, "SCALEDARK", "Shin")
    # a coral censer staff in the right hand
    wr = V(r.joints["ForeR"][1]) + V((0.05, 0.25, -1.05))
    r.put("ForeR", cyl(0.08, 4.4, 8), "Staff", "CORALDARK", wr + V((0, 0, 0.6)))
    r.put("ForeR", sphere(0.32, n=12, rings=8), "Orb", "TIDE", wr + V((0, 0, 2.95)))
    r.put("ForeR", torus(0.38, 0.06, 14, 5), "Cage", "CORAL", wr + V((0, 0, 2.95)), (90, 0, 0))
    r.anim("Idle", 3.0, [
        (0.0, {"ArmR": (20, 0, 6), "ForeR": (-30, 0, 0), "ArmL": (10, 0, -10), "ForeL": (-40, 0, 0)}),
        (1.5, {"ArmR": (22, 0, 8), "ForeR": (-34, 0, 0), "ArmL": (14, 0, -14), "ForeL": (-50, 0, 0), "Torso": (0, 0, 0, 0, 0, 0.06), "Head": (-6, 0, 0)}),
        (3.0, {"ArmR": (20, 0, 6), "ForeR": (-30, 0, 0), "ArmL": (10, 0, -10), "ForeL": (-40, 0, 0)}),
    ], priority=0)
    r.anim("Walk", 1.6, walk_keys(1.6, 18, 26, 6, bob=0.05, sway=3, armbend=-20,
        extra=lambda i, s, l: {"ArmR": (20, 0, 6), "ForeR": (-30, 0, 0)}))
    r.anim("Attack", 1.3, [
        (0.0, {"ArmR": (20, 0, 6), "ForeR": (-30, 0, 0)}),
        (0.45, {"ArmR": (150, 0, 0), "ForeR": (-20, 0, 0), "Torso": (-10, 0, 0)}),
        (0.6, {"ArmR": (50, 0, 0), "ForeR": (-5, 0, 0), "Torso": (18, 0, 0, 0, 0.1, -0.1)}),
        (1.3, {"ArmR": (20, 0, 6), "ForeR": (-30, 0, 0)}),
    ], loop=False, priority=2)
    r.anim("Buff", 1.8, [
        (0.0, {}),
        (0.7, {"ArmR": (170, 0, 10), "ForeR": (-5, 0, 0), "ArmL": (150, 0, -30), "Head": (-25, 0, 0), "Torso": (-8, 0, 0, 0, 0, 0.15)}),
        (1.2, {"ArmR": (170, 0, 10), "ForeR": (-5, 0, 0), "ArmL": (150, 0, -30), "Head": (-25, 0, 0), "Torso": (-8, 0, 0, 0, 0, 0.15)}),
        (1.8, {}),
    ], loop=False, priority=2)
    return dict(hrp=(2.0, 2.2, 1.4), hip=2.7, walkSpeed=9)

ENEMIES = [("DrownedSailor", sailor), ("SirenArcher", siren), ("ReefCrab", crab), ("BloatPuffer", puffer),
           ("RiptideLurker", lurker), ("BroodKeeper", keeper), ("Spawnling", spawnling), ("DeepChanter", chanter)]

RIGS = {}

def build():
    sc = bpy.data.scenes.get(SCENE) or bpy.data.scenes.new(SCENE)
    for o in list(sc.objects):
        bpy.data.objects.remove(o, do_unlink=True)
    G["SC"] = sc
    G["emit"].__globals__["SC"] = sc
    G["COUNT"].clear()
    RIGS.clear()
    E["RIGS"].clear()
    for i, (name, fn) in enumerate(ENEMIES):
        r = Rig(name, i * 9.0)
        r.info = fn(r)
        RIGS[name] = r
        E["RIGS"][name] = r
    E["key_timeline"](sc)
    print("halls enemies:", len(RIGS), "meshes:", len([o for o in sc.objects if o.type == "MESH"]))
    return sc

def export(sc):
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
        path = os.path.join(OUT, "HallsEnemies.glb")
        bpy.ops.export_scene.gltf(filepath=path, export_format="GLB", use_selection=True, use_active_scene=True, export_apply=True, export_animations=False)
    finally:
        win.scene = prev
    rigs = {}
    n = 0
    for r in RIGS.values():
        rigs[r.name] = {"joints": [[j, par or "", [round(v, 4) for v in E["to_rbx_vec"](p)]] for j, (par, p) in r.joints.items()],
                        "hrp": list(r.info["hrp"]), "hip": r.info["hip"], "walkSpeed": r.info["walkSpeed"], "anims": [a[0] for a in r.anims]}
        for a in r.anims:
            E["write_anim"](r, a)
            n += 1
    with open(os.path.join(ANIM_OUT, "halls_rigs.json"), "w") as f:
        json.dump(rigs, f)
    E["key_timeline"](sc)
    print("exported", path, os.path.getsize(path), "anims", n)
    return rigs

if __name__ == "__main__":
    export(build())
