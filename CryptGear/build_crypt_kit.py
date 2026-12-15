# Crypt of Ash room kit: wall props for the generated crypt rooms.
# Run inside Blender (reuses the primitives from build_crypt_gear.py).
# Every prop has an "Origin" marker at its base centre; its back sits on y=0 and it faces +Y
# (into the room), so in Roblox it is placed with its LookVector pointing away from the wall.
# Part names: <Prop>__<Part>__<MAT>, same palette as the gear.
import bpy, math, os, runpy

G = runpy.run_path(os.path.expanduser("~/Documents/GitHub/DungeonDelver-assets/CryptGear/build_crypt_gear.py"), run_name="lib")
loft, tube, box, sphere, cyl, cone, torus, skull = (G[k] for k in ("loft", "tube", "box", "sphere", "cyl", "cone", "torus", "skull"))
OUT = os.path.expanduser("~/Documents/GitHub/DungeonDelver-assets/CryptGear")
SCENE = "CryptKit"

G["PAL"].update({"MOSS": (62, 82, 52, 0), "COBWEB": (200, 200, 200, 0), "LIQUID": (90, 200, 120, 1)})

def emit(*a, **k):
    return G["emit"](*a, **k)

# ------------------------------------------------------------------ props (studs; wall at y=0)
def sconce():
    emit(box(0.9, 0.3, 1.4, 0.08), "Plate", "ASHIRON", (0, 0.15, 7.0))
    emit(box(0.25, 1.2, 0.25), "Arm", "ASHIRON", (0, 0.75, 6.8), (25, 0, 0))
    emit(loft([(0, 0.18, 0.18), (0.5, 0.35, 0.35), (0.6, 0.38, 0.38)], 10), "Cup", "ASHIRON", (0, 1.35, 7.0))
    emit(loft([(0, 0.3, 0.3), (0.45, 0.22, 0.22), (1.1, 0, 0)], 8), "Flame", "FLAME", (0, 1.35, 7.55))

def half_pillar():
    emit(box(2.6, 1.4, 0.9, 0.08), "Base", "STONEDARK", (0, 0.7, 0.45))
    emit(cyl(1.0, 20.5, 14), "Shaft", "STONE", (0, 0.6, 11.15))
    emit(box(2.6, 1.4, 1.0, 0.08), "Capital", "STONEDARK", (0, 0.7, 21.9))
    for z in (5.0, 15.0):
        emit(torus(1.02, 0.12, 18, 6), "Ring", "STONEDARK", (0, 0.6, z))

def niche():
    emit(box(4.4, 1.6, 0.6, 0.05), "Sill", "STONEDARK", (0, 0.8, 1.6))
    emit(box(4.4, 1.6, 0.6, 0.05), "Head", "STONEDARK", (0, 0.8, 6.6))
    for x in (-2.0, 2.0):
        emit(box(0.5, 1.6, 5.6, 0.05), "Jamb", "STONEDARK", (x, 0.8, 4.1))
    emit(box(3.5, 0.25, 4.4), "Back", "CHAR", (0, 0.15, 4.1))
    emit(box(4.0, 1.4, 0.35, 0.04), "Shelf", "STONEDARK", (0, 0.75, 4.2))
    for i, x in enumerate((-1.1, 0.0, 1.1)):
        skull("Skull", (x, 0.8, 2.3 if i != 1 else 2.25), 0.75, "BONE", "CHAR")
        skull("Skull", (x * 0.9, 0.75, 4.75), 0.7, "BONEDARK", "CHAR")

def sarcophagus():
    emit(box(3.2, 6.6, 2.2, 0.12), "Body", "STONE", (0, 3.4, 1.1))
    emit(box(3.5, 6.9, 0.5, 0.12), "Lid", "STONEDARK", (0, 3.4, 2.45))
    emit(box(1.6, 4.2, 0.4, 0.15), "Effigy", "STONE", (0, 3.6, 2.85))
    emit(sphere(0.6, 0.55, 0.45), "EffigyHead", "STONE", (0, 6.0, 2.95))
    for y in (1.0, 5.8):
        emit(box(3.3, 0.25, 1.4), "Band", "BRONZE", (0, y, 1.2))
    emit(box(0.6, 0.12, 0.6), "Cross", "BRONZE", (0, 0.05, 1.3))

def coffin_shelf():
    for z in (0.0, 2.6, 5.2):
        emit(box(7.4, 2.6, 0.35, 0.04), "Shelf", "WOODDARK", (0, 1.3, z + 0.18))
    for x in (-3.55, 3.55):
        emit(box(0.35, 2.6, 7.6, 0.04), "Post", "WOODDARK", (x, 1.3, 3.8))
    for i, z in enumerate((0.36, 2.96, 5.56)):
        emit(loft([(-3.1, 0, 0), (-3.1, 0.6, 0.55), (-2.0, 0.95, 0.65), (3.1, 0.6, 0.55), (3.15, 0, 0)], 6), "Coffin", "WOOD" if i % 2 else "WOODDARK", (0, 1.35, z + 0.6), (0, 90, 0))
    emit(box(0.9, 0.15, 7.6), "Cobweb", "COBWEB", (3.0, 2.0, 6.2), (0, 0, 35))

def bone_pile():
    import random
    r = random.Random(4)
    for i in range(16):
        x, y = r.uniform(-1.8, 1.8), r.uniform(0.4, 2.4)
        emit(loft([(-0.7, 0.12, 0.12), (-0.55, 0.08, 0.08), (0.55, 0.08, 0.08), (0.7, 0.12, 0.12)], 6), "Bone", "BONE" if i % 3 else "BONEDARK",
             (x, y, 0.15 + r.uniform(0, 0.9 - abs(x) * 0.3)), (r.uniform(0, 180), r.uniform(-30, 30), r.uniform(0, 180)))
    for x, y, z in ((-0.6, 1.2, 1.0), (0.8, 1.8, 0.8), (0.1, 0.8, 1.5)):
        skull("Skull", (x, y, z), 0.8, "BONE", "CHAR", (0, 0, r.uniform(-40, 40)))
    emit(sphere(2.3, 1.6, 0.6, 14, 6), "Dust", "CLOTHASH", (0, 1.4, 0.1))

def candelabra():
    emit(loft([(0, 0.9, 0.9), (0.25, 0.7, 0.7), (0.45, 0.2, 0.2)], 10), "Foot", "ASHIRON", (0, 1.2, 0))
    emit(cyl(0.14, 5.4, 8), "Stem", "ASHIRON", (0, 1.2, 3.1))
    emit(torus(0.9, 0.08, 18, 6, arc=0.5), "Arms", "ASHIRON", (0, 1.2, 5.6), (90, 0, 0))
    for i, x in enumerate((-0.9, 0.0, 0.9)):
        h = (0.9, 1.3, 0.7)[i]
        z0 = 5.8 if i != 1 else 6.0
        emit(cyl(0.2, 0.15, 8, 0.24), "Cup", "ASHIRON", (x, 1.2, z0))
        emit(cyl(0.15, h, 8), "Candle", "WAX", (x, 1.2, z0 + h / 2))
        emit(loft([(0, 0.1, 0.1), (0.15, 0.12, 0.12), (0.45, 0, 0)], 6), "Flame", "FLAME", (x, 1.2, z0 + h + 0.02))
        emit(sphere(0.12, 0.12, 0.28, 6, 4), "Drip", "WAX", (x + 0.16, 1.2, z0 + h * 0.5))

def altar():
    emit(box(7.0, 3.2, 3.2, 0.12), "Block", "STONE", (0, 1.8, 1.6))
    emit(box(7.6, 3.6, 0.4, 0.1), "Top", "STONEDARK", (0, 1.8, 3.4))
    emit(box(3.2, 0.1, 3.0), "Cloth", "CLOTHRED", (0, 3.62, 2.2))
    emit(box(0.6, 0.12, 1.4), "Cross", "GOLD", (0, 3.69, 2.4))
    emit(box(1.2, 0.12, 0.4), "Cross", "GOLD", (0, 3.69, 2.7))
    for x in (-2.8, -2.2, 2.4, 2.9):
        h = 0.6 + (abs(x) % 0.5)
        emit(cyl(0.18, h, 8), "Candle", "WAX", (x, 2.0, 3.6 + h / 2))
        emit(loft([(0, 0.1, 0.1), (0.4, 0, 0)], 6), "Flame", "FLAME", (x, 2.0, 3.62 + h))
    emit(box(4.0, 0.4, 9.0, 0.05), "Window", "STONEDARK", (0, 0.2, 9.0))
    emit(box(3.2, 0.2, 8.2), "Glass", "GLASS", (0, 0.35, 9.0))
    emit(box(3.2, 0.3, 0.25), "Lead", "ASHIRON", (0, 0.4, 9.0))
    emit(box(0.25, 0.3, 8.2), "Lead", "ASHIRON", (0, 0.4, 9.0))

def pew():
    emit(box(6.5, 1.6, 0.3, 0.04), "Seat", "WOODDARK", (0, 1.2, 1.5))
    emit(box(6.5, 0.3, 1.9, 0.04), "Back", "WOODDARK", (0, 0.3, 2.55))
    for x in (-3.1, 3.1):
        emit(box(0.3, 1.9, 3.4, 0.04), "End", "WOOD", (x, 1.0, 1.7))
    emit(box(6.0, 0.3, 0.3), "Rail", "WOOD", (0, 1.9, 0.6))

def bell():
    emit(loft([(0, 3.1, 3.1), (0.35, 2.95, 2.95), (1.2, 2.3, 2.3), (3.8, 1.9, 1.9), (5.0, 1.6, 1.6), (5.6, 0.9, 0.9), (5.8, 0, 0)], 22), "Bell", "BRONZE", (0, 3.6, 0.2), (-78, 0, 0))
    emit(box(0.25, 3.0, 0.4), "Crack", "CHAR", (1.1, 2.4, 2.8), (0, 30, 0))
    emit(box(1.0, 1.0, 0.6, 0.1), "Rubble", "STONEDARK", (2.8, 5.5, 0.3), (10, 20, 30))
    emit(box(1.4, 1.0, 0.7, 0.1), "Rubble", "STONE", (-2.6, 6.0, 0.35), (-15, 5, 50))

def embalm_table():
    emit(box(6.0, 3.0, 0.5, 0.06), "Slab", "STONE", (0, 1.9, 3.0))
    for x in (-2.4, 2.4):
        emit(box(0.9, 2.2, 2.8, 0.06), "Leg", "STONEDARK", (x, 1.9, 1.4))
    emit(box(1.6, 2.4, 0.2), "Shroud", "CLOTHWHITE", (0.5, 1.9, 3.35))
    for i, x in enumerate((-2.2, -1.4, 1.6, 2.3)):
        h = (0.9, 0.7, 1.0, 0.6)[i]
        emit(cyl(0.3, h, 10), "Jar", "GLASS", (x, 0.8 if i % 2 else 2.9, 3.25 + h / 2))
        emit(cyl(0.22, h * 0.7, 8), "Liquid", "LIQUID", (x, 0.8 if i % 2 else 2.9, 3.25 + h * 0.36))
        emit(cyl(0.33, 0.12, 10), "Lid", "BRONZE", (x, 0.8 if i % 2 else 2.9, 3.25 + h + 0.06))

def banner():
    emit(cyl(0.12, 4.0, 8), "Rod", "ASHIRON", (0, 0.5, 14.0), (0, 90, 0))
    for i in range(5):
        x = -1.6 + i * 0.8
        ln = 7.0 - (i * 7 % 3) * 0.9
        emit(box(0.78, 0.08, ln), "Cloth", "CLOTHGREEN", (x, 0.55, 14.0 - ln / 2))
    emit(box(1.2, 0.1, 1.6), "Sigil", "BONE", (0, 0.62, 11.6))

def chandelier():
    emit(torus(2.4, 0.16, 26, 6), "Ring", "ASHIRON", (0, 0, 0))
    for a in range(8):
        ang = a * math.pi / 4
        x, y = 2.4 * math.cos(ang), 2.4 * math.sin(ang)
        emit(cyl(0.15, 0.6, 8), "Candle", "WAX", (x, y, 0.45))
        emit(loft([(0, 0.09, 0.09), (0.35, 0, 0)], 6), "Flame", "FLAME", (x, y, 0.78))
    for a in range(3):
        ang = a * 2 * math.pi / 3
        emit(box(0.1, 0.1, 6.2), "Chain", "ASHIRON", (1.2 * math.cos(ang), 1.2 * math.sin(ang), 3.0), (math.degrees(math.sin(ang)) * -0.3, math.degrees(math.cos(ang)) * 0.3, 0))

def gravestone():
    emit(box(2.4, 0.6, 2.6, 0.1), "Stone", "STONE", (0, 0.6, 1.3), (0, -6, 0))
    emit(cyl(1.2, 0.6, 16), "Top", "STONE", (0.14, 0.6, 2.6), (90, 0, 0))
    emit(box(0.3, 0.2, 1.4), "Cross", "STONEDARK", (0.05, 0.92, 1.8))
    emit(box(0.9, 0.2, 0.3), "Cross", "STONEDARK", (0.05, 0.92, 2.1))
    emit(sphere(0.9, 0.5, 0.25), "Moss", "MOSS", (-0.6, 0.85, 0.4))

def urns():
    for i, (x, y, s) in enumerate(((-0.9, 0.9, 1.0), (0.6, 0.8, 0.8), (0.0, 1.9, 1.2), (1.4, 1.7, 0.7))):
        emit(loft([(0, 0.35 * s, 0.35 * s), (0.5 * s, 0.6 * s, 0.6 * s), (1.2 * s, 0.55 * s, 0.55 * s), (1.6 * s, 0.25 * s, 0.25 * s), (1.8 * s, 0.32 * s, 0.32 * s)], 12), "Urn", ("BRONZE", "STONE", "BONEDARK", "BRONZE")[i], (x, y, 0))
        emit(cyl(0.3 * s, 0.1, 10), "Ash", "CLOTHASH", (x, y, 1.78 * s))

def arch():
    # decorative arch framing a 12-wide doorway; legs hug the wall
    for x in (-7.2, 7.2):
        emit(box(2.4, 1.2, 14.0, 0.1), "Jamb", "STONEDARK", (x, 0.6, 7.0))
    for i in range(9):
        a = math.pi * i / 8
        emit(box(1.9, 1.2, 1.9, 0.08), "Voussoir", "STONEDARK" if i % 2 else "STONE", (-7.2 * math.cos(a), 0.6, 14.0 + 4.2 * math.sin(a)), (0, -math.degrees(math.atan2(4.2 * math.cos(a), 7.2 * math.sin(a) + 1e-6)), 0))
    skull("Keystone", (0, 1.1, 17.2), 1.3, "BONE", "EMBER")

PROPS = [
    ("Sconce", sconce), ("HalfPillar", half_pillar), ("Niche", niche), ("Sarcophagus", sarcophagus),
    ("CoffinShelf", coffin_shelf), ("BonePile", bone_pile), ("Candelabra", candelabra), ("Altar", altar),
    ("Pew", pew), ("Bell", bell), ("EmbalmTable", embalm_table), ("Banner", banner), ("Chandelier", chandelier),
    ("Gravestone", gravestone), ("Urns", urns), ("Arch", arch),
]

def build():
    sc = bpy.data.scenes.get(SCENE) or bpy.data.scenes.new(SCENE)
    for o in list(sc.objects):
        bpy.data.objects.remove(o, do_unlink=True)
    G["SC"] = sc
    G["emit"].__globals__["SC"] = sc
    for i, (name, fn) in enumerate(PROPS):
        G["begin"].__globals__["SC"] = sc
        G["begin"](name, (i % 4) * 14.0, (i // 4) * 14.0)
        emit(box(0.05, 0.05, 0.05), "Origin", "STONE")
        fn()
    print("kit:", len(PROPS), "props,", len([o for o in sc.objects if o.type == "MESH"]), "meshes")
    return sc

def export(sc):
    win = bpy.context.window
    prev = win.scene
    win.scene = sc
    try:
        for o in bpy.context.view_layer.objects:
            o.select_set(o.type == "MESH" or o.type == "EMPTY")
        path = os.path.join(OUT, "CryptKit.glb")
        bpy.ops.export_scene.gltf(filepath=path, export_format="GLB", use_selection=True, use_active_scene=True, export_apply=True)
        print("exported", path, os.path.getsize(path))
    finally:
        win.scene = prev

if __name__ == "__main__":
    export(build())
