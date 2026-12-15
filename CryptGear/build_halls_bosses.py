# Sunken Halls bosses: the Tidecaller Priest (miniboss) and the Leviathan Matriarch (boss),
# plus the meshes their attacks use (water spout, tentacle, ink blob, wave crest, whirlpool).
# Reuses the rig/animation plumbing of build_crypt_enemies.py.
# export() writes HallsBosses.glb, HallsBossFX.glb, ../Enemies/<Boss>_<Anim>.rbxmx and
# halls_bosses.json.
import bpy, math, os, json, runpy
from mathutils import Vector

H = runpy.run_path(os.path.expanduser("~/Documents/GitHub/DungeonDelver-assets/CryptGear/build_halls_enemies.py"), run_name="lib")
E, G = H["E"], H["G"]
Rig, biped, walk_keys = E["Rig"], E["biped"], E["walk_keys"]
loft, tube, box, sphere, cyl, cone, torus = (G[k] for k in ("loft", "tube", "box", "sphere", "cyl", "cone", "torus"))
V = Vector
OUT, ANIM_OUT = E["OUT"], E["ANIM_OUT"]
SCENE, FX_SCENE = "HallsBosses", "HallsBossFX"

# ------------------------------------------------------------------ Tidecaller Priest (miniboss)
def tidecaller(r):
    biped(r, hip=4.0, legx=0.8, knee=2.1, shoulder=7.0, shx=1.6, elbow=5.3, neck=7.4, lean=0.6, spine=4.6)
    # long tattered vestments, barnacled hem, kelp sash
    r.put("Root", loft([(0.4, 1.7, 1.5), (1.8, 1.55, 1.35), (3.4, 1.25, 1.05), (4.6, 1.05, 0.9)], 18), "Robe", "BRINE")
    for i in range(12):
        a = i * math.tau / 12
        r.put("Root", cone(0.16, 0.22, 6), "Barnacle", "BARNACLE", (math.sin(a) * 1.62, math.cos(a) * 1.42, 0.7 + (i % 3) * 0.2), (0, 90, -math.degrees(a)))
    r.put("Root", torus(1, 0.14, 20, 5), "Sash", "KELP", (0, 0, 4.3), (0, 0, 0), (1.1, 0.95, 1))
    r.put("Root", box(0.4, 0.1, 2.6), "SashTail", "KELP", (0.5, 0.95, 3.0), (-6, 0, -8))
    r.put("Torso", loft([(4.4, 1.05, 0.9, 0, 0), (5.5, 1.35, 1.0, 0, 0.2), (6.6, 1.5, 1.05, 0, 0.45), (7.3, 1.1, 0.85, 0, 0.6), (7.55, 0.6, 0.5, 0, 0.65)], 16), "Body", "BRINE")
    r.put("Torso", loft([(5.6, 1.2, 0.2), (6.9, 1.35, 0.2)], 16), "Stole", "PEARL", (0, 0.95, 0), (8, 0, 0), (1, 1, 1))
    for i in range(6):
        r.put("Torso", sphere(0.12, n=8, rings=4), "Pearl", "PEARL", (-0.9 + i * 0.36, 1.12, 6.95 - abs(i - 2.5) * 0.08))
    r.put("Torso", sphere(0.45, n=14, rings=8), "Heart", "TIDE", (0, 1.15, 6.0))
    r.put("Torso", torus(0.5, 0.08, 16, 5), "HeartRim", "CORAL", (0, 1.15, 6.0), (90, 0, 0))
    # head: a fish-headed priest with a tall coral mitre and dangling feelers
    h = V((0, 1.35, 7.9))
    r.put("Head", sphere(0.75, 0.85, 0.8), "Head", "SCALE", h)
    r.put("Head", loft([(0, 0.5, 0.45), (0.5, 0.42, 0.36), (0.8, 0.2, 0.18)], 10), "Snout", "SCALEDARK", h + V((0, 0.6, -0.25)), (-90, 0, 0))
    for x in (-0.35, 0.35):
        r.put("Head", sphere(0.2, 0.12, 0.17, 10, 6), "Eye", "TIDE", h + V((x, 0.68, 0.2)))
    for i, x in enumerate((-0.4, -0.15, 0.15, 0.4)):
        r.put("Head", loft([(0, 0.07, 0.07), (0.9, 0.05, 0.05, 0, 0.2), (1.5, 0.02, 0.02, 0, 0.1)], 6), "Feeler", "SCALEDARK", h + V((x, 0.7, -0.55)), (180, 0, x * 25))
    r.put("Head", loft([(0, 0.7, 0.6), (0.9, 0.62, 0.42), (1.8, 0.3, 0.15), (2.3, 0.04, 0.04)], 14), "Mitre", "CORAL", h + V((0, -0.1, 0.55)))
    r.put("Head", tube([(h.z + 0.55, 0.72, 0.62), (h.z + 0.8, 0.7, 0.6)], 0.06, 20, 3), "MitreBand", "PEARL")
    r.put("Head", sphere(0.22, n=10, rings=6), "MitreGem", "TIDE", h + V((0, 0.6, 1.2)))
    for s, n in ((-1, "L"), (1, "R")):
        sh, el = V(r.joints["Arm" + n][1]), V(r.joints["Fore" + n][1])
        wr = el + V((s * 0.1, 0.4, -1.7))
        r.seg("Arm" + n, sh, el, 0.48, 0.44, "BRINE", "Sleeve")
        r.ball("Arm" + n, sh, 0.55, "CORALDARK", "Shoulder")
        r.seg("Fore" + n, el, wr, 0.42, 0.55, "BRINE", "Cuff")
        r.put("Fore" + n, sphere(0.32, 0.26, 0.34), "Hand", "SCALEDARK", wr + V((0, 0, -0.2)))
        hp, kn = V(r.joints["Leg" + n][1]), V(r.joints["Shin" + n][1])
        r.seg("Leg" + n, hp, kn, 0.4, 0.34, "SCALEDARK", "Thigh")
        r.seg("Shin" + n, kn, V((kn.x, 0, 0.3)), 0.32, 0.26, "SCALEDARK", "Shin")
        r.put("Shin" + n, loft([(0, 0.45, 0.08), (0.8, 0.55, 0.06), (1.2, 0.12, 0.03)], 6), "Flipper", "CORALDARK", (kn.x, 0.1, 0.12), (-90, 0, 0))
    # trident in the right hand
    wr = V(r.joints["ForeR"][1]) + V((0.1, 0.4, -1.8))
    r.put("ForeR", cyl(0.12, 8.0, 8), "Shaft", "BRONZE", wr + V((0, 0, 1.2)))
    for x in (-0.55, 0.0, 0.55):
        r.put("ForeR", cone(0.16, 1.3 if x == 0 else 1.0, 4), "Prong", "PEARL", wr + V((x, 0, 5.4 + (0.2 if x == 0 else 0))))
    r.put("ForeR", box(1.3, 0.2, 0.2, 0.06), "Guard", "BRONZE", wr + V((0, 0, 5.2)))
    r.put("ForeR", sphere(0.3, n=10, rings=6), "Gem", "TIDE", wr + V((0, 0, 5.0)))
    rest = {"ArmR": (20, 0, 6), "ForeR": (-30, 0, 0), "ArmL": (10, 0, -8), "ForeL": (-35, 0, 0)}
    r.anim("Idle", 3.0, [
        (0.0, rest),
        (1.5, dict(rest, Torso=(4, 0, 0, 0, 0, -0.08), Head=(-6, 0, 4), ArmL=(16, 0, -12))),
        (3.0, rest),
    ], priority=0)
    r.anim("Walk", 1.7, walk_keys(1.7, 20, 28, 8, bob=0.2, sway=4, armbend=-25,
        extra=lambda i, s, l: {"ArmR": (20, 0, 6), "ForeR": (-30, 0, 0)}))
    r.anim("Attack", 1.4, [
        (0.0, rest),
        (0.5, {"Torso": (-12, 0, 18), "ArmR": (150, 0, -10), "ForeR": (-30, 0, 0), "ArmL": (40, 0, -20)}),
        (0.65, {"Torso": (22, 0, -12, 0, 0.3, -0.15), "ArmR": (70, 0, 10), "ForeR": (-5, 0, 0), "Head": (10, 0, 0)}),
        (1.4, rest),
    ], loop=False, priority=2)
    # Undertow: plant the trident, water rings out
    plant = {"Torso": (18, 0, 0, 0, 0, -0.4), "ArmR": (60, 0, 0), "ForeR": (-10, 0, 0), "ArmL": (60, 0, -10), "ForeL": (-20, 0, 0), "Head": (12, 0, 0)}
    raise_ = {"Torso": (-14, 0, 0, 0, 0, 0.2), "ArmR": (165, 0, -5), "ForeR": (-15, 0, 0), "ArmL": (150, 0, -20), "ForeL": (-10, 0, 0), "Head": (-20, 0, 0)}
    r.anim("Undertow", 2.4, [(0.0, rest), (1.0, raise_), (1.25, raise_), (1.4, plant), (1.9, plant), (2.4, rest)], loop=False, priority=2)
    # Geyser: arms spread, call water up from the floor
    spread = {"ArmR": (90, 0, 70), "ArmL": (90, 0, -70), "ForeR": (-10, 0, 0), "ForeL": (-10, 0, 0), "Head": (-25, 0, 0), "Torso": (-10, 0, 0, 0, 0, 0.15)}
    r.anim("Geyser", 2.2, [(0.0, rest), (0.8, spread), (1.3, dict(spread, Root=(0, 0, 0, 0, 0, 0.3))), (1.5, plant), (2.2, rest)], loop=False, priority=2)
    # Breaker: a sweeping thrust that sends a wave forward
    r.anim("Breaker", 1.8, [(0.0, rest),
        (0.6, {"Torso": (-10, 0, 40), "ArmR": (100, 0, -40), "ForeR": (-60, 0, 0), "ArmL": (40, 0, -30)}),
        (0.9, {"Torso": (25, 0, -30, 0, 0.6, -0.2), "ArmR": (90, 0, 30), "ForeR": (0, 0, 0), "Head": (10, 0, -10)}),
        (1.3, {"Torso": (20, 0, -20, 0, 0.4, -0.15), "ArmR": (80, 0, 20)}),
        (1.8, rest)], loop=False, priority=2)
    return dict(hrp=(4.0, 3.6, 3.0), hip=3.6, walkSpeed=10)

# ------------------------------------------------------------------ Leviathan Matriarch (boss)
def matriarch(r):
    # a serpent body coiled under a scaled, four-armed upper body; front faces +Y
    r.joint("Root", None, (0, 0, 2.2))
    r.joint("Tail1", "Root", (0, -2.6, 1.6))
    r.joint("Tail2", "Tail1", (0, -5.4, 1.2))
    r.joint("Tail3", "Tail2", (0, -8.0, 0.9))
    r.joint("Torso", "Root", (0, 0.4, 4.6))
    r.joint("Head", "Torso", (0, 1.2, 10.4))
    r.joint("Jaw", "Head", (0, 2.4, 10.0))
    for s, n in ((-1, "L"), (1, "R")):
        r.joint("Arm" + n, "Torso", (s * 2.5, 0.7, 9.2))
        r.joint("Fore" + n, "Arm" + n, (s * 4.4, 1.4, 7.0))
        r.joint("Tent" + n, "Torso", (s * 1.8, -0.4, 6.4))
        r.joint("Tent" + n + "b", "Tent" + n, (s * 4.2, 0.8, 5.0))
    # serpent coils (big, scaled, with a pale belly and a spined crest)
    segs = [("Root", V((0, 1.0, 1.9)), V((0, -2.6, 1.6)), 2.0, 1.8), ("Tail1", V((0, -2.6, 1.6)), V((0, -5.4, 1.2)), 1.8, 1.4),
            ("Tail2", V((0, -5.4, 1.2)), V((0, -8.0, 0.9)), 1.4, 1.0), ("Tail3", V((0, -8.0, 0.9)), V((0, -11.0, 0.7)), 1.0, 0.25)]
    for j, a, b, r0, r1 in segs:
        r.seg(j, a, b, r0, r1, "SCALE", "Coil", 14)
        r.seg(j, a + V((0, 0, -r0 * 0.35)), b + V((0, 0, -r1 * 0.35)), r0 * 0.8, r1 * 0.8, "BELLY", "Belly", 12)
        d = b - a
        for k in range(3):
            p = a + d * (0.2 + 0.3 * k)
            rr = r0 + (r1 - r0) * (0.2 + 0.3 * k)
            r.put(j, loft([(0, 0.35 * rr, 0.08), (0.9 * rr, 0.2 * rr, 0.05), (1.3 * rr, 0.0, 0.0)], 6), "Crest", "CORALDARK", p + V((0, 0, rr * 0.9)), (-25, 0, 0))
    r.put("Tail3", loft([(0, 0.8, 0.12), (1.4, 1.4, 0.08), (2.0, 0.2, 0.02)], 8), "TailFin", "CORAL", (0, -11.0, 0.7), (90, 0, 0))
    # upper body
    r.put("Torso", loft([(3.4, 1.9, 1.6, 0, 0.3), (5.5, 2.3, 1.8, 0, 0.4), (7.8, 2.6, 1.9, 0, 0.6), (9.4, 2.0, 1.6, 0, 0.8), (10.0, 1.0, 0.9, 0, 0.9)], 16), "Body", "SCALE")
    r.put("Torso", loft([(4.0, 1.5, 0.5, 0, 1.6), (8.5, 1.8, 0.5, 0, 1.9)], 14), "Belly", "BELLY")
    for i in range(5):
        r.put("Torso", torus(1, 0.12, 18, 5, arc=0.5), "Plate", "SCALEDARK", (0, 0.6, 5.0 + i * 0.9), (0, 0, 90), (2.2 - abs(i - 2) * 0.1, 1.7, 1))
    for i in range(6):
        r.put("Torso", loft([(0, 0.4, 0.1), (1.6, 0.2, 0.05), (2.4, 0, 0)], 6), "Spine", "CORALDARK", (0, -1.4, 6.0 + i * 0.75), (-50 + i * 4, 0, 0))
    for i in range(8):
        a = i * 0.8
        r.put("Torso", sphere(0.22, n=8, rings=5), "Glow", "BIO", (math.cos(a) * 2.2, 0.6 + math.sin(a) * 0.9, 5.0 + i * 0.5))
    # crowned eel head with a hinged jaw and rows of teeth
    h = V((0, 2.0, 11.2))
    r.put("Head", loft([(0, 1.3, 1.1), (1.6, 1.4, 1.1), (3.0, 0.9, 0.7), (3.6, 0.4, 0.35)], 14), "Head", "SCALE", h + V((0, -1.6, 0)), (-90, 0, 0))
    r.put("Head", box(2.6, 2.6, 0.3, 0.15), "Brow", "SCALEDARK", h + V((0, -0.2, 0.95)), (-8, 0, 0))
    for x in (-0.85, 0.85):
        r.put("Head", sphere(0.38, 0.3, 0.3, 12, 8), "Eye", "TIDE", h + V((x, 0.6, 0.55)))
    for i in range(7):
        a = (i - 3) * 0.32
        r.put("Head", cone(0.25, 1.6 + (1.0 if i == 3 else 0.4 * (i % 2)), 5), "Crown", "PEARL", h + V((math.sin(a) * 1.2, -0.8, 1.3 + math.cos(a) * 0.2)), (-20, math.degrees(a) * 0.6, 0))
    for i in range(8):
        r.put("Head", cone(0.12, 0.5, 3), "Tooth", "PEARL", h + V((-0.95 + i * 0.27, 1.45 - abs(i - 3.5) * 0.12, -0.45)), (180, 0, 0))
    r.put("Jaw", loft([(0, 1.1, 0.4), (1.8, 0.9, 0.3), (2.6, 0.4, 0.15)], 12), "Jaw", "SCALEDARK", (0, 0.9, 10.0), (-95, 0, 0))
    for i in range(6):
        r.put("Jaw", cone(0.1, 0.45, 3), "Fang", "PEARL", (-0.7 + i * 0.28, 2.6 - abs(i - 2.5) * 0.15, 10.05))
    for x in (-1.2, 1.2):
        for k in range(3):
            r.put("Head", loft([(0, 0.12, 0.12), (1.2, 0.08, 0.08, 0, 0.4), (2.2, 0.03, 0.03, 0, 0.2)], 6), "Barbel", "SCALEDARK", h + V((x, 1.3 - k * 0.3, -0.6)), (160, 0, x * 20))
    # arms with webbed claws
    for s, n in ((-1, "L"), (1, "R")):
        sh, el = V(r.joints["Arm" + n][1]), V(r.joints["Fore" + n][1])
        wr = el + V((s * 0.6, 1.8, -1.6))
        r.seg("Arm" + n, sh, el, 0.8, 0.65, "SCALE", "Upper", 12)
        r.ball("Arm" + n, sh, 1.0, "SCALEDARK", "Shoulder")
        r.seg("Fore" + n, el, wr, 0.6, 0.5, "SCALE", "Fore", 12)
        r.put("Fore" + n, loft([(0, 0.4, 0.1), (1.0, 0.7, 0.08), (1.5, 0.2, 0.03)], 8), "Web", "CORALDARK", el + V((s * 0.4, 0.4, -0.3)), (180, 0, s * 30))
        for c in (-0.4, 0.0, 0.4):
            r.put("Fore" + n, cone(0.16, 1.1, 4), "Claw", "PEARL", wr + V((c, 0.5, -0.4)), (150, 0, c * 30))
        # back tentacles: long tapering suckered lofts
        a, b = V(r.joints["Tent" + n][1]), V(r.joints["Tent" + n + "b"][1])
        r.seg("Tent" + n, a, b, 0.75, 0.55, "CORALDARK", "Tentacle", 12)
        tip = b + V((s * 3.0, 2.2, -4.2))
        r.seg("Tent" + n + "b", b, tip, 0.55, 0.08, "CORALDARK", "TentacleTip", 12)
        for k in range(5):
            p = b + (tip - b) * (0.12 + 0.18 * k)
            r.put("Tent" + n + "b", sphere(0.2 - 0.025 * k, n=8, rings=4), "Sucker", "CORAL", p + V((0, 0, -0.35 + 0.05 * k)))
    rest = {"ArmL": (10, 0, -6), "ArmR": (10, 0, 6), "TentL": (0, 0, 0), "TentR": (0, 0, 0)}
    def sway(ph, amp=1.0, slide=0.0):
        a = math.sin(ph * 2 * math.pi)
        c = math.cos(ph * 2 * math.pi)
        return {"Tail1": (0, 0, 14 * a * amp), "Tail2": (0, 0, -20 * c * amp), "Tail3": (0, 0, 26 * a * amp),
                "Root": (0, 0, -5 * a * amp, 0, slide * a, 0.15 * c), "Torso": (3 * c, 0, 4 * a),
                "TentL": (10 * a, 0, -8 * c), "TentR": (-10 * a, 0, 8 * c), "TentLb": (0, 15 * c, 0), "TentRb": (0, -15 * c, 0),
                "ArmL": (10, 0, -6 - 4 * a), "ArmR": (10, 0, 6 + 4 * a), "Head": (-3 * c, 0, -3 * a)}
    r.anim("Idle", 3.6, [(t * 3.6, sway(t, 0.6)) for t in (0, 0.25, 0.5, 0.75, 1.0)], priority=0)
    r.anim("Walk", 2.0, [(t * 2.0, sway(t, 1.4, 0.3)) for t in (0, 0.25, 0.5, 0.75, 1.0)])
    r.anim("Attack", 1.6, [
        (0.0, rest),
        (0.6, {"Torso": (-12, 0, 20), "ArmR": (150, 0, -20), "ForeR": (-40, 0, 0), "Head": (-10, 0, 0), "Jaw": (30, 0, 0)}),
        (0.78, {"Torso": (22, 0, -16, 0, 0.8, -0.3), "ArmR": (50, 0, 20), "ForeR": (0, 0, 0), "Head": (14, 0, 0), "Jaw": (5, 0, 0)}),
        (1.6, rest)], loop=False, priority=2)
    # Tentacles: both tentacles rise, then whip down in front
    up = {"TentL": (-80, 0, -20), "TentR": (-80, 0, 20), "TentLb": (-40, 0, 0), "TentRb": (-40, 0, 0), "Torso": (-10, 0, 0), "Head": (-14, 0, 0), "Jaw": (25, 0, 0)}
    down = {"TentL": (70, 0, 10), "TentR": (70, 0, -10), "TentLb": (30, 0, 0), "TentRb": (30, 0, 0), "Torso": (18, 0, 0, 0, 0.5, -0.3), "Head": (12, 0, 0)}
    r.anim("Tentacles", 2.2, [(0.0, rest), (0.9, up), (1.1, up), (1.25, down), (1.7, down), (2.2, rest)], loop=False, priority=2)
    # Wave: rear up, then sweep both arms across
    rear = {"Root": (0, 0, 0, 0, -0.5, 1.2), "Torso": (-18, 0, 35), "ArmL": (120, 0, -50), "ArmR": (120, 0, 60), "ForeL": (-30, 0, 0), "ForeR": (-30, 0, 0), "Head": (-20, 0, 0), "Jaw": (35, 0, 0)}
    sweep = {"Root": (0, 0, 0, 0, 0.6, -0.2), "Torso": (20, 0, -40), "ArmL": (60, 0, 40), "ArmR": (70, 0, -30), "ForeL": (0, 0, 0), "ForeR": (0, 0, 0), "Head": (10, 0, -10)}
    r.anim("Wave", 2.4, [(0.0, rest), (1.1, rear), (1.3, rear), (1.5, sweep), (1.9, sweep), (2.4, rest)], loop=False, priority=2)
    # Ink: rear back and spit
    spit0 = {"Torso": (-20, 0, 0, 0, -0.4, 0.4), "Head": (-30, 0, 0), "Jaw": (10, 0, 0), "ArmL": (40, 0, -30), "ArmR": (40, 0, 30)}
    spit1 = {"Torso": (14, 0, 0, 0, 0.4, -0.1), "Head": (20, 0, 0), "Jaw": (45, 0, 0), "ArmL": (20, 0, -20), "ArmR": (20, 0, 20)}
    r.anim("Ink", 1.9, [(0.0, rest), (0.8, spit0), (1.0, spit1), (1.4, spit1), (1.9, rest)], loop=False, priority=2)
    # Maelstrom: coil tight and spin the water
    coil = {"Tail1": (0, 0, 50), "Tail2": (0, 0, 60), "Tail3": (0, 0, 60), "Root": (0, 0, -30, 0, 0, -0.4), "Torso": (14, 0, 30),
            "ArmL": (80, 0, -60), "ArmR": (80, 0, 60), "TentL": (30, 0, -50), "TentR": (30, 0, 50), "Head": (10, 0, 0)}
    burst = {"Root": (0, 0, 30, 0, 0, 0.8), "Torso": (-20, 0, -30), "ArmL": (140, 0, -80), "ArmR": (140, 0, 80),
             "TentL": (-50, 0, -60), "TentR": (-50, 0, 60), "Head": (-30, 0, 0), "Jaw": (40, 0, 0)}
    r.anim("Maelstrom", 2.8, [(0.0, rest), (1.3, coil), (1.6, coil), (1.8, burst), (2.3, burst), (2.8, rest)], loop=False, priority=2)
    r.anim("Summon", 2.2, [(0.0, rest), (0.9, dict(rear, Root=(0, 0, 0, 0, 0, 0.6))), (1.4, dict(rear, Jaw=(50, 0, 0))), (2.2, rest)], loop=False, priority=2)
    return dict(hrp=(6.0, 6.0, 5.0), hip=2.6, walkSpeed=8)

BOSSES = [("Tidecaller", tidecaller), ("Matriarch", matriarch)]

# ------------------------------------------------------------------ attack meshes
def fx_props():
    out = []
    def prop(name, x):
        e = bpy.data.objects.new(name, None)
        e.location = (x, 0, 0)
        G["SC"].collection.objects.link(e)
        G["emit"].__globals__["ROOT"] = e
        G["emit"](box(0.05, 0.05, 0.05), "Origin", "STONE", (0, 0, 0))
        out.append(name)
        return e
    emit = lambda *a, **k: G["emit"](*a, **k)
    # a column of water bursting up (radius ~2, 12 tall), foam crown
    prop("WaterSpout", 0)
    lv = [(z, 1.6 + 0.35 * math.sin(z * 1.3), 1.6 + 0.35 * math.cos(z * 1.1)) for z in [i * 1.0 for i in range(12)]] + [(12.5, 0.4, 0.4)]
    emit(loft(lv, 14), "Column", "TIDE", (0, 0, 0))
    for i in range(8):
        a = i * math.tau / 8
        emit(sphere(0.7, n=8, rings=5), "Foam", "PEARL", (math.cos(a) * 1.6, math.sin(a) * 1.6, 11.8 + (i % 2) * 0.5))
    emit(torus(2.0, 0.35, 20, 6), "Splash", "PEARL", (0, 0, 0.3))
    # a giant tentacle slamming out of the floor (rests lying along +Y)
    prop("Tentacle", 6)
    lv = [(0, 1.4, 1.2), (3, 1.3, 1.1), (6, 1.0, 0.9), (9, 0.7, 0.6), (11.5, 0.35, 0.3), (13, 0.05, 0.05)]
    emit(loft(lv, 12), "Arm", "CORALDARK", (0, 0, 0.6), (-90, 0, 0))
    for k in range(8):
        emit(sphere(0.45 - 0.04 * k, 0.45 - 0.04 * k, 0.2, 8, 4), "Sucker", "CORAL", (0, 1.0 + k * 1.5, 0.05))
    # a blob of ink (radius ~1.5) with a trailing drip
    prop("InkBlob", 12)
    emit(sphere(1.5, 1.4, 1.3, 14, 8), "Blob", "INK", (0, 0, 0))
    for i in range(6):
        a = i * 1.05
        emit(sphere(0.5, n=8, rings=5), "Glob", "INK", (math.cos(a) * 1.3, math.sin(a) * 1.3, -0.3 + (i % 2) * 0.5))
    emit(sphere(0.35, n=8, rings=5), "Glint", "BIO", (0.5, -0.6, 0.8))
    # an ink pool left where it lands (radius 1, flat)
    prop("InkPool", 16)
    emit(cyl(1.0, 0.08, 28), "Pool", "INK", (0, 0, 0.04))
    for i in range(7):
        a = i * 0.9
        emit(cyl(0.3, 0.08, 10), "Splat", "INK", (math.cos(a) * 1.05, math.sin(a) * 1.05, 0.04))
    # a wall of water (unit footprint: 1 wide along X, 1 deep, curls forward toward +Y)
    prop("WaveCrest", 20)
    lv = [(-0.5, 0.0, 0.5), (0.0, 0.3, 0.45), (0.5, 0.7, 0.3), (0.8, 0.95, 0.1)]
    for i in range(10):
        x = -4.5 + i
        emit(box(1.05, 1.0, 3.0, 0.2), "Wall", "TIDE", (x, 0, 1.5))
        emit(loft([(0, 0.55, 0.3), (0.5, 0.6, 0.4), (0.9, 0.3, 0.2)], 8), "Curl", "TIDE", (x, 0.2, 3.0), (-60, 0, 0))
        emit(sphere(0.45, n=8, rings=5), "Foam", "PEARL", (x, 0.55, 3.4))
    # a whirlpool ring (radius 1, flat spiral arms) for Maelstrom / Undertow
    prop("Whirlpool", 34)
    for k in range(4):
        start = k * math.tau / 4
        pts = 18
        for i in range(pts):
            t = i / pts
            a = start + t * math.pi * 1.2
            rr = 0.25 + 0.75 * t
            emit(box(0.16, 0.08, 0.06), "Swirl", "TIDE" if k % 2 else "PEARL", (math.cos(a) * rr, math.sin(a) * rr, 0.05), (0, 0, math.degrees(a) + 90))
    return out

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
    for i, (name, fn) in enumerate(BOSSES):
        r = Rig(name, i * 20.0)
        r.info = fn(r)
        RIGS[name] = r
        E["RIGS"][name] = r
    order = ["Idle", "Walk", "Attack"] + sorted({a[0] for r in RIGS.values() for a in r.anims} - {"Idle", "Walk", "Attack"})
    E["key_timeline"].__globals__  # (key_timeline only keys a fixed list; keep it for Idle/Walk/Attack previews)
    E["key_timeline"](sc)
    fx = bpy.data.scenes.get(FX_SCENE) or bpy.data.scenes.new(FX_SCENE)
    for o in list(fx.objects):
        bpy.data.objects.remove(o, do_unlink=True)
    G["SC"] = fx
    G["emit"].__globals__["SC"] = fx
    props = fx_props()
    print("bosses:", len(RIGS), "fx:", props)
    return sc, fx

def export_scene(sc, path):
    win = bpy.context.window
    prev = win.scene
    win.scene = sc
    try:
        for o in sc.objects:
            o.select_set(True)
        bpy.ops.export_scene.gltf(filepath=path, export_format="GLB", use_selection=True, use_active_scene=True, export_apply=True, export_animations=False)
    finally:
        win.scene = prev

def export(sc, fx):
    for r in RIGS.values():
        for j, o in r.objs.items():
            if o.animation_data:
                o.animation_data.action = None
            o.rotation_euler = (0, 0, 0)
            par = r.joints[j][0]
            o.location = r.joints[j][1] - r.joints[par][1] if par else r.joints[j][1]
    bpy.context.view_layer.update()
    export_scene(sc, os.path.join(OUT, "HallsBosses.glb"))
    export_scene(fx, os.path.join(OUT, "HallsBossFX.glb"))
    rigs = {}
    n = 0
    for r in RIGS.values():
        rigs[r.name] = {"joints": [[j, par or "", [round(v, 3) for v in E["to_rbx_vec"](p)]] for j, (par, p) in r.joints.items()],
                        "hrp": list(r.info["hrp"]), "hip": r.info["hip"], "walkSpeed": r.info["walkSpeed"], "anims": [a[0] for a in r.anims]}
        for a in r.anims:
            E["write_anim"](r, a)
            n += 1
    with open(os.path.join(ANIM_OUT, "halls_bosses.json"), "w") as f:
        json.dump(rigs, f)
    E["key_timeline"](sc)
    print("exported bosses, anims", n)
    return rigs

if __name__ == "__main__":
    export(*build())
