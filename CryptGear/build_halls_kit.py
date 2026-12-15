# Sunken Halls room kit + fork hints + trap props. Run inside Blender (primitives and palette
# from build_crypt_gear.py / build_halls_enemies.py). Same conventions as build_crypt_kit.py:
# "Origin" marker at the base centre, wall props have their back on y=0 and face +Y (into the
# room); floor props are centred and flat. Exports HallsKit.glb and HallsTraps.glb.
#
# Kit names mirror the crypt kit's roles so the builder can swap them:
#   Sconce->KelpLantern  HalfPillar->CoralPillar  Arch->ShellArch  Chandelier->JellyLamp
#   Banner->TornSail     Urns->Amphorae           BonePile->ShellPile
#   plus room props: TideAltar, SirenStatue, ShipRibs, Anchor, Barrels, GiantClam, KelpStrands,
#   CoralCluster, SunkenChest
import bpy, math, os, runpy

H = runpy.run_path(os.path.expanduser("~/Documents/GitHub/DungeonDelver-assets/CryptGear/build_halls_enemies.py"), run_name="lib")
G = H["G"]
loft, tube, box, sphere, cyl, cone, torus = (G[k] for k in ("loft", "tube", "box", "sphere", "cyl", "cone", "torus"))
G["PAL"].update({"SEASTONE": (78, 104, 108, 0), "SEASTONEDARK": (52, 72, 78, 0), "MOSSSEA": (60, 100, 80, 0),
                 "GOLDSEA": (200, 168, 80, 0), "WET": (40, 52, 60, 0), "INKP": (28, 22, 40, 0)})
OUT = os.path.expanduser("~/Documents/GitHub/DungeonDelver-assets/CryptGear")

def emit(*a, **k):
    return G["emit"](*a, **k)

# ------------------------------------------------------------------ kit
def kelp_lantern():
    emit(box(0.9, 0.3, 1.4, 0.08), "Plate", "BRONZE", (0, 0.15, 7.0))
    emit(box(0.22, 1.2, 0.22), "Arm", "BRONZE", (0, 0.75, 6.8), (25, 0, 0))
    emit(sphere(0.55, 0.55, 0.65, 12, 8), "Globe", "GLASS", (0, 1.4, 6.6))
    emit(sphere(0.32, n=10, rings=6), "Flame", "BIO", (0, 1.4, 6.6))
    emit(cyl(0.35, 0.15, 10), "Cap", "BRONZE", (0, 1.4, 7.25))
    for i in range(3):
        emit(box(0.12, 0.05, 1.4 - i * 0.3), "Kelp", "KELP", (-0.3 + i * 0.3, 1.45, 5.6), (0, 0, i * 12 - 12))

def coral_pillar():
    emit(box(2.6, 1.4, 0.9, 0.08), "Base", "SEASTONEDARK", (0, 0.7, 0.45))
    emit(cyl(1.0, 20.5, 14), "Shaft", "SEASTONE", (0, 0.6, 11.15))
    emit(box(2.6, 1.4, 1.0, 0.08), "Capital", "SEASTONEDARK", (0, 0.7, 21.9))
    for z, k in ((3.0, "CORAL"), (8.5, "CORALDARK"), (14.0, "CORAL")):
        emit(loft([(0, 0.55, 0.45), (0.9, 0.35, 0.3), (1.4, 0.05, 0.05)], 7), "Coral", k, (0.7, 1.1, z), (-40, 25, 0))
    for i in range(9):
        emit(cone(0.18, 0.2, 6), "Barnacle", "BARNACLE", (math.cos(i) * 0.9, 0.9 + math.sin(i) * 0.4, 1.2 + i * 0.7), (-70, 0, 0))
    emit(box(1.6, 0.2, 5.5), "Moss", "MOSSSEA", (-0.5, 1.55, 17.5), (0, 0, 8))

def shell_arch():
    for x in (-7.2, 7.2):
        emit(box(2.4, 1.2, 14.0, 0.1), "Jamb", "SEASTONEDARK", (x, 0.6, 7.0))
        for z in (2.0, 6.5, 11.0):
            emit(cone(0.25, 0.3, 6), "Barnacle", "BARNACLE", (x + 0.6, 1.25, z), (-90, 0, 0))
    for i in range(9):
        a = math.pi * i / 8
        emit(box(1.9, 1.2, 1.9, 0.08), "Voussoir", "SEASTONEDARK" if i % 2 else "SEASTONE", (-7.2 * math.cos(a), 0.6, 14.0 + 4.2 * math.sin(a)), (0, -math.degrees(math.atan2(4.2 * math.cos(a), 7.2 * math.sin(a) + 1e-6)), 0))
    # a scallop shell keystone with a pearl
    for k in range(7):
        a = math.radians(-60 + k * 20)
        emit(box(0.35, 0.4, 2.2, 0.1), "Shell", "SHELL", (math.sin(a) * 1.0, 1.1, 17.4 + math.cos(a) * 1.0 - 1.0), (0, math.degrees(a), 0))
    emit(sphere(0.45, n=10, rings=6), "Pearl", "PEARL", (0, 1.4, 17.0))

def jelly_lamp():
    emit(sphere(2.0, 2.0, 1.3, 20, 8), "Bell", "GLASS", (0, 0, 0.6))
    emit(sphere(1.2, 1.2, 0.8, 16, 6), "Core", "BIO", (0, 0, 0.5))
    for a in range(10):
        ang = a * math.tau / 10
        emit(box(0.12, 0.12, 3.0 + (a % 3) * 0.8), "Tendril", "BIO" if a % 2 else "GLASS", (1.5 * math.cos(ang), 1.5 * math.sin(ang), -1.2 - (a % 3) * 0.4))
    for a in range(3):
        ang = a * 2 * math.pi / 3
        emit(box(0.1, 0.1, 6.2), "Chain", "BRONZE", (1.0 * math.cos(ang), 1.0 * math.sin(ang), 4.3), (math.degrees(math.sin(ang)) * -0.3, math.degrees(math.cos(ang)) * 0.3, 0))

def torn_sail():
    emit(cyl(0.14, 4.4, 8), "Spar", "WOODDARK", (0, 0.5, 14.0), (0, 90, 0))
    for i in range(5):
        x = -1.6 + i * 0.8
        ln = 7.0 - (i * 7 % 3) * 1.1
        emit(box(0.78, 0.08, ln), "Sail", "SAILCLOTH", (x, 0.55, 14.0 - ln / 2))
    emit(box(1.6, 0.1, 1.6), "Mark", "BRINE", (0, 0.62, 11.4), (0, 45, 0))
    emit(box(0.12, 0.12, 8.0), "Rope", "LEATHER", (1.9, 0.5, 10.0), (0, 0, 6))

def amphorae():
    for i, (x, y, s) in enumerate(((-0.9, 0.9, 1.0), (0.6, 0.8, 0.8), (0.0, 1.9, 1.2), (1.4, 1.7, 0.7))):
        emit(loft([(0, 0.3 * s, 0.3 * s), (0.5 * s, 0.62 * s, 0.62 * s), (1.3 * s, 0.6 * s, 0.6 * s), (1.8 * s, 0.22 * s, 0.22 * s), (2.1 * s, 0.28 * s, 0.28 * s)], 12), "Jar", ("CORALDARK", "SHELLDARK", "SEASTONE", "CORALDARK")[i], (x, y, 0))
        for sx in (-1, 1):
            emit(torus(0.25 * s, 0.06 * s, 8, 4), "Handle", "SHELLDARK", (x + sx * 0.45 * s, y, 1.65 * s), (90, 0, 0))
        emit(cone(0.12, 0.15, 6), "Barnacle", "BARNACLE", (x + 0.3 * s, y - 0.4 * s, 0.9 * s), (90, 0, 0))

def shell_pile():
    import random
    r = random.Random(7)
    for i in range(14):
        x, y = r.uniform(-1.8, 1.8), r.uniform(0.4, 2.4)
        emit(sphere(0.45, 0.5, 0.18, 10, 4), "Shell", ("SHELL", "CORAL", "PEARL", "SHELLDARK")[i % 4], (x, y, 0.2 + r.uniform(0, 0.6 - abs(x) * 0.2)), (r.uniform(-30, 30), r.uniform(-30, 30), r.uniform(0, 180)))
    for i in range(3):
        emit(loft([(0, 0.25, 0.25), (0.5, 0.35, 0.3), (1.0, 0.05, 0.05)], 8), "Conch", "SHELL", (r.uniform(-1, 1), r.uniform(0.8, 2.0), 0.5), (r.uniform(40, 80), 0, r.uniform(0, 360)))
    emit(sphere(2.3, 1.6, 0.5, 14, 6), "Sand", "SHELLDARK", (0, 1.4, 0.05))

def tide_altar():
    emit(box(7.0, 3.2, 3.2, 0.12), "Block", "SEASTONE", (0, 1.8, 1.6))
    emit(box(7.6, 3.6, 0.4, 0.1), "Top", "SEASTONEDARK", (0, 1.8, 3.4))
    emit(cyl(1.4, 0.5, 20), "Basin", "SEASTONEDARK", (0, 2.0, 3.85))
    emit(cyl(1.15, 0.1, 20), "Water", "TIDE", (0, 2.0, 4.05))
    for x in (-2.8, 2.8):
        emit(loft([(0, 0.45, 0.35), (1.0, 0.3, 0.25), (1.6, 0.05, 0.05)], 7), "Coral", "CORAL", (x, 2.0, 3.6), (0, x * 4, 0))
    emit(box(4.0, 0.4, 9.0, 0.05), "Relief", "SEASTONEDARK", (0, 0.2, 9.0))
    for i in range(3):
        emit(torus(1.0 - i * 0.28, 0.12, 20, 5), "Wave", "TIDE" if i == 1 else "SEASTONE", (0, 0.45, 9.0), (90, 0, 0))

def siren_statue():
    emit(box(3.0, 3.0, 1.2, 0.1), "Plinth", "SEASTONEDARK", (0, 1.6, 0.6))
    emit(loft([(0, 0.9, 0.7), (1.5, 0.6, 0.5), (3.0, 0.4, 0.3), (3.6, 0.2, 0.15)], 12), "Tail", "SEASTONE", (0, 1.6, 1.2))
    emit(loft([(0, 0.9, 0.18), (0.6, 1.3, 0.12), (0.9, 0.4, 0.05)], 8), "Fluke", "SEASTONE", (0, 1.3, 1.4), (-70, 0, 0))
    emit(loft([(0, 0.5, 0.38), (1.4, 0.62, 0.42), (2.2, 0.45, 0.34)], 12), "Body", "SEASTONE", (0, 1.6, 4.6))
    emit(sphere(0.45, 0.5, 0.55), "Head", "SEASTONE", (0, 1.7, 7.3))
    for i, x in enumerate((-0.35, -0.12, 0.12, 0.35)):
        emit(box(0.14, 0.08, 2.4), "Hair", "SEASTONEDARK", (x, 1.35, 6.4), (8, 0, x * 15))
    for s in (-1, 1):
        emit(cyl(0.16, 2.0, 8), "Arm", "SEASTONE", (s * 0.75, 1.9, 6.0), (0, s * 150, 0))
    emit(sphere(0.35, n=10, rings=6), "Orb", "TIDE", (0, 2.4, 8.4))
    emit(box(2.4, 0.3, 4.0), "Moss", "MOSSSEA", (0.6, 2.05, 3.0), (0, 0, 20))

def ship_ribs():
    # the curved ribs of a wrecked hull along a wall (wide, low)
    for i in range(6):
        x = -6 + i * 2.4
        for s in (-1, 1):
            emit(torus(3.2, 0.25, 18, 5, arc=0.25), "Rib", "WOODDARK" if i % 2 else "WOOD", (x, 0.6, 0.0), (90, 0, 90 + s * 0 - 45), (1, 1, 1))
    emit(box(14.0, 0.8, 0.6, 0.1), "Keel", "WOODDARK", (0, 3.2, 0.3))
    for i in range(4):
        emit(box(3.0, 0.3, 0.12), "Plank", "WOOD", (-4.5 + i * 3.1, 0.8 + (i % 2) * 0.5, 2.4 + (i % 3) * 0.7), (0, 0, i * 8 - 12))
    for i in range(5):
        emit(cone(0.2, 0.25, 6), "Barnacle", "BARNACLE", (-5 + i * 2.3, 0.9, 3.5), (-60, 0, 0))

def anchor():
    emit(cyl(0.3, 7.0, 10), "Shank", "RUST", (0, 1.2, 4.0))
    emit(torus(0.7, 0.18, 14, 5), "Ring", "RUST", (0, 1.2, 8.1), (90, 0, 0))
    emit(box(3.4, 0.4, 0.4), "Stock", "WOODDARK", (0, 1.2, 7.0))
    emit(torus(2.2, 0.3, 20, 6, arc=0.5), "Arms", "RUST", (0, 1.2, 2.6), (90, 0, 180))
    for s in (-1, 1):
        emit(cone(0.45, 0.9, 4), "Fluke", "RUST", (s * 2.2, 1.2, 2.9), (0, 0, 0))
    emit(box(0.5, 0.5, 5.0), "Chain", "RUST", (1.4, 0.8, 0.3), (0, 80, 20))

def barrels():
    for i, (x, y, z, rot) in enumerate(((-1.2, 1.2, 0, 0), (1.0, 1.0, 0, 0), (0, 1.6, 2.1, 0), (2.6, 2.4, 0, 90))):
        emit(loft([(-1.0, 0.85, 0.85), (0, 1.0, 1.0), (1.0, 0.85, 0.85)], 14), "Barrel", "WOOD" if i % 2 else "WOODDARK", (x, y, z + 1.0 if rot == 0 else 1.0), (rot, 0, 0))
        for zz in (-0.6, 0.6):
            emit(torus(0.95, 0.06, 16, 4), "Hoop", "RUST", (x, y, (z + 1.0 + zz) if rot == 0 else 1.0), (rot, 0, 0), (1, 1, 1))
    emit(box(1.8, 1.8, 1.4, 0.06), "Crate", "WOOD", (-2.8, 2.2, 0.7), (0, 0, 15))

def giant_clam():
    emit(sphere(2.6, 2.0, 0.9, 20, 8), "Lower", "SHELL", (0, 2.2, 0.9))
    emit(sphere(2.6, 2.0, 0.9, 20, 8), "Upper", "SHELLDARK", (0, 1.4, 2.6), (-35, 0, 0))
    for k in range(7):
        a = math.radians(-60 + k * 20)
        emit(box(0.3, 0.2, 2.4), "Ridge", "SHELL", (math.sin(a) * 2.1, 2.9 + math.cos(a) * 0.4, 1.55), (90, math.degrees(a), 0))
    emit(sphere(0.9, n=14, rings=10), "Pearl", "PEARL", (0, 2.4, 1.7))
    emit(sphere(1.5, 1.2, 0.4, 14, 6), "Flesh", "CORAL", (0, 2.3, 1.2))

def kelp_strands():
    import random
    r = random.Random(3)
    for i in range(9):
        x = r.uniform(-2.5, 2.5)
        y = r.uniform(0.4, 2.0)
        h = r.uniform(8, 14)
        lv = [(z * h / 6, 0.28, 0.08, math.sin(z * 0.9) * 0.4, 0) for z in range(7)]
        emit(loft(lv, 6), "Kelp", "KELP" if i % 3 else "MOSSSEA", (x, y, 0), (0, 0, r.uniform(0, 180)))
        for k in range(3):
            emit(sphere(0.18, n=6, rings=4), "Bulb", "KELP", (x, y, h * (0.3 + 0.25 * k)))
    emit(sphere(2.6, 1.4, 0.4, 14, 6), "Rocks", "SEASTONEDARK", (0, 1.2, 0.1))

def coral_cluster():
    import random
    r = random.Random(11)
    for i in range(8):
        x, y = r.uniform(-2.0, 2.0), r.uniform(0.6, 2.4)
        h = r.uniform(1.5, 3.8)
        emit(loft([(0, 0.4, 0.35), (h * 0.6, 0.25, 0.2), (h, 0.04, 0.04)], 7), "Branch", ("CORAL", "CORALDARK", "TIDE" if i == 4 else "CORAL")[i % 3], (x, y, 0), (r.uniform(-20, 20), r.uniform(-20, 20), 0))
    for i in range(5):
        emit(sphere(0.6, 0.6, 0.45, 10, 6), "Brain", "CORALDARK" if i % 2 else "PUFF", (r.uniform(-2, 2), r.uniform(0.6, 2.2), 0.3))
    emit(sphere(2.4, 1.6, 0.4, 14, 6), "Rock", "SEASTONEDARK", (0, 1.4, 0.05))

def sunken_chest():
    emit(box(3.6, 2.4, 1.8, 0.08), "Box", "WOODDARK", (0, 1.4, 0.9), (0, 0, 6))
    emit(cyl(1.2, 3.6, 12), "Lid", "WOOD", (0.1, 1.3, 2.4), (0, 90, 6))
    for x in (-1.2, 1.2):
        emit(box(0.25, 2.5, 3.3), "Band", "GOLDSEA", (x, 1.4, 1.6), (0, 0, 6))
    for i in range(6):
        emit(cyl(0.3, 0.1, 10), "Coin", "GOLDSEA", (-2.4 + i * 0.35, 2.8 + (i % 2) * 0.3, 0.05))
    emit(sphere(0.35, n=10, rings=6), "Pearl", "PEARL", (0.5, 3.0, 0.3))

KIT = [
    ("KelpLantern", kelp_lantern), ("CoralPillar", coral_pillar), ("ShellArch", shell_arch), ("JellyLamp", jelly_lamp),
    ("TornSail", torn_sail), ("Amphorae", amphorae), ("ShellPile", shell_pile), ("TideAltar", tide_altar),
    ("SirenStatue", siren_statue), ("ShipRibs", ship_ribs), ("Anchor", anchor), ("Barrels", barrels),
    ("GiantClam", giant_clam), ("KelpStrands", kelp_strands), ("CoralCluster", coral_cluster), ("SunkenChest", sunken_chest),
]

# ------------------------------------------------------------------ fork hints + trap props
def kelp_curtain():            # hangs across the wrong doorway (wall prop, door centred)
    for i in range(11):
        x = -5.5 + i * 1.1
        ln = 4 + (i * 5 % 4) * 1.3
        emit(box(0.35, 0.06, ln), "Kelp", "KELP" if i % 2 else "MOSSSEA", (x, 0.3, 14.0 - ln / 2), (0, 0, (i % 3 - 1) * 6))

def scratched_shell():         # deep gouges on the wall beside the door
    emit(box(3.0, 0.15, 4.0, 0.1), "Plate", "SHELLDARK", (0, 0.08, 5.0))
    for i in range(4):
        emit(box(0.18, 0.3, 3.2), "Gouge", "INKP", (-0.9 + i * 0.6, 0.12, 5.0), (0, 0, 18))

def ink_stain():               # floor splat
    emit(cyl(2.0, 0.05, 24), "Ink", "INKP", (0, 0, 0.03))
    for i in range(6):
        a = i * 1.05
        emit(cyl(0.4 + (i % 2) * 0.2, 0.05, 10), "Splat", "INKP", (math.cos(a) * 2.3, math.sin(a) * 2.3, 0.03))

def bubble_grate():            # floor grate with rising bubbles
    emit(box(3.0, 3.0, 0.15, 0.04), "Grate", "RUST", (0, 0, 0.08))
    for i in range(4):
        emit(box(2.6, 0.15, 0.2), "Bar", "WET", (0, -1.0 + i * 0.66, 0.12))
    for i in range(6):
        emit(sphere(0.12 + (i % 3) * 0.05, n=6, rings=4), "Bubble", "GLASS", ((i % 3 - 1) * 0.6, (i // 3 - 0.5) * 0.8, 0.5 + i * 0.3))

def wet_prints():              # footprints leading to the right door (floor prop)
    for i in range(5):
        s = 1 if i % 2 else -1
        emit(sphere(0.35, 0.55, 0.03, 10, 4), "Print", "WET", (s * 0.4, -3 + i * 1.5, 0.03))

def flood_sluice():            # trap room: a sluice gate high on the back wall pouring water
    emit(box(10.0, 1.6, 8.0, 0.1), "Frame", "SEASTONEDARK", (0, 0.8, 10.0))
    emit(box(8.0, 0.6, 5.0, 0.06), "Gate", "RUST", (0, 1.5, 10.0))
    emit(box(7.0, 4.0, 0.4), "Pour", "TIDE", (0, 3.0, 4.0), (-60, 0, 0))
    emit(box(7.5, 3.0, 0.2), "Fall", "TIDE", (0, 4.5, 1.2), (-85, 0, 0))

def ink_idol():                # trap room: a squid idol leaking ink (wall prop)
    emit(box(4.0, 3.0, 1.2, 0.1), "Plinth", "SEASTONEDARK", (0, 1.6, 0.6))
    emit(sphere(1.4, 1.2, 2.0, 16, 10), "Mantle", "INKP", (0, 1.6, 3.6))
    for x in (-0.5, 0.5):
        emit(sphere(0.3, n=10, rings=6), "Eye", "BIO", (x, 2.7, 2.8))
    for i in range(8):
        a = i * math.tau / 8
        emit(loft([(0, 0.3, 0.3), (1.2, 0.18, 0.18), (2.0, 0.03, 0.03)], 6), "Tentacle", "INKP", (math.cos(a) * 0.9, 1.6 + math.sin(a) * 0.7, 1.8), (110 + math.sin(a) * 20, 0, math.degrees(a)))
    emit(cyl(2.2, 0.05, 20), "Pool", "INKP", (0, 3.0, 0.03))

def brine_vent():              # trap room: a vent in the wall spewing toxic brine (wall prop)
    emit(box(3.0, 1.0, 3.0, 0.1), "Plate", "RUST", (0, 0.5, 2.0))
    emit(cyl(0.9, 1.2, 14), "Pipe", "WET", (0, 1.2, 2.0), (90, 0, 0))
    for i in range(5):
        emit(sphere(0.5 + i * 0.15, n=8, rings=5), "Cloud", "KELP", (0, 2.2 + i * 0.7, 2.0 + i * 0.2))

def eel_hole():                # ambush room: holes in the walls where eels burst out (wall prop)
    emit(cyl(1.6, 0.6, 16), "Rim", "SEASTONEDARK", (0, 0.3, 3.0), (90, 0, 0))
    emit(cyl(1.3, 0.2, 16), "Dark", "INKP", (0, 0.62, 3.0), (90, 0, 0))
    for x in (-0.4, 0.4):
        emit(sphere(0.14, n=8, rings=4), "Eye", "BIO", (x, 0.7, 3.2))

TRAPS = [("KelpCurtain", kelp_curtain), ("ScratchedShell", scratched_shell), ("InkStain", ink_stain), ("BubbleGrate", bubble_grate),
         ("WetPrints", wet_prints), ("FloodSluice", flood_sluice), ("InkIdol", ink_idol), ("BrineVent", brine_vent), ("EelHole", eel_hole)]

def build_set(scene, items, cols, spacing):
    sc = bpy.data.scenes.get(scene) or bpy.data.scenes.new(scene)
    for o in list(sc.objects):
        bpy.data.objects.remove(o, do_unlink=True)
    G["SC"] = sc
    G["emit"].__globals__["SC"] = sc
    for i, (name, fn) in enumerate(items):
        G["begin"].__globals__["SC"] = sc
        G["begin"](name, (i % cols) * spacing, (i // cols) * spacing)
        emit(box(0.05, 0.05, 0.05), "Origin", "STONE")
        fn()
    return sc

def build():
    kit = build_set("HallsKit", KIT, 4, 16.0)
    traps = build_set("HallsTraps", TRAPS, 3, 14.0)
    print("kit", len(KIT), "traps", len(TRAPS))
    return kit, traps

def export(kit, traps):
    win = bpy.context.window
    prev = win.scene
    try:
        for sc, name in ((kit, "HallsKit"), (traps, "HallsTraps")):
            win.scene = sc
            for o in sc.objects:
                o.select_set(o.type == "MESH" or o.type == "EMPTY")
            path = os.path.join(OUT, name + ".glb")
            bpy.ops.export_scene.gltf(filepath=path, export_format="GLB", use_selection=True, use_active_scene=True, export_apply=True)
            print("exported", path, os.path.getsize(path))
    finally:
        win.scene = prev

if __name__ == "__main__":
    export(*build())
