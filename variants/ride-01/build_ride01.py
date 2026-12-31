"""RIDE-01 — variante du velo (ticket Astra/Kams, issue #1) : guidon horizontal
avec poignees aux ancres imposees, selle affinee centree, pedales distinctes
dephasees d'un demi-tour, cadre coherent, roues mesurees.

Ancres imposees (repere glTF, Y-up, +Z avant) converties en Blender
(x, y=-z_gltf, z=y_gltf) :
  poignees : (+-0.58, -0.78, 2.44)   selle : (0, 0.68, 1.75)
  pedale L : (0.52, -0.17, 0.90)    pedale R : (-0.52, 0.27, 0.90)
  boitier de pedalier deduit : (0, 0.05, 0.90), rayon de manivelle 0.22
Roues : rayon exterieur 1.00, axe avant (0, -1.20, 1.00), axe arriere (0, 1.60, 1.00).

Ne modifie ni l'original (assets/vehicles/velo) ni tools/.
Usage : blender -b --python build_ride01.py
"""
import bpy
import sys
import os
import math
from mathutils import Vector, Matrix

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
sys.path.insert(0, os.path.join(ROOT, "tools"))
import studio_lib as S

NAME = "VeloRide01"
O = (0, 0, 0)

# ---------------------------------------------------------------- ancres (Blender)
GRIP_L = (0.58, -0.78, 2.44)
GRIP_R = (-0.58, -0.78, 2.44)
SADDLE = (0, 0.68, 1.75)
PEDAL_L = (0.52, -0.17, 0.90)
PEDAL_R = (-0.52, 0.27, 0.90)
BB = (0, 0.05, 0.90)              # boitier de pedalier (deduit des ancres pedales)
AXLE_F = (0, -1.20, 1.00)
AXLE_R = (0, 1.60, 1.00)
WHEEL_R_OUT = 1.00                # rayon exterieur (torus 0.90 + tube 0.10)


def tube(name, p1, p2, radius, material, coll, root, vertices=16):
    """Cylindre entre deux points, geometrie cuite en coordonnees monde,
    origine a (0,0,0), enfant de root (meme convention que build_all)."""
    p1, p2 = Vector(p1), Vector(p2)
    d = p2 - p1
    bpy.ops.mesh.primitive_cylinder_add(location=(0, 0, 0), radius=radius,
                                        depth=d.length, vertices=vertices)
    obj = bpy.context.active_object
    obj.name = name
    obj.rotation_euler = d.to_track_quat('Z', 'Y').to_euler()
    bpy.ops.object.transform_apply(location=False, rotation=True, scale=False)
    obj.data.transform(Matrix.Translation((p1 + p2) / 2))
    if material is not None:
        obj.data.materials.append(material)
    for c in list(obj.users_collection):
        c.objects.unlink(obj)
    coll.objects.link(obj)
    obj.parent = root
    obj.location = (0, 0, 0)
    obj.rotation_euler = (0, 0, 0)
    return obj


def build_velo_ride01():
    S.reset_scene()
    coll = bpy.data.collections.new(NAME)
    bpy.context.scene.collection.children.link(coll)
    root = bpy.data.objects.new(NAME, None)
    coll.objects.link(root)

    m_frame = S.mat(f"{NAME}_cadre", (0.75, 0.15, 0.12), 0.4, metallic=0.25)
    m_dark = S.mat(f"{NAME}_noir", (0.04, 0.04, 0.05), 0.6)
    m_tire = S.mat(f"{NAME}_pneu", (0.02, 0.02, 0.02), 0.9)
    m_metal = S.mat(f"{NAME}_metal", (0.7, 0.7, 0.72), 0.3, metallic=0.7)
    m_saddle = S.mat(f"{NAME}_selle_mat", (0.16, 0.10, 0.07), 0.55)
    m_grip = S.mat(f"{NAME}_poignee_mat", (0.05, 0.05, 0.06), 0.8)

    def L(o):
        o.parent = root
        o.location = (0, 0, 0)
        return o

    HT_TOP = (0, -0.88, 2.30)
    HT_BOT = (0, -1.00, 2.00)
    SEAT_TOP = (0, 0.64, 1.70)

    # ---- cadre ------------------------------------------------------------
    tube(f"{NAME}_tube_diagonal", BB, HT_BOT, 0.075, m_frame, coll, root)
    tube(f"{NAME}_tube_superieur", HT_TOP, (0, 0.60, 1.66), 0.07, m_frame, coll, root)
    tube(f"{NAME}_tube_selle", BB, SEAT_TOP, 0.07, m_frame, coll, root)
    tube(f"{NAME}_tube_direction", HT_BOT, HT_TOP, 0.09, m_frame, coll, root)
    tube(f"{NAME}_tige_selle", (0, 0.60, 1.58), (0, 0.68, 1.74), 0.05, m_dark, coll, root)
    for sx in (-1, 1):
        tube(f"{NAME}_base_{sx}", (0.09 * sx, 0.06, 0.90), (0.09 * sx, 1.60, 1.02),
             0.04, m_frame, coll, root)                                    # bases (chain stays)
        tube(f"{NAME}_hauban_{sx}", (0.09 * sx, 0.60, 1.64), (0.09 * sx, 1.60, 1.02),
             0.04, m_frame, coll, root)                                    # haubans (seat stays)
        tube(f"{NAME}_fourche_{sx}", (0.10 * sx, -0.99, 1.97), (0.10 * sx, -1.20, 1.02),
             0.045, m_frame, coll, root)                                   # fourche avant

    # ---- direction / guidon ------------------------------------------------
    tube(f"{NAME}_potence", HT_TOP, (0, -0.78, 2.44), 0.055, m_metal, coll, root)
    tube(f"{NAME}_guidon", (-0.68, -0.78, 2.44), (0.68, -0.78, 2.44), 0.05, m_metal, coll, root)
    # poignees : cylindres le long de X, centres EXACTEMENT sur les ancres mains
    tube(f"{NAME}_poignee_L", (0.42, -0.78, 2.44), (0.74, -0.78, 2.44), 0.078, m_grip, coll, root)
    tube(f"{NAME}_poignee_R", (-0.74, -0.78, 2.44), (-0.42, -0.78, 2.44), 0.078, m_grip, coll, root)
    L(S.psphere(f"{NAME}_embout_L", O, (0.755, -0.78, 2.44), (0.078, 0.078, 0.078), m_grip, coll))
    L(S.psphere(f"{NAME}_embout_R", O, (-0.755, -0.78, 2.44), (0.078, 0.078, 0.078), m_grip, coll))

    # ---- selle affinee : 2 boites jointes, bbox symetrique autour de l'ancre
    rear = S.pbox(f"{NAME}_selle_arr", O, (0, 0.91, 1.75), (0.58, 0.46, 0.18), 0.07, m_saddle, coll)
    nose = S.pbox(f"{NAME}_selle_nez", O, (0, 0.45, 1.75), (0.30, 0.46, 0.12), 0.05, m_saddle, coll)
    bpy.ops.object.select_all(action='DESELECT')
    rear.select_set(True)
    nose.select_set(True)
    bpy.context.view_layer.objects.active = rear
    bpy.ops.object.join()
    saddle = bpy.context.active_object
    saddle.name = f"{NAME}_selle"
    L(saddle)

    # ---- transmission / pedales --------------------------------------------
    tube(f"{NAME}_axe_pedalier", (-0.16, 0.05, 0.90), (0.16, 0.05, 0.90), 0.06, m_dark, coll, root)
    tube(f"{NAME}_plateau", (0.145, 0.05, 0.90), (0.20, 0.05, 0.90), 0.30, m_metal, coll, root)
    tube(f"{NAME}_pignon_ar", (0.10, 1.60, 1.00), (0.15, 1.60, 1.00), 0.13, m_metal, coll, root)
    tube(f"{NAME}_chaine_haut", (0.17, 0.03, 1.19), (0.13, 1.58, 1.10), 0.022, m_dark, coll, root)
    tube(f"{NAME}_chaine_bas", (0.17, 0.07, 0.61), (0.13, 1.58, 0.90), 0.022, m_dark, coll, root)
    # manivelle + axe + plateforme gauche (pedale a l'ancre imposee)
    tube(f"{NAME}_manivelle_L", (0.19, 0.05, 0.90), (0.47, -0.17, 0.90), 0.06, m_dark, coll, root)
    tube(f"{NAME}_axe_pedale_L", (0.47, -0.17, 0.90), (0.56, -0.17, 0.90), 0.035, m_metal, coll, root)
    L(S.pbox(f"{NAME}_pedale_L", O, PEDAL_L, (0.30, 0.44, 0.07), 0.03, m_dark, coll))
    # manivelle + axe + plateforme droite (dephasee d'un demi-tour)
    tube(f"{NAME}_manivelle_R", (-0.16, 0.05, 0.90), (-0.47, 0.27, 0.90), 0.06, m_dark, coll, root)
    tube(f"{NAME}_axe_pedale_R", (-0.47, 0.27, 0.90), (-0.56, 0.27, 0.90), 0.035, m_metal, coll, root)
    L(S.pbox(f"{NAME}_pedale_R", O, PEDAL_R, (0.30, 0.44, 0.07), 0.03, m_dark, coll))

    # ---- roues (pivots separes, geometrie locale centree a l'origine) -------
    def wheel(label, axle):
        pivot = bpy.data.objects.new(f"{NAME}_{label}", None)
        coll.objects.link(pivot)
        pivot.parent = root
        pivot.location = axle
        pivot.empty_display_type = 'PLAIN_AXES'
        pivot.empty_display_size = 0.3
        parts = [
            S.ptorus(f"{NAME}_{label}_pneu", O, O, 0.90, 0.10, m_tire, coll, rot=(0, math.pi / 2, 0)),
            S.ptorus(f"{NAME}_{label}_jante", O, O, 0.90, 0.04, m_metal, coll, rot=(0, math.pi / 2, 0)),
            S.pcyl(f"{NAME}_{label}_moyeu", O, O, 0.07, 0.18, m_metal, coll, rot=(0, math.pi / 2, 0)),
        ]
        for i, ang in enumerate((0.0, math.pi / 3, 2 * math.pi / 3)):
            parts.append(S.pbox(f"{NAME}_{label}_rayon_{i}", O, O, (0.035, 1.74, 0.035), 0.0,
                                m_metal, coll, rot=(ang, 0, 0)))
        for p in parts:
            p.parent = pivot
            p.location = (0, 0, 0)
        return pivot

    wheel("WheelF", AXLE_F)
    wheel("WheelR", AXLE_R)
    return root, coll


def deliver():
    folder = HERE
    # source + GLB AVANT tout decor de preview (comme build_all.deliver)
    bpy.ops.wm.save_as_mainfile(filepath=os.path.join(folder, "source_ride01.blend"))
    bpy.ops.export_scene.gltf(filepath=os.path.join(folder, "velo_ride01.glb"),
                              export_format='GLB', export_apply=True)
    scene = bpy.context.scene
    S.cloudy_sky(scene)
    S.ground_disc(40)
    S.setup_workbench(520, 650)
    target = (0, 0.2, 1.2)
    dist = 7.5
    views = {
        "face": (target[0], target[1] - dist, target[2] + 0.4),
        "troisquart": (target[0] - dist * 0.68, target[1] - dist * 0.68, target[2] + 0.7),
        "profil": (target[0] - dist, target[1], target[2] + 0.4),
        "dos": (target[0], target[1] + dist, target[2] + 0.4),
    }
    cam = None
    for label, loc in views.items():
        if cam is None:
            cam = S.add_camera(loc, target, lens=40)
        else:
            cam.location = loc
            S.look_at(cam, target)
        scene.render.filepath = os.path.join(folder, f"view_{label}.png")
        bpy.ops.render.render(write_still=True)
    print("RIDE01 DELIVERED (blend + glb + vues) ->", folder)


if __name__ == "__main__":
    build_velo_ride01()
    deliver()
