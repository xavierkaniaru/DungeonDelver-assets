# Helmets and leggings for the 24 Crypt of Ash armor sets (armor was split into Helmet /
# Chestpiece / Leggings on 2026-12-14). Run inside Blender; reuses build_crypt_gear.py's
# primitives and palette. Exports ArmorPieces.glb.
#
# Same body frame as the chest armor (blocky R15, studs, relative to the UpperTorso centre,
# Blender Z up, +Y = the character's front):
#   Head centre (0, 0, 1.3), size (2, 1, 1)  [the classic block head: 2 wide is the mesh box;
#                                             the visible head is about 1.2 across]
#   UpperLeg centre (+-0.5, 0, -1.81), size (1, 1.217, 1)
#   LowerLeg centre (+-0.5, 0, -3.01), size (1, 1.193, 1)
# Part names: <Set>_Helm or <Set>_Legs root, parts "<BONE>-<Name>" with BONE one of
# H (Head), LUL/RUL (upper legs), LLL/RLL (lower legs), LT (LowerTorso).
import bpy, math, os, runpy

G = runpy.run_path(os.path.expanduser("~/Documents/GitHub/DungeonDelver-assets/CryptGear/build_crypt_gear.py"), run_name="lib")
loft, tube, box, sphere, cyl, cone, torus, skull = (G[k] for k in ("loft", "tube", "box", "sphere", "cyl", "cone", "torus", "skull"))
OUT = os.path.expanduser("~/Documents/GitHub/DungeonDelver-assets/CryptGear")
SCENE = "ArmorPieces"

def emit(*a, **k):
    return G["emit"](*a, **k)

HZ = 1.3          # head centre
HR = 0.62         # visible head half-width (block head is ~1.2 across)
UL, LL = -1.81, -3.01
LEGX = 0.5

# ------------------------------------------------------------------ helmet pieces
def cap(key, rx=0.68, ry=0.66, z0=HZ - 0.05, z1=HZ + 0.72, thick=0.06):
    lv = [(z0, rx, ry), (HZ + 0.35, rx, ry), (HZ + 0.6, rx * 0.8, ry * 0.8), (z1, 0.04, 0.04)]
    emit(tube(lv, thick, 28, 2.4), "H-Cap", key)

def full_helm(key, slit="CHAR", rx=0.7, ry=0.68):
    emit(tube([(HZ - 0.62, rx, ry), (HZ + 0.3, rx + 0.02, ry + 0.02), (HZ + 0.62, rx * 0.75, ry * 0.75), (HZ + 0.72, 0.05, 0.05)], 0.07, 28, 3), "H-Helm", key)
    emit(box(0.9, 0.08, 0.1), "H-Slit", slit, (0, ry + 0.03, HZ + 0.08))
    emit(box(0.08, 0.08, 0.5), "H-Nasal", key, (0, ry + 0.06, HZ - 0.15))

def coif(key, rx=0.72, ry=0.7):
    # mail hood: open face
    emit(tube([(HZ - 0.75, 0.95, 0.75), (HZ - 0.45, rx, ry), (HZ + 0.4, rx, ry), (HZ + 0.7, 0.4, 0.4), (HZ + 0.76, 0.04, 0.04)], 0.06, 28, 2.2), "H-Coif", key)
    emit(box(1.0, 0.1, 0.9), "H-Face", "CHAR", (0, ry + 0.02, HZ - 0.05))  # dark face opening

def crest(key, h=0.35, l=1.2):
    emit(box(0.08, l, h, 0.03), "H-Crest", key, (0, -0.05, HZ + 0.72 + h / 2 - 0.05))

def horns(key, s=1.0, up=True):
    for sx in (-1, 1):
        lv = [(0, 0.12 * s, 0.12 * s), (0.25 * s, 0.1 * s, 0.1 * s), (0.5 * s, 0.06 * s, 0.06 * s), (0.7 * s, 0.0, 0.0)]
        emit(loft(lv, 8), "H-Horn", key, (sx * 0.66, 0.05, HZ + 0.35), (0, sx * (55 if up else 100), 0))

def brim(key, r=1.05, z=HZ + 0.18):
    emit(cyl(r, 0.06, 32), "H-Brim", key, (0, 0, z))

def pointed_hat(key, band=None, h=1.6, tip_bend=0.35):
    lv = [(0, 0.7, 0.7), (h * 0.35, 0.5, 0.5), (h * 0.7, 0.26, 0.26), (h, 0.02, 0.02, 0, -tip_bend)]
    emit(loft(lv, 20), "H-Hat", key, (0, 0, HZ + 0.25))
    brim(key, 1.1, HZ + 0.25)
    if band:
        emit(tube([(HZ + 0.27, 0.71, 0.71), (HZ + 0.42, 0.66, 0.66)], 0.03, 24, 2), "H-Band", band)

def hood(key, trim=None):
    emit(tube([(HZ - 0.7, 0.9, 0.72), (HZ - 0.3, 0.78, 0.74), (HZ + 0.4, 0.76, 0.72), (HZ + 0.75, 0.42, 0.46, 0, -0.18), (HZ + 0.85, 0.05, 0.05, 0, -0.35)], 0.07, 28, 2.2), "H-Hood", key)
    emit(box(1.05, 0.1, 1.0), "H-Shadow", "CHAR", (0, 0.7, HZ - 0.02))
    if trim:
        emit(torus(0.72, 0.04, 24, 6), "H-Trim", trim, (0, 0.18, HZ - 0.05), (70, 0, 0))

def mask(key, eye=None):
    emit(box(1.0, 0.08, 0.42, 0.04), "H-Mask", key, (0, 0.72, HZ - 0.25))
    if eye:
        for sx in (-1, 1):
            emit(sphere(0.07, n=8, rings=4), "H-Eye", eye, (sx * 0.22, 0.75, HZ + 0.12))

def circlet(key, gem=None, z=HZ + 0.32, points=0, pkey=None):
    emit(torus(0.72, 0.06, 28, 6), "H-Circlet", key, (0, 0, z))
    if gem:
        emit(sphere(0.11, n=10, rings=6), "H-Gem", gem, (0, 0.74, z + 0.02))
    for k in range(points):
        a = (k / points) * math.tau
        emit(cone(0.08, 0.35 + (0.2 if k % 2 == 0 else 0), 5), "H-Point", pkey or key, (math.sin(a) * 0.72, math.cos(a) * 0.72, z + 0.2))

def band_feathers(key, feather):
    emit(torus(0.7, 0.07, 28, 6), "H-Band", key, (0, 0, HZ + 0.2))
    for k, sx in enumerate((-1, -0.6)):
        emit(loft([(0, 0.08, 0.02), (0.3, 0.12, 0.02), (0.75, 0.02, 0.01)], 6), "H-Feather", feather, (sx * 0.66, -0.3, HZ + 0.25), (0, -40 - 15 * k, 20))
    for k in range(3):
        a = math.radians(200 + k * 20)
        emit(sphere(0.07, n=8, rings=4), "H-Bead", "BONE", (math.sin(a) * 0.72, math.cos(a) * 0.72, HZ + 0.12))

def mitre(key, trim):
    lv = [(0, 0.68, 0.6), (0.5, 0.62, 0.5), (0.95, 0.35, 0.25), (1.2, 0.04, 0.04)]
    emit(loft(lv, 20), "H-Mitre", key, (0, 0, HZ + 0.25))
    emit(tube([(HZ + 0.25, 0.69, 0.61), (HZ + 0.4, 0.68, 0.6)], 0.03, 24, 2), "H-MitreBand", trim)
    emit(box(0.1, 0.06, 0.7), "H-MitreCross", trim, (0, 0.5, HZ + 0.8))
    emit(box(0.4, 0.06, 0.1), "H-MitreCross", trim, (0, 0.5, HZ + 0.9))

def wings(key, s=1.0):
    for sx in (-1, 1):
        for k in range(3):
            emit(box(0.06, 0.55 * s - 0.1 * k, 0.16, 0.02), "H-Wing", key, (sx * (0.72 + 0.02 * k), -0.15 - 0.08 * k, HZ + 0.2 + 0.16 * k), (20 + 12 * k, 0, sx * 12))

def halo(key, ray=None, z=HZ + 1.0):
    emit(torus(0.75, 0.06, 32, 8), "H-Halo", key, (0, -0.25, z), (80, 0, 0))
    if ray:
        for a in range(10):
            ang = a * math.pi / 5
            emit(cone(0.05, 0.3 if a % 2 else 0.42, 4), "H-HaloRay", ray, (0.82 * math.cos(ang), -0.25 + 0.1 * math.sin(ang), z + 0.82 * math.sin(ang)), (0, 90 - math.degrees(ang), 0))

def skull_helm(key, eye):
    skull("H-SkullHelm", (0, 0.1, HZ + 0.35), 1.35, key, eye)

def crown(key, gem=None, h=0.42, n=7, z=HZ + 0.5):
    emit(tube([(z, 0.74, 0.74), (z + 0.22, 0.76, 0.76)], 0.05, 28, 2), "H-Crown", key)
    for k in range(n):
        a = (k / n) * math.tau
        emit(cone(0.12, h + (0.18 if k % 2 == 0 else 0), 4), "H-CrownSpike", key, (math.sin(a) * 0.74, math.cos(a) * 0.74, z + 0.22 + h / 2))
    if gem:
        emit(sphere(0.13, n=10, rings=6), "H-CrownGem", gem, (0, 0.78, z + 0.12))

# ------------------------------------------------------------------ leg pieces
def thighs(key, r=0.56, ry=0.56, length=1.1, trim=None):
    for sx, b in ((-1, "LUL"), (1, "RUL")):
        emit(tube([(UL - length / 2, r, ry), (UL + length / 2, r + 0.02, ry + 0.02)], 0.06, 22, 2.6), b + "-Thigh", key, (sx * LEGX, 0, 0))
        if trim:
            emit(tube([(UL + length / 2 - 0.08, r + 0.03, ry + 0.03), (UL + length / 2, r + 0.03, ry + 0.03)], 0.03, 22, 2.6), b + "-ThighTrim", trim, (sx * LEGX, 0, 0))

def knees(key, s=1.0, spike=None):
    for sx, b in ((-1, "LLL"), (1, "RLL")):
        emit(sphere(0.32 * s, 0.22 * s, 0.3 * s, 12, 6), b + "-Knee", key, (sx * LEGX, 0.5, LL + 0.52))
        if spike:
            emit(cone(0.08, 0.35, 5), b + "-KneeSpike", spike, (sx * LEGX, 0.68, LL + 0.55), (-75, 0, 0))

def greaves(key, r=0.55, ry=0.55, length=1.05, trim=None):
    for sx, b in ((-1, "LLL"), (1, "RLL")):
        emit(tube([(LL - length / 2, r + 0.02, ry + 0.04), (LL + length / 2, r, ry)], 0.06, 22, 2.6), b + "-Greave", key, (sx * LEGX, 0, 0))
        if trim:
            emit(tube([(LL - length / 2, r + 0.04, ry + 0.06), (LL - length / 2 + 0.1, r + 0.04, ry + 0.06)], 0.03, 22, 2.6), b + "-GreaveTrim", trim, (sx * LEGX, 0, 0))

def wraps(key, n=4, lower=True):
    for sx in (-1, 1):
        for k in range(n):
            z = (LL if lower else UL) - 0.4 + k * 0.26
            b = ("LLL" if sx < 0 else "RLL") if lower else ("LUL" if sx < 0 else "RUL")
            emit(tube([(z - 0.05, 0.56, 0.56), (z + 0.05, 0.56, 0.56)], 0.04, 20, 2.6), b + "-Wrap", key, (sx * LEGX, 0, 0), (0, sx * 8, 0))

def trousers(key, r=0.54):
    for sx, (bu, bl) in ((-1, ("LUL", "LLL")), (1, ("RUL", "RLL"))):
        emit(tube([(UL - 0.6, r, r), (UL + 0.6, r + 0.02, r + 0.02)], 0.05, 22, 2.6), bu + "-Trouser", key, (sx * LEGX, 0, 0))
        emit(tube([(LL - 0.55, r - 0.01, r - 0.01), (LL + 0.6, r, r)], 0.05, 22, 2.6), bl + "-Trouser", key, (sx * LEGX, 0, 0))

def boots(key, cuff=None):
    for sx, b in ((-1, "LLL"), (1, "RLL")):
        emit(tube([(LL - 0.6, 0.56, 0.58), (LL - 0.05, 0.55, 0.56)], 0.06, 22, 2.6), b + "-Boot", key, (sx * LEGX, 0, 0))
        if cuff:
            emit(tube([(LL - 0.1, 0.6, 0.62), (LL + 0.02, 0.6, 0.62)], 0.04, 22, 2.6), b + "-Cuff", cuff, (sx * LEGX, 0, 0))

def skirt(key, length=1.6, trim=None, n=8):
    # long robe skirt hanging from the waist (LowerTorso), split so the legs can move
    for k in range(n):
        a = (k / n) * math.tau
        x, y = math.sin(a) * 1.0, math.cos(a) * 0.55
        emit(box(0.42, 0.05, length, 0.02), "LT-Skirt", key, (x, y, -1.15 - length / 2), (math.degrees(-math.sin(a)) * 0.12, 0, -math.degrees(a)))
        if trim:
            emit(box(0.44, 0.06, 0.08), "LT-SkirtTrim", trim, (x * 1.02, y * 1.04, -1.15 - length + 0.04), (0, 0, -math.degrees(a)))

def bone_plates(key, n=3):
    for sx, b in ((-1, "LUL"), (1, "RUL")):
        for k in range(n):
            emit(box(0.7, 0.08, 0.12, 0.03), b + "-Bone", key, (sx * LEGX, 0.58, UL + 0.35 - k * 0.3), (0, 0, 0))

def glowstrip(key, lower=True):
    for sx, b in ((-1, "LLL" if lower else "LUL"), (1, "RLL" if lower else "RUL")):
        emit(box(0.1, 0.06, 0.8), b + "-Glow", key, (sx * LEGX, 0.6, (LL if lower else UL)))

# ------------------------------------------------------------------ sets
def warrior(v):
    if v == "rusted_mail":
        H = lambda: (coif("MAIL"),)
        L = lambda: (trousers("MAIL"), boots("LEATHERDARK"), knees("RUST", 0.9))
    elif v == "crypt_guard":
        H = lambda: (full_helm("IRON"),)
        L = lambda: (thighs("IRON"), knees("IRON"), greaves("IRON"))
    elif v == "bone_cuirass":
        H = lambda: (cap("LEATHERDARK"), horns("BONE", 0.9), mask("BONE", "EMBER"))
        L = lambda: (trousers("LEATHERDARK"), bone_plates("BONE"), knees("BONEDARK", 1.0, "BONE"), boots("LEATHER"))
    elif v == "ashen_knight":
        H = lambda: (full_helm("ASHIRON", "CHAR"), crest("BRONZE"))
        L = lambda: (thighs("ASHIRON", trim="BRONZE"), knees("ASHIRON"), greaves("ASHIRON", trim="BRONZE"))
    elif v == "deathwarden":
        H = lambda: (full_helm("ASHIRON", "EMBER"), horns("ASHIRON", 1.1))
        L = lambda: (thighs("ASHIRON", trim="EMBER"), knees("ASHIRON", 1.1, "ASHIRON"), greaves("ASHIRON", trim="EMBER"), glowstrip("EMBER"))
    elif v == "ashen_king":
        H = lambda: (full_helm("ASHIRON", "SOUL"), crown("GOLD", "SOUL", 0.4, 7, HZ + 0.6))
        L = lambda: (thighs("ASHIRON", trim="GOLD"), knees("GOLD", 1.15, "BONE"), greaves("ASHIRON", trim="GOLD"), glowstrip("SOUL"))
    return H, L

def ranger(v):
    if v == "grave_robber":
        H = lambda: (cap("LEATHER", z1=HZ + 0.65), mask("CLOTHASH"))
        L = lambda: (trousers("LEATHERDARK"), wraps("LEATHER"), boots("LEATHER"))
    elif v == "hunter_hide":
        H = lambda: (hood("CLOTHASH"),)
        L = lambda: (trousers("LEATHER"), wraps("LEATHERDARK", 3, False), boots("LEATHERDARK", "LEATHER"))
    elif v == "ashwalker":
        H = lambda: (hood("CLOTHASH", "EMBER"), mask("CHAR"))
        L = lambda: (trousers("CHAR"), wraps("CLOTHASH"), boots("LEATHERDARK", "EMBER"))
    elif v == "bone_strung":
        H = lambda: (band_feathers("LEATHERDARK", "BONEDARK"),)
        L = lambda: (trousers("LEATHER"), bone_plates("BONE", 2), boots("LEATHERDARK", "BONE"))
    elif v == "gravewind":
        H = lambda: (hood("CLOTHGREEN", "SOUL"), mask("ASHIRON", "SOUL"))
        L = lambda: (trousers("LEATHERDARK"), wraps("CLOTHGREEN"), boots("ASHIRON", "SOUL"))
    elif v == "wailing":
        H = lambda: (hood("CLOTHGREEN", "SOUL"), mask("BONE", "SOUL"), circlet("BONE", None, HZ + 0.4, 6, "BONE"))
        L = lambda: (trousers("CHAR"), bone_plates("BONE", 2), knees("BONE", 1.0, "BONE"), boots("ASHIRON", "SOUL"), glowstrip("SOUL"))
    return H, L

def mage(v):
    if v == "novice_robe":
        H = lambda: (pointed_hat("CLOTHASH", "LEATHER"),)
        L = lambda: (skirt("CLOTHASH", 1.5), boots("LEATHER"))
    elif v == "candlekeeper":
        H = lambda: (hood("CLOTHWHITE", "BRONZE"), circlet("BRONZE", "FLAME", HZ + 0.55))
        L = lambda: (skirt("CLOTHWHITE", 1.6, "BRONZE"), boots("LEATHERDARK"))
    elif v == "ossuary":
        H = lambda: (circlet("BONEDARK", "SOUL", HZ + 0.3, 8, "BONE"),)
        L = lambda: (skirt("CLOTHPURPLE", 1.6, "BONE"), boots("BONEDARK"))
    elif v == "embercloth":
        H = lambda: (pointed_hat("CHAR", "EMBER", 1.7, 0.45),)
        L = lambda: (skirt("CLOTHRED", 1.65, "EMBER"), boots("CHAR", "EMBER"))
    elif v == "necrotic":
        H = lambda: (hood("CLOTHPURPLE", "SOUL"), circlet("BONE", None, HZ + 0.5, 7, "BONE"))
        L = lambda: (skirt("CLOTHPURPLE", 1.7, "SOUL"), boots("ASHIRON", "SOUL"))
    elif v == "lich_regalia":
        H = lambda: (crown("BONE", "SOUL", 0.55, 9, HZ + 0.45), mask("GOLD", "SOUL"))
        L = lambda: (skirt("CLOTHPURPLE", 1.8, "GOLD", 10), boots("GOLD", "SOUL"))
    return H, L

def cleric(v):
    if v == "chapel_tabard":
        H = lambda: (coif("CLOTHWHITE"),)
        L = lambda: (trousers("CLOTHWHITE"), boots("LEATHER"))
    elif v == "pilgrim_vest":
        H = lambda: (hood("CLOTHASH", "LEATHER"),)
        L = lambda: (trousers("LEATHER"), wraps("CLOTHASH"), boots("LEATHERDARK"))
    elif v == "bellringer":
        H = lambda: (mitre("CLOTHWHITE", "BRONZE"),)
        L = lambda: (skirt("CLOTHWHITE", 1.4, "BRONZE"), boots("BRONZE"))
    elif v == "reliquary_guard":
        H = lambda: (full_helm("BRONZE", "CHAR"), crest("GOLD", 0.3, 1.0))
        L = lambda: (thighs("BRONZE", trim="GOLD"), knees("BRONZE"), greaves("BRONZE", trim="GOLD"))
    elif v == "saints_plate":
        H = lambda: (full_helm("IRON", "HOLY"), wings("GOLD"))
        L = lambda: (thighs("IRON", trim="GOLD"), knees("GOLD"), greaves("IRON", trim="GOLD"), glowstrip("HOLY"))
    elif v == "sepulcher":
        H = lambda: (full_helm("GOLD", "HOLY"), wings("GOLD", 1.2), halo("HOLY", "GOLD"))
        L = lambda: (thighs("GOLD", trim="HOLY"), knees("GOLD", 1.1), greaves("GOLD", trim="HOLY"), glowstrip("HOLY"))
    return H, L

SETS = [
    ("AW_RustedMail", warrior, "rusted_mail"), ("AW_CryptGuard", warrior, "crypt_guard"), ("AW_BoneCuirass", warrior, "bone_cuirass"),
    ("AW_AshenKnight", warrior, "ashen_knight"), ("AW_Deathwarden", warrior, "deathwarden"), ("AW_AshenKing", warrior, "ashen_king"),
    ("AR_GraveRobber", ranger, "grave_robber"), ("AR_HunterHide", ranger, "hunter_hide"), ("AR_Ashwalker", ranger, "ashwalker"),
    ("AR_BoneStrung", ranger, "bone_strung"), ("AR_Gravewind", ranger, "gravewind"), ("AR_Wailing", ranger, "wailing"),
    ("AM_NoviceRobe", mage, "novice_robe"), ("AM_Candlekeeper", mage, "candlekeeper"), ("AM_Ossuary", mage, "ossuary"),
    ("AM_Embercloth", mage, "embercloth"), ("AM_Necrotic", mage, "necrotic"), ("AM_LichRegalia", mage, "lich_regalia"),
    ("AC_ChapelTabard", cleric, "chapel_tabard"), ("AC_PilgrimVest", cleric, "pilgrim_vest"), ("AC_Bellringer", cleric, "bellringer"),
    ("AC_ReliquaryGuard", cleric, "reliquary_guard"), ("AC_SaintsPlate", cleric, "saints_plate"), ("AC_Sepulcher", cleric, "sepulcher"),
]

def build():
    sc = bpy.data.scenes.get(SCENE) or bpy.data.scenes.new(SCENE)
    for o in list(sc.objects):
        bpy.data.objects.remove(o, do_unlink=True)
    G["emit"].__globals__["SC"] = sc
    G["begin"].__globals__["SC"] = sc
    for i, (name, fn, v) in enumerate(SETS):
        H, L = fn(v)
        G["begin"](name + "_Helm", (i % 6) * 5.0, (i // 6) * 9.0)
        emit(box(0.05, 0.05, 0.05), "Origin", "STONE")
        H()
        G["begin"](name + "_Legs", (i % 6) * 5.0 + 2.5, (i // 6) * 9.0)
        emit(box(0.05, 0.05, 0.05), "Origin", "STONE")
        L()
    print("pieces:", len(SETS) * 2, "models,", len([o for o in sc.objects if o.type == "MESH"]), "meshes")
    return sc

def export(sc):
    win = bpy.context.window
    prev = win.scene
    win.scene = sc
    try:
        for o in bpy.context.view_layer.objects:
            o.select_set(o.type == "MESH" or o.type == "EMPTY")
        path = os.path.join(OUT, "ArmorPieces.glb")
        bpy.ops.export_scene.gltf(filepath=path, export_format="GLB", use_selection=True, use_active_scene=True, export_apply=True)
        print("exported", path, os.path.getsize(path))
    finally:
        win.scene = prev

if __name__ == "__main__":
    export(build())
