# Crypt of Ash bosses: The Sexton (miniboss) and Vael, the Necromancer (final boss), plus the
# meshes their attacks use (telegraph shapes, thrown gravestone, skull meteor, bone spikes,
# soul pillar, shock ring). Reuses the rig/animation plumbing of build_crypt_enemies.py.
# export() writes CryptBosses.glb, BossFX.glb, ../Enemies/<Boss>_<Anim>.rbxmx and bosses.json.
import bpy, math, os, json, runpy, io, contextlib
from mathutils import Vector, Euler

E = runpy.run_path(os.path.expanduser("~/Documents/GitHub/DungeonDelver-assets/CryptGear/build_crypt_enemies.py"), run_name="lib")
G = E["G"]
Rig, biped, walk_keys, pose_at = E["Rig"], E["biped"], E["walk_keys"], E["pose_at"]
loft, tube, box, sphere, cyl, cone, torus = (G[k] for k in ("loft", "tube", "box", "sphere", "cyl", "cone", "torus"))
V = Vector
OUT = E["OUT"]
ANIM_OUT = E["ANIM_OUT"]
SCENE, FX_SCENE = "CryptBosses", "BossFX"

# ------------------------------------------------------------------ The Sexton (miniboss)
def sexton(r):
    biped(r, hip=4.0, legx=0.85, knee=2.1, shoulder=7.0, shx=1.75, elbow=5.2, neck=7.3, lean=1.0, spine=4.6)
    # hips, leather apron, belt with a hanging soul-lantern
    r.put("Root", loft([(3.5, 1.25, 0.95), (4.2, 1.3, 1.0), (4.7, 1.2, 0.92)], 14), "Hips", "LEATHERDARK")
    r.put("Root", box(1.7, 0.12, 2.8, 0.05), "Apron", "LEATHER", (0, 1.0, 3.0), (-6, 0, 0))
    r.put("Root", torus(1, 0.12, 18, 5), "Belt", "ASHIRON", (0, 0, 4.2), (0, 0, 0), (1.32, 1.02, 1))
    r.put("Root", box(0.5, 0.15, 0.45, 0.04), "Buckle", "BRONZE", (0, 1.05, 4.2))
    lp = V((-1.35, 0.3, 3.4))
    r.put("Root", cyl(0.32, 0.1, 8), "LanternTop", "ASHIRON", lp + V((0, 0, 0.4)))
    r.put("Root", cyl(0.25, 0.65, 8), "Lantern", "SOUL", lp)
    r.put("Root", cyl(0.34, 0.1, 8), "LanternBase", "ASHIRON", lp + V((0, 0, -0.38)))
    for i in range(3):
        r.put("Root", torus(0.14, 0.045, 8, 4), "Chain", "RUST", V((1.3, 0.2, 3.9 - i * 0.28)), (0, 90 * (i % 2), 0))
    # huge hunched coat with patches and a hump
    r.put("Torso", loft([(4.4, 1.2, 0.9, 0, 0), (5.4, 1.55, 1.05, 0, 0.3), (6.4, 1.7, 1.12, 0, 0.7), (7.1, 1.35, 0.95, 0, 1.0), (7.45, 0.75, 0.62, 0, 1.1)], 16), "Coat", "LEATHERDARK")
    r.put("Torso", sphere(1.2, 0.9, 1.0), "Hump", "LEATHERDARK", (0, -0.15, 6.6))
    for x, z in ((-0.8, 5.6), (0.9, 6.3), (0.2, 4.9)):
        r.put("Torso", box(0.6, 0.1, 0.55, 0.03), "Patch", "CLOTHASH", (x, 1.12 + (z - 4.9) * 0.25, z), (-15, 0, 0))
    r.put("Torso", torus(1, 0.22, 18, 6), "Scarf", "CLOTHGREEN", (0, 1.05, 7.2), (12, 0, 0), (0.9, 0.75, 1))
    r.put("Torso", box(0.5, 0.15, 1.4), "ScarfTail", "CLOTHGREEN", (0.4, 1.5, 6.4), (-20, 0, -10))
    # burlap mask, stitched mouth, wide hat
    h = V((0, 1.65, 7.75))
    r.put("Head", sphere(0.78, 0.82, 0.85), "Sack", "LINEN", h)
    for x in (-0.28, 0.28):
        r.put("Head", sphere(0.14, 0.06, 0.12, 8, 4), "Eye", "SOUL", h + V((x, 0.78, 0.12)))
    for i in range(5):
        r.put("Head", box(0.04, 0.05, 0.22), "Stitch", "CHAR", h + V((-0.24 + i * 0.12, 0.8, -0.3)))
    r.put("Head", box(0.55, 0.04, 0.04), "Mouth", "CHAR", h + V((0, 0.82, -0.3)))
    r.put("Head", torus(1, 0.06, 14, 4), "Tie", "LEATHERDARK", h + V((0, 0, -0.55)), (0, 0, 0), (0.6, 0.65, 1))
    r.put("Head", cyl(1.7, 0.12, 20), "Brim", "CHAR", h + V((0, -0.05, 0.72)), (-8, 0, 0))
    r.put("Head", cyl(0.8, 1.0, 14, 0.7), "Crown", "CHAR", h + V((0, -0.1, 1.25)), (-8, 0, 0))
    r.put("Head", torus(0.78, 0.07, 16, 4), "Band", "CLOTHRED", h + V((0, -0.08, 0.92)), (-8, 0, 0))
    # arms and big hands
    for s, n in ((-1, "L"), (1, "R")):
        sh, el = V(r.joints["Arm" + n][1]), V(r.joints["Fore" + n][1])
        wr = el + V((s * 0.1, 0.45, -1.8))
        r.seg("Arm" + n, sh, el, 0.55, 0.45, "LEATHERDARK", "Sleeve", 10)
        r.ball("Arm" + n, sh, 0.62, "LEATHERDARK", "Shoulder")
        r.seg("Fore" + n, el, wr, 0.45, 0.38, "LEATHERDARK", "Sleeve", 10)
        r.put("Fore" + n, torus(0.4, 0.1, 12, 4), "Cuff", "CLOTHASH", wr, (0, 0, 0))
        r.put("Fore" + n, sphere(0.5, 0.42, 0.55), "Hand", "FLESHDARK", wr + V((0, 0.08, -0.45)))
    # the shovel: held in the right hand, reaching down and forward
    hand = V(r.joints["ForeR"][1]) + V((0.1, 0.5, -2.25))
    d = V((0, 0.8, -0.6)).normalized()
    a, b = hand - d * 2.2, hand + d * 4.6
    r.seg("ForeR", a, b, 0.16, 0.16, "WOODDARK", "Shaft", 8)
    r.put("ForeR", box(0.9, 0.25, 0.25), "Grip", "WOODDARK", a)
    q = V((0, 0, 1)).rotation_difference(d).to_euler()
    rot = [math.degrees(v) for v in q]
    blade = b + d * 1.1
    r.put("ForeR", box(1.9, 0.16, 2.3, 0.06), "Blade", "IRON", blade, rot)
    r.put("ForeR", box(1.95, 0.2, 0.25), "Edge", "RUST", blade + d * 1.1, rot)
    r.put("ForeR", box(0.5, 0.3, 0.9), "Socket", "ASHIRON", b, rot)
    # thick legs, big boots
    for s, n in ((-1, "L"), (1, "R")):
        hp, kn = V(r.joints["Leg" + n][1]), V(r.joints["Shin" + n][1])
        r.seg("Leg" + n, hp, kn, 0.62, 0.52, "LEATHERDARK", "Thigh", 10)
        r.seg("Shin" + n, kn, V((kn.x, 0.1, 0.6)), 0.5, 0.46, "LEATHERDARK", "Shin", 10)
        r.put("Shin" + n, box(1.15, 1.7, 0.7, 0.18), "Boot", "LEATHER", (kn.x, 0.4, 0.35))
        r.put("Shin" + n, torus(0.52, 0.08, 12, 4), "BootTop", "LEATHERDARK", (kn.x, 0.1, 1.2))
    r.anim("Idle", 2.6, [
        (0.0, {"Torso": (0, 0, 0), "Head": (0, 0, -8), "ArmR": (6, 0, 4), "ArmL": (4, 0, -6)}),
        (1.3, {"Torso": (4, 0, 0, 0, 0, -0.12), "Head": (4, 0, 8), "ArmR": (10, 0, 6), "ArmL": (8, 0, -8), "Root": (0, 0, 0, 0, 0, -0.08)}),
        (2.6, {"Torso": (0, 0, 0), "Head": (0, 0, -8), "ArmR": (6, 0, 4), "ArmL": (4, 0, -6)}),
    ], priority=0)
    r.anim("Walk", 1.6, walk_keys(1.6, 24, 34, 12, bob=0.3, sway=6,
        extra=lambda i, s, l: {"ArmR": (10 - 6 * s, 0, 6), "ForeR": (-12, 0, 0), "Torso": (6, 0, -8 * s), "Head": (0, 0, 6 * s)}))
    r.anim("Attack", 1.3, [
        (0.0, {}),
        (0.45, {"Torso": (-10, 0, 30), "ArmR": (60, 0, 70), "ForeR": (-30, 0, 0)}),
        (0.65, {"Torso": (16, 0, -30), "ArmR": (70, 0, -40), "ForeR": (-6, 0, 0)}),
        (0.9, {"Torso": (12, 0, -24), "ArmR": (55, 0, -30)}),
        (1.3, {}),
    ], loop=False, priority=2)
    # Grave Slam: shovel raised high with both hands, brought down at 1.4
    up = {"Torso": (-22, 0, 0), "ArmR": (175, 0, -25), "ForeR": (-30, 0, 0), "ArmL": (170, 0, 25), "ForeL": (-35, 0, 0), "Head": (-20, 0, 0), "Root": (0, 0, 0, 0, -0.3, 0.3)}
    down = {"Torso": (40, 0, 0, 0, 0.4, -0.6), "ArmR": (60, 0, -10), "ForeR": (-5, 0, 0), "ArmL": (55, 0, 10), "ForeL": (-10, 0, 0), "Head": (18, 0, 0),
            "Root": (0, 0, 0, 0, 0.3, -0.7), "LegR": (40, 0, 0), "ShinR": (-60, 0, 0), "LegL": (-10, 0, 0), "ShinL": (-40, 0, 0)}
    r.anim("Slam", 2.4, [(0.0, {}), (1.0, up), (1.25, up), (1.4, down), (1.9, down), (2.4, {})], loop=False, priority=2)
    # Gravestone Toss: reach down, heave up over the shoulder, throw at 1.0
    r.anim("Toss", 1.8, [
        (0.0, {}),
        (0.4, {"Torso": (45, 0, 0, 0, 0.3, -0.5), "Root": (0, 0, 0, 0, 0, -0.6), "ArmL": (80, 0, 10), "ArmR": (75, 0, -10), "LegR": (40, 0, 0), "ShinR": (-70, 0, 0), "LegL": (40, 0, 0), "ShinL": (-70, 0, 0)}),
        (0.8, {"Torso": (-25, 0, -20), "ArmL": (170, 0, 30), "ForeL": (-60, 0, 0), "ArmR": (40, 0, 20), "Head": (-15, 0, 0)}),
        (1.0, {"Torso": (30, 0, 15, 0, 0.3, 0), "ArmL": (60, 0, -10), "ForeL": (0, 0, 0), "ArmR": (20, 0, 20), "Head": (10, 0, 0)}),
        (1.8, {}),
    ], loop=False, priority=2)
    # Shovel Sweep: wind back to the right, sweep across at 0.9
    r.anim("Sweep", 1.7, [
        (0.0, {}),
        (0.7, {"Torso": (0, 0, 55), "Root": (0, 0, 20), "ArmR": (70, 0, 85), "ForeR": (-20, 0, 0), "ArmL": (60, 0, 40)}),
        (0.9, {"Torso": (10, 0, -60), "Root": (0, 0, -25), "ArmR": (70, 0, -55), "ForeR": (-5, 0, 0), "ArmL": (60, 0, -10)}),
        (1.2, {"Torso": (8, 0, -55), "Root": (0, 0, -20), "ArmR": (60, 0, -50)}),
        (1.7, {}),
    ], loop=False, priority=2)
    return dict(hrp=(4.0, 3.6, 3.0), hip=3.6, walkSpeed=10)

# ------------------------------------------------------------------ Vael, the Necromancer
def necromancer(r):
    r.joint("Root", None, (0, 0, 3.2))
    r.joint("Torso", "Root", (0, 0, 3.8))
    r.joint("Head", "Torso", (0, 0.2, 7.7))
    for s, n in ((-1, "L"), (1, "R")):
        r.joint("Arm" + n, "Torso", (s * 1.6, 0.05, 7.0))
        r.joint("Fore" + n, "Arm" + n, (s * 1.9, 0.35, 5.3))
        r.joint("Wing" + n, "Torso", (s * 0.7, -0.95, 6.8))
    # floating robe: tattered hem, soul wisps beneath
    r.put("Root", loft([(0.9, 2.0, 1.75), (1.9, 1.7, 1.45), (3.0, 1.35, 1.05), (4.1, 1.15, 0.85)], 18), "Robe", "CHAR")
    for i in range(12):
        a = i * math.tau / 12
        ln = 0.9 + 0.5 * ((i * 7) % 3) / 2
        r.put("Root", box(0.85, 0.1, ln), "Tatter", "CLOTHGREEN" if i % 3 == 0 else "CHAR",
              (1.9 * math.cos(a), 1.65 * math.sin(a), 0.95 - ln / 2), (0, 0, math.degrees(a) + 90))
    for i in range(6):
        a = i * math.tau / 6 + 0.3
        r.put("Root", cone(0.25, 1.1, 5), "Wisp", "SOUL", (1.2 * math.cos(a), 1.0 * math.sin(a), 0.6), (180, 0, 0))
    r.put("Root", torus(1, 0.1, 22, 5), "Sash", "CLOTHRED", (0, 0, 3.9), (0, 0, 0), (1.18, 0.88, 1))
    # chest: open robe over a glowing ribcage, skull mantle, high collar
    r.put("Torso", loft([(3.8, 1.15, 0.85), (5.0, 1.35, 0.95), (6.4, 1.6, 1.05), (7.2, 1.0, 0.75)], 16), "Chest", "CHAR")
    r.put("Torso", sphere(0.6, 0.35, 0.8), "Heart", "SOUL", (0, 0.95, 5.6))
    for i in range(5):
        r.put("Torso", torus(1, 0.09, 14, 5, arc=0.38), "Rib", "BONE", (0, 0.1, 4.9 + i * 0.38), (0, 0, 22), (1.05, 0.95, 1))
    r.put("Torso", box(0.2, 0.15, 2.0), "Sternum", "BONE", (0, 1.0, 5.7))
    r.put("Torso", loft([(7.0, 1.3, 1.0, 0, -0.1), (7.8, 1.15, 0.95, 0, -0.3), (8.6, 1.25, 1.0, 0, -0.5)], 16, cap0=False, cap1=False), "Collar", "CLOTHGREEN")
    for i, (x, y) in enumerate(((-1.55, 0.2), (-0.9, 0.65), (0.0, 0.85), (0.9, 0.65), (1.55, 0.2))):
        r.skull("Torso", (x, y, 7.25), 0.55, "BONE", "SOUL", (0, 0, -x * 25))
    # head: skull under a deep hood with a crown of bone
    r.skull("Head", (0, 0.45, 8.05), 1.25, "BONE", "SOUL")
    r.put("Head", loft([(7.4, 0.95, 0.95, 0, 0.1), (8.3, 1.0, 1.0, 0, 0.05), (9.1, 0.7, 0.75, 0, -0.25), (9.6, 0, 0, 0, -0.75)], 14, cap0=False), "Hood", "CHAR")
    r.put("Head", torus(0.78, 0.09, 18, 5), "Crown", "BONEDARK", (0, 0.2, 9.0), (-12, 0, 0))
    for i in range(7):
        a = math.pi * (0.15 + 0.7 * i / 6)
        r.put("Head", cone(0.12, 0.6 + 0.35 * (i == 3), 4), "CrownSpike", "BONE", (0.78 * math.cos(a), 0.2 + 0.7 * math.sin(a) * 0.5, 9.05), (-10, 0, 0))
    # arms: wide bell sleeves, a soulfire left hand
    for s, n in ((-1, "L"), (1, "R")):
        sh, el = V(r.joints["Arm" + n][1]), V(r.joints["Fore" + n][1])
        wr = el + V((s * 0.15, 0.5, -1.5))
        r.seg("Arm" + n, sh, el, 0.5, 0.55, "CHAR", "Sleeve", 12)
        r.seg("Fore" + n, el, wr, 0.55, 0.85, "CHAR", "Sleeve", 12)
        r.put("Fore" + n, torus(0.82, 0.07, 16, 4), "Cuff", "CLOTHGREEN", wr, (-18, 0, 0))
        r.put("Fore" + n, box(0.45, 0.4, 0.55, 0.06), "Hand", "BONE", wr + V((0, 0.1, -0.4)))
        for f in (-0.15, 0.0, 0.15):
            r.put("Fore" + n, cone(0.06, 0.5, 4), "Claw", "BONE", wr + V((f, 0.2, -0.75)), (190, 0, 0))
    r.put("ForeL", sphere(0.55), "SoulOrb", "SOUL", V(r.joints["ForeL"][1]) + V((-0.15, 0.7, -2.3)))
    # staff in the right hand: bone shaft, ring cage, skull and a great soul orb
    hand = V(r.joints["ForeR"][1]) + V((0.15, 0.6, -1.95))
    r.put("ForeR", cyl(0.17, 9.5, 8), "Staff", "BONEDARK", hand + V((0, 0, 1.3)))
    for z in (-2.5, 0.0, 3.0):
        r.put("ForeR", torus(0.25, 0.07, 10, 4), "StaffBand", "GOLD", hand + V((0, 0, z)))
    top = hand + V((0, 0, 6.3))
    r.skull("ForeR", top, 1.0, "BONE", "SOUL")
    r.put("ForeR", sphere(0.75), "StaffOrb", "SOUL", top + V((0, 0, 1.25)))
    for k in range(3):
        r.put("ForeR", torus(1.15, 0.06, 20, 4), "OrbRing", "BONEDARK", top + V((0, 0, 1.25)), (60 * k, 30, 0))
    # bone wings: three long spines fanning up and back, torn green membrane
    for s, n in ((-1, "L"), (1, "R")):
        base = V(r.joints["Wing" + n][1])
        for k, (ang, ln) in enumerate(((35, 4.5), (55, 5.5), (78, 4.2))):
            a = math.radians(ang)
            tip = base + V((s * math.sin(a) * ln, -0.9 - k * 0.3, math.cos(a) * ln * 0.9))
            r.seg("Wing" + n, base, tip, 0.18, 0.04, "BONE", "Spine", 6)
        for k, (ang, ln) in enumerate(((45, 3.6), (66, 3.4))):
            a = math.radians(ang)
            mid = base + V((s * math.sin(a) * ln * 0.5, -1.1 - k * 0.3, math.cos(a) * ln * 0.45))
            r.put("Wing" + n, box(0.9, 0.05, ln * 0.85), "Membrane", "CLOTHGREEN", mid, (0, s * ang, 0))
    # animations: it floats, so every pose bobs gently
    r.anim("Idle", 3.0, [
        (0.0, {"Root": (0, 0, 0, 0, 0, 0.0), "WingL": (0, 0, 6), "WingR": (0, 0, -6), "ArmL": (14, 0, -10), "ForeL": (-30, 0, 0)}),
        (1.5, {"Root": (0, 0, 0, 0, 0, 0.35), "WingL": (0, 0, -8), "WingR": (0, 0, 8), "ArmL": (18, 0, -14), "ForeL": (-38, 0, 0), "Head": (-6, 0, 0)}),
        (3.0, {"Root": (0, 0, 0, 0, 0, 0.0), "WingL": (0, 0, 6), "WingR": (0, 0, -6), "ArmL": (14, 0, -10), "ForeL": (-30, 0, 0)}),
    ], priority=0)
    r.anim("Walk", 1.6, [
        (0.0, {"Root": (10, 0, 0, 0, 0, 0.2), "WingL": (0, 0, 12), "WingR": (0, 0, -12), "ArmL": (-10, 0, -12)}),
        (0.8, {"Root": (10, 0, 0, 0, 0, 0.45), "WingL": (0, 0, -4), "WingR": (0, 0, 4), "ArmL": (-14, 0, -14)}),
        (1.6, {"Root": (10, 0, 0, 0, 0, 0.2), "WingL": (0, 0, 12), "WingR": (0, 0, -12), "ArmL": (-10, 0, -12)}),
    ])
    r.anim("Attack", 1.5, [
        (0.0, {}),
        (0.55, {"Torso": (-10, 0, 25), "ArmR": (120, 0, 30), "ForeR": (-30, 0, 0)}),
        (0.85, {"Torso": (20, 0, -15), "ArmR": (70, 0, -10), "ForeR": (-5, 0, 0), "Root": (0, 0, 0, 0, 0.5, 0)}),
        (1.5, {}),
    ], loop=False, priority=2)
    # Soul Nova (1.7): rise, gather, slam the staff down
    gather = {"Root": (0, 0, 0, 0, 0, 1.6), "ArmL": (60, 0, -70), "ForeL": (-40, 0, 0), "ArmR": (60, 0, 70), "ForeR": (-40, 0, 0), "WingL": (0, -20, 30), "WingR": (0, 20, -30), "Head": (-20, 0, 0), "Torso": (-12, 0, 0)}
    r.anim("Nova", 2.6, [(0.0, {}), (1.2, gather), (1.55, dict(gather, Root=(0, 0, 0, 0, 0, 2.0))),
        (1.7, {"Root": (0, 0, 0, 0, 0, -0.2), "ArmR": (40, 0, 10), "ArmL": (40, 0, -40), "Torso": (25, 0, 0), "WingL": (0, 0, -25), "WingR": (0, 0, 25), "Head": (15, 0, 0)}),
        (2.1, {"Root": (0, 0, 0, 0, 0, 0.0), "ArmR": (30, 0, 10), "Torso": (18, 0, 0)}), (2.6, {})], loop=False, priority=2)
    # Bone Spikes (1.2): stab the staff into the floor
    r.anim("Spikes", 2.0, [(0.0, {}),
        (0.9, {"ArmR": (150, 0, -10), "ForeR": (-20, 0, 0), "Torso": (-15, 0, 0), "Root": (0, 0, 0, 0, 0, 0.8), "Head": (-10, 0, 0)}),
        (1.2, {"ArmR": (55, 0, -5), "ForeR": (-5, 0, 0), "Torso": (30, 0, 0), "Root": (0, 0, 0, 0, 0.3, -0.2), "Head": (20, 0, 0)}),
        (1.6, {"ArmR": (50, 0, -5), "Torso": (24, 0, 0)}), (2.0, {})], loop=False, priority=2)
    # Skull Meteor (1.0): left hand conjures overhead and hurls
    r.anim("Hurl", 1.8, [(0.0, {}),
        (0.75, {"ArmL": (175, 0, 10), "ForeL": (-40, 0, 0), "Torso": (-20, 0, 20), "Head": (-15, 0, 0), "Root": (0, 0, 0, 0, -0.3, 0.4)}),
        (1.0, {"ArmL": (60, 0, -10), "ForeL": (-5, 0, 0), "Torso": (25, 0, -20), "Head": (10, 0, 0), "Root": (0, 0, 0, 0, 0.4, 0)}),
        (1.8, {})], loop=False, priority=2)
    # Grave Rift (1.4): both hands claw upward
    lift = {"ArmL": (100, 0, -40), "ForeL": (-70, 0, 0), "ArmR": (100, 0, 40), "ForeR": (-70, 0, 0), "Torso": (12, 0, 0), "Head": (10, 0, 0), "Root": (0, 0, 0, 0, 0, 0.4)}
    r.anim("Rift", 2.2, [(0.0, {}), (1.0, lift),
        (1.4, {"ArmL": (165, 0, -30), "ForeL": (-10, 0, 0), "ArmR": (165, 0, 30), "ForeR": (-10, 0, 0), "Torso": (-18, 0, 0), "Head": (-25, 0, 0), "Root": (0, 0, 0, 0, 0, 1.0), "WingL": (0, 0, 25), "WingR": (0, 0, -25)}),
        (1.8, {"ArmL": (150, 0, -30), "ArmR": (150, 0, 30), "Torso": (-14, 0, 0), "Root": (0, 0, 0, 0, 0, 0.8)}), (2.2, {})], loop=False, priority=2)
    r.anim("Summon", 2.2, [(0.0, {}),
        (0.8, {"ArmL": (60, 0, -80), "ArmR": (60, 0, 80), "Torso": (-20, 0, 0), "Head": (-30, 0, 0), "Root": (0, 0, 0, 0, 0, 1.2), "WingL": (0, -30, 30), "WingR": (0, 30, -30)}),
        (1.5, {"ArmL": (130, 0, -60), "ArmR": (130, 0, 60), "Torso": (-25, 0, 0), "Head": (-35, 0, 0), "Root": (0, 0, 0, 0, 0, 1.5), "WingL": (0, -30, 35), "WingR": (0, 30, -35)}),
        (2.2, {})], loop=False, priority=2)
    return dict(hrp=(4.0, 4.0, 3.0), hip=2.4, walkSpeed=9)

BOSSES = [("Sexton", sexton), ("Necromancer", necromancer)]

# ------------------------------------------------------------------ attack meshes
def fx_props():
    import bmesh
    def disc(n=48):
        bm = bmesh.new()
        c = bm.verts.new((0, 0, 0))
        ring = [bm.verts.new((math.cos(2 * math.pi * i / n), math.sin(2 * math.pi * i / n), 0)) for i in range(n)]
        for i in range(n):
            bm.faces.new((c, ring[i], ring[(i + 1) % n]))
        return bm
    def annulus(r0, n=48, arc=1.0, start=0.0):
        bm = bmesh.new()
        cnt = n + (0 if arc >= 1 else 1)
        a = [bm.verts.new((r0 * math.cos(start + 2 * math.pi * arc * i / n), r0 * math.sin(start + 2 * math.pi * arc * i / n), 0)) for i in range(cnt)]
        b = [bm.verts.new((math.cos(start + 2 * math.pi * arc * i / n), math.sin(start + 2 * math.pi * arc * i / n), 0)) for i in range(cnt)]
        for i in range(n):
            j = (i + 1) % cnt
            bm.faces.new((a[i], b[i], b[j], a[j]))
        return bm
    def sector(deg, n=28):
        bm = bmesh.new()
        c = bm.verts.new((0, 0, 0))
        half = math.radians(deg) / 2
        ring = [bm.verts.new((math.sin(-half + 2 * half * i / n), math.cos(-half + 2 * half * i / n), 0)) for i in range(n + 1)]
        for i in range(n):
            bm.faces.new((c, ring[i + 1], ring[i]))
        return bm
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
    # telegraphs (radius 1, flat at z=0; sectors open toward +Y = forward)
    prop("TeleDisc", 0); emit(disc(), "Disc", "CLOTHRED", (0, 0, 0)); emit(annulus(0.95), "Rim", "CLOTHRED", (0, 0, 0.01))
    prop("TeleSector", 4); emit(sector(140), "Fan", "CLOTHRED", (0, 0, 0)); emit(annulus(0.95, 28, 140 / 360, math.radians(20)), "Rim", "CLOTHRED", (0, 0, 0.01))
    # a gravestone torn up with the earth still on it
    prop("TossStone", 8)
    emit(box(2.4, 0.8, 2.6, 0.12), "Stone", "STONE", (0, 0, 1.3))
    emit(cyl(1.2, 0.8, 16), "Top", "STONE", (0, 0, 2.6), (90, 0, 0))
    emit(box(0.25, 0.12, 1.4), "Cross", "STONEDARK", (0, 0.42, 1.9)); emit(box(0.9, 0.12, 0.25), "Cross", "STONEDARK", (0, 0.42, 2.2))
    emit(sphere(1.5, 1.0, 0.8, 10, 6), "Earth", "WOODDARK", (0, 0, 0.1))
    for i in range(5):
        emit(sphere(0.35, 0.3, 0.3, 6, 4), "Clod", "CHAR", (math.cos(i * 1.3) * 1.2, math.sin(i * 1.3) * 0.7, -0.3))
    # a great soulfire skull
    prop("SkullMeteor", 13)
    G["emit"].__globals__["ROOT"] = bpy.data.objects["SkullMeteor"]
    G["skull"]("Skull", (0, 0, 0), 3.2, "BONE", "SOUL")
    for i in range(9):
        a = i * math.tau / 9
        emit(cone(0.55, 2.4 + (i % 3) * 0.8, 5), "Flame", "SOUL", (1.2 * math.cos(a), -0.8 + 0.4 * math.sin(a), 1.2 + 0.5 * math.sin(a)), (-35 + 20 * math.cos(a), 25 * math.sin(a), 0))
    # bone spikes erupting from the floor
    prop("BoneSpike", 19)
    for i, (x, y, h, t) in enumerate(((0, 0, 5.0, 0), (0.7, 0.3, 3.4, 18), (-0.6, -0.4, 3.9, -15))):
        emit(loft([(0, 0.45, 0.45), (h * 0.6, 0.25, 0.25), (h, 0, 0)], 6), "Spike", "BONE" if i else "BONEDARK", (x, y, -0.4), (t, -t * 0.6, 0))
    emit(sphere(1.2, 1.2, 0.3, 10, 4), "Rubble", "STONEDARK", (0, 0, 0))
    # a twisting soul pillar
    prop("SoulPillar", 23)
    lv = [(z, 0.9 + 0.25 * math.sin(z * 0.8), 0.9 + 0.25 * math.cos(z * 0.8)) for z in [i * 1.0 for i in range(15)]] + [(15.0, 0, 0)]
    emit(loft(lv, 12), "Pillar", "SOUL", (0, 0, 0))
    emit(torus(1.3, 0.12, 20, 5), "Band", "SOUL", (0, 0, 3), (10, 0, 0)); emit(torus(1.2, 0.1, 20, 5), "Band", "SOUL", (0, 0, 7), (-10, 0, 0))
    # an expanding shock ring (scaled up in Roblox)
    prop("ShockRing", 27)
    emit(torus(1.0, 0.08, 48, 6), "Ring", "SOUL", (0, 0, 0.1), (0, 0, 0), (1, 1, 2.5))
    return out

# ------------------------------------------------------------------ build / export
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
        r = Rig(name, i * 14.0)
        r.info = fn(r)
        RIGS[name] = r
        E["RIGS"][name] = r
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
    export_scene(sc, os.path.join(OUT, "CryptBosses.glb"))
    export_scene(fx, os.path.join(OUT, "BossFX.glb"))
    rigs = {}
    for r in RIGS.values():
        rigs[r.name] = {"joints": [[j, par or "", [round(v, 3) for v in E["to_rbx_vec"](p)]] for j, (par, p) in r.joints.items()],
                        "hrp": list(r.info["hrp"]), "hip": r.info["hip"], "walkSpeed": r.info["walkSpeed"], "anims": [a[0] for a in r.anims]}
        for a in r.anims:
            E["write_anim"](r, a)
    with open(os.path.join(ANIM_OUT, "bosses.json"), "w") as f:
        json.dump(rigs, f)
    E["key_timeline"](sc)
    return rigs
