# Ciel Ekiee City — dôme de ciel texturé (bleu vif, nuages cartoon), rayon 300.
# Texture générée dans le style de la référence validée par clavs le 2026-12-31.
# Usage : blender -b --python assets/city/ciel_ekiee/build.py
import bpy, math, os

ROOT = os.path.expanduser("~/workspace/douala-3d-studio")
OUT = os.path.join(ROOT, "assets/city/ciel_ekiee")

bpy.ops.wm.read_factory_settings(use_empty=True)
scene = bpy.context.scene

bpy.ops.mesh.primitive_uv_sphere_add(radius=300, segments=48, ring_count=24, location=(0, 0, 0))
dome = bpy.context.active_object
dome.name = "CielDome"
# inverser les faces pour voir l'intérieur
bpy.ops.object.mode_set(mode="EDIT")
bpy.ops.mesh.flip_normals()
bpy.ops.object.mode_set(mode="OBJECT")

img = bpy.data.images.load(os.path.join(OUT, "ciel-texture.png"))
mat = bpy.data.materials.new("Ciel")
mat.use_nodes = True
nt = mat.node_tree
nt.nodes.clear()
out = nt.nodes.new("ShaderNodeOutputMaterial")
em = nt.nodes.new("ShaderNodeEmission")
em.inputs["Strength"].default_value = 1.0
tex = nt.nodes.new("ShaderNodeTexImage")
tex.image = img
tex.extension = "REPEAT"
nt.links.new(tex.outputs["Color"], em.inputs["Color"])
nt.links.new(em.outputs["Emission"], out.inputs["Surface"])
dome.data.materials.append(mat)
mat.use_backface_culling = False

# caméra au centre, légèrement vers le haut, pour l'aperçu
cam_data = bpy.data.cameras.new("Cam")
cam = bpy.data.objects.new("Cam", cam_data)
bpy.context.collection.objects.link(cam)
cam.location = (0, 0, 3)
cam.rotation_euler = (math.radians(78), 0, math.radians(20))
cam_data.lens = 24
scene.camera = cam
scene.render.engine = "BLENDER_EEVEE_NEXT"
scene.view_settings.view_transform = "Standard"
scene.view_settings.look = "None"
scene.render.resolution_x = 1080
scene.render.resolution_y = 1080
scene.render.filepath = os.path.join(OUT, "preview.png")
bpy.ops.render.render(write_still=True)

bpy.ops.wm.save_as_mainfile(filepath=os.path.join(OUT, "source.blend"))
bpy.ops.export_scene.gltf(filepath=os.path.join(OUT, "ciel_ekiee.glb"),
                          export_format="GLB", export_yup=True)
print("CIEL EKIEE OK")
