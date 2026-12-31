# Rue complète Ekiee City — section de rue : sol pavés + trottoirs + façades colorées + fanions.
# Réf : capture "Drole de ville" validée par clavs le 2026-12-31.
# Usage : blender -b --python assets/city/rue_ekiee/build.py
import bpy, bmesh, random, math, os

random.seed(41)
ROOT = os.path.expanduser("~/workspace/douala-3d-studio")
OUT = os.path.join(ROOT, "assets/city/rue_ekiee")
os.makedirs(OUT, exist_ok=True)

bpy.ops.wm.read_factory_settings(use_empty=True)
scene = bpy.context.scene

LONG = 24.0        # longueur de la section (2 modules de sol)
ROAD_W = 12.0      # largeur chaussée pavée
WALK_W = 2.6       # trottoir de chaque côté

def mat(name, rgb, rough=0.95):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    m.node_tree.nodes["Principled BSDF"].inputs["Base Color"].default_value = (*rgb, 1)
    m.node_tree.nodes["Principled BSDF"].inputs["Roughness"].default_value = rough
    return m

def box(name, loc, scale, material):
    bpy.ops.mesh.primitive_cube_add(location=loc)
    ob = bpy.context.active_object
    ob.name = name
    ob.scale = (scale[0] / 2, scale[1] / 2, scale[2] / 2)
    bpy.ops.object.transform_apply(scale=True)
    if material:
        ob.data.materials.append(material)
    return ob

MAT_MORTAR = mat("Mortier", (0.23, 0.21, 0.19))
MAT_WALK = mat("Trottoir", (0.62, 0.60, 0.57))
MAT_CURB = mat("Bordure", (0.45, 0.43, 0.40))
MAT_WIN = mat("Fenetre", (0.13, 0.16, 0.22), 0.4)
MAT_ROOF = mat("Toit", (0.55, 0.30, 0.22))
MAT_POLE = mat("Poteau", (0.10, 0.10, 0.12), 0.6)
MAT_LAMP = mat("Lampe", (1.0, 0.85, 0.55), 0.3)
FACADE_COLORS = [(1.00, 0.72, 0.15), (0.98, 0.38, 0.30), (0.20, 0.50, 0.95),
                 (1.00, 0.52, 0.15), (0.25, 0.75, 0.40), (0.95, 0.62, 0.40),
                 (0.45, 0.38, 0.90), (1.00, 0.78, 0.30)]
FLAG_COLORS = [(0.95, 0.25, 0.25), (0.25, 0.70, 0.35), (0.98, 0.80, 0.20),
               (0.25, 0.45, 0.95), (0.98, 0.55, 0.20), (0.95, 0.95, 0.92)]

# ---------- sol pavé (même recette que le lot sol_paves) ----------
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
        ob.location = (x + random.uniform(-0.015, 0.015), y + random.uniform(-0.015, 0.015),
                       0.08 + random.uniform(-0.012, 0.012))
        ob.rotation_euler = (0, 0, random.uniform(-0.02, 0.02))
        s = random.uniform(0.96, 1.03)
        ob.scale = (s, s, random.uniform(0.9, 1.05))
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

# ---------- trottoirs + bordures ----------
for side in (-1, 1):
    cx = side * (ROAD_W / 2 + WALK_W / 2)
    box("Trottoir", (cx, 0, 0.09), (WALK_W, LONG, 0.18), MAT_WALK)
    box("Bordure", (side * (ROAD_W / 2 + 0.06), 0, 0.10), (0.14, LONG, 0.22), MAT_CURB)

# ---------- façades des deux côtés ----------
def building(side, y0, depth, width, height, color):
    cx = side * (ROAD_W / 2 + WALK_W + depth / 2)
    m = mat("Facade", color)
    box("Batiment", (cx, y0, height / 2), (depth, width, height), m)
    box("Toit", (cx, y0, height + 0.18), (depth + 0.5, width + 0.4, 0.36), MAT_ROOF)
    floors = max(1, int(height // 3.2))
    cols = max(1, int(width // 2.2))
    for f in range(floors):
        for c in range(cols):
            wy = y0 - width / 2 + (c + 0.5) * (width / cols)
            wz = 1.6 + f * 3.2
            if wz > height - 0.8:
                continue
            fx = cx - side * (depth / 2 + 0.03)
            box("Fenetre", (fx, wy, wz), (0.06, 1.05, 1.5), MAT_WIN)
            box("Volet", (fx, wy - 0.75, wz), (0.05, 0.4, 1.5), m)
            box("Volet", (fx, wy + 0.75, wz), (0.05, 0.4, 1.5), m)
    # porte au rez-de-chaussée
    fx = cx - side * (depth / 2 + 0.03)
    box("Porte", (fx, y0, 1.05), (0.06, 1.2, 2.1), MAT_WIN)
    # auvent rayé simple
    box("Auvent", (cx - side * (depth / 2 + 0.55), y0, 2.45), (1.1, min(3.2, width - 0.6), 0.08),
        mat("Auvent", (0.92, 0.30, 0.28) if side < 0 else (0.30, 0.45, 0.90)))

for side in (-1, 1):
    y = -LONG / 2
    i = 0
    while y < LONG / 2 - 3:
        w = random.uniform(4.5, 6.5)
        if y + w > LONG / 2:
            w = LONG / 2 - y
        h = random.choice([7.0, 7.2, 10.4, 10.6, 13.6])
        building(side, y + w / 2, 4.0, w, h, FACADE_COLORS[(i + (0 if side < 0 else 3)) % len(FACADE_COLORS)])
        y += w
        i += 1

# ---------- fanions en travers de la rue ----------
def flag(x, y, z, color):
    mesh = bpy.data.meshes.new("Fanion")
    verts = [(-0.28, 0, 0), (0.28, 0, 0), (0, 0, -0.55)]
    mesh.from_pydata(verts, [], [[0, 1, 2]])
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
        flag(x, span_y + random.uniform(-0.05, 0.05), z, FLAG_COLORS[i % len(FLAG_COLORS)])
    # guirlande (fin cylindre en courbe approchée par segments)
    for i in range(n - 1):
        t0, t1 = i / (n - 1), (i + 1) / (n - 1)
        x0 = -ROAD_W / 2 - 1 + t0 * (ROAD_W + 2)
        x1 = -ROAD_W / 2 - 1 + t1 * (ROAD_W + 2)
        z0 = 8.6 - math.sin(t0 * math.pi) * 0.8
        z1 = 8.6 - math.sin(t1 * math.pi) * 0.8
        seg = box("Guirlande", ((x0 + x1) / 2, span_y, (z0 + z1) / 2),
                  (math.dist((x0, z0), (x1, z1)), 0.03, 0.03), MAT_POLE)
        seg.rotation_euler = (0, -math.atan2(z1 - z0, x1 - x0), 0)

# ---------- lampadaires ----------
for side in (-1, 1):
    for ly in (-9.0, 0.0, 9.0):
        lx = side * (ROAD_W / 2 + WALK_W - 0.35)
        box("Lampadaire", (lx, ly, 2.4), (0.14, 0.14, 4.8), MAT_POLE)
        s = bpy.ops.mesh.primitive_uv_sphere_add(radius=0.30, location=(lx, ly, 4.95))
        lamp = bpy.context.active_object
        lamp.name = "Globe"
        lamp.data.materials.append(MAT_LAMP)

# ---------- lumière, caméra, rendu ----------
sun_data = bpy.data.lights.new("Sun", "SUN")
sun_data.energy = 3.0
sun = bpy.data.objects.new("Sun", sun_data)
bpy.context.collection.objects.link(sun)
sun.rotation_euler = (math.radians(50), 0, math.radians(35))
world = bpy.data.worlds.new("W")
scene.world = world
world.use_nodes = True
world.node_tree.nodes["Background"].inputs["Color"].default_value = (0.55, 0.70, 0.90, 1)
world.node_tree.nodes["Background"].inputs["Strength"].default_value = 0.7

cam_data = bpy.data.cameras.new("Cam")
cam = bpy.data.objects.new("Cam", cam_data)
bpy.context.collection.objects.link(cam)
cam.location = (0, -23.5, 7.5)
cam.rotation_euler = (math.radians(74), 0, 0)
cam_data.lens = 30
scene.camera = cam
scene.render.engine = "BLENDER_EEVEE_NEXT"
scene.view_settings.view_transform = "Standard"
scene.view_settings.look = "None"
scene.render.resolution_x = 1080
scene.render.resolution_y = 1080
scene.render.filepath = os.path.join(OUT, "preview.png")
bpy.ops.render.render(write_still=True)

bpy.ops.wm.save_as_mainfile(filepath=os.path.join(OUT, "source.blend"))
bpy.ops.export_scene.gltf(filepath=os.path.join(OUT, "rue_ekiee.glb"),
                          export_format="GLB", export_yup=True)
print("RUE EKIEE OK")
