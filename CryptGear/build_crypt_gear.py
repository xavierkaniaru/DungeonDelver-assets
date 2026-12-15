# Crypt of Ash gear: 16 weapons (2 Rare, 1 Epic, 1 Legendary per class) and
# 24 armor sets (2 Common, 2 Rare, 1 Epic, 1 Legendary per class).
# Run inside Blender. Builds scene "CryptGear"; parts are named
#   <Root>__<Part>__<MAT>        (weapons; Handle centred at the root, blade/shaft +Z, guard X)
#   <Root>__<BONE>-<Part>__<MAT> (armor; BONE = UT, LT, LA, RA; built on a blocky R15 body,
#                                  UpperTorso centred at the root, front = +Y)
# Roblox maps MAT to a material + colour (see PAL), so GLB colours don't matter there.
import bpy, bmesh, math, os
from mathutils import Vector, Euler, Matrix

OUT = os.path.expanduser("~/Documents/GitHub/DungeonDelver-assets/CryptGear")
SCENE = "CryptGear"

PAL = {  # key: (r, g, b, emissive)
    "BONE": (226, 214, 186, 0), "BONEDARK": (180, 164, 134, 0),
    "ASHIRON": (58, 56, 60, 0), "IRON": (140, 140, 146, 0), "MAIL": (105, 105, 110, 0),
    "RUST": (122, 74, 50, 0), "BRONZE": (170, 118, 58, 0), "GOLD": (214, 170, 70, 0),
    "LEATHER": (96, 64, 42, 0), "LEATHERDARK": (56, 41, 33, 0),
    "CLOTHASH": (96, 93, 92, 0), "CLOTHGREEN": (48, 78, 56, 0), "CLOTHWHITE": (205, 198, 182, 0),
    "CLOTHPURPLE": (68, 44, 88, 0), "CLOTHRED": (104, 30, 32, 0),
    "WOOD": (112, 80, 54, 0), "WOODDARK": (62, 46, 34, 0), "CHAR": (36, 31, 29, 0),
    "STONE": (124, 124, 120, 0), "STONEDARK": (84, 84, 82, 0), "WAX": (236, 226, 200, 0),
    "STRING": (222, 220, 210, 0), "GLASS": (110, 210, 150, 0),
    "SOUL": (90, 255, 150, 1), "EMBER": (255, 118, 38, 1), "FLAME": (255, 196, 90, 1),
    "HOLY": (255, 226, 140, 1),
}

# ------------------------------------------------------------------ scene / materials
def get_scene():
    sc = bpy.data.scenes.get(SCENE) or bpy.data.scenes.new(SCENE)
    for o in list(sc.objects):
        bpy.data.objects.remove(o, do_unlink=True)
    return sc

def mat(key):
    name = "CG_" + key
    m = bpy.data.materials.get(name)
    if m:
        return m
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    bsdf = next(n for n in m.node_tree.nodes if n.type == "BSDF_PRINCIPLED")
    r, g, b, e = PAL[key]
    col = (r / 255) ** 2.2, (g / 255) ** 2.2, (b / 255) ** 2.2, 1
    bsdf.inputs["Base Color"].default_value = col
    metal = key in ("ASHIRON", "IRON", "MAIL", "RUST", "BRONZE", "GOLD")
    bsdf.inputs["Metallic"].default_value = 0.8 if metal else 0.0
    bsdf.inputs["Roughness"].default_value = 0.45 if metal else 0.75
    if e:
        for nm in ("Emission Color", "Emission"):
            if nm in bsdf.inputs:
                bsdf.inputs[nm].default_value = col
                break
        bsdf.inputs["Emission Strength"].default_value = 4.0
    m.diffuse_color = col
    return m

SC = None
ROOT = None
COUNT = {}

def begin(root_name, x, y=0.0):
    global ROOT
    e = bpy.data.objects.new(root_name, None)
    e.location = (x, y, 0)
    SC.collection.objects.link(e)
    ROOT = e
    COUNT.clear()

def emit(bm, part, key, loc=(0, 0, 0), rot=(0, 0, 0), scale=(1, 1, 1)):
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
    n = COUNT.get(part, 0)
    COUNT[part] = n + 1
    pname = part if n == 0 else f"{part}{n}"
    name = f"{ROOT.name}__{pname}__{key}"
    me = bpy.data.meshes.new(name)
    bm.to_mesh(me)
    bm.free()
    me.materials.append(mat(key))
    for p in me.polygons:
        p.use_smooth = False
    o = bpy.data.objects.new(name, me)
    SC.collection.objects.link(o)
    o.parent = ROOT
    o.location = loc
    o.rotation_euler = Euler([math.radians(a) for a in rot])
    o.scale = scale
    return o

# ------------------------------------------------------------------ primitives
def loft(levels, n=16, cap0=True, cap1=True, phase=0.0):
    """levels: (z, rx, ry[, cx, cy]); rx=ry=0 gives a pole."""
    bm = bmesh.new()
    rings = []
    for lv in levels:
        z, rx, ry = lv[0], lv[1], lv[2]
        cx = lv[3] if len(lv) > 3 else 0.0
        cy = lv[4] if len(lv) > 4 else 0.0
        if rx == 0 and ry == 0:
            rings.append([bm.verts.new((cx, cy, z))])
        else:
            ring = []
            for i in range(n):
                a = phase + 2 * math.pi * i / n
                ring.append(bm.verts.new((cx + rx * math.cos(a), cy + ry * math.sin(a), z)))
            rings.append(ring)
    for a, b in zip(rings, rings[1:]):
        if len(a) == 1 and len(b) == 1:
            continue
        if len(a) == 1:
            for i in range(n):
                bm.faces.new((a[0], b[i], b[(i + 1) % n]))
        elif len(b) == 1:
            for i in range(n):
                bm.faces.new((a[i], b[0], a[(i + 1) % n]))
        else:
            for i in range(n):
                bm.faces.new((a[i], a[(i + 1) % n], b[(i + 1) % n], b[i]))
    if cap0 and len(rings[0]) > 1:
        bm.faces.new(list(reversed(rings[0])))
    if cap1 and len(rings[-1]) > 1:
        bm.faces.new(rings[-1])
    return bm

def tube(levels, thick, n=24, p=2.0):
    """Closed thick shell: outer loft up, inner loft back down. p>2 squares the ring (superellipse)."""
    bm = bmesh.new()
    def se(v):
        return math.copysign(abs(v) ** (2.0 / p), v)
    def ring(z, rx, ry, cx, cy):
        return [bm.verts.new((cx + rx * se(math.cos(2 * math.pi * i / n)), cy + ry * se(math.sin(2 * math.pi * i / n)), z)) for i in range(n)]
    outer = [ring(l[0], l[1], l[2], *(l[3:5] if len(l) > 3 else (0, 0))) for l in levels]
    inner = [ring(l[0], max(l[1] - thick, 0.01), max(l[2] - thick, 0.01), *(l[3:5] if len(l) > 3 else (0, 0))) for l in levels]
    def bridge(a, b):
        for i in range(n):
            bm.faces.new((a[i], a[(i + 1) % n], b[(i + 1) % n], b[i]))
    for a, b in zip(outer, outer[1:]):
        bridge(a, b)
    for a, b in zip(inner, inner[1:]):
        bridge(b, a)
    bridge(inner[0], outer[0])
    bridge(outer[-1], inner[-1])
    return bm

def box(sx, sy, sz, bevel=0.0):
    bm = bmesh.new()
    bmesh.ops.create_cube(bm, size=1.0)
    bmesh.ops.scale(bm, vec=(sx, sy, sz), verts=bm.verts)
    if bevel > 0:
        bmesh.ops.bevel(bm, geom=bm.edges[:] + bm.verts[:], offset=bevel, segments=2, affect="EDGES", profile=0.5)
    return bm

def sphere(rx, ry=None, rz=None, n=14, rings=8):
    ry = rx if ry is None else ry
    rz = rx if rz is None else rz
    lv = [(-rz, 0, 0)]
    for i in range(1, rings):
        t = math.pi * i / rings - math.pi / 2
        lv.append((rz * math.sin(t), rx * math.cos(t), ry * math.cos(t)))
    lv.append((rz, 0, 0))
    return loft(lv, n)

def cyl(r, h, n=12, r2=None):
    r2 = r if r2 is None else r2
    return loft([(-h / 2, r, r), (h / 2, r2, r2)], n)

def cone(r, h, n=8):
    return loft([(0, r, r), (h, 0, 0)], n)

def torus(R, r, n=20, m=8, arc=1.0):
    bm = bmesh.new()
    full = arc >= 0.999
    cnt = n if full else n + 1
    rings = []
    for i in range(cnt):
        a = 2 * math.pi * arc * i / n
        c = Vector((R * math.cos(a), R * math.sin(a), 0))
        out = Vector((math.cos(a), math.sin(a), 0))
        rings.append([bm.verts.new(c + out * r * math.cos(2 * math.pi * j / m) + Vector((0, 0, r * math.sin(2 * math.pi * j / m)))) for j in range(m)])
    for i in range(cnt if full else cnt - 1):
        a, b = rings[i], rings[(i + 1) % cnt]
        for j in range(m):
            bm.faces.new((a[j], b[j], b[(j + 1) % m], a[(j + 1) % m]))
    if not full:
        bm.faces.new(list(reversed(rings[0])))
        bm.faces.new(rings[-1])
    return bm

def blade(levels, n=4):
    """levels (z, half-width, half-thickness, xoff). Diamond cross-section, pointed tip."""
    return loft([(z, w, t, x, 0) for (z, w, t, x) in levels], n, cap0=True, cap1=True)

# ------------------------------------------------------------------ composite bits
def grip(z0, z1, r, key, wrapkey=None, wraps=0):
    emit(cyl(r, z1 - z0), "Handle", key, (0, 0, (z0 + z1) / 2))
    if wrapkey and wraps:
        step = (z1 - z0 - 0.2) / wraps
        for i in range(wraps):
            emit(torus(r + 0.015, 0.035, 14, 6), "Wrap", wrapkey, (0, 0, z0 + 0.1 + step * (i + 0.5)))

def skull(part, loc, s, key, eye, rot=(0, 0, 0), face=Vector((0, 1, 0))):
    """Skull facing +Y in its own frame."""
    x, y, z = loc
    R = Euler([math.radians(a) for a in rot]).to_matrix()
    def at(v):
        return tuple(Vector((x, y, z)) + R @ (Vector(v) * s))
    emit(sphere(0.5 * s, 0.55 * s, 0.48 * s), part, key, at((0, 0, 0.1)), rot)
    emit(box(0.62 * s, 0.4 * s, 0.32 * s, 0.05 * s), part + "Jaw", key, at((0, 0.22, -0.32)), rot)
    for sx in (-0.19, 0.19):
        emit(sphere(0.12 * s, 0.07 * s, 0.13 * s, 8, 5), part + "Eye", eye, at((sx, 0.47, 0.05)), rot)
    emit(cone(0.06 * s, 0.12 * s, 3), part + "Nose", eye, at((0, 0.52, -0.12)), (rot[0] + 180, rot[1], rot[2]))

# ================================================================== WEAPONS
def w_gravedigger():
    grip(-0.95, 0.95, 0.17, "WOOD", "LEATHER", 6)
    emit(sphere(0.26), "Pommel", "IRON", (0, 0, -1.12))
    emit(box(1.5, 0.36, 0.28, 0.05), "Guard", "IRON", (0, 0, 1.08))
    emit(cyl(0.26, 0.5, 10, 0.34), "Socket", "IRON", (0, 0, 1.45))
    emit(blade([(1.55, 0.5, 0.1, 0), (2.4, 0.62, 0.11, 0), (4.6, 0.64, 0.1, 0), (5.7, 0.55, 0.09, 0), (6.4, 0.26, 0.06, 0), (6.75, 0, 0, 0)]), "Blade", "RUST")
    for i, z in enumerate((2.6, 3.4, 4.2)):
        emit(sphere(0.07, 0.04, 0.07, 8, 4), "Rivet", "IRON", (0.42 * (1 if i % 2 else -1), 0.1, z))

def w_bonecleaver():
    emit(loft([(-1.05, 0.24, 0.22), (-0.85, 0.16, 0.15), (0.85, 0.15, 0.14), (1.0, 0.22, 0.2), (1.1, 0, 0)], 12), "Handle", "BONE")
    for z in (-0.4, 0.0, 0.4):
        emit(torus(0.17, 0.04, 12, 6), "Wrap", "LEATHERDARK", (0, 0, z))
    emit(sphere(0.34, 0.3, 0.16), "Guard", "BONEDARK", (0, 0, 1.15))
    lv = [(1.25, 0.42, 0.1, 0.12), (2.0, 0.74, 0.12, 0.3), (4.4, 0.82, 0.11, 0.34), (5.8, 0.74, 0.1, 0.28), (6.4, 0.42, 0.07, 0.12), (6.65, 0, 0, 0)]
    emit(blade(lv), "Blade", "BONEDARK")
    for i in range(7):
        z = 2.0 + i * 0.6
        emit(cone(0.09, 0.28, 4), "Tooth", "BONE", (-0.42, 0, z), (0, -90, 0))
    emit(blade([(1.6, 0.06, 0.12, 0.55), (5.6, 0.05, 0.12, 0.6), (5.9, 0, 0, 0.6)]), "Crack", "BONE")

def w_ashbound():
    grip(-1.0, 1.0, 0.17, "CHAR", "LEATHERDARK", 7)
    skull("Pommel", (0, 0, -1.35), 0.55, "ASHIRON", "EMBER", (0, 0, 0))
    emit(box(2.5, 0.42, 0.3, 0.06), "Guard", "ASHIRON", (0, 0, 1.12))
    for sx in (-1, 1):
        emit(cone(0.16, 0.6, 4), "GuardSpike", "ASHIRON", (1.2 * sx, 0, 1.05), (180, 25 * sx, 0))
        emit(sphere(0.08, n=8, rings=4), "GuardEmber", "EMBER", (0.55 * sx, 0.2, 1.12))
    emit(blade([(1.25, 0.44, 0.11, 0), (5.6, 0.38, 0.1, 0), (6.9, 0.22, 0.07, 0), (7.5, 0, 0, 0)]), "Blade", "ASHIRON")
    emit(blade([(1.5, 0.07, 0.125, 0), (6.4, 0.05, 0.12, 0), (6.7, 0, 0, 0)]), "Fuller", "EMBER")
    for i, z in enumerate((2.3, 3.4, 4.6, 5.6)):
        s = 1 if i % 2 else -1
        emit(box(0.28, 0.24, 0.035), "Crack", "EMBER", (0.18 * s, 0, z), (0, 35 * s, 0))

def w_requiem():
    grip(-1.0, 1.0, 0.17, "ASHIRON", "CLOTHGREEN", 7)
    emit(sphere(0.24), "Pommel", "SOUL", (0, 0, -1.25))
    for a in range(4):
        emit(cone(0.07, 0.45, 4), "Claw", "ASHIRON", (0.18 * math.cos(a * math.pi / 2), 0.18 * math.sin(a * math.pi / 2), -1.05), (180 + 0, 0, 0))
    skull("Guard", (0, 0, 1.2), 0.62, "BONE", "SOUL")
    for sx in (-1, 1):
        for i in range(3):
            emit(torus(0.55 - i * 0.1, 0.05, 16, 6, arc=0.45), "Rib", "BONE", (0.35 * sx, 0, 1.05 + i * 0.02), (90, 0, 0 if sx > 0 else 180))
    lv = []
    z = 1.45
    i = 0
    while z < 6.9:
        lv.append((z, 0.46 if i % 2 == 0 else 0.36, 0.05, 0))
        z += 0.55
        i += 1
    lv += [(7.3, 0.2, 0.04, 0), (7.7, 0, 0, 0)]
    emit(blade(lv), "Edge", "SOUL")
    emit(blade([(l[0], l[1] * 0.78, 0.1, 0) if l[1] else l for l in lv]), "Blade", "ASHIRON")
    for z in (2.4, 3.8, 5.2):
        emit(box(0.16, 0.22, 0.16), "Rune", "SOUL", (0, 0, z), (0, 45, 0))

def bow_limbs(key, length=3.5, curve=0.85, w0=0.13, w1=0.06, recurve=0.0, tipkey=None):
    for sgn, nm in ((1, "UpperLimb"), (-1, "LowerLimb")):
        lv = []
        for k in range(9):
            t = k / 8
            z = 0.45 + (length - 0.45) * t
            x = 0.15 - curve * t * t + recurve * max(0, t - 0.8) * 5 * (t - 0.8)
            lv.append((z * sgn, w0 + (w1 - w0) * t, 0.1 - 0.04 * t, x))
        if sgn < 0:
            lv.reverse()
        emit(loft([(l[0], l[1], l[2], l[3], 0) for l in lv], 10), nm, key)
        if tipkey:
            tipx = 0.15 - curve + recurve
            emit(cone(0.09, 0.35, 6), nm + "Tip", tipkey, (tipx, 0, (length - 0.05) * sgn), (0 if sgn > 0 else 180, 0, 0))
    return 0.15 - curve + recurve

def bow_string(x, length, key="STRING", r=0.03):
    emit(cyl(r, length * 2 - 0.1, 6), "String", key, (x + 0.02, 0, 0))

def r_ashen():
    grip(-0.55, 0.55, 0.2, "LEATHERDARK", "CHAR", 4)
    tx = bow_limbs("CHAR", 3.5, 0.85, tipkey="EMBER")
    for z in (1.2, 2.1, -1.2, -2.1):
        emit(box(0.05, 0.22, 0.3), "Ember", "EMBER", (0.18 - 0.85 * ((abs(z) - 0.45) / 3.05) ** 2 + 0.11, 0, z), (0, 20 if z > 0 else -20, 0))
    bow_string(tx, 3.45)

def r_ribcage():
    grip(-0.55, 0.55, 0.2, "LEATHER", "BONEDARK", 4)
    tx = bow_limbs("BONEDARK", 3.6, 0.9, w0=0.1, w1=0.05)
    for sgn in (1, -1):
        for k in range(1, 9):
            t = k / 9
            z = (0.45 + 3.15 * t) * sgn
            x = 0.15 - 0.9 * t * t
            emit(sphere(0.16 - 0.06 * t, 0.15 - 0.05 * t, 0.1), "Vertebra", "BONE", (x, 0, z))
        emit(cone(0.1, 0.45, 6), "Claw", "BONE", (tx, 0, 3.55 * sgn), (0 if sgn > 0 else 180, -35 * sgn, 0))
    bow_string(tx, 3.55)

def r_gravewind():
    grip(-0.6, 0.6, 0.21, "WOODDARK", "LEATHERDARK", 5)
    tx = bow_limbs("WOODDARK", 4.1, 0.95, w0=0.15, w1=0.07, tipkey="ASHIRON")
    for sgn in (1, -1):
        for z in (1.4, 2.6):
            t = (z - 0.45) / 3.65
            emit(box(0.3, 0.26, 0.12, 0.03), "Plate", "ASHIRON", (0.15 - 0.95 * t * t + 0.05, 0, z * sgn))
        for j in range(3):
            emit(box(0.04, 0.16 - j * 0.03, 0.9 + j * 0.35), "Streamer", "CLOTHGREEN", (tx + 0.05 + j * 0.06, 0.02 * j, 4.0 * sgn - (0.45 + j * 0.18)), (0, 8 * j, 0))
    emit(sphere(0.17), "Gem", "SOUL", (0.25, 0, 0))
    bow_string(tx, 4.05)

def r_wailing():
    grip(-0.6, 0.6, 0.21, "ASHIRON", "CLOTHGREEN", 5)
    tx = bow_limbs("BONE", 3.9, 1.0, w0=0.15, w1=0.07, recurve=0.35)
    for sgn in (1, -1):
        for z in (1.1, 1.9, 2.7):
            t = (z - 0.45) / 3.45
            emit(box(0.22, 0.3, 0.14, 0.04), "Plate", "ASHIRON", (0.15 - 1.0 * t * t + 0.06, 0, z * sgn), (0, -25 * t * sgn, 0))
        emit(loft([(0, 0.1, 0.1), (0.35, 0.07, 0.07), (0.75, 0, 0)], 8), "Wisp", "SOUL", (tx, 0, 3.85 * sgn), (0 if sgn > 0 else 180, 30 * sgn, 0))
    skull("Grip", (0.32, 0, 0), 0.5, "BONE", "SOUL", (0, 0, -90))
    bow_string(tx, 3.85, "SOUL", 0.035)

def staff_shaft(key, wrapkey=None, ferrule="IRON"):
    emit(loft([(-2.0, 0.17, 0.17), (2.0, 0.19, 0.19), (4.2, 0.17, 0.17)], 12), "Handle", key)
    if wrapkey:
        for i in range(5):
            emit(torus(0.2, 0.035, 14, 6), "Wrap", wrapkey, (0, 0, -0.48 + i * 0.24))
    emit(cone(0.19, 0.4, 10), "Ferrule", ferrule, (0, 0, -1.95), (180, 0, 0))

def m_candle():
    staff_shaft("WOODDARK", "LEATHER")
    for z in (1.4, 3.0, 4.1):
        emit(torus(0.2, 0.04, 14, 6), "Band", "IRON", (0, 0, z))
    emit(torus(0.55, 0.05, 24, 6), "Ring", "IRON", (0, 0, 4.35))
    for a in range(3):
        ang = a * 2 * math.pi / 3
        x, y = 0.55 * math.cos(ang), 0.55 * math.sin(ang)
        emit(box(0.06, 0.06, 0.6), "Arm", "IRON", (x / 2, y / 2, 4.3), (0, 0, math.degrees(ang)))
        emit(cyl(0.14, 0.1, 10, 0.17), "Cup", "IRON", (x, y, 4.45))
        h = (0.55, 0.4, 0.7)[a]
        emit(cyl(0.1, h, 10), "Candle", "WAX", (x, y, 4.5 + h / 2))
        emit(loft([(0, 0.06, 0.06), (0.1, 0.07, 0.07), (0.28, 0, 0)], 8), "Flame", "FLAME", (x, y, 4.53 + h))
        emit(sphere(0.04, 0.04, 0.09, 6, 4), "Drip", "WAX", (x + 0.1, y, 4.5 + h * 0.6))
    emit(cyl(0.12, 0.9, 10), "Candle", "WAX", (0, 0, 4.85))
    emit(loft([(0, 0.08, 0.08), (0.14, 0.1, 0.1), (0.4, 0, 0)], 8), "Orb", "FLAME", (0, 0, 5.32))

def m_ossuary():
    staff_shaft("BONEDARK", "LEATHERDARK", "BONE")
    for i in range(9):
        z = 1.0 + i * 0.36
        emit(sphere(0.27, 0.25, 0.14, 12, 6), "Vertebra", "BONE", (0, 0, z))
        emit(cone(0.06, 0.22, 4), "Spine", "BONE", (0, -0.25, z), (90, 0, 0))
    skull("Skull", (0, 0, 4.75), 0.85, "BONE", "SOUL", (0, 0, 0))
    emit(sphere(0.12), "Orb", "SOUL", (0, 0.1, 4.8))

def m_censer():
    staff_shaft("CHAR", "CLOTHASH")
    for z in (2.5, 3.6):
        emit(torus(0.2, 0.04, 14, 6), "Band", "BRONZE", (0, 0, z))
    emit(torus(0.45, 0.09, 20, 8, arc=0.5), "Crook", "ASHIRON", (0.45, 0, 4.2), (90, 0, 0))
    hx = 0.9
    for i in range(4):
        emit(torus(0.08, 0.025, 10, 5), "Chain", "BRONZE", (hx, 0, 4.05 - i * 0.14), (0 if i % 2 else 90, 90, 0))
    cz = 3.25
    emit(loft([(-0.32, 0, 0), (-0.3, 0.18, 0.18), (-0.15, 0.3, 0.3), (0.1, 0.32, 0.32), (0.2, 0.22, 0.22), (0.38, 0.08, 0.08), (0.45, 0, 0)], 12), "CenserCap", "BRONZE", (hx, 0, cz + 0.38))
    emit(loft([(-0.3, 0, 0), (-0.25, 0.22, 0.22), (0, 0.33, 0.33), (0.05, 0.33, 0.33)], 12), "Censer", "BRONZE", (hx, 0, cz - 0.05))
    for a in range(6):
        ang = a * math.pi / 3
        emit(box(0.05, 0.05, 0.42), "Cage", "BRONZE", (hx + 0.33 * math.cos(ang), 0.33 * math.sin(ang), cz + 0.18))
    emit(sphere(0.24), "Orb", "EMBER", (hx, 0, cz + 0.18))

def m_lich():
    staff_shaft("ASHIRON", "CLOTHPURPLE")
    for z in (2.0, 3.4):
        emit(torus(0.21, 0.05, 14, 6), "Band", "BONE", (0, 0, z))
    emit(cyl(0.3, 0.3, 12, 0.2), "Collar", "ASHIRON", (0, 0, 4.25))
    for a in range(4):
        ang = a * math.pi / 2 + math.pi / 4
        emit(loft([(0, 0.08, 0.08, 0, 0), (0.4, 0.07, 0.07, 0.25, 0), (0.8, 0.05, 0.05, 0.3, 0), (1.15, 0, 0, 0.12, 0)], 8), "Prong", "BONE", (0.12 * math.cos(ang), 0.12 * math.sin(ang), 4.3), (0, 0, math.degrees(ang)))
    emit(sphere(0.36), "Orb", "SOUL", (0, 0, 4.95))
    emit(torus(0.42, 0.06, 24, 6), "Crown", "GOLD", (0, 0, 5.65))
    for a in range(6):
        ang = a * math.pi / 3
        emit(cone(0.08, 0.32 if a % 2 else 0.22, 4), "CrownSpike", "GOLD", (0.42 * math.cos(ang), 0.42 * math.sin(ang), 5.68))
        if a % 2:
            emit(sphere(0.05, n=6, rings=4), "CrownGem", "SOUL", (0.46 * math.cos(ang), 0.46 * math.sin(ang), 5.65))
    for j in range(2):
        emit(box(0.03, 0.16, 0.9), "Ribbon", "CLOTHPURPLE", (0.22 - j * 0.44, 0, 3.7), (0, 15 - j * 30, 0))

def mace_grip(key, wrapkey):
    emit(cyl(0.16, 2.4, 12), "Handle", key)
    for i in range(6):
        emit(torus(0.175, 0.035, 12, 6), "Wrap", wrapkey, (0, 0, -0.95 + i * 0.27))
    emit(sphere(0.22), "Pommel", "IRON", (0, 0, -1.3))
    emit(cyl(0.18, 0.7, 12), "Shaft", key, (0, 0, 1.45))

def c_bell():
    mace_grip("WOODDARK", "LEATHER")
    emit(loft([(1.72, 0.62, 0.62), (1.82, 0.6, 0.6), (2.0, 0.47, 0.47), (2.5, 0.4, 0.4), (2.8, 0.34, 0.34), (2.92, 0.2, 0.2), (2.96, 0, 0)], 20), "Head", "BRONZE")
    emit(torus(0.6, 0.05, 22, 6), "Lip", "GOLD", (0, 0, 1.78))
    emit(torus(0.41, 0.035, 20, 6), "Band", "GOLD", (0, 0, 2.45))
    emit(torus(0.12, 0.04, 12, 6), "Crown", "BRONZE", (0, 0, 3.02), (90, 0, 0))
    emit(sphere(0.16), "Clapper", "IRON", (0, 0, 1.75))

def c_tombstone():
    mace_grip("WOODDARK", "LEATHERDARK")
    emit(box(1.15, 0.5, 0.95, 0.06), "Head", "STONE", (0, 0, 2.2))
    emit(cyl(0.575, 0.5, 18), "HeadTop", "STONE", (0, 0, 2.68), (90, 0, 0))
    emit(box(0.14, 0.56, 0.75), "Cross", "STONEDARK", (0, 0, 2.45))
    emit(box(0.5, 0.56, 0.12), "Cross", "STONEDARK", (0, 0, 2.6))
    emit(box(1.25, 0.62, 0.16, 0.03), "Bracket", "IRON", (0, 0, 1.78))
    for x, z in ((-0.4, 1.95), (0.35, 2.9), (0.5, 2.05)):
        emit(sphere(0.18, 0.28, 0.1), "Moss", "CLOTHGREEN", (x, 0, z))

def c_reliquary():
    mace_grip("ASHIRON", "CLOTHWHITE")
    emit(cyl(0.48, 0.14, 16), "Base", "GOLD", (0, 0, 1.82))
    emit(cyl(0.48, 0.14, 16), "Cap", "GOLD", (0, 0, 2.78))
    for a in range(6):
        ang = a * math.pi / 3
        emit(cyl(0.05, 0.9, 6), "Bar", "GOLD", (0.43 * math.cos(ang), 0.43 * math.sin(ang), 2.3))
    emit(cyl(0.34, 0.82, 16), "Head", "GLASS", (0, 0, 2.3))
    emit(loft([(-0.25, 0.07, 0.07), (-0.18, 0.05, 0.05), (0.18, 0.05, 0.05), (0.25, 0.07, 0.07)], 8), "Relic", "BONE", (0, 0, 2.3), (0, 20, 0))
    emit(sphere(0.12), "Glow", "SOUL", (0, 0, 2.3))
    emit(box(0.1, 0.1, 0.55), "Cross", "GOLD", (0, 0, 3.08))
    emit(box(0.36, 0.1, 0.1), "Cross", "GOLD", (0, 0, 3.15))

def c_sepulcher():
    mace_grip("GOLD", "CLOTHWHITE")
    emit(sphere(0.38), "Head", "GOLD", (0, 0, 2.3))
    emit(torus(0.68, 0.07, 28, 8), "Halo", "HOLY", (0, 0, 2.3), (90, 0, 0))
    for a in range(12):
        ang = a * math.pi / 6
        ln = 0.42 if a % 2 == 0 else 0.26
        emit(cone(0.07, ln, 4), "Ray", "GOLD", (0.72 * math.cos(ang), 0, 2.3 + 0.72 * math.sin(ang)), (0, 90 - math.degrees(ang), 0))
    emit(sphere(0.2), "Core", "HOLY", (0, 0.3, 2.3))
    emit(sphere(0.2), "Core", "HOLY", (0, -0.3, 2.3))
    for j in range(2):
        emit(box(0.03, 0.14, 1.0), "Ribbon", "CLOTHASH", (0.2 - j * 0.4, 0, 1.2), (0, 12 - j * 24, 0))

WEAPONS = [
    ("W_Gravedigger", w_gravedigger), ("W_Bonecleaver", w_bonecleaver), ("W_Ashbound", w_ashbound), ("W_Requiem", w_requiem),
    ("R_Ashen", r_ashen), ("R_Ribcage", r_ribcage), ("R_Gravewind", r_gravewind), ("R_Wailing", r_wailing),
    ("M_Candle", m_candle), ("M_Ossuary", m_ossuary), ("M_Censer", m_censer), ("M_Lich", m_lich),
    ("C_Bell", c_bell), ("C_Tombstone", c_tombstone), ("C_Reliquary", c_reliquary), ("C_Sepulcher", c_sepulcher),
]

# ================================================================== ARMOR
# Blocky R15 reference (studs, relative to UpperTorso centre): UT size (2,1.6,1);
# LT centre (0,0,-1.0) size (2,0.4,1); arms centre (+-1.5,0,0.215) size (1,1.17,1).
ARM_X, ARM_Z = 1.5, 0.215
TOP = 0.8

def chest(key, rx=1.12, ry=0.62, thick=0.07, z0=-0.82, z1=0.84, bone="UT"):
    lv = [(z0, rx - 0.02, ry - 0.02), (-0.3, rx, ry), (0.45, rx + 0.02, ry + 0.03), (z1 - 0.06, rx - 0.08, ry - 0.04), (z1, rx - 0.3, ry - 0.12)]
    emit(tube(lv, thick, 32, 5), bone + "-Chest", key)

def belt(key, buckle=None, h=0.3, z=-0.92):
    emit(tube([(z - h / 2, 1.14, 0.64), (z + h / 2, 1.14, 0.64)], 0.06, 32, 5), "LT-Belt", key)
    if buckle:
        emit(box(0.34, 0.1, 0.32, 0.03), "LT-Buckle", buckle, (0, 0.68, z))

def pauldron(key, size=1.0, layers=1, trim=None, spikes=0, spikekey=None, tilt=18):
    for sx, b in ((-1, "LA"), (1, "RA")):
        cx, cz = ARM_X * sx + 0.08 * sx, ARM_Z + 0.48
        for L in range(layers):
            s = size * (1 - 0.18 * L)
            lv = [(0, 0.66 * s, 0.62 * s), (0.18 * s, 0.64 * s, 0.6 * s), (0.36 * s, 0.5 * s, 0.48 * s), (0.48 * s, 0.26 * s, 0.26 * s), (0.52 * s, 0.02, 0.02)]
            emit(tube(lv, 0.06, 24, 4), b + "-Pauldron", key, (cx + 0.05 * sx * L, 0, cz - 0.22 * L), (0, tilt * sx, 0))
            if trim:
                emit(torus(0.65 * s, 0.04, 22, 6), b + "-Trim", trim, (cx + 0.05 * sx * L, 0, cz - 0.22 * L), (0, tilt * sx, 0))
        for k in range(spikes):
            ang = (k - (spikes - 1) / 2) * 32
            emit(cone(0.1, 0.42, 6), b + "-Spike", spikekey or key, (cx + 0.18 * sx, math.sin(math.radians(ang)) * 0.25, cz + 0.42), (0, 25 * sx, ang * -0.6))

def gorget(key, rx=0.62, ry=0.46, h=0.22):
    emit(tube([(TOP - 0.06, rx, ry), (TOP + h, rx - 0.06, ry - 0.04)], 0.06, 24, 4), "UT-Collar", key)

def tassets(key, n=3, length=0.55, front=True, back=True):
    for side in ((1, 0) if not back else (1, -1)) if front else (-1,):
        if side == 0:
            continue
        for i in range(n):
            x = (i - (n - 1) / 2) * 0.62
            emit(box(0.56, 0.06, length, 0.02), "LT-Tasset", key, (x, 0.68 * side, -1.05 - length / 2), (8 * side, 0, 0))

def emblem_skull(key, eye, z=0.2, s=0.42):
    skull("UT-Emblem", (0, 0.72, z), s, key, eye)

def cape(key, strips=5, length=2.2, tattered=True):
    for i in range(strips):
        x = (i - (strips - 1) / 2) * 0.36
        ln = length * (0.75 + 0.25 * ((i * 7) % 3) / 2) if tattered else length
        emit(box(0.34, 0.04, ln), "UT-Cape", key, (x, -0.71, TOP - ln / 2), (-6, 0, 0))

def strap(key, beads=None):
    # diagonal strap wrapping the chest front and back
    for y in (0.69, -0.69):
        emit(box(0.22, 0.05, 1.9), "UT-Strap", key, (0, y, 0.0), (0, 40 if y > 0 else -40, 0))
    if beads:
        for k in range(5):
            t = (k - 2) * 0.32
            emit(sphere(0.07, n=8, rings=4), "UT-Bead", beads, (t * math.sin(math.radians(40)) * 1.0, 0.74, t * math.cos(math.radians(40))))

def hood(key, up=False):
    emit(tube([(TOP - 0.05, 0.74, 0.56), (TOP + 0.2, 0.68, 0.52)], 0.08, 24, 4), "UT-Cowl", key)
    emit(sphere(0.75, 0.55, 0.45, 16, 8), "UT-Hood", key, (0, -0.42, TOP + 0.15), (-20, 0, 0))

def mantle(key, trim=None, flare=1.4):
    lv = [(TOP - 0.25, flare, 0.78), (TOP - 0.05, flare - 0.12, 0.72), (TOP + 0.1, 0.9, 0.6), (TOP + 0.22, 0.62, 0.46)]
    emit(tube(lv, 0.07, 32, 4), "UT-Mantle", key)
    if trim:
        emit(tube([(TOP - 0.3, flare + 0.02, 0.8), (TOP - 0.22, flare + 0.02, 0.8)], 0.05, 32, 4), "UT-MantleTrim", trim)

def panels(key, length=1.1, trim=None, back=True):
    for side in ((1, -1) if back else (1,)):
        emit(box(0.8, 0.05, length, 0.02), "LT-Panel", key, (0, 0.68 * side, -0.95 - length / 2 + 0.1), (6 * side, 0, 0))
        if trim:
            emit(box(0.86, 0.06, 0.08), "LT-PanelTrim", trim, (0, 0.68 * side + 0.06 * side * math.sin(0.1), -0.95 - length + 0.12), (6 * side, 0, 0))

def sash(key):
    emit(box(0.3, 0.05, 1.95), "UT-Sash", key, (0, 0.69, 0), (0, -38, 0))

def cross(key, z=0.2, s=1.0, y=0.7):
    emit(box(0.14 * s, 0.06, 0.7 * s), "UT-Cross", key, (0, y, z))
    emit(box(0.46 * s, 0.06, 0.14 * s), "UT-Cross", key, (0, y, z + 0.14 * s))

def ribs(key, n=3):
    for i in range(n):
        z = 0.35 - i * 0.28
        for sx in (-1, 1):
            emit(box(0.78, 0.08, 0.11, 0.03), "UT-Rib", key, (0.45 * sx, 0.7, z), (0, -18 * sx, 0))
    emit(box(0.16, 0.09, 0.95, 0.03), "UT-Sternum", key, (0, 0.71, 0.05))

def glowline(key, z):
    emit(tube([(z - 0.03, 1.16, 0.66), (z + 0.03, 1.16, 0.66)], 0.03, 32, 5), "UT-Glow", key)

# ---- class sets
def warrior(v):
    if v == "rusted_mail":
        chest("MAIL"); belt("LEATHER", "IRON"); pauldron("RUST", 0.9); tassets("MAIL", 3, 0.45)
    elif v == "crypt_guard":
        chest("IRON"); gorget("IRON"); belt("LEATHERDARK", "IRON"); pauldron("IRON", 1.0, 2); tassets("IRON", 3, 0.5)
        emit(box(0.16, 0.08, 1.3), "UT-Ridge", "IRON", (0, 0.7, 0.0))
    elif v == "bone_cuirass":
        chest("LEATHERDARK"); ribs("BONE", 3); gorget("BONEDARK"); belt("LEATHER", "BONE")
        pauldron("BONE", 1.0, 2, spikes=2, spikekey="BONEDARK"); tassets("BONEDARK", 3, 0.5)
    elif v == "ashen_knight":
        chest("ASHIRON"); gorget("ASHIRON"); belt("CHAR", "BRONZE"); pauldron("ASHIRON", 1.05, 3, trim="BRONZE")
        tassets("ASHIRON", 3, 0.6); emit(box(0.16, 0.08, 1.3), "UT-Ridge", "BRONZE", (0, 0.7, 0.0)); cape("CLOTHASH", 5, 2.0)
    elif v == "deathwarden":
        chest("ASHIRON"); gorget("ASHIRON", h=0.32); belt("CHAR", "EMBER"); glowline("EMBER", 0.05); glowline("EMBER", -0.45)
        pauldron("ASHIRON", 1.12, 3, trim="EMBER", spikes=3, spikekey="ASHIRON"); tassets("ASHIRON", 3, 0.65)
        emblem_skull("BONE", "EMBER", 0.25, 0.48); cape("CLOTHRED", 5, 2.2)
    elif v == "ashen_king":
        chest("ASHIRON"); gorget("GOLD", h=0.36); belt("CHAR", "SOUL"); glowline("SOUL", 0.1); glowline("SOUL", -0.4)
        pauldron("ASHIRON", 1.22, 3, trim="GOLD", spikes=3, spikekey="BONE"); tassets("ASHIRON", 3, 0.7)
        emblem_skull("BONE", "SOUL", 0.25, 0.55); cape("CLOTHGREEN", 6, 2.5)
        for sx in (-1, 1):
            skull(("LA" if sx < 0 else "RA") + "-Skull", (sx * (ARM_X + 0.6), 0, ARM_Z + 0.25), 0.36, "BONE", "SOUL", (0, 0, -90 * sx))

def ranger(v):
    if v == "grave_robber":
        chest("LEATHER", 1.11, 0.61, 0.05); belt("LEATHERDARK", "IRON"); strap("LEATHERDARK"); pauldron("LEATHERDARK", 0.75, 1, tilt=28)
    elif v == "hunter_hide":
        chest("LEATHERDARK", 1.11, 0.61, 0.05); belt("LEATHER", "BONE"); hood("CLOTHASH"); pauldron("LEATHER", 0.8, 2, tilt=28)
    elif v == "ashwalker":
        chest("CHAR", 1.11, 0.61, 0.05); belt("LEATHERDARK", "EMBER"); hood("CLOTHASH"); strap("LEATHER")
        pauldron("LEATHERDARK", 0.85, 2, trim="BRONZE", tilt=28); cape("CLOTHASH", 4, 1.9)
    elif v == "bone_strung":
        chest("LEATHER", 1.11, 0.61, 0.05); belt("LEATHERDARK", "BONE"); strap("LEATHERDARK", beads="BONE")
        pauldron("BONE", 0.82, 2, spikes=2, spikekey="BONE", tilt=28); ribs("BONE", 2)
    elif v == "gravewind":
        chest("LEATHERDARK", 1.11, 0.61, 0.05); belt("CHAR", "SOUL"); hood("CLOTHGREEN"); strap("ASHIRON", beads="SOUL")
        pauldron("ASHIRON", 0.88, 2, trim="SOUL", tilt=28); cape("CLOTHGREEN", 5, 2.2)
    elif v == "wailing":
        chest("CHAR", 1.11, 0.61, 0.05); belt("ASHIRON", "SOUL"); hood("CLOTHGREEN"); strap("BONE", beads="SOUL")
        pauldron("BONE", 0.95, 3, trim="SOUL", spikes=2, spikekey="BONE", tilt=28); emblem_skull("BONE", "SOUL", 0.15, 0.4)
        glowline("SOUL", -0.3); cape("CLOTHGREEN", 6, 2.5)

def mage(v):
    if v == "novice_robe":
        chest("CLOTHASH", 1.11, 0.61, 0.05); belt("LEATHER"); panels("CLOTHASH", 1.0); mantle("CLOTHASH", flare=1.25)
    elif v == "candlekeeper":
        chest("CLOTHWHITE", 1.11, 0.61, 0.05); belt("LEATHERDARK", "BRONZE"); panels("CLOTHWHITE", 1.1, "BRONZE"); mantle("CLOTHASH", "BRONZE", 1.3)
        for sx in (-1, 1):
            emit(cyl(0.08, 0.3, 8), ("LA" if sx < 0 else "RA") + "-Candle", "WAX", (sx * 1.25, 0.1, TOP + 0.05))
            emit(loft([(0, 0.05, 0.05), (0.18, 0, 0)], 6), ("LA" if sx < 0 else "RA") + "-Flame", "FLAME", (sx * 1.25, 0.1, TOP + 0.2))
    elif v == "ossuary":
        chest("CLOTHPURPLE", 1.11, 0.61, 0.05); belt("BONEDARK", "BONE"); panels("CLOTHPURPLE", 1.15, "BONE"); mantle("BONEDARK", "BONE", 1.32)
        for sx in (-1, 1):
            skull(("LA" if sx < 0 else "RA") + "-Skull", (sx * 1.2, 0.05, TOP - 0.05), 0.32, "BONE", "SOUL")
    elif v == "embercloth":
        chest("CHAR", 1.11, 0.61, 0.05); belt("CLOTHRED", "EMBER"); panels("CLOTHRED", 1.15, "EMBER"); mantle("CHAR", "EMBER", 1.35); sash("CLOTHRED")
    elif v == "necrotic":
        chest("CLOTHPURPLE", 1.11, 0.61, 0.05); belt("ASHIRON", "SOUL"); panels("CLOTHPURPLE", 1.2, "SOUL"); mantle("ASHIRON", "SOUL", 1.4)
        glowline("SOUL", -0.2); hood("CLOTHPURPLE")
        for sx in (-1, 1):
            for k in range(3):
                emit(cone(0.08, 0.45 + 0.1 * k, 5), ("LA" if sx < 0 else "RA") + "-Spike", "BONE", (sx * (1.0 + 0.18 * k), -0.1, TOP + 0.1), (0, 25 * sx, 0))
    elif v == "lich_regalia":
        chest("CLOTHPURPLE", 1.11, 0.61, 0.05); belt("GOLD", "SOUL"); panels("CLOTHPURPLE", 1.3, "GOLD"); mantle("ASHIRON", "GOLD", 1.48)
        emblem_skull("BONE", "SOUL", 0.2, 0.42); cape("CLOTHPURPLE", 6, 2.5, tattered=False)
        for k in range(7):
            ang = (k - 3) * 22
            emit(cone(0.09, 0.75 - abs(k - 3) * 0.1, 5), "UT-CollarSpike", "BONE", (math.sin(math.radians(ang)) * 0.72, -0.45 - math.cos(math.radians(ang)) * 0.1, TOP + 0.2), (-15, 0, -ang * 0.5))
        for sx in (-1, 1):
            emit(sphere(0.14), ("LA" if sx < 0 else "RA") + "-Gem", "SOUL", (sx * 1.3, 0.2, TOP - 0.1))

def cleric(v):
    if v == "chapel_tabard":
        chest("CLOTHWHITE", 1.11, 0.61, 0.05); belt("LEATHER", "BRONZE"); panels("CLOTHWHITE", 0.9, back=False); cross("CLOTHRED")
    elif v == "pilgrim_vest":
        chest("LEATHER", 1.11, 0.61, 0.05); belt("LEATHERDARK", "IRON"); pauldron("BRONZE", 0.8); hood("CLOTHASH")
        emit(box(0.4, 0.3, 0.5, 0.04), "LT-Book", "LEATHERDARK", (0.75, 0.45, -0.95))
    elif v == "bellringer":
        chest("CLOTHWHITE", 1.11, 0.61, 0.05); belt("LEATHERDARK", "BRONZE"); panels("CLOTHWHITE", 1.0, "BRONZE"); pauldron("BRONZE", 0.9, 1, trim="GOLD")
        cross("GOLD")
        for sx in (-1, 1):
            emit(loft([(0, 0.16, 0.16), (0.2, 0.12, 0.12), (0.3, 0, 0)], 10), "LT-Bell", "BRONZE", (sx * 0.9, 0.35, -1.25))
    elif v == "reliquary_guard":
        chest("BRONZE"); gorget("BRONZE"); belt("LEATHERDARK", "GOLD"); pauldron("BRONZE", 1.0, 2, trim="GOLD"); panels("CLOTHWHITE", 1.0, "GOLD")
        emit(cyl(0.16, 0.36, 10), "UT-Relic", "GLASS", (0, 0.74, 0.2), (90, 0, 0)); emit(torus(0.17, 0.04, 14, 6), "UT-RelicRim", "GOLD", (0, 0.74, 0.2), (90, 0, 0))
    elif v == "saints_plate":
        chest("IRON"); gorget("GOLD"); belt("CLOTHWHITE", "HOLY"); pauldron("IRON", 1.05, 2, trim="GOLD", spikes=0); panels("CLOTHWHITE", 1.15, "GOLD")
        cross("GOLD", 0.2, 1.2, 0.68); glowline("HOLY", -0.45); cape("CLOTHWHITE", 5, 2.2, tattered=False)
    elif v == "sepulcher":
        chest("GOLD"); gorget("GOLD", h=0.3); belt("CLOTHWHITE", "HOLY"); pauldron("GOLD", 1.12, 3, trim="HOLY"); panels("CLOTHWHITE", 1.3, "GOLD")
        cross("HOLY", 0.2, 1.2, 0.68); cape("CLOTHWHITE", 6, 2.5, tattered=False)
        emit(torus(0.9, 0.06, 32, 8), "UT-Halo", "HOLY", (0, -0.95, TOP + 0.6), (90, 0, 0))
        for a in range(12):
            ang = a * math.pi / 6
            emit(cone(0.06, 0.3 if a % 2 else 0.45, 4), "UT-HaloRay", "GOLD", (0.98 * math.cos(ang), -0.95, TOP + 0.6 + 0.98 * math.sin(ang)), (0, 90 - math.degrees(ang), 0))

ARMOR = [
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
    global SC
    SC = get_scene()
    for i, (name, fn) in enumerate(WEAPONS):
        begin(name, (i % 4) * 4.0, (i // 4) * 4.0)
        fn()
    for i, (name, fn, v) in enumerate(ARMOR):
        begin(name, (i % 6) * 5.0, 20 + (i // 6) * 4.0)
        emit(box(0.05, 0.05, 0.05), "Origin", "STONE")
        fn(v)
    print("built", len(WEAPONS), "weapons,", len(ARMOR), "armor;", len([o for o in SC.objects if o.type == "MESH"]), "meshes")

def export():
    os.makedirs(OUT, exist_ok=True)
    win = bpy.context.window
    prev = win.scene
    win.scene = SC
    try:
        for tag, roots in (("CryptWeapons", [w[0] for w in WEAPONS]), ("CryptArmor", [a[0] for a in ARMOR])):
            for o in bpy.context.view_layer.objects:
                o.select_set(False)
            for o in SC.objects:
                top = o
                while top.parent:
                    top = top.parent
                if top.name in roots:
                    o.select_set(True)
            path = os.path.join(OUT, tag + ".glb")
            bpy.ops.export_scene.gltf(filepath=path, export_format="GLB", use_selection=True, use_active_scene=True, export_apply=True)
            print("exported", path, os.path.getsize(path))
    finally:
        win.scene = prev

if __name__ == "__main__":
    build()
