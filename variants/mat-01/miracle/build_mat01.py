"""MAT-01 — Variante tissu de la salopette de Miracle (Douala 3D Studio).

Base : révision personnages a3052a8 / branche assets/characters (CHAR-01).
La géométrie, les pivots, les noms d'objets et le casting sont STRICTEMENT
ceux de assets/characters/miracle (construction identique à build_all.b_miracle).
Seul changement : les matériaux violets de la salopette (Miracle_salopette,
Miracle_bas, Miracle_poche) reçoivent des textures procédurales originales
intégrées au GLB :
  - couleur sRGB : trame tissée douce basse fréquence + coutures cousues
    le long des bords de chaque face UV + ombre de pli au bord ;
  - rugosité Non-Color : écarts doux, coutures plus rugueuses ;
  - normale Non-Color : relief faible de la trame + sillon des coutures.
Aucune haute fréquence (trame 8-16 px sur 512) : pas de scintillement à 540p.
Aucun dessin du visage. L'originale n'est pas modifiée.

Usage : blender -b --python build_mat01.py
Livrables (dans ce dossier) : miracle_mat01.glb, source_mat01.blend,
view_face/troisquart/profil/dos.png (preview.png composé ensuite en PIL).
"""
import bpy
import sys
import os
import math
import json

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(os.path.dirname(os.path.dirname(HERE)))
sys.path.append(os.path.join(REPO, "tools"))
import studio_lib as S

OUT_DIR = HERE
TEX_SIZE = 512
INFO_PATH = "/tmp/mat01_build_info.json"

# ------------------------------------------------------------------ textures
def _fields(size=TEX_SIZE):
    """Champs UV partagés : trame, coutures (sillon + points), plis, marbrure."""
    yy, xx = np.mgrid[0:size, 0:size].astype(np.float32)
    u = xx / size
    v = yy / size
    # trame tissée basse fréquence : damier de cellules 8 px, profil doux
    cx = (xx // 8) % 2
    cy = (yy // 8) % 2
    sign8 = np.where(cx == cy, 1.0, -1.0)
    tx = np.sin(np.pi * (xx % 8) / 8.0)
    ty = np.sin(np.pi * (yy % 8) / 8.0)
    weave = sign8 * (0.6 + 0.4 * tx * ty)                    # [-1, 1]
    # trame plus large (16 px) pour rugosité / normale
    cx16 = (xx // 16) % 2
    cy16 = (yy // 16) % 2
    sign16 = np.where(cx16 == cy16, 1.0, -1.0)
    # marbrure très basse fréquence (grandes ondes déterministes)
    mottle = (0.018 * np.sin(2 * np.pi * (3 * u + 1.7 * v) + 0.8)
              + 0.014 * np.sin(2 * np.pi * (5 * v - 2 * u) + 2.1)
              + 0.010 * np.sin(2 * np.pi * (7 * u + 4 * v) + 4.0))
    # coutures : distance au bord UV le plus proche + coordonnée le long du bord
    du = np.minimum(u, 1.0 - u)
    dv = np.minimum(v, 1.0 - v)
    d = np.minimum(du, dv)
    s = np.where(du < dv, v, u)
    groove = np.exp(-(((d - 0.055) / 0.006) ** 2))           # sillon de couture
    dash = ((np.mod(s / 0.045, 1.0)) < 0.55).astype(np.float32)
    stitch = ((np.abs(d - 0.028) < 0.0045) * dash)           # points de fil
    edge = np.exp(-((d / 0.010) ** 2))                       # ombre de pli au bord
    return weave, sign16, mottle, groove, stitch, edge


def _make_image(name, rgb, colorspace):
    """rgb : tableau float (H, W, 3) dans [0, 1]. Image packée dans le .blend."""
    h, w = rgb.shape[:2]
    img = bpy.data.images.new(name, width=w, height=h, alpha=False)
    img.colorspace_settings.name = colorspace
    rgba = np.ones((h, w, 4), dtype=np.float32)
    rgba[:, :, :3] = np.clip(rgb, 0.0, 1.0)
    img.pixels.foreach_set(rgba.ravel())
    img.pack()
    return img


def fabric_textures(name, hexcode, rough_mean):
    """Génère (couleur sRGB, rugosité Non-Color, normale Non-Color) pour un tissu."""
    weave, sign16, mottle, groove, stitch, edge = _fields()
    base = np.array([int(hexcode[i:i + 2], 16) / 255.0 for i in (1, 3, 5)],
                    dtype=np.float32)                        # valeurs sRGB du casting
    factor = ((1.0 + 0.030 * weave) * (1.0 + mottle)
              * (1.0 - 0.16 * groove) * (1.0 + 0.20 * stitch)
              * (1.0 - 0.06 * edge))
    color = base[None, None, :] * factor[:, :, None]
    img_color = _make_image(f"{name}_tissu_couleur", color, 'sRGB')

    rough = np.clip(rough_mean + 0.05 * sign16 + 0.10 * groove + 0.04 * stitch,
                    0.05, 1.0)
    img_rough = _make_image(f"{name}_tissu_rugosite",
                            np.repeat(rough[:, :, None], 3, axis=2), 'Non-Color')

    height = 0.5 * sign16 - 0.9 * groove + 0.15 * stitch
    gx = (np.roll(height, -1, axis=1) - np.roll(height, 1, axis=1))
    gy = (np.roll(height, -1, axis=0) - np.roll(height, 1, axis=0))
    k = 0.8
    nx, ny, nz = -gx * k, -gy * k, np.ones_like(height)
    norm = np.sqrt(nx ** 2 + ny ** 2 + nz ** 2)
    normal = np.stack([nx / norm, ny / norm, nz / norm], axis=2) * 0.5 + 0.5
    img_normal = _make_image(f"{name}_tissu_normale", normal, 'Non-Color')
    return img_color, img_rough, img_normal


def fabric_material(name, hexcode, rough_mean):
    """Matériau tissu : créé AVANT la construction pour que S.mat() le réutilise
    tel quel (il ne fait que régler les valeurs par défaut, sans casser les liens)."""
    m = bpy.data.materials.get(name)
    if m is None:
        m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    for node in list(nt.nodes):
        nt.nodes.remove(node)
    bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled")
    bsdf.location = (300, 0)
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    out.location = (520, 0)
    nt.links.new(bsdf.outputs["BSDF"], out.inputs["Surface"])
    lin = S.hx(hexcode)
    bsdf.inputs["Base Color"].default_value = (*lin, 1.0)
    bsdf.inputs["Roughness"].default_value = rough_mean
    bsdf.inputs["Metallic"].default_value = 0.0
    m.diffuse_color = (*lin, 1.0)

    img_c, img_r, img_n = fabric_textures(name, hexcode, rough_mean)
    tex_c = nt.nodes.new("ShaderNodeTexImage")
    tex_c.image = img_c
    tex_c.location = (-500, 250)
    tex_c.label = "tissu couleur (sRGB)"
    nt.links.new(tex_c.outputs["Color"], bsdf.inputs["Base Color"])
    tex_r = nt.nodes.new("ShaderNodeTexImage")
    tex_r.image = img_r
    tex_r.location = (-500, -40)
    tex_r.label = "tissu rugosite (Non-Color)"
    nt.links.new(tex_r.outputs["Color"], bsdf.inputs["Roughness"])
    tex_n = nt.nodes.new("ShaderNodeTexImage")
    tex_n.image = img_n
    tex_n.location = (-500, -330)
    tex_n.label = "tissu normale (Non-Color)"
    nmap = nt.nodes.new("ShaderNodeNormalMap")
    nmap.location = (-140, -330)
    nmap.inputs["Strength"].default_value = 0.35
    nt.links.new(tex_n.outputs["Color"], nmap.inputs["Color"])
    nt.links.new(nmap.outputs["Normal"], bsdf.inputs["Normal"])
    return m


# ------------------------------------------------------------------ construction
FABRIC = [
    # (nom matériau, couleur casting, rugosité moyenne d'origine)
    ("Miracle_salopette", '#7046ad', 0.70),   # bavette + bretelles
    ("Miracle_bas",       '#61349a', 0.75),   # bassin + cuisses + mollets
    ("Miracle_poche",     '#8159b8', 0.70),   # poche
]
OVERALLS_MESHES = ["Miracle_bassin", "Miracle_cuisse_L", "Miracle_cuisse_R",
                   "Miracle_mollet_L", "Miracle_mollet_R", "Miracle_bavette",
                   "Miracle_poche", "Miracle_bretelle_-1", "Miracle_bretelle_1"]


def build():
    S.reset_scene()
    for mat_name, hexcode, rough in FABRIC:
        fabric_material(mat_name, hexcode, rough)
    # --- construction IDENTIQUE à build_all.b_miracle (CHAR-01) ---
    A = S.Actor("Miracle", W=0.96)
    violet = S.hx('#7046ad')
    S.build_body(A, skin=S.hx('#a96640'), top=S.hx('#ef58a6'),
                 bottom=S.hx('#61349a'), shoe=S.hx('#ffe8eb'), sleeve='short')
    m_violet = S.mat("Miracle_salopette", violet, 0.7)
    A.box('Spine', "Miracle_bavette", (0, -0.31, 2.05), (0.78, 0.14, 0.72), 0.03, m_violet)
    A.box('Spine', "Miracle_poche", (0, -0.39, 2.02), (0.34, 0.05, 0.3), 0.015,
          S.mat("Miracle_poche", S.hx('#8159b8'), 0.7))
    m_gold = S.mat("Miracle_boutons_or", S.hx('#eec45d'), 0.3, metallic=0.7)
    for sx in (-1, 1):
        A.box('Spine', f"Miracle_bretelle_{sx}", (0.26 * sx, -0.29, 2.42), (0.16, 0.12, 0.5), 0.02, m_violet)
        A.sphere('Spine', f"Miracle_bouton_{sx}", (0.26 * sx, -0.39, 2.3), (0.06, 0.04, 0.06), m_gold)
    S.hair_two_buns(A, S.hx('#d3277f'), S.hx('#ec4d9d'), S.hx('#ec429b'), S.hx('#d82a83'), S.hx('#ffd56a'))
    return A


def main():
    A = build()
    # --- contrôles : UV présentes sur la salopette, inventaire visage ---
    uv_report = {}
    for mesh_name in OVERALLS_MESHES:
        obj = bpy.data.objects.get(mesh_name)
        assert obj is not None, f"mesh manquant: {mesh_name}"
        uvs = [layer.name for layer in obj.data.uv_layers]
        uv_report[mesh_name] = uvs
        assert uvs, f"pas d'UV sur {mesh_name}"
    face_meshes = sorted(o.name for o in A.J['Head'].children_recursive
                         if o.type == 'MESH')
    dims, mins, maxs = S.bbox_of([o for o in bpy.context.scene.objects])
    info = {
        "face_meshes": face_meshes,
        "overalls_meshes": OVERALLS_MESHES,
        "uv_layers": uv_report,
        "bbox_blender_dims": dims, "bbox_blender_min": mins, "bbox_blender_max": maxs,
        "materials": {},
    }
    for mat_name, hexcode, rough in FABRIC:
        m = bpy.data.materials[mat_name]
        imgs = []
        for node in m.node_tree.nodes:
            if node.type == 'TEX_IMAGE' and node.image:
                imgs.append({"node": node.label or node.name,
                             "image": node.image.name,
                             "size": list(node.image.size),
                             "colorspace": node.image.colorspace_settings.name,
                             "packed": bool(node.image.packed_file)})
        info["materials"][mat_name] = {"casting_hex": hexcode,
                                       "roughness_mean": rough, "textures": imgs}
    with open(INFO_PATH, "w", encoding="utf-8") as f:
        json.dump(info, f, ensure_ascii=False, indent=2)
    print("MAT01 INFO", json.dumps(info, ensure_ascii=False))

    # --- source + GLB (avant tout décor de preview, comme deliver()) ---
    blend_path = os.path.join(OUT_DIR, "source_mat01.blend")
    bpy.ops.wm.save_as_mainfile(filepath=blend_path)
    glb_path = os.path.join(OUT_DIR, "miracle_mat01.glb")
    bpy.ops.export_scene.gltf(filepath=glb_path, export_format='GLB', export_apply=True)
    print("MAT01 GLB", glb_path, os.path.getsize(glb_path))

    # --- vues multi-angles EEVEE (montre la matière tissu) ---
    scene = bpy.context.scene
    S.cloudy_sky(scene)
    S.ground_disc(40)
    scene.render.engine = 'BLENDER_EEVEE_NEXT'
    scene.eevee.taa_render_samples = 16
    scene.render.resolution_x = 520
    scene.render.resolution_y = 650
    scene.render.resolution_percentage = 100
    scene.render.image_settings.file_format = 'PNG'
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
    print("MAT01 VIEWS OK")


main()
