# Sol pavés clairs — Ekiee City (réf : rue pavée "Drole de ville" validée par clavs le 2026-12-31)
# Module de rue 12 x 12 unités, pavés gris clair en quinconce, joints sombres.
# Usage : blender -b --python assets/city/sol_paves/build.py
import bpy, bmesh, random, math, os

random.seed(237)
ROOT = os.path.expanduser("~/workspace/douala-3d-studio")
OUT = os.path.join(ROOT, "assets/city/sol_paves")
os.makedirs(OUT, exist_ok=True)

# --- scène propre ---
bpy.ops.wm.read_factory_settings(use_empty=True)
scene = bpy.context.scene

SIZE = 12.0          # module 12 x 12
SX, SY = 0.98, 0.66  # taille d'un pavé
PITCH_X, PITCH_Y = 1.04, 0.72
H = 0.16             # hauteur du pavé

# --- base (joints / mortier) ---
bpy.ops.mesh.primitive_plane_add(size=SIZE, location=(0, 0, 0.0))
base = bpy.context.active_object
base.name = "SolBase"
mat_base = bpy.data.materials.new("Mortier")
mat_base.use_nodes = True
mat_base.node_tree.nodes["Principled BSDF"].inputs["Base Color"].default_value = (0.23, 0.21, 0.19, 1)
mat_base.node_tree.nodes["Principled BSDF"].inputs["Roughness"].default_value = 1.0
base.data.materials.append(mat_base)

# --- un pavé : cube biseauté ---
def make_cobble():
    mesh = bpy.data.meshes.new("Pave")
    bm = bmesh.new()
    bmesh.ops.create_cube(bm, size=1.0)
    bm.to_mesh(mesh)
    bm.free()
    obj = bpy.data.objects.new("Pave", mesh)
    bpy.context.collection.objects.link(obj)
    obj.scale = (SX, SY, H)
    bpy.context.view_layer.objects.active = obj
    obj.select_set(True)
    bpy.ops.object.transform_apply(scale=True)
    bev = obj.modifiers.new("bev", "BEVEL")
    bev.width = 0.04
    bev.segments = 2
    bpy.ops.object.modifier_apply(modifier="bev")
    obj.select_set(False)
    return obj

cobble = make_cobble()

# --- grille en quinconce avec jitter + couleurs par pavé ---
palette = []
for i in range(24):
    v = random.uniform(0.60, 0.80)
    warm = random.uniform(-0.02, 0.03)
    palette.append((v + warm, v, v - warm * 0.6))

meshes = []
row = 0
y = -SIZE / 2 + PITCH_Y / 2
while y < SIZE / 2 - 0.2:
    offset = (PITCH_X / 2) if (row % 2) else 0.0
    x = -SIZE / 2 + PITCH_X / 2 + offset
    while x < SIZE / 2 - 0.2:
        m = cobble.data.copy()
        ob = bpy.data.objects.new("p", m)
        bpy.context.collection.objects.link(ob)
        ob.location = (x + random.uniform(-0.015, 0.015),
                       y + random.uniform(-0.015, 0.015),
                       H / 2 + random.uniform(-0.012, 0.012))
        ob.rotation_euler = (0, 0, random.uniform(-0.02, 0.02))
        s = random.uniform(0.96, 1.03)
        ob.scale = (s, s, random.uniform(0.9, 1.05))
        # couleur par sommet
        col = random.choice(palette)
        layer = m.vertex_colors.new(name="Col")
        for poly in m.polygons:
            for li in poly.loop_indices:
                layer.data[li].color = (*col, 1.0)
        meshes.append(ob)
        x += PITCH_X
    y += PITCH_Y
    row += 1

bpy.ops.object.select_all(action="DESELECT")
for ob in meshes:
    ob.select_set(True)
bpy.context.view_layer.objects.active = meshes[0]
bpy.ops.object.join()
sol = bpy.context.active_object
sol.name = "SolPaves"
bpy.data.objects.remove(cobble, do_unlink=True)

mat = bpy.data.materials.new("Paves")
mat.use_nodes = True
nt = mat.node_tree
bsdf = nt.nodes["Principled BSDF"]
vc = nt.nodes.new("ShaderNodeVertexColor")
vc.layer_name = "Col"
nt.links.new(vc.outputs["Color"], bsdf.inputs["Base Color"])
bsdf.inputs["Roughness"].default_value = 0.95
sol.data.materials.append(mat)

# --- lumière + caméra pour l'aperçu ---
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
cam.location = (8.5, -9.5, 7.5)
cam.rotation_euler = (math.radians(56), 0, math.radians(42))
scene.camera = cam
scene.render.engine = "BLENDER_EEVEE_NEXT"
scene.render.resolution_x = 960
scene.render.resolution_y = 960
scene.render.filepath = os.path.join(OUT, "preview.png")
bpy.ops.render.render(write_still=True)

# --- exports ---
bpy.ops.wm.save_as_mainfile(filepath=os.path.join(OUT, "source.blend"))
bpy.ops.object.select_all(action="DESELECT")
sol.select_set(True)
base.select_set(True)
bpy.ops.export_scene.gltf(filepath=os.path.join(OUT, "sol_paves.glb"),
                          export_format="GLB", use_selection=True, export_yup=True)
print("SOL PAVES OK — pavés :", len(meshes))
