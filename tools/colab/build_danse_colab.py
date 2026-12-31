import os
os.makedirs('/content/danse-test', exist_ok=True)
import bpy, math, os

bpy.ops.object.select_all(action='SELECT'); bpy.ops.object.delete(use_global=False)
bpy.ops.import_scene.gltf(filepath='/content/miracle.glb')

names = [o.name for o in bpy.context.scene.objects]
print("OBJECTS:", names)

# find pivots: objects (or armature bones) whose name contains the keyword
pivots = {}
for o in bpy.context.scene.objects:
    for key in ("Pelvis","Spine","Neck","Head","ShoulderL","ShoulderR","ElbowL","ElbowR","WristL","WristR","HipL","HipR","KneeL","KneeR","AnkleL","AnkleR"):
        if key.lower() in o.name.lower() and o.type in ('EMPTY','MESH','ARMATURE'):
            if key not in pivots:
                pivots[key] = o
print("PIVOTS:", {k: v.name for k, v in pivots.items()})

for o in pivots.values():
    o.rotation_mode = 'XYZ'  # les noeuds glTF sont en quaternion : sans ceci, rotation_euler est ignore
base = {}
for k, o in pivots.items():
    base[k] = (o.location.copy(), o.rotation_euler.copy())

FPS = 24; BEAT = 24; FRAMES = 96
D = math.pi / 180
def S(ph): return math.sin(ph)

def pose(t):  # t in beats, loops every 4
    p = {}
    w = 2*math.pi*t
    # pelvis: bounce twice per beat (small), sway, twist, side shift
    p['Pelvis'] = dict(
        loc=(0.10*S(w), 0, -0.045 + 0.045*S(2*w - math.pi/2)),
        rot=(0, 6*D*S(w), 9*D*S(w)))
    p['Spine'] = dict(rot=(3*D + 2.5*D*S(2*w), -5*D*S(w + 0.55), 3*D*S(w + 0.3)))
    p['Neck'] = dict(rot=(0, -4*D*S(w + 0.8), 0))
    p['Head'] = dict(rot=(2*D*S(2*w + 1.0), -8*D*S(w + 0.95), 12*D*S(w*0.5)))
    # arms: swing opposite phases, elbows pump; arms rise on beats 3-4
    rise = 0.0
    if t >= 2.0:
        rise = min(1.0, (t - 2.0) / 0.35)
    if t >= 3.65:
        rise = max(0.0, 1.0 - (t - 3.65) / 0.35)
    p['ShoulderL'] = dict(rot=(-115*D*rise + 18*D*S(w), -(30*D + 25*D*S(w)), 0))
    p['ShoulderR'] = dict(rot=(-115*D*rise + 18*D*S(w + math.pi), 30*D + 25*D*S(w + math.pi), 0))
    p['ElbowL'] = dict(rot=(-35*D - 28*D*S(2*w + 0.4) - 30*D*rise, 0, 0))
    p['ElbowR'] = dict(rot=(-35*D - 28*D*S(2*w + math.pi + 0.4) - 30*D*rise, 0, 0))
    p['WristL'] = dict(rot=(0, 0, 15*D*S(2*w + 0.9)))
    p['WristR'] = dict(rot=(0, 0, -15*D*S(2*w + math.pi + 0.9)))
    # legs: alternating small steps in place
    p['HipL'] = dict(rot=(16*D*S(w), 0, 3*D))
    p['HipR'] = dict(rot=(16*D*S(w + math.pi), 0, -3*D))
    p['KneeL'] = dict(rot=(14*D + 14*D*S(w - 0.7), 0, 0))
    p['KneeR'] = dict(rot=(14*D + 14*D*S(w + math.pi - 0.7), 0, 0))
    p['AnkleL'] = dict(rot=(-8*D*S(w - 0.7), 0, 0))
    p['AnkleR'] = dict(rot=(-8*D*S(w + math.pi - 0.7), 0, 0))
    return p

sc = bpy.context.scene
sc.frame_start = 1; sc.frame_end = FRAMES; sc.render.fps = FPS
for f in range(1, FRAMES + 1, 3):
    t = (f - 1) / BEAT
    poses = pose(t % 4.0)
    sc.frame_set(f)
    for k, o in pivots.items():
        if k not in poses: continue
        bl, br = base[k]
        d = poses[k]
        if 'loc' in d:
            o.location = (bl.x + d['loc'][0], bl.y + d['loc'][1], bl.z + d['loc'][2])
            o.keyframe_insert(data_path="location", frame=f)
        if 'rot' in d:
            o.rotation_euler = (br.x + d['rot'][0], br.y + d['rot'][1], br.z + d['rot'][2])
            o.keyframe_insert(data_path="rotation_euler", frame=f)
# smooth bezier everywhere
for o in pivots.values():
    if o.animation_data and o.animation_data.action:
        for fc in o.animation_data.action.fcurves:
            for kp in fc.keyframe_points:
                kp.interpolation = 'BEZIER'; kp.handle_left_type = 'AUTO'; kp.handle_right_type = 'AUTO'

# ground + sky + light + camera
def mat(name, rgb, rough=0.95, emission=None, estr=0.0):
    m = bpy.data.materials.new(name); m.use_nodes = True
    b = m.node_tree.nodes["Principled BSDF"]
    b.inputs["Base Color"].default_value = (*rgb, 1); b.inputs["Roughness"].default_value = rough
    if emission:
        b.inputs["Emission Color"].default_value = (*emission, 1); b.inputs["Emission Strength"].default_value = estr
    return m
bpy.ops.mesh.primitive_circle_add(radius=9, location=(0, 0, -0.01))
g = bpy.context.active_object; g.data.materials.append(mat("ground", (0.62, 0.60, 0.58)))
world = bpy.data.worlds['World']; world.use_nodes = True
bg = world.node_tree.nodes["Background"]; bg.inputs[0].default_value = (0.50, 0.70, 0.96, 1); bg.inputs[1].default_value = 0.7
bpy.ops.object.light_add(type='SUN', location=(6, -8, 12), rotation=(math.radians(50), 0, math.radians(35)))
sun = bpy.context.active_object; sun.data.energy = 2.6; sun.data.color = (1.0, 0.93, 0.80); sun.data.angle = 0.5
from mathutils import Vector
bpy.ops.object.camera_add(location=(0.4, -8.4, 2.4))
cam = bpy.context.active_object; cam.data.lens = 42
cam.rotation_euler = (Vector((0, 0, 1.75)) - cam.location).to_track_quat('-Z', 'Y').to_euler()
sc.camera = cam

sc.render.engine = 'CYCLES'
cp = bpy.context.preferences.addons['cycles'].preferences
cp.compute_device_type = 'CUDA'
cp.refresh_devices()
for d in cp.devices: d.use = d.type == 'CUDA'
assert any(d.use for d in cp.devices), 'CUDA GPU indisponible'
print('GPU:', [(d.name,d.type,d.use) for d in cp.devices], flush=True)
sc.cycles.device = 'GPU'
sc.cycles.samples = 8
sc.cycles.use_denoising = True
sc.view_settings.view_transform = 'Standard'; sc.view_settings.look = 'Medium Contrast'
sc.render.resolution_x = 540; sc.render.resolution_y = 960
sc.render.filepath = '/content/danse-test/frame_'
sc.render.image_settings.file_format = 'PNG'
bpy.ops.render.render(animation=True)
print("DANSE RENDER DONE")
