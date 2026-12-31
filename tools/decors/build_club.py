import bpy, math, random
from mathutils import Vector

bpy.ops.object.select_all(action='SELECT'); bpy.ops.object.delete(use_global=False)
for lib in (bpy.data.meshes, bpy.data.curves, bpy.data.materials, bpy.data.cameras, bpy.data.lights):
    pass

def mat(name, rgb, rough=0.85, metal=0.0, emission=None, estr=0.0):
    m = bpy.data.materials.new(name); m.use_nodes = True
    b = m.node_tree.nodes["Principled BSDF"]
    b.inputs["Base Color"].default_value = (*rgb, 1)
    b.inputs["Roughness"].default_value = rough
    b.inputs["Metallic"].default_value = metal
    if emission:
        b.inputs["Emission Color"].default_value = (*emission, 1)
        b.inputs["Emission Strength"].default_value = estr
    return m

DARK   = mat("dark", (0.05, 0.05, 0.09), 0.95)
WALL   = mat("wall", (0.07, 0.07, 0.13), 0.95)
FLOOR  = mat("floor", (0.10, 0.10, 0.14), 0.6)
BLACK  = mat("black", (0.02, 0.02, 0.03), 0.7)
CHROME = mat("chrome", (0.75, 0.78, 0.85), 0.25, metal=0.9)
MIRROR = mat("mirrorball", (0.55, 0.62, 0.78), 0.35, metal=0.6, emission=(0.35, 0.45, 0.65), estr=0.5)
PINK_E = mat("neon_pink", (1, 0.25, 0.6), 0.4, emission=(1, 0.15, 0.55), estr=2.6)
BLUE_E = mat("neon_blue", (0.2, 0.5, 1), 0.4, emission=(0.15, 0.45, 1), estr=2.6)
PURP_E = mat("neon_purple", (0.55, 0.3, 1), 0.4, emission=(0.5, 0.25, 1), estr=2.4)
WARM_E = mat("warm_glow", (1, 0.75, 0.45), 0.5, emission=(1, 0.65, 0.3), estr=1.1)
TEAL   = mat("teal_fab", (0.05, 0.35, 0.38), 0.9)
ORANGE = mat("orange_fab", (0.85, 0.45, 0.15), 0.9)
NAVY   = mat("banquette", (0.08, 0.12, 0.35), 0.95)
GLASS_C = [(0.9, 0.5, 0.1), (0.15, 0.6, 0.25), (0.75, 0.15, 0.15), (0.15, 0.45, 0.85), (0.95, 0.8, 0.3), (0.6, 0.3, 0.7)]

def box(name, loc, size, material, bevel=0.0):
    bpy.ops.mesh.primitive_cube_add(location=loc)
    o = bpy.context.active_object; o.name = name; o.dimensions = size
    bpy.ops.object.transform_apply(scale=True)
    if bevel > 0:
        mod = o.modifiers.new("b", 'BEVEL'); mod.width = bevel; mod.segments = 2
    if material: o.data.materials.append(material)
    return o

def cyl(name, loc, r, h, material, verts=20):
    bpy.ops.mesh.primitive_cylinder_add(vertices=verts, radius=r, depth=h, location=loc)
    o = bpy.context.active_object; o.name = name
    if material: o.data.materials.append(material)
    return o

# ---------- room ----------
box("floor", (0, 0, -0.05), (17, 13, 0.1), FLOOR)
box("ceiling", (0, 0, 4.7), (17, 13, 0.1), DARK)
box("wall_back", (0, 6.5, 2.35), (17, 0.15, 4.7), WALL)
box("wall_left", (-8.5, 0, 2.35), (0.15, 13, 4.7), WALL)
box("wall_right", (8.5, 0, 2.35), (0.15, 13, 4.7), WALL)

# ---------- dance floor (emissive tiles) ----------
random.seed(7)
tile_cols = [(1, 0.3, 0.65), (0.2, 0.55, 1), (0.55, 0.3, 1), (0.2, 0.9, 0.85), (1, 0.55, 0.25), (0.9, 0.25, 0.9)]
box("dance_base", (0, -1.2, 0.05), (8.6, 5.6, 0.1), BLACK)
for i in range(6):
    for j in range(4):
        c = tile_cols[(i + j * 2) % len(tile_cols)]
        tm = mat(f"tile_{i}_{j}", c, 0.35, emission=c, estr=1.5)
        box(f"tile_{i}_{j}", (-3.55 + i * 1.42, -3.35 + j * 1.42, 0.13), (1.32, 1.32, 0.06), tm)

# ---------- stage + DJ booth ----------
box("stage", (0, 5.1, 0.18), (11, 2.6, 0.36), DARK)
box("stage_strip", (0, 3.78, 0.30), (11, 0.06, 0.08), PINK_E)
booth = box("dj_booth", (0, 5.0, 0.95), (5.6, 1.0, 1.2), BLACK, bevel=0.03)
for k in range(7):
    box(f"booth_slat_{k}", (-2.3 + k * 0.77, 4.48, 0.95), (0.30, 0.05, 0.85), PINK_E if k % 2 == 0 else PURP_E)
# turntables
for sx in (-1.5, 1.5):
    box(f"deck_{sx}", (sx, 5.0, 1.62), (1.1, 0.7, 0.12), DARK)
    cyl(f"platter_{sx}", (sx, 5.0, 1.70), 0.26, 0.04, CHROME)
box("mixer", (0, 5.0, 1.62), (0.9, 0.6, 0.12), DARK)
# DJ silhouette
box("dj_body", (0, 5.75, 1.55), (0.85, 0.45, 1.05), mat("dj_c", (0.10, 0.12, 0.20), 0.9))
bpy.ops.mesh.primitive_uv_sphere_add(radius=0.30, location=(0, 5.75, 2.32))
dj_head = bpy.context.active_object; dj_head.name = "dj_head"; dj_head.data.materials.append(mat("dj_h", (0.10, 0.12, 0.20), 0.9))
box("dj_headphones", (0, 5.75, 2.35), (0.68, 0.30, 0.18), BLACK)
# backdrop: dark panel + neon wave lines + bridge arcs
box("backdrop", (0, 6.38, 2.6), (10.5, 0.08, 3.4), mat("backdrop_c", (0.04, 0.05, 0.16), 0.9))
for r in range(3):
    box(f"wave_{r}", (0, 6.32, 1.55 + r * 0.35), (9.6 - r * 0.8, 0.04, 0.06), BLUE_E if r % 2 == 0 else PINK_E)
# ---------- disco ball ----------
cyl("ball_rod", (0, -1.2, 4.45), 0.03, 0.5, CHROME)
bpy.ops.mesh.primitive_uv_sphere_add(radius=0.44, location=(0, -1.2, 4.05))
ball = bpy.context.active_object; ball.name = "disco_ball"; ball.data.materials.append(MIRROR)

# ---------- ceiling neon frames ----------
def neon_frame(name, w, d, z, material):
    box(name + "_a", (0, -1.2 - d / 2, z), (w, 0.06, 0.06), material)
    box(name + "_b", (0, -1.2 + d / 2, z), (w, 0.06, 0.06), material)
    box(name + "_c", (-w / 2, -1.2, z), (0.06, d, 0.06), material)
    box(name + "_d", (w / 2, -1.2, z), (0.06, d, 0.06), material)
neon_frame("neon1", 13.5, 9.5, 4.62, PINK_E)
neon_frame("neon2", 10.5, 7.0, 4.62, BLUE_E)

# ---------- bar (left) ----------
box("bar_counter", (-7.6, 0.6, 0.55), (1.3, 7.6, 1.1), BLACK, bevel=0.03)
box("bar_top", (-7.6, 0.6, 1.14), (1.5, 7.8, 0.08), CHROME)
box("bar_strip", (-6.92, 0.6, 0.92), (0.05, 7.6, 0.09), PINK_E)
box("bar_back_panel", (-8.38, 0.6, 2.2), (0.06, 7.2, 2.6), WARM_E)
for s in range(3):
    box(f"shelf_{s}", (-8.15, 0.6, 1.55 + s * 0.62), (0.45, 7.0, 0.05), DARK)
    for bidx in range(14):
        bc = GLASS_C[bidx % len(GLASS_C)]
        bm = mat(f"bottle_{s}_{bidx}", bc, 0.25, emission=bc, estr=0.25)
        cyl(f"bottle_{s}_{bidx}", (-8.15, -2.6 + bidx * 0.49, 1.55 + s * 0.62 + 0.24), 0.055, 0.42, bm, verts=10)
for i in range(5):
    y = -2.2 + i * 1.35
    cyl(f"stool_seat_{i}", (-6.3, y, 0.78), 0.34, 0.09, BLACK)
    cyl(f"stool_pole_{i}", (-6.3, y, 0.39), 0.05, 0.78, CHROME)
    cyl(f"stool_base_{i}", (-6.3, y, 0.03), 0.30, 0.05, CHROME)

# ---------- speakers ----------
def speaker_stack(x, y):
    box(f"spk_low_{x}_{y}", (x, y, 0.55), (1.1, 0.8, 1.1), BLACK)
    box(f"spk_high_{x}_{y}", (x, y, 1.65), (1.1, 0.8, 1.1), BLACK)
    for dz in (0.35, 0.75, 1.45, 1.85):
        r = 0.30 if dz in (0.35, 1.45) else 0.16
        c = cyl(f"cone_{x}_{y}_{dz}", (x, y - 0.42, dz), r, 0.06, mat("cone", (0.15, 0.15, 0.18), 0.5), verts=18)
        c.rotation_euler = (math.radians(90), 0, 0)
speaker_stack(-5.6, 4.6); speaker_stack(5.6, 4.6); speaker_stack(-7.9, -4.9); speaker_stack(7.9, -4.9)

# ---------- right side: banquette + tables ----------
box("banquette_seat", (8.0, 1.2, 0.45), (0.9, 6.4, 0.5), NAVY, bevel=0.05)
box("banquette_back", (8.32, 1.2, 1.05), (0.28, 6.4, 1.25), NAVY, bevel=0.05)
for i, ty in enumerate((2.6, -0.6)):
    cyl(f"table_top_{i}", (6.9, ty, 0.78), 0.62, 0.06, BLACK)
    cyl(f"table_pole_{i}", (6.9, ty, 0.39), 0.06, 0.78, CHROME)
    cyl(f"pouf_{i}", (5.9, ty + 0.4, 0.28), 0.34, 0.55, BLACK)
    cyl(f"candle_{i}", (6.9, ty, 0.86), 0.07, 0.10, WARM_E, verts=10)

# ---------- decorative wall panels ----------
for i, (px, py, pm) in enumerate(((-8.4, 4.9, TEAL), (8.4, 4.9, ORANGE), (-8.4, -3.4, ORANGE))):
    p = box(f"panel_{i}", (px, py, 2.6), (0.06, 1.7, 2.4), pm)
    d = box(f"panel_d_{i}", (px * 0.995, py, 2.6), (0.07, 1.1, 1.6), TEAL if pm == ORANGE else ORANGE)
    d.rotation_euler = (0, 0, math.radians(45))

# ---------- lights ----------
world = bpy.data.worlds['World']; world.use_nodes = True
bg = world.node_tree.nodes["Background"]; bg.inputs[0].default_value = (0.02, 0.02, 0.06, 1); bg.inputs[1].default_value = 0.5
def point(name, loc, color, energy):
    bpy.ops.object.light_add(type='POINT', location=loc)
    l = bpy.context.active_object; l.name = name; l.data.color = color; l.data.energy = energy
    return l
def spot(name, loc, target, color, energy, angle=0.6):
    bpy.ops.object.light_add(type='SPOT', location=loc)
    l = bpy.context.active_object; l.name = name; l.data.color = color; l.data.energy = energy
    l.data.spot_size = angle; l.data.spot_blend = 0.5
    l.rotation_euler = (Vector(target) - Vector(loc)).to_track_quat('-Z', 'Y').to_euler()
    return l
point("glow_dance", (0, -1.2, 3.4), (0.9, 0.5, 1.0), 500)
point("glow_bar", (-7.2, 0.6, 3.2), (1.0, 0.7, 0.4), 260)
point("glow_dj", (0, 4.6, 3.6), (0.5, 0.6, 1.0), 320)
spot("spot_pink", (-3.5, -3.5, 4.5), (0.5, -0.5, 0.1), (1.0, 0.3, 0.7), 900)
spot("spot_blue", (3.5, -3.5, 4.5), (-0.5, -0.5, 0.1), (0.3, 0.5, 1.0), 900)
spot("spot_dj", (0, 1.5, 4.5), (0, 5.2, 1.2), (0.85, 0.85, 1.0), 700)


# ---------- V3 : faisceaux visibles + vraies lumières de club ----------
def beam(name, loc, target, color, r_top=0.10, r_bot=1.15, h=None):
    import math as _m
    from mathutils import Vector as _V
    L = (_V(target) - _V(loc)).length
    bpy.ops.mesh.primitive_cone_add(vertices=24, radius1=r_bot, radius2=r_top, depth=L, location=_V(loc).lerp(_V(target), 0.5))
    o = bpy.context.active_object; o.name = name
    o.rotation_euler = (_V(target) - _V(loc)).to_track_quat('-Y', 'Z').to_euler()
    bm = bpy.data.materials.new(name + "_m"); bm.use_nodes = True
    nt = bm.node_tree; nt.nodes.clear()
    em = nt.nodes.new('ShaderNodeEmission'); em.inputs[0].default_value = (*color, 1); em.inputs[1].default_value = 0.55
    tp = nt.nodes.new('ShaderNodeBsdfTransparent')
    mx = nt.nodes.new('ShaderNodeMixShader'); mx.inputs[0].default_value = 0.82
    out = nt.nodes.new('ShaderNodeOutputMaterial')
    nt.links.new(tp.outputs[0], mx.inputs[1]); nt.links.new(em.outputs[0], mx.inputs[2]); nt.links.new(mx.outputs[0], out.inputs[0])
    bm.blend_method = 'BLEND'
    o.data.materials.append(bm)
    return o
beam("beam_pink", (-3.5, -3.5, 4.55), (0.6, -0.4, 0.15), (1.0, 0.3, 0.7))
beam("beam_blue", (3.5, -3.5, 4.55), (-0.6, -0.4, 0.15), (0.3, 0.5, 1.0))
beam("beam_purp", (-3.2, 2.8, 4.55), (-0.8, 0.8, 0.15), (0.6, 0.3, 1.0))
beam("beam_cyan", (3.2, 2.8, 4.55), (0.8, 0.8, 0.15), (0.2, 0.9, 0.9))
point("glow_pink2", (-2.5, -1.2, 3.2), (1.0, 0.3, 0.7), 420)
point("glow_blue2", (2.5, -1.2, 3.2), (0.3, 0.5, 1.0), 420)

# ---------- camera ----------
bpy.ops.object.camera_add(location=(8.8, -9.8, 3.9))
cam = bpy.context.active_object; cam.data.lens = 38
cam.rotation_euler = (Vector((-0.8, 1.8, 1.05)) - cam.location).to_track_quat('-Z', 'Y').to_euler()
sc = bpy.context.scene; sc.camera = cam
sc.render.engine = 'BLENDER_EEVEE_NEXT'; sc.eevee.use_shadows = True
sc.view_settings.view_transform = 'Standard'; sc.view_settings.look = 'Medium Contrast'
sc.render.resolution_x = 1280; sc.render.resolution_y = 720
# bloom (compositeur)
sc.use_nodes = True
nt = sc.node_tree
rl = nt.nodes.get("Render Layers"); comp = nt.nodes.get("Composite")
glare = nt.nodes.new("CompositorNodeGlare"); glare.glare_type = 'FOG_GLOW'; glare.quality = 'HIGH'; glare.threshold = 0.55; glare.size = 7
nt.links.new(rl.outputs[0], glare.inputs[0]); nt.links.new(glare.outputs[0], comp.inputs[0])
sc.render.filepath = '/home/hatch/workspace/douala-decors-3d/club-v3.png'
bpy.ops.render.render(write_still=True)
print("CLUB RENDER DONE")
