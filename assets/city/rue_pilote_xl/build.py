# Rue pilote XL — extension de la rue pilote (le décor préféré de clavs, confirmé le 2026-12-31) :
# même recette détaillée (pavés, balcons, corniches, étals), rue doublée (LONG 24 -> 48),
# mairie conservée au bout, immeuble SOCADEL ajouté, tours à fenêtres en miroir derrière la mairie, drapeau camerounais corrigé
# (bandes VERTICALES vert-rouge-jaune, étoile jaune au centre, comme demandé par Kams).
# Usage : blender -b --python assets/city/rue_pilote_xl/build.py
# Réutilise les recettes SOL-01 (pavés, dessus uniformisé à 0,16), RUE-01 (section de rue)
# et CIEL-01 (fond ciel des aperçus). Enrichissement : corniches, balcons, enseignes,
# auvents rayés, végétation, objets de vie, mairie au bout de la rue, tours en fond.
# Usage : blender -b --python assets/city/rue_pilote/build.py
import bpy, bmesh, random, math, os
from mathutils import Vector

random.seed(97)
ROOT = os.path.dirname(os.path.abspath(__file__))
OUT = ROOT
ASSET_DIR = os.path.dirname(ROOT)

bpy.ops.wm.read_factory_settings(use_empty=True)
scene = bpy.context.scene

LONG = 48.0
ROAD_W = 12.0
WALK_W = 2.6

def mat(name, rgb, rough=0.95):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    m.node_tree.nodes["Principled BSDF"].inputs["Base Color"].default_value = (*rgb, 1)
    m.node_tree.nodes["Principled BSDF"].inputs["Roughness"].default_value = rough
    return m

def box(name, loc, scale, material, rot_z=0.0):
    bpy.ops.mesh.primitive_cube_add(location=loc)
    ob = bpy.context.active_object
    ob.name = name
    ob.scale = (scale[0] / 2, scale[1] / 2, scale[2] / 2)
    bpy.ops.object.transform_apply(scale=True)
    if rot_z:
        ob.rotation_euler = (0, 0, rot_z)
    if material:
        ob.data.materials.append(material)
    return ob

def cyl(name, loc, radius, depth, material):
    bpy.ops.mesh.primitive_cylinder_add(radius=radius, depth=depth, location=loc)
    ob = bpy.context.active_object
    ob.name = name
    if material:
        ob.data.materials.append(material)
    return ob

MAT_MORTAR = mat("Mortier", (0.23, 0.21, 0.19))
MAT_WALK = mat("Trottoir", (0.66, 0.64, 0.61))
MAT_CURB = mat("Bordure", (0.45, 0.43, 0.40))
MAT_WIN = mat("Fenetre", (0.13, 0.16, 0.22), 0.4)
MAT_ROOF = mat("Toit", (0.55, 0.30, 0.22))
MAT_POLE = mat("Poteau", (0.10, 0.10, 0.12), 0.6)
MAT_LAMP = mat("Lampe", (1.0, 0.85, 0.55), 0.3)
MAT_WHITE = mat("Blanc", (0.96, 0.95, 0.92))
MAT_TRUNK = mat("Tronc", (0.35, 0.22, 0.12))
MAT_LEAF = mat("Feuillage", (0.25, 0.62, 0.22))
MAT_LEAF2 = mat("Feuillage2", (0.35, 0.72, 0.28))
MAT_WOOD = mat("Bois", (0.55, 0.35, 0.18))
MAT_METAL = mat("Metal", (0.15, 0.15, 0.18), 0.5)
FACADE_COLORS = [(1.00, 0.72, 0.15), (0.98, 0.38, 0.30), (0.20, 0.50, 0.95),
                 (1.00, 0.52, 0.15), (0.25, 0.75, 0.40), (0.95, 0.62, 0.40),
                 (0.45, 0.38, 0.90), (1.00, 0.78, 0.30)]
FLAG_COLORS = [(0.95, 0.25, 0.25), (0.25, 0.70, 0.35), (0.98, 0.80, 0.20),
               (0.25, 0.45, 0.95), (0.98, 0.55, 0.20), (0.95, 0.95, 0.92)]
SIGN_COLORS = [(0.90, 0.20, 0.20), (0.10, 0.55, 0.45), (0.95, 0.60, 0.10), (0.20, 0.30, 0.85)]

# ---------- sol pavé : dessus uniformisé à 0,16 (correction QA SOL-01 appliquée) ----------
bpy.ops.mesh.primitive_plane_add(size=1, location=(0, 0, 0))
base = bpy.context.active_object
base.name = "ChausseeBase"
base.scale = (ROAD_W, LONG, 1)
bpy.ops.object.transform_apply(scale=True)
base.data.materials.append(MAT_MORTAR)

def make_cobble():
    mesh = bpy.data.meshes.new("Pave")
    bm = bmesh.new()
    bmesh.ops.create_cube(bm, size=1.0)
    bm.to_mesh(mesh)
    bm.free()
    ob = bpy.data.objects.new("Pave", mesh)
    bpy.context.collection.objects.link(ob)
    ob.scale = (0.98, 0.66, 0.16)
    bpy.context.view_layer.objects.active = ob
    ob.select_set(True)
    bpy.ops.object.transform_apply(scale=True)
    bev = ob.modifiers.new("bev", "BEVEL")
    bev.width = 0.04
    bev.segments = 2
    bpy.ops.object.modifier_apply(modifier="bev")
    ob.select_set(False)
    return ob

cobble = make_cobble()
palette = []
for i in range(24):
    v = random.uniform(0.60, 0.80)
    w = random.uniform(-0.02, 0.03)
    palette.append((v + w, v, v - w * 0.6))
stones = []
row, y = 0, -LONG / 2 + 0.36
while y < LONG / 2 - 0.2:
    off = 0.52 if row % 2 else 0.0
    x = -ROAD_W / 2 + 0.52 + off
    while x < ROAD_W / 2 - 0.2:
        m = cobble.data.copy()
        ob = bpy.data.objects.new("p", m)
        bpy.context.collection.objects.link(ob)
        ob.location = (x + random.uniform(-0.015, 0.015), y + random.uniform(-0.015, 0.015), 0.08)
        ob.rotation_euler = (0, 0, random.uniform(-0.02, 0.02))
        s = random.uniform(0.97, 1.02)
        ob.scale = (s, s, 1.0)
        col = random.choice(palette)
        layer = m.vertex_colors.new(name="Col")
        for poly in m.polygons:
            for li in poly.loop_indices:
                layer.data[li].color = (*col, 1.0)
        stones.append(ob)
        x += 1.04
    y += 0.72
    row += 1
bpy.ops.object.select_all(action="DESELECT")
for ob in stones:
    ob.select_set(True)
bpy.context.view_layer.objects.active = stones[0]
bpy.ops.object.join()
paves = bpy.context.active_object
paves.name = "ChausseePaves"
bpy.data.objects.remove(cobble, do_unlink=True)
mp = bpy.data.materials.new("Paves")
mp.use_nodes = True
vc = mp.node_tree.nodes.new("ShaderNodeVertexColor")
vc.layer_name = "Col"
mp.node_tree.links.new(vc.outputs["Color"], mp.node_tree.nodes["Principled BSDF"].inputs["Base Color"])
mp.node_tree.nodes["Principled BSDF"].inputs["Roughness"].default_value = 0.95
paves.data.materials.append(mp)

# passage piéton (bandes blanches sur les pavés)
for i in range(6):
    box("PassagePieton", (-4.6 + i * 1.85, -6.0, 0.168), (1.1, 3.4, 0.016), MAT_WHITE)

# ---------- trottoirs + bordures ----------
for side in (-1, 1):
    cx = side * (ROAD_W / 2 + WALK_W / 2)
    box("Trottoir", (cx, 0, 0.09), (WALK_W, LONG, 0.18), MAT_WALK)
    box("Bordure", (side * (ROAD_W / 2 + 0.06), 0, 0.10), (0.14, LONG, 0.22), MAT_CURB)

# ---------- végétation : arbres ronds + jardinières (données liées) ----------
def make_tree():
    trunk = cyl("Tronc", (0, 0, 0.9), 0.14, 1.8, MAT_TRUNK)
    bpy.ops.mesh.primitive_uv_sphere_add(radius=1.05, location=(0, 0, 2.6))
    c1 = bpy.context.active_object
    c1.name = "Couronne"
    c1.data.materials.append(MAT_LEAF)
    bpy.ops.mesh.primitive_uv_sphere_add(radius=0.7, location=(0.55, 0.3, 3.2))
    c2 = bpy.context.active_object
    c2.name = "Couronne2"
    c2.data.materials.append(MAT_LEAF2)
    return [trunk, c1, c2]

tree_proto = make_tree()
for side in (-1, 1):
    for ty in (-9.5, -3.0, 3.5, 9.5):
        tx = side * (ROAD_W / 2 + WALK_W - 0.7)
        for proto in tree_proto:
            dup = proto.copy()
            bpy.context.collection.objects.link(dup)
            dup.location = (proto.location.x + tx, proto.location.y + ty, proto.location.z)
for proto in tree_proto:
    bpy.data.objects.remove(proto, do_unlink=True)

def planter(x, y):
    box("Jardiniere", (x, y, 0.30), (0.9, 0.9, 0.6), mat("Pot", (0.65, 0.35, 0.20)))
    bpy.ops.mesh.primitive_ico_sphere_add(radius=0.5, location=(x, y, 0.85))
    ob = bpy.context.active_object
    ob.name = "Plante"
    ob.scale = (1, 1, 0.75)
    ob.data.materials.append(random.choice([MAT_LEAF, MAT_LEAF2]))

# ---------- bâtiments enrichis ----------
def striped_awning(cx, y0, z, c1, c2, width=3.0):
    n = 6
    for i in range(n):
        yy = y0 - width / 2 + (i + 0.5) * (width / n)
        box("Auvent", (cx, yy, z - i * 0.012), (1.15, width / n - 0.02, 0.07),
            mat("Auvent", c1 if i % 2 == 0 else c2))

def building(side, y0, depth, width, height, color, idx):
    cx = side * (ROAD_W / 2 + WALK_W + depth / 2)
    m = mat("Facade", color)
    box("Batiment", (cx, y0, height / 2), (depth, width, height), m)
    box("Toit", (cx, y0, height + 0.18), (depth + 0.5, width + 0.4, 0.36), MAT_ROOF)
    face_x = cx - side * (depth / 2)
    floors = max(1, int(height // 3.2))
    cols = max(1, int(width // 2.2))
    for f in range(floors):
        # corniche à chaque étage
        box("Corniche", (face_x - side * 0.06, y0, 3.1 + f * 3.2), (0.16, width, 0.16), MAT_WHITE)
        for c in range(cols):
            wy = y0 - width / 2 + (c + 0.5) * (width / cols)
            wz = 1.6 + f * 3.2
            if wz > height - 0.8:
                continue
            box("Fenetre", (face_x - side * 0.03, wy, wz), (0.06, 1.05, 1.5), MAT_WIN)
            box("Volet", (face_x - side * 0.03, wy - 0.75, wz), (0.05, 0.4, 1.5), m)
            box("Volet", (face_x - side * 0.03, wy + 0.75, wz), (0.05, 0.4, 1.5), m)
            # balcon sur certains étages supérieurs
            if f >= 1 and (c + f + idx) % 2 == 0:
                bz = wz - 0.85
                box("Balcon", (face_x - side * 0.35, wy, bz), (0.7, 1.7, 0.09), MAT_WHITE)
                box("Balustrade", (face_x - side * 0.68, wy, bz + 0.45), (0.05, 1.7, 0.07), MAT_METAL)
                for b in range(5):
                    box("Barreau", (face_x - side * 0.68, wy - 0.68 + b * 0.34, bz + 0.22),
                        (0.04, 0.05, 0.4), MAT_METAL)
    box("Porte", (face_x - side * 0.03, y0, 1.05), (0.06, 1.2, 2.1), MAT_WIN)
    # auvent rayé + enseigne au rez-de-chaussée
    ac = (0.92, 0.25, 0.22) if idx % 2 == 0 else (0.15, 0.60, 0.55)
    striped_awning(face_x - side * 0.55, y0, 2.5, ac, (0.97, 0.96, 0.93))
    box("Enseigne", (face_x - side * 0.75, y0 + width / 2 - 0.8, 3.1), (0.08, 1.5, 0.55),
        mat("Enseigne", SIGN_COLORS[idx % len(SIGN_COLORS)]))
    planter(face_x - side * 0.8, y0 - width / 2 + 0.7)
    # objets de vie : caisses et étal devant certaines boutiques
    if idx % 2 == 0:
        ex = face_x - side * 1.1
        box("Etal", (ex, y0 + 0.9, 0.45), (1.0, 1.8, 0.9), MAT_WOOD)
        for k in range(4):
            bpy.ops.mesh.primitive_uv_sphere_add(radius=0.16,
                location=(ex, y0 + 0.35 + (k % 2) * 0.9, 1.05 + (k // 2) * 0.05))
            fr = bpy.context.active_object
            fr.name = "Fruit"
            fr.data.materials.append(mat("Fruit", (1.0, 0.55, 0.05)))

for side in (-1, 1):
    y = -LONG / 2
    i = 0
    while y < LONG / 2 - 3:
        w = random.uniform(4.5, 6.5)
        if y + w > LONG / 2:
            w = LONG / 2 - y
        if side == 1 and y + w > 11.0 and y < 23.0:
            y = 23.0  # emplacement reserve a la SOCADEL (y 12 a 22)
            continue
        h = random.choice([7.0, 7.2, 10.4, 10.6, 13.6])
        building(side, y + w / 2, 4.0, w, h, FACADE_COLORS[(i + (0 if side < 0 else 3)) % len(FACADE_COLORS)], i)
        y += w
        i += 1

# terrasse café côté droit : tables + parasols
for ty in (-4.5, -1.0):
    tx = ROAD_W / 2 + WALK_W - 0.9
    cyl("Table", (tx, ty, 0.55), 0.55, 0.07, MAT_WHITE)
    cyl("PiedTable", (tx, ty, 0.27), 0.06, 0.55, MAT_METAL)
    bpy.ops.mesh.primitive_cone_add(radius1=1.15, radius2=0.05, depth=0.5, location=(tx, ty, 2.0))
    par = bpy.context.active_object
    par.name = "Parasol"
    par.data.materials.append(mat("Parasol", (0.20, 0.65, 0.35)))
    cyl("MatParasol", (tx, ty, 1.1), 0.04, 1.8, MAT_WOOD)

# ---------- mairie au bout de la rue ----------
MY = LONG / 2 + 5.5
MM = mat("Mairie", (0.97, 0.90, 0.75))
box("MairieCorps", (0, MY, 4.0), (15, 5, 8.0), MM)
for s in range(3):
    box("Marche", (0, MY - 3.2 - s * 0.55, 0.18 + s * 0.18), (9.5 - s * 0.8, 0.55, 0.36), MAT_WHITE)
for ci in range(4):
    cyl("Colonne", (-3.3 + ci * 2.2, MY - 2.9, 3.6), 0.34, 6.4, MAT_WHITE)
box("Entablement", (0, MY - 2.9, 7.05), (10.5, 0.7, 0.5), MAT_WHITE)
# fronton triangulaire
mesh = bpy.data.meshes.new("Fronton")
verts = [(-5.4, MY - 3.2, 7.3), (5.4, MY - 3.2, 7.3), (0, MY - 3.2, 9.6),
         (-5.4, MY - 2.6, 7.3), (5.4, MY - 2.6, 7.3), (0, MY - 2.6, 9.6)]
faces = [[0, 1, 2], [5, 4, 3], [0, 3, 4, 1], [1, 4, 5, 2], [2, 5, 3, 0]]
mesh.from_pydata(verts, [], faces)
mesh.update()
fronton = bpy.data.objects.new("Fronton", mesh)
bpy.context.collection.objects.link(fronton)
fronton.data.materials.append(MM)
box("ToitMairie", (0, MY + 0.4, 8.3), (15.4, 5.6, 0.35), MAT_ROOF)
box("PorteMairie", (0, MY - 2.55, 1.6), (1.7, 0.1, 3.2), mat("PorteMairie", (0.40, 0.22, 0.10)))
for wx in (-5.5, -1.9, 1.9, 5.5):
    box("FenetreMairie", (wx, MY - 2.55, 3.4), (1.1, 0.08, 1.8), MAT_WIN)
    box("FenetreMairie", (wx, MY - 2.55, 6.0), (1.1, 0.08, 1.8), MAT_WIN)
# horloge sur le fronton
cyl("Horloge", (0, MY - 3.30, 8.15), 0.62, 0.10, MAT_WHITE).rotation_euler = (math.radians(90), 0, 0)
box("AiguilleH", (0, MY - 3.37, 8.30), (0.07, 0.02, 0.34), MAT_POLE)
aig = box("AiguilleM", (0.14, MY - 3.37, 8.10), (0.30, 0.02, 0.06), MAT_POLE)
# drapeau vert-rouge-jaune au sommet
cyl("Mat", (0, MY - 2.9, 10.6), 0.05, 2.2, MAT_POLE)
box("Drapeau", (0.19, MY - 2.9, 11.10), (0.34, 0.03, 0.72), mat("DrapV", (0.10, 0.55, 0.25)))
box("Drapeau", (0.55, MY - 2.9, 11.10), (0.34, 0.03, 0.72), mat("DrapR", (0.85, 0.15, 0.15)))
box("Drapeau", (0.91, MY - 2.9, 11.10), (0.34, 0.03, 0.72), mat("DrapJ", (0.98, 0.80, 0.10)))
box("DrapeauEtoile", (0.55, MY - 2.93, 11.10), (0.16, 0.02, 0.16), mat("DrapEtoile", (0.98, 0.80, 0.10)))
planter(-6.2, MY - 3.6)
planter(6.2, MY - 3.6)

# ---------- SOCADEL : siege blanc/orange cote droit, enseigne lisible face rue ----------
SX = ROAD_W / 2 + WALK_W  # 8.6 : ligne des facades
box("SocadelCorps", (SX + 2.6, 17.0, 5.5), (5.2, 10.0, 11.0), mat("SocadelBlanc", (0.96, 0.95, 0.93)))
box("SocadelBande", (SX + 2.6, 17.0, 10.2), (5.4, 10.2, 1.1), mat("SocadelOrange", (0.95, 0.48, 0.10)))
box("SocadelEntree", (SX - 0.05, 17.0, 1.5), (0.12, 3.0, 3.0), MAT_WIN)
for fz in (3.6, 5.6, 7.6):
    for wy in (13.8, 17.0, 20.2):
        box("SocadelFenetre", (SX - 0.03, wy, fz), (0.08, 1.9, 1.4), MAT_WIN)
bpy.ops.object.text_add(location=(SX - 0.25, 17.0, 9.0))
_txt = bpy.context.active_object
_txt.name = "SocadelEnseigne"
_txt.data.body = "SOCADEL"
_txt.data.align_x = "CENTER"
_txt.data.align_y = "CENTER"
_txt.data.size = 1.0
_txt.data.extrude = 0.03
bpy.context.view_layer.objects.active = _txt
bpy.ops.object.convert(target="MESH")
_sc = 1.15 / _txt.dimensions.y
if _txt.dimensions.x * _sc > 8.6:
    _sc = 8.6 / _txt.dimensions.x
_txt.scale = (_sc, _sc, _sc)
bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
_txt.rotation_euler = (math.radians(90), 0, math.radians(-90))
_txt.data.materials.append(mat("SocadelTexte", (0.08, 0.08, 0.10)))

# ---------- tours en arrière-plan : avec fenêtres, en miroir (demandé par clavs le 2026-12-31) ----------
TOWER_COLORS = [(0.55, 0.70, 0.90), (0.85, 0.88, 0.92), (0.95, 0.60, 0.35), (0.45, 0.60, 0.85)]
MAT_TOUR_LIT = mat("TourFenetreAllumee", (1.0, 0.82, 0.45), 0.6)

def tower(tx, ty, th, color, tw=7.5):
    box("Tour", (tx, ty, th / 2), (tw, tw, th), mat("Tour", color, 0.7))
    floors = int(th // 2.3)
    cols = int(tw // 1.7)
    for f in range(floors):
        wz = 1.6 + f * 2.3
        for c in range(cols):
            wx = tx - tw / 2 + 1.0 + c * 1.7
            mm = MAT_TOUR_LIT if (f * 3 + c) % 5 == 0 else MAT_WIN
            box("TourFenetre", (wx, ty - tw / 2 - 0.05, wz), (0.95, 0.08, 1.25), mm)
            box("TourFenetre", (wx, ty + tw / 2 + 0.05, wz), (0.95, 0.08, 1.25), mm)

# derrière la mairie, en miroir des deux côtés
for ti, (tx, ty, th) in enumerate([(10, 39, 26), (19, 43, 34), (6, 47, 40), (15, 52, 30), (24, 36, 22)]):
    tower(tx, ty, th, TOWER_COLORS[ti % len(TOWER_COLORS)])
    tower(-tx, ty, th, TOWER_COLORS[(ti + 1) % len(TOWER_COLORS)])
tower(0, 55, 36, TOWER_COLORS[2], tw=9.0)
# tours latérales, en miroir aussi
for ti, (tx, ty, th) in enumerate([(25, 18, 24), (26, -4, 22), (24, -16, 27)]):
    tower(tx, ty, th, TOWER_COLORS[(ti + 2) % len(TOWER_COLORS)])
    tower(-tx, ty, th, TOWER_COLORS[ti % len(TOWER_COLORS)])

# ---------- fanions + lampadaires (recette RUE-01) ----------
def flag(x, y, z, color):
    mesh = bpy.data.meshes.new("Fanion")
    mesh.from_pydata([(-0.28, 0, 0), (0.28, 0, 0), (0, 0, -0.55)], [], [[0, 1, 2]])
    mesh.update()
    ob = bpy.data.objects.new("Fanion", mesh)
    bpy.context.collection.objects.link(ob)
    ob.location = (x, y, z)
    ob.data.materials.append(mat("Fanion", color, 0.8))
    ob.data.polygons[0].flip()
    return ob

for span_y in (-8.0, 0.0, 8.0):
    n = 11
    for i in range(n):
        t = i / (n - 1)
        x = -ROAD_W / 2 - 1 + t * (ROAD_W + 2)
        z = 8.6 - math.sin(t * math.pi) * 0.8
        flag(x, span_y, z, FLAG_COLORS[i % len(FLAG_COLORS)])
    for i in range(n - 1):
        t0, t1 = i / (n - 1), (i + 1) / (n - 1)
        x0 = -ROAD_W / 2 - 1 + t0 * (ROAD_W + 2)
        x1 = -ROAD_W / 2 - 1 + t1 * (ROAD_W + 2)
        z0 = 8.6 - math.sin(t0 * math.pi) * 0.8
        z1 = 8.6 - math.sin(t1 * math.pi) * 0.8
        seg = box("Guirlande", ((x0 + x1) / 2, span_y, (z0 + z1) / 2),
                  (math.dist((x0, z0), (x1, z1)), 0.03, 0.03), MAT_POLE)
        seg.rotation_euler = (0, -math.atan2(z1 - z0, x1 - x0), 0)

for side in (-1, 1):
    for ly in (-9.0, 0.0, 9.0):
        lx = side * (ROAD_W / 2 + WALK_W - 0.35)
        box("Lampadaire", (lx, ly, 2.4), (0.14, 0.14, 4.8), MAT_POLE)
        bpy.ops.mesh.primitive_uv_sphere_add(radius=0.30, location=(lx, ly, 4.95))
        lamp = bpy.context.active_object
        lamp.name = "Globe"
        lamp.data.materials.append(MAT_LAMP)

# ---------- lumières ----------
sun_data = bpy.data.lights.new("Sun", "SUN")
sun_data.energy = 3.0
sun = bpy.data.objects.new("Sun", sun_data)
bpy.context.collection.objects.link(sun)
sun.rotation_euler = (math.radians(50), 0, math.radians(35))
world = bpy.data.worlds.new("W")
scene.world = world
world.use_nodes = True
world.node_tree.nodes["Background"].inputs["Color"].default_value = (0.35, 0.62, 0.95, 1)
world.node_tree.nodes["Background"].inputs["Strength"].default_value = 0.8

def look_at(cam, target):
    d = Vector(target) - Vector(cam.location)
    cam.rotation_euler = d.to_track_quat("-Z", "Y").to_euler()

def shot(name, loc, target=None, rot=None, lens=30, size=1080):
    cd = bpy.data.cameras.new("Cam")
    cam = bpy.data.objects.new("Cam", cd)
    bpy.context.collection.objects.link(cam)
    cam.location = loc
    cd.lens = lens
    if rot:
        cam.rotation_euler = rot
    else:
        look_at(cam, target)
    scene.camera = cam
    scene.render.resolution_x = size
    scene.render.resolution_y = size
    scene.render.filepath = os.path.join(OUT, name)
    bpy.ops.render.render(write_still=True)
    bpy.data.objects.remove(cam, do_unlink=True)

scene.render.engine = "BLENDER_EEVEE_NEXT"
scene.view_settings.view_transform = "Standard"
scene.view_settings.look = "None"

# après : même cadrage que l'aperçu RUE-01 (l'avant)
shot("preview.png", (0, -23.5, 7.5), rot=(math.radians(74), 0, 0))
# face : dans l'axe de la rue, vers la mairie
shot("view_face.png", (0, -16, 3.0), target=(0, 14, 4.5), lens=26)
# 3/4 aérien
shot("view_troisquart.png", (17, -19, 15), target=(0, 3, 2), lens=30)
# niveau des pieds : sur le trottoir
shot("view_pieds.png", (4.6, -9, 1.7), target=(-1, 8, 2.2), lens=24)

bpy.ops.wm.save_as_mainfile(filepath=os.path.join(OUT, "source.blend"))
bpy.ops.object.select_all(action="DESELECT")
for ob in bpy.context.scene.objects:
    if ob.type == "MESH":
        ob.select_set(True)
bpy.ops.export_scene.gltf(filepath=os.path.join(OUT, "rue_pilote_xl.glb"),
                          export_format="GLB", use_selection=True, export_yup=True)
print("RUE PILOTE XL OK")
