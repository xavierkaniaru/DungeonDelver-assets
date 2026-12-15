# Crypt of Ash fork-and-trap kit: door hints, the sealing stone and trap-room props.
# Run inside Blender (reuses the primitives from build_crypt_gear.py), exports CryptTraps.glb.
# Same conventions as build_crypt_kit.py: "Origin" marker at the base centre, wall props have
# their back on y=0 and face +Y (into the room). Floor props are centred on the origin, flat.
# Part names: <Prop>__<Part>__<MAT>.
#
# Hints (subtle on purpose):
#   true door  -> Footprints in the dust leading through it, a lit sconce beside it
#   wrong door -> Cobweb across the top, ClawMarks on the jamb, BloodStain, a raised
#                 PressurePlate in the threshold, the sconce beside it is cold
import bpy, math, os, runpy, random

G = runpy.run_path(os.path.expanduser("~/Documents/GitHub/DungeonDelver-assets/CryptGear/build_crypt_gear.py"), run_name="lib")
loft, box, sphere, cyl, cone, torus, skull = (G[k] for k in ("loft", "box", "sphere", "cyl", "cone", "torus", "skull"))
OUT = os.path.expanduser("~/Documents/GitHub/DungeonDelver-assets/CryptGear")
SCENE = "CryptTraps"

G["PAL"].update({
    "COBWEB": (205, 205, 200, 0), "DUST": (70, 64, 60, 0), "BLOOD": (78, 22, 22, 0),
    "GOUGE": (34, 30, 30, 0), "CURSE": (170, 80, 255, 1), "STONEPLATE": (104, 100, 96, 0),
})

def emit(*a, **k):
    return G["emit"](*a, **k)

# ------------------------------------------------------------------ door hints
def cobweb():
    # a web strung across the top corner of a 12-wide doorway (doorway spans x -6..6, z 0..14)
    hub = (4.2, 0.35, 12.4)
    r = random.Random(7)
    spokes = []
    for i in range(7):
        a = math.radians(95 + i * 26)
        L = r.uniform(2.8, 3.8)
        end = (hub[0] + math.cos(a) * L, hub[1], hub[2] + math.sin(a) * L)
        spokes.append((a, L))
        mid = ((hub[0] + end[0]) / 2, hub[1], (hub[2] + end[2]) / 2)
        emit(box(L, 0.04, 0.04), "Strand", "COBWEB", mid, (0, -math.degrees(a), 0))
    for ring in (0.9, 1.7, 2.5):
        for i in range(len(spokes) - 1):
            a0, a1 = spokes[i][0], spokes[i + 1][0]
            p0 = (hub[0] + math.cos(a0) * ring, hub[2] + math.sin(a0) * ring)
            p1 = (hub[0] + math.cos(a1) * ring, hub[2] + math.sin(a1) * ring)
            dx, dz = p1[0] - p0[0], p1[1] - p0[1]
            emit(box(math.hypot(dx, dz), 0.03, 0.03), "Thread", "COBWEB", ((p0[0] + p1[0]) / 2, hub[1], (p0[1] + p1[1]) / 2), (0, -math.degrees(math.atan2(dz, dx)), 0))
    # a second, smaller web low in the other corner
    for i in range(4):
        a = math.radians(i * 30)
        emit(box(1.8, 0.04, 0.04), "Strand", "COBWEB", (-5.2 + math.cos(a) * 0.9, 0.35, 0.4 + math.sin(a) * 0.9), (0, -math.degrees(a), 0))

def foot(part, x, y, flip):
    s = -1 if flip else 1
    emit(sphere(0.32, 0.55, 0.03, 10, 3), part, "DUST", (x, y, 0.06))
    emit(sphere(0.26, 0.28, 0.03, 10, 3), part, "DUST", (x + 0.05 * s, y - 0.75, 0.06))

def footprints():
    # scuffed prints walking along +Y (through the doorway): someone made it out this way
    r = random.Random(3)
    for i in range(9):
        y = -6 + i * 1.6
        x = (0.55 if i % 2 else -0.55) + r.uniform(-0.15, 0.15)
        foot("Print", x, y, i % 2 == 1)
    emit(sphere(1.6, 3.0, 0.02, 12, 3), "Scuff", "DUST", (0.3, 2.0, 0.04))

def blood_stain():
    r = random.Random(11)
    emit(sphere(1.5, 1.1, 0.03, 14, 3), "Pool", "BLOOD", (0, 0, 0.05))
    for i in range(6):
        a = r.uniform(0, math.tau)
        d = r.uniform(1.4, 2.6)
        emit(sphere(r.uniform(0.15, 0.35), r.uniform(0.15, 0.3), 0.03, 8, 3), "Drop", "BLOOD", (math.cos(a) * d, math.sin(a) * d, 0.05))
    # a smear dragged toward the door
    emit(box(0.5, 3.0, 0.04), "Smear", "BLOOD", (0.3, 2.2, 0.05), (0, 0, 8))

def claw_marks():
    # four gouges raked down a door jamb, at shoulder height
    for i in range(4):
        x = -0.6 + i * 0.4
        emit(box(0.12, 0.2, 2.4), "Gouge", "GOUGE", (x, 0.05, 5.2 - i * 0.15), (0, 12, 0))

def pressure_plate():
    # a floor tile that sits a hair proud of the rest, with a hairline gap round it
    emit(box(4.4, 4.4, 0.08), "Gap", "GOUGE", (0, 0, 0.04))
    emit(box(4.0, 4.0, 0.22, 0.04), "Plate", "STONEPLATE", (0, 0, 0.14))
    emit(box(0.1, 2.6, 0.03), "Crack", "GOUGE", (0.6, 0.2, 0.26), (0, 0, 24))

def seal_stone():
    # the slab that drops to seal a doorway (12 x 14 opening): wall prop, slides on Z
    emit(box(12.4, 1.4, 14.4, 0.12), "Slab", "STONEDARK", (0, 0.7, 7.2))
    for z in (3.0, 7.2, 11.4):
        emit(box(12.5, 1.5, 0.35), "Band", "ASHIRON", (0, 0.7, z))
    skull("Seal", (0, 1.45, 8.8), 1.6, "BONE", "EMBER")
    for x in (-4.5, 4.5):
        emit(cyl(0.35, 0.25, 10), "Rivet", "ASHIRON", (x, 1.45, 7.2), (90, 0, 0))

# ------------------------------------------------------------------ trap rooms
def spike_trap():
    # 16 x 16 floor grate; the Spike parts are lifted out of it when the trap fires
    emit(box(16.0, 16.0, 0.2), "Grate", "ASHIRON", (0, 0, 0.1))
    for i in range(-3, 4):
        emit(box(16.0, 0.18, 0.25), "Bar", "IRON", (0, i * 2.2, 0.22))
        emit(box(0.18, 16.0, 0.25), "Bar", "IRON", (i * 2.2, 0, 0.22))
    for i in range(-3, 3):
        for j in range(-3, 3):
            emit(cone(0.38, 2.6, 6), "Spike", "IRON", (1.1 + i * 2.2, 1.1 + j * 2.2, 1.3))

def curse_idol():
    # wall prop: a skull idol on a plinth whose eyes glow when the curse lands
    emit(box(3.0, 2.0, 3.2, 0.1), "Plinth", "STONEDARK", (0, 1.0, 1.6))
    emit(box(3.4, 2.3, 0.4, 0.06), "Cap", "STONE", (0, 1.0, 3.4))
    skull("Idol", (0, 1.1, 4.6), 2.2, "BONEDARK", "CURSE")
    for x in (-1.2, 1.2):
        emit(loft([(0, 0.16, 0.16), (0.4, 0.2, 0.2), (0.8, 0, 0)], 8), "Horn", "BONE", (x, 1.1, 5.3), (0, x * 18, 0))
    emit(torus(1.7, 0.08, 24, 6), "Rune", "CURSE", (0, 1.0, 0.05))

def gas_vent():
    # wall prop low on the wall: a grille the poison mist pours from
    emit(box(4.0, 0.6, 2.0, 0.06), "Frame", "STONEDARK", (0, 0.3, 1.4))
    for i in range(5):
        emit(box(0.18, 0.7, 1.5), "Slat", "ASHIRON", (-1.4 + i * 0.7, 0.3, 1.4))
    emit(box(3.2, 0.1, 1.4), "Dark", "CHAR", (0, 0.05, 1.4))

PROPS = [
    ("Cobweb", cobweb), ("Footprints", footprints), ("BloodStain", blood_stain), ("ClawMarks", claw_marks),
    ("PressurePlate", pressure_plate), ("SealStone", seal_stone), ("SpikeTrap", spike_trap),
    ("CurseIdol", curse_idol), ("GasVent", gas_vent),
]

def build():
    sc = bpy.data.scenes.get(SCENE) or bpy.data.scenes.new(SCENE)
    for o in list(sc.objects):
        bpy.data.objects.remove(o, do_unlink=True)
    G["SC"] = sc
    G["emit"].__globals__["SC"] = sc
    for i, (name, fn) in enumerate(PROPS):
        G["begin"].__globals__["SC"] = sc
        G["begin"](name, (i % 3) * 22.0, (i // 3) * 22.0)
        emit(box(0.05, 0.05, 0.05), "Origin", "STONE")
        fn()
    print("traps:", len(PROPS), "props,", len([o for o in sc.objects if o.type == "MESH"]), "meshes")
    return sc

def export(sc):
    win = bpy.context.window
    prev = win.scene
    win.scene = sc
    try:
        for o in bpy.context.view_layer.objects:
            o.select_set(o.type == "MESH" or o.type == "EMPTY")
        path = os.path.join(OUT, "CryptTraps.glb")
        bpy.ops.export_scene.gltf(filepath=path, export_format="GLB", use_selection=True, use_active_scene=True, export_apply=True)
        print("exported", path, os.path.getsize(path))
    finally:
        win.scene = prev

if __name__ == "__main__":
    export(build())
