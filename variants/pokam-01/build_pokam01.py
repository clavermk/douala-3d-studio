"""POKAM-01 — Variante de Pokam avec jambes articulees et chaussures (Douala 3D Studio).

Base : branche assets/characters (CHAR-01, PR #3), assets/characters/pokam.
Construction STRICTEMENT identique a build_all.b_pokam (perruque, barbe, jabot,
marteau, robe, casting), avec les seuls changements du ticket POKAM-01
(Astra + Kams, issue #1) :
  1. jambes articulees sous la robe : cuisses attachees a HipL/R, mollets a
     KneeL/R (geometrie et dimensions standard de studio_lib.build_body,
     materiau Pokam_bas #28252c) ;
  2. CHAUSSURES attachees a AnkleL/R (geometrie standard build_body,
     materiau Pokam_chaussure #241726) : les pieds suivent les pivots de
     cheville ;
  3. ourlet de robe releve (robe toujours longue, sous le genou) pour degager
     jambes et chaussures : Pokam_robe descend a z=0.64 (au lieu de 0.0),
     Pokam_robe_bas devient une bande d'ourlet evasee z in [0.60, 0.98]
     (au lieu de [0.01, 0.67]). Remappage lineaire des sommets en Z local,
     aucune autre coordonnee touchee.
L'originale n'est pas modifiee ; tools/ n'est pas touche.

Tests integres (apres export du GLB, pose de repos) :
  - appui gauche / appui droit : jambe d'appui droite (semelle a z=0),
    jambe libre en pas modeste (Hip -0.25, Knee +0.45, Ankle -0.20 rad),
    bassin decale de 0.10 vers l'appui. Mesures : hauteur de semelle des deux
    chaussures, et depassement robe (aucun sommet de jambe/chaussure au-dessus
    de l'ourlet ne doit sortir de l'empreinte XY de la robe).
  - rendus appui_gauche.png / appui_droit.png.

Usage : blender -b --python build_pokam01.py
Livrables (dans ce dossier) : pokam_pokam01.glb, source_pokam01.blend,
view_face/troisquart/profil/dos.png, appui_gauche.png, appui_droit.png
(preview.png compose ensuite en PIL).
"""
import bpy
import sys
import os
import math
import json

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(os.path.dirname(HERE))
sys.path.append(os.path.join(REPO, "tools"))
import studio_lib as S
from mathutils import Vector

OUT_DIR = HERE
MESURES_PATH = "/tmp/pokam01_mesures.json"

# ourlet releve (coordonnees acteur Blender, Z up, sol = 0)
ROBE_MAIN_BOTTOM = 0.64     # bas de Pokam_robe (etait 0.0)
HEM_BOTTOM = 0.60           # bas de la bande d'ourlet Pokam_robe_bas (etait 0.01)
HEM_TOP = 0.98              # haut de la bande d'ourlet (etait 0.67)
PELVIS_Z = 1.47             # pivot Pelvis (origine locale des maillages de robe)

# empreinte XY de la robe par bande de hauteur (demi-largeurs acteur)
ROBE_BANDS = [  # (z_min, z_max, demi_x, demi_y)
    (HEM_BOTTOM, HEM_TOP, 1.62 * 1.12 / 2, 0.97 / 2),   # bande d'ourlet evasee
    (HEM_TOP, 1.90, 1.5 * 1.12 / 2, 0.88 / 2),          # corps de robe
]

POSE = {'hip': -0.25, 'knee': 0.45, 'ankle': -0.20, 'shift': 0.10}


def remap_z(obj, new_bottom_actor, new_top_actor=None):
    """Remappe lineairement les Z locaux d'un maillage rattache a Pelvis.
    new_top_actor=None -> le haut d'origine est conserve."""
    zs = [v.co.z for v in obj.data.vertices]
    old_min, old_max = min(zs), max(zs)
    new_min = new_bottom_actor - PELVIS_Z
    new_max = (new_top_actor - PELVIS_Z) if new_top_actor is not None else old_max
    f = (new_max - new_min) / (old_max - old_min)
    for v in obj.data.vertices:
        v.co.z = new_max + (v.co.z - old_max) * f
    obj.data.update()
    zs = [v.co.z for v in obj.data.vertices]
    return [round(min(zs) + PELVIS_Z, 3), round(max(zs) + PELVIS_Z, 3)]


def build():
    S.reset_scene()
    A = S.Actor("Pokam", W=1.12)  # build stout
    mats = S.build_body(A, skin=S.hx('#a5683f'), top=S.hx('#25252e'),
                        bottom=S.hx('#28252c'), robe=True, shoe=S.hx('#241726'))
    # --- POKAM-01 (3) : ourlet de robe releve ---
    robe_span = remap_z(bpy.data.objects["Pokam_robe"], ROBE_MAIN_BOTTOM)
    hem_span = remap_z(bpy.data.objects["Pokam_robe_bas"], HEM_BOTTOM, HEM_TOP)
    # --- POKAM-01 (1+2) : jambes articulees + chaussures (geometrie build_body) ---
    legx = 0.27 * (1 + (A.W - 1) * 0.7)
    for side, sx in (('L', 1), ('R', -1)):
        A.box(f'Hip{side}', f"Pokam_cuisse_{side}", (legx * sx, 0, 1.13),
              (0.44, 0.48, 0.75), 0.07, mats['bottom'])
        A.box(f'Knee{side}', f"Pokam_mollet_{side}", (legx * sx, 0, 0.44),
              (0.42, 0.46, 0.72), 0.07, mats['bottom'])
        A.box(f'Ankle{side}', f"Pokam_chaussure_{side}", (legx * sx, -0.08, 0.09),
              (0.44, 0.68, 0.18), 0.05, mats['shoe'])
    # --- identique a b_pokam : perruque blanche bouclee ---
    m_wig = S.mat("perruque_blanche", S.hx('#e9e3dc'), 0.8)
    m_wig_hi = S.mat("perruque_reflet", S.hx('#f6f1e8'), 0.8)
    m_wig_sh = S.mat("perruque_ombre", S.hx('#c7c1bd'), 0.85)
    A.sphere('Head', "Pokam_perruque_top", (0, 0.03, 3.44), (0.6, 0.55, 0.3), m_wig)
    for sx in (-1, 1):
        for i, dz in enumerate((3.3, 3.02, 2.74, 2.46)):
            mm = m_wig_sh if i == 3 else (m_wig_hi if i % 2 else m_wig)
            A.sphere('Head', f"Pokam_boucle_{sx}_{i}", (0.58 * sx, 0.03, dz), (0.17, 0.18, 0.18), mm)
        for i, dz in enumerate((3.24, 2.96, 2.68)):
            A.sphere('Head', f"Pokam_boucle_arr_{sx}_{i}", (0.29 * sx, 0.48, dz), (0.16, 0.14, 0.17), m_wig)
    for i, fx in enumerate((-0.32, 0.0, 0.32)):
        A.sphere('Head', f"Pokam_boucle_front_{i}", (fx, -0.38, 3.48), (0.16, 0.15, 0.16), m_wig_hi)
    # --- barbe sombre : cadre de machoire en U ---
    m_beard = S.mat("barbe_pokam", S.hx('#2a2029'), 0.7)
    A.box('Head', "Pokam_barbe_bas", (0, -0.02, 2.55), (0.92, 1.04, 0.24), 0.08, m_beard)
    for sx in (-1, 1):
        A.box('Head', f"Pokam_barbe_cote_{sx}", (0.47 * sx, -0.02, 2.72), (0.16, 1.04, 0.5), 0.05, m_beard)
    A.box('Spine', "Pokam_jabot", (0, -0.42, 2.1), (0.36, 0.05, 0.5), 0.02,
          S.mat("jabot_blanc", S.hx('#fbf4e8'), 0.8))
    # --- marteau rose (main droite) ---
    A.cyl('WristR', "Pokam_marteau_manche", (-0.94, -0.2, 1.18), 0.05, 0.8,
          S.mat("marteau_manche", S.hx('#ed4d94'), 0.5), rot=(0.9, 0, 0))
    A.cyl('WristR', "Pokam_marteau_tete", (-0.94, -0.48, 1.42), 0.14, 0.48,
          S.mat("marteau_tete", S.hx('#f162ad'), 0.45), rot=(0, 0, math.pi / 2))
    for sx in (-1, 1):
        A.sphere('WristR', f"Pokam_marteau_embout_{sx}", (-0.94 + 0.26 * sx, -0.48, 1.42),
                 (0.15, 0.15, 0.15), S.mat("marteau_embout", S.hx('#f483bb'), 0.45))
    return A, robe_span, hem_span


def shoe_min_z(name):
    obj = bpy.data.objects[name]
    corners = [obj.matrix_world @ Vector(c) for c in obj.bound_box]
    return round(min(c.z for c in corners), 4)


def robe_clearance(root_shift_x):
    """Pour chaque sommet de jambe/chaussure situe au-dessus de l'ourlet,
    verifie qu'il reste dans l'empreinte XY de la robe (coordonnees acteur).
    Retourne la plus petite marge (positive = dedans, negative = depassement)."""
    worst = 1e9
    worst_info = None
    for side in ('L', 'R'):
        for part in ('cuisse', 'mollet', 'chaussure'):
            obj = bpy.data.objects[f"Pokam_{part}_{side}"]
            for v in obj.data.vertices:
                w = obj.matrix_world @ v.co
                ax, ay, az = w.x - root_shift_x, w.y, w.z
                if az < HEM_BOTTOM - 0.02:
                    continue
                for z0, z1, hx, hy in ROBE_BANDS:
                    if z0 - 0.02 <= az <= z1 + 0.02:
                        mx = hx - abs(ax)
                        my = hy - abs(ay)
                        m = min(mx, my)
                        if m < worst:
                            worst = m
                            worst_info = (obj.name, round(ax, 3), round(ay, 3), round(az, 3))
                        break
    return round(worst, 4), worst_info


def set_pose(A, support):
    """support = jambe d'appui ('L' ou 'R'). L'autre jambe fait un pas modeste."""
    free = 'R' if support == 'L' else 'L'
    sx = 1 if support == 'L' else -1
    A.root.location.x = POSE['shift'] * sx
    A.J[f'Hip{free}'].rotation_euler = (POSE['hip'], 0, 0)
    A.J[f'Knee{free}'].rotation_euler = (POSE['knee'], 0, 0)
    A.J[f'Ankle{free}'].rotation_euler = (POSE['ankle'], 0, 0)
    bpy.context.view_layer.update()
    return free


def reset_pose(A):
    for j in ('HipL', 'KneeL', 'AnkleL', 'HipR', 'KneeR', 'AnkleR'):
        A.J[j].rotation_euler = (0, 0, 0)
    A.root.location.x = 0
    bpy.context.view_layer.update()


def main():
    A, robe_span, hem_span = build()
    mesures = {"robe_span_z": robe_span, "hem_span_z": hem_span}
    bpy.context.view_layer.update()
    mesures["repos"] = {
        "chaussure_L_min_z": shoe_min_z("Pokam_chaussure_L"),
        "chaussure_R_min_z": shoe_min_z("Pokam_chaussure_R"),
        "robe_marge_min": robe_clearance(0.0),
    }
    dims, mins, maxs = S.bbox_of([o for o in bpy.context.scene.objects])
    mesures["bbox_blender"] = {"dims": dims, "min": mins, "max": maxs}
    print("POKAM01 REPOS", json.dumps(mesures, ensure_ascii=False))

    # --- source + GLB (pose de repos, avant tout decor de preview) ---
    blend_path = os.path.join(OUT_DIR, "source_pokam01.blend")
    bpy.ops.wm.save_as_mainfile(filepath=blend_path)
    glb_path = os.path.join(OUT_DIR, "pokam_pokam01.glb")
    bpy.ops.export_scene.gltf(filepath=glb_path, export_format='GLB', export_apply=True)
    mesures["glb_size_bytes"] = os.path.getsize(glb_path)
    print("POKAM01 GLB", glb_path, mesures["glb_size_bytes"])

    # --- decor de preview + vues de repos (workbench, comme CHAR-01) ---
    scene = bpy.context.scene
    S.cloudy_sky(scene)
    S.ground_disc(40)
    S.setup_workbench(520, 650)
    target = (0, 0, 1.75)
    dist = 7.2
    views = {
        "face": (target[0], target[1] - dist, target[2] + 0.4),
        "troisquart": (target[0] - dist * 0.68, target[1] - dist * 0.68, target[2] + 0.7),
        "profil": (target[0] - dist, target[1], target[2] + 0.4),
        "dos": (target[0], target[1] + dist, target[2] + 0.4),
    }
    cam = None
    for label, loc in views.items():
        if cam is None:
            cam = S.add_camera(loc, target, lens=44)
        else:
            cam.location = loc
            S.look_at(cam, target)
        scene.render.filepath = os.path.join(OUT_DIR, f"view_{label}.png")
        bpy.ops.render.render(write_still=True)
    print("POKAM01 VIEWS OK")

    # --- tests d'appui alternes ---
    cam.location = (-5.0, -5.4, 2.4)
    S.look_at(cam, (0, 0, 1.4))
    for support, fname in (('L', "appui_gauche.png"), ('R', "appui_droit.png")):
        free = set_pose(A, support)
        mesures[f"appui_{support}"] = {
            "jambe_libre": free,
            "semelle_appui_min_z": shoe_min_z(f"Pokam_chaussure_{support}"),
            "semelle_libre_min_z": shoe_min_z(f"Pokam_chaussure_{free}"),
            "robe_marge_min": robe_clearance(A.root.location.x),
        }
        scene.render.filepath = os.path.join(OUT_DIR, fname)
        bpy.ops.render.render(write_still=True)
        reset_pose(A)
        print("POKAM01", fname, json.dumps(mesures[f"appui_{support}"], ensure_ascii=False))

    with open(MESURES_PATH, "w", encoding="utf-8") as f:
        json.dump(mesures, f, ensure_ascii=False, indent=2)
    print("POKAM01 DONE")


main()
