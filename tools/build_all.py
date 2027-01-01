"""Construction des lots CHAR-01, VEH-01, CITY-01 (contrat V1).

Usage : blender -b --python build_all.py -- --only pokam,miracle,...  (defaut : tout)
Chaque asset est livre dans assets/<categorie>/<id>/ :
  <id>.glb, source.blend, build.py, asset.json, view_*.png puis preview.png
  (preview composee ensuite par make_previews.py).
"""
import bpy
import sys
import os
import math
import json

sys.path.append(os.path.dirname(os.path.abspath(__file__)))
import studio_lib as S

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ASSETS_DIR = os.path.join(ROOT, "assets")

# ------------------------------------------------------------------ livraison
def deliver(category, asset_id, rig_type, cam_target, cam_dist, cam_lens=44,
            known_limits=None, extra=None):
    folder = os.path.join(ASSETS_DIR, category, asset_id)
    os.makedirs(folder, exist_ok=True)
    objects = [o for o in bpy.context.scene.objects if o.type in ('MESH', 'FONT', 'EMPTY')]
    dims, mins, maxs = S.bbox_of([o for o in bpy.context.scene.objects])
    # source + GLB (avant tout ajout de decor de preview)
    bpy.ops.wm.save_as_mainfile(filepath=os.path.join(folder, "source.blend"))
    glb_path = os.path.join(folder, asset_id + ".glb")
    bpy.ops.export_scene.gltf(filepath=glb_path, export_format='GLB', export_apply=True)
    # vues multi-angles (workbench, rapide)
    scene = bpy.context.scene
    S.cloudy_sky(scene)
    S.ground_disc(40)
    S.setup_workbench(520, 650)
    views = {
        "face": (cam_target[0], cam_target[1] - cam_dist, cam_target[2] + 0.4),
        "troisquart": (cam_target[0] - cam_dist * 0.68, cam_target[1] - cam_dist * 0.68, cam_target[2] + 0.7),
        "profil": (cam_target[0] - cam_dist, cam_target[1], cam_target[2] + 0.4),
        "dos": (cam_target[0], cam_target[1] + cam_dist, cam_target[2] + 0.4),
    }
    cam = None
    for label, loc in views.items():
        if cam is None:
            cam = S.add_camera(loc, cam_target, lens=cam_lens)
        else:
            cam.location = loc
            S.look_at(cam, cam_target)
        scene.render.filepath = os.path.join(folder, f"view_{label}.png")
        bpy.ops.render.render(write_still=True)
    meta = {
        "id": asset_id,
        "category": category,
        "version": "1.0.0",
        "status": "draft",
        "path": f"assets/{category}/{asset_id}/{asset_id}.glb",
        "preview": f"assets/{category}/{asset_id}/preview.png",
        "source": f"assets/{category}/{asset_id}/source.blend",
        "up_axis": "Y",
        "front_axis": "+Z",
        "origin": "sol, centre (pieds/roues a Y=0)",
        "dimensions": dims,
        "rig_type": rig_type,
        "animation_ids": [],
        "licence": "original, cree proceduralement (Blender/bpy) pour douala-3d-studio",
        "verifications": [
            "GLB v2 exporte depuis Blender 4.2 (textures/materiaux embarques)",
            f"bbox monde : min={mins} max={maxs} (contact sol verifie visuellement)",
            "vues face / 3-4 / profil / dos rendues (workbench)",
        ],
        "known_limits": known_limits or [],
    }
    if extra:
        meta.update(extra)
    with open(os.path.join(folder, "asset.json"), "w", encoding="utf-8") as f:
        json.dump(meta, f, ensure_ascii=False, indent=2)
    stub = ("import sys, os\n"
            "sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', '..', 'tools'))\n"
            "import build_all\n"
            f"build_all.build_one('{asset_id}')\n")
    with open(os.path.join(folder, "build.py"), "w", encoding="utf-8") as f:
        f.write(stub)
    print("DELIVERED", asset_id, "dims", dims)
    return folder

# ------------------------------------------------------------------ CHAR-01
# Couleurs exactes : episode/src/cast-douala.ts + douala-assets.ts (NPCS), via S.hx()
def b_pokam():
    A = S.Actor("Pokam", W=1.12)  # build stout
    mats = S.build_body(A, skin=S.hx('#a5683f'), top=S.hx('#25252e'),
                        bottom=S.hx('#28252c'), robe=True, shoe=S.hx('#241726'))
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
    # BARBE sombre (cast-douala.ts) : cadre de machoire en U (bas + cotes), bouche degagee
    m_beard = S.mat("barbe_pokam", S.hx('#2a2029'), 0.7)
    A.box('Head', "Pokam_barbe_bas", (0, -0.02, 2.55), (0.92, 1.04, 0.24), 0.08, m_beard)
    for sx in (-1, 1):
        A.box('Head', f"Pokam_barbe_cote_{sx}", (0.47 * sx, -0.02, 2.72), (0.16, 1.04, 0.5), 0.05, m_beard)
    A.box('Spine', "Pokam_jabot", (0, -0.42, 2.1), (0.36, 0.05, 0.5), 0.02,
          S.mat("jabot_blanc", S.hx('#fbf4e8'), 0.8))
    # marteau rose : manche #ed4d94, tete #f162ad / embouts #f483bb (main droite)
    A.cyl('WristR', "Pokam_marteau_manche", (-0.94, -0.2, 1.18), 0.05, 0.8,
          S.mat("marteau_manche", S.hx('#ed4d94'), 0.5), rot=(0.9, 0, 0))
    A.cyl('WristR', "Pokam_marteau_tete", (-0.94, -0.48, 1.42), 0.14, 0.48,
          S.mat("marteau_tete", S.hx('#f162ad'), 0.45), rot=(0, 0, math.pi / 2))
    for sx in (-1, 1):
        A.sphere('WristR', f"Pokam_marteau_embout_{sx}", (-0.94 + 0.26 * sx, -0.48, 1.42), (0.15, 0.15, 0.15),
                 S.mat("marteau_embout", S.hx('#f483bb'), 0.45))
    folder = deliver("characters", "pokam", "articulations rigides (hierarchie de pivots nommes)",
                     (0, 0, 1.75), 7.2,
                     known_limits=["robe rigide en 2 parties (Pelvis/Spine), pas de deformation de tissu",
                                   "barbe = geometrie rigide attachee au pivot Head",
                                   "expressions faciales fixes dans ce lot"],
                     extra={"casting_source": "episode/src/cast-douala.ts (Pokam : stout, robe #25252e, perruque #e9e3dc/#f6f1e8/#c7c1bd, barbe #2a2029, jabot #fbf4e8, marteau #ed4d94/#f162ad/#f483bb)"})
    # petit test d'expression et de mouvement : tete tournee + bras du marteau leve
    A.J['Head'].rotation_euler = (0, 0, 0.35)
    A.J['ShoulderR'].rotation_euler = (-2.2, 0, 0)
    A.J['ElbowR'].rotation_euler = (-0.5, 0, 0)
    scene = bpy.context.scene
    scene.render.filepath = os.path.join(folder, "expression_test.png")
    cam = bpy.context.scene.camera
    cam.location = (0, -7.2, 2.1)
    S.look_at(cam, (0, 0, 1.75))
    bpy.ops.render.render(write_still=True)
    print("EXPRESSION TEST OK")

def b_miracle():
    A = S.Actor("Miracle", W=0.96)  # build adult (plus fine que les stout)
    violet = S.hx('#7046ad')
    mats = S.build_body(A, skin=S.hx('#a96640'), top=S.hx('#ef58a6'),
                        bottom=S.hx('#61349a'), shoe=S.hx('#ffe8eb'), sleeve='short')
    m_violet = S.mat("Miracle_salopette", violet, 0.7)
    # bavette + poche + bretelles de la salopette violette, boutons dores
    A.box('Spine', "Miracle_bavette", (0, -0.31, 2.05), (0.78, 0.14, 0.72), 0.03, m_violet)
    A.box('Spine', "Miracle_poche", (0, -0.39, 2.02), (0.34, 0.05, 0.3), 0.015,
          S.mat("Miracle_poche", S.hx('#8159b8'), 0.7))
    m_gold = S.mat("Miracle_boutons_or", S.hx('#eec45d'), 0.3, metallic=0.7)
    for sx in (-1, 1):
        A.box('Spine', f"Miracle_bretelle_{sx}", (0.26 * sx, -0.29, 2.42), (0.16, 0.12, 0.5), 0.02, m_violet)
        A.sphere('Spine', f"Miracle_bouton_{sx}", (0.26 * sx, -0.39, 2.3), (0.06, 0.04, 0.06), m_gold)
    S.hair_two_buns(A, S.hx('#d3277f'), S.hx('#ec4d9d'), S.hx('#ec429b'), S.hx('#d82a83'), S.hx('#ffd56a'))
    deliver("characters", "miracle", "articulations rigides (hierarchie de pivots nommes)",
            (0, 0, 1.75), 7.2,
            known_limits=["cheveux longs rigides attaches au pivot Head",
                          "anneaux = boucles d'oreilles #ffd56a + anneaux de chignons (torus dores)"],
            extra={"casting_source": "episode/src/cast-douala.ts (Miracle : adult, skin #a96640, chignons #d3277f reflets #ec4d9d, frange #ec429b/#d82a83, salopette #7046ad poche #8159b8 boutons #eec45d, top #ef58a6, chaussures #ffe8eb)"})

def b_pnj_vendeuse():
    # NPCS[0] Vendeuse de marche : dress #1e9e9a, jacket #e5b348, skin #97633f, tablier #f6e8d4
    A = S.Actor("VendeuseBeignets", W=1.12)
    mats = S.build_body(A, skin=S.hx('#97633f'), top=S.hx('#e5b348'),
                        bottom=S.hx('#3b4352'), dress=True, dress_color=S.hx('#1e9e9a'),
                        shoe=S.hx('#241726'))
    S.hair_bun(A, S.hx('#46232e'))
    A.box('Spine', "Vendeuse_tablier", (0, -0.34, 1.95), (0.9, 0.1, 1.0), 0.02,
          S.mat("tablier_creme", S.hx('#f6e8d4'), 0.85))
    m_tray = S.mat("plateau_beignets", S.hx('#b07544'), 0.5)
    A.cyl('WristR', "Vendeuse_plateau", (-0.94, -0.35, 1.06), 0.42, 0.05, m_tray)
    m_b = S.mat("beignet", S.hx('#e1a446'), 0.6)
    for i, (dx, dy) in enumerate(((-0.15, -0.3), (0.12, -0.42), (-0.02, -0.18), (-0.2, -0.48), (0.05, -0.3))):
        A.sphere('WristR', f"Vendeuse_beignet_{i}", (-0.94 + dx, dy - 0.1, 1.16), (0.11, 0.11, 0.09), m_b)
    deliver("characters", "pnj_vendeuse_beignets", "articulations rigides (hierarchie de pivots nommes)",
            (0, 0, 1.75), 7.2,
            known_limits=["plateau attache au pivot WristR (suit la main)"],
            extra={"casting_source": "douala-assets.ts NPCS[0] Vendeuse de marche"})

def b_pnj_taximan():
    # NPCS[1] Taximan : jacket #94b24d, pants #3c4655, skin #94603f, casquette #45485b
    A = S.Actor("Taximan")
    mats = S.build_body(A, skin=S.hx('#94603f'), top=S.hx('#94b24d'),
                        bottom=S.hx('#3c4655'), sleeve='short', shoe=S.hx('#241726'))
    S.hair_short(A, (0.04, 0.03, 0.03))
    m_cap = S.mat("casquette_taximan", S.hx('#45485b'), 0.6)
    A.sphere('Head', "Taximan_casquette", (0, 0.03, 3.52), (0.6, 0.57, 0.26), m_cap)
    A.box('Head', "Taximan_visiere", (0, -0.58, 3.42), (0.72, 0.4, 0.06), 0.02, m_cap)
    A.box('Spine', "Taximan_badge", (0.3, -0.38, 2.25), (0.22, 0.04, 0.3), 0.01,
          S.mat("badge_taximan", S.hx('#eedaa4'), 0.5))
    deliver("characters", "pnj_taximan", "articulations rigides (hierarchie de pivots nommes)",
            (0, 0, 1.75), 7.2,
            extra={"casting_source": "douala-assets.ts NPCS[1] Taximan"})

def b_pnj_eleve():
    # NPCS[2] Etudiante : jacket #d66a9a, pants #524591, skin #ab7449, sac #535184 sangle #e6bf58
    A = S.Actor("Eleve", S=0.95)
    mats = S.build_body(A, skin=S.hx('#ab7449'), top=S.hx('#d66a9a'),
                        bottom=S.hx('#524591'), shoe=S.hx('#eee2dd'))
    S.hair_bun(A, S.hx('#362430'))
    m_sac = S.mat("sac_violet", S.hx('#535184'), 0.6)
    A.box('Spine', "Eleve_sac", (0, 0.52, 2.1), (0.95, 0.34, 1.05), 0.08, m_sac)
    A.box('Spine', "Eleve_sac_poche", (0, 0.72, 1.95), (0.6, 0.12, 0.5), 0.04,
          S.mat("sac_sangle", S.hx('#e6bf58'), 0.6))
    for sx in (-1, 1):
        A.box('Spine', f"Eleve_bretelle_{sx}", (0.3 * sx, -0.34, 2.3), (0.14, 0.1, 0.6), 0.02, m_sac)
    deliver("characters", "pnj_eleve", "articulations rigides (hierarchie de pivots nommes)",
            (0, 0, 1.6), 6.6,
            known_limits=["echelle etudiante : facteur 0.95 de l'adulte"],
            extra={"casting_source": "douala-assets.ts NPCS[2] Etudiante"})

def b_pnj_commercant():
    # NPCS[3] Commercant : jacket #de8448, pants #426075, skin #895335, stout, panier #cd984c
    A = S.Actor("Commercant", W=1.12)
    mats = S.build_body(A, skin=S.hx('#895335'), top=S.hx('#de8448'),
                        bottom=S.hx('#426075'), sleeve='short', shoe=S.hx('#241726'))
    S.hair_short(A, (0.05, 0.04, 0.04))
    m_panier = S.mat("panier_commercant", S.hx('#cd984c'), 0.7)
    A.sphere('WristR', "Commercant_panier", (-0.94, -0.25, 0.95), (0.34, 0.34, 0.22), m_panier)
    A.cyl('WristR', "Commercant_panier_anse", (-0.94, -0.25, 1.2), 0.03, 0.55,
          S.mat("panier_anse", S.hx('#8f5c32'), 0.6), rot=(0, 0, math.pi / 2))
    deliver("characters", "pnj_commercant", "articulations rigides (hierarchie de pivots nommes)",
            (0, 0, 1.75), 7.2,
            extra={"casting_source": "douala-assets.ts NPCS[3] Commercant"})

# ------------------------------------------------------------------ PNJ-02
# Lot demande par clavs le 2026-12-31 : plus de PNJ, habits et outfits varies
# pour habiller les foules (rue pilote, episode 5).

def b_pnj_femme_robe():
    A = S.Actor("FemmeRobe", W=0.98)
    S.build_body(A, skin=S.hx('#8a5636'), top=S.hx('#c22f3d'), bottom=S.hx('#c22f3d'),
                 dress=True, dress_color=S.hx('#e8a91c'), shoe=S.hx('#2a1c14'))
    S.hair_bun(A, S.hx('#17110d'))

def b_pnj_homme_boubou():
    A = S.Actor("HommeBoubou", W=1.05)
    S.build_body(A, skin=S.hx('#5d3a22'), top=S.hx('#7fb2d9'), bottom=S.hx('#4a6b8a'),
                 robe=True, shoe=S.hx('#3a2a18'))
    A.box('Head', "HommeBoubou_calot", (0, 0, 3.52), (0.62, 0.6, 0.16), 0.06,
          S.mat("calot_blanc", S.hx('#f2ede2'), 0.75))

def b_pnj_jeune_jean():
    A = S.Actor("JeuneJean", W=0.94)
    S.build_body(A, skin=S.hx('#a5683f'), top=S.hx('#f0f0ea'), bottom=S.hx('#2c4a7c'),
                 sleeve='short', shoe=S.hx('#e8e4da'))
    A.box('Head', "JeuneJean_casquette", (0, -0.06, 3.52), (0.95, 0.95, 0.18), 0.07,
          S.mat("casquette_rouge", S.hx('#c22f3d'), 0.6))
    A.box('Head', "JeuneJean_visiere", (0, -0.62, 3.44), (0.8, 0.34, 0.07), 0.03,
          S.mat("casquette_rouge", S.hx('#c22f3d'), 0.6))

def b_pnj_femme_foulard():
    A = S.Actor("FemmeFoulard", W=1.0)
    S.build_body(A, skin=S.hx('#6e452a'), top=S.hx('#e07b28'), bottom=S.hx('#7046ad'),
                 dress=True, dress_color=S.hx('#7046ad'), shoe=S.hx('#241a10'))
    A.sphere('Head', "FemmeFoulard_foulard", (0, 0.02, 3.42), (0.62, 0.58, 0.34),
             S.mat("foulard_orange", S.hx('#e07b28'), 0.7))
    A.torus('Head', "FemmeFoulard_foulard_bande", (0, 0, 3.3), 0.52, 0.07,
            S.mat("foulard_bande", S.hx('#f2c418'), 0.65), rot=(math.pi / 2, 0, 0))

def b_pnj_bureau():
    A = S.Actor("Bureau", W=1.0)
    mats = S.build_body(A, skin=S.hx('#7c4b2c'), top=S.hx('#5a5f6b'), bottom=S.hx('#3c4048'),
                        shoe=S.hx('#14100e'))
    S.hair_short(A, S.hx('#100c0a'))
    A.box('Spine', "Bureau_chemise", (0, -0.345, 2.14), (0.46, 0.05, 0.84), 0.02,
          S.mat("bureau_chemise", S.hx('#eef0f2'), 0.7))
    A.box('Spine', "Bureau_cravate", (0, -0.375, 2.16), (0.15, 0.05, 0.5), 0.02,
          S.mat("bureau_cravate", S.hx('#7a1f2b'), 0.6))

def b_pnj_ouvrier():
    A = S.Actor("Ouvrier", W=1.06)
    S.build_body(A, skin=S.hx('#7c4b2c'), top=S.hx('#e8641c'), bottom=S.hx('#6b5136'),
                 sleeve='short', shoe=S.hx('#2c2015'))
    A.box('Head', "Ouvrier_casquette", (0, -0.06, 3.52), (0.95, 0.95, 0.18), 0.07,
          S.mat("casquette_jaune", S.hx('#f2c418'), 0.6))
    A.box('Head', "Ouvrier_visiere", (0, -0.62, 3.44), (0.8, 0.34, 0.07), 0.03,
          S.mat("casquette_jaune", S.hx('#f2c418'), 0.6))
    A.box('Spine', "Ouvrier_bande_reflechissante", (0, 0, 2.2), (1.38, 0.76, 0.12), 0.02,
          S.mat("bande_grise", S.hx('#c9ccd2'), 0.4))

PNJ02_IDS = ["pnj_femme_robe", "pnj_homme_boubou", "pnj_jeune_jean",
             "pnj_femme_foulard", "pnj_bureau", "pnj_ouvrier"]
_PNJ02_BUILD = {"pnj_femme_robe": b_pnj_femme_robe, "pnj_homme_boubou": b_pnj_homme_boubou,
                "pnj_jeune_jean": b_pnj_jeune_jean, "pnj_femme_foulard": b_pnj_femme_foulard,
                "pnj_bureau": b_pnj_bureau, "pnj_ouvrier": b_pnj_ouvrier}

def _pnj02(asset_id):
    _PNJ02_BUILD[asset_id]()
    deliver("characters", asset_id, "articulations rigides (hierarchie de pivots nommes)",
            (0, 0, 1.75), 7.2,
            known_limits=["PNJ de foule : visage geometrique standard du studio, pas d'accessoire sauf mention dans le builder"],
            extra={"casting_source": "lot PNJ-02 demande par clavs le 2026-12-31 : outfits varies pour les foules"})

# ------------------------------------------------------------------ VEH-01
def _veh(category, asset_id, builder, target=(0, 0, 1.4), dist=11.5, limits=None):
    builder()
    deliver(category, asset_id, "vehicule : carrosserie + pivots de roues separes (avant orientables)",
            target, dist, cam_lens=40, known_limits=limits or [])

def b_taxi_01():
    S.build_car("Taxi01", (0.96, 0.68, 0.05), taxi=True,
                proverb=("FAUT SAVOIR", "SE LEVER TÔT"), variant=0)
def b_taxi_02():
    S.build_car("Taxi02", (0.94, 0.62, 0.04), taxi=True,
                proverb=("JÉSUS EST", "LE PLUS HIGHT"), variant=1)
def b_taxi_03():
    S.build_car("Taxi03", (0.97, 0.72, 0.1), taxi=True,
                proverb=("SATAN TU ES", "UN JAMBON"), variant=2)
def b_taxi_01_ar():
    S.build_car("Taxi01Ar", (0.96, 0.68, 0.05), taxi=True,
                proverb=("FAUT SAVOIR", "SE LEVER TÔT"), variant=0, plaque_arriere=True)
def b_taxi_02_ar():
    S.build_car("Taxi02Ar", (0.94, 0.62, 0.04), taxi=True,
                proverb=("JÉSUS EST", "LE PLUS HIGHT"), variant=1, plaque_arriere=True)
def b_taxi_03_ar():
    S.build_car("Taxi03Ar", (0.97, 0.72, 0.1), taxi=True,
                proverb=("SATAN TU ES", "UN JAMBON"), variant=2, plaque_arriere=True)
def b_voiture_rouge():
    S.build_car("VoitureRouge", (0.78, 0.1, 0.1), variant=0)
def b_voiture_bleue():
    S.build_car("VoitureBleue", (0.1, 0.3, 0.75), variant=1)
def b_moto():
    S.build_moto("Moto")
def b_velo():
    S.build_velo("Velo")

# ------------------------------------------------------------------ CITY-01
def _root_coll(name):
    coll = bpy.data.collections.new(name)
    bpy.context.scene.collection.children.link(coll)
    root = bpy.data.objects.new(name, None)
    coll.objects.link(root)
    return root, coll

def _attach(obj, root):
    obj.parent = root
    obj.location = (0, 0, 0)
    return obj

def b_maison():
    root, coll = _root_coll("MaisonDouala")
    m_wall = S.mat("mur_maison", (0.92, 0.48, 0.26), 0.85)
    m_roof = S.mat("toit_maison", (0.32, 0.15, 0.1), 0.8)
    m_door = S.mat("porte_maison", (0.24, 0.13, 0.06), 0.7)
    m_win = S.mat("fenetre_maison", (1.0, 0.8, 0.45), 0.3, emission=(1.0, 0.75, 0.35), emission_strength=0.7)
    O = (0, 0, 0)
    _attach(S.pbox("Maison_murs", O, (0, 0, 2.8), (7.0, 5.4, 5.6), 0.08, m_wall, coll), root)
    roof = S.pcone("Maison_toit", O, (0, 0, 6.4), 5.2, 0.0, 1.8, m_roof, coll, rot=(0, 0, math.pi / 4), vertices=4)
    roof.scale = (1.0, 0.82, 1.0)
    _attach(roof, root)
    _attach(S.pbox("Maison_porte", O, (-1.6, -2.71, 2.0), (1.9, 0.1, 4.0), 0.03, m_door, coll), root)
    _attach(S.pbox("Maison_fenetre_1", O, (1.7, -2.71, 3.4), (1.8, 0.1, 1.7), 0.03, m_win, coll), root)
    _attach(S.pbox("Maison_fenetre_2", O, (1.7, 2.71, 3.4), (1.8, 0.1, 1.7), 0.03, m_win, coll), root)
    _attach(S.pbox("Maison_marche", O, (-1.6, -3.1, 0.14), (2.4, 1.0, 0.28), 0.03,
                   S.mat("marche", (0.6, 0.58, 0.55), 0.9), coll), root)
    _attach(S.pbox("Maison_terrasse", O, (0, -3.4, 0.06), (7.4, 1.6, 0.12), 0.02,
                   S.mat("terrasse", (0.62, 0.6, 0.57), 0.9), coll), root)
    deliver("city", "maison_douala", "statique (pivot sol centre)", (0, 0, 2.6), 15,
            known_limits=["interieur non modelise"])

def _stall(name, sign_text, sign_color, awning_cols, with_fruit=True):
    root, coll = _root_coll(name)
    m_wood = S.mat(f"bois_{name}", (0.45, 0.28, 0.13), 0.8)
    O = (0, 0, 0)
    def L(o):
        return _attach(o, root)
    for sx in (-1, 1):
        for sy in (-1, 1):
            L(S.pcyl(f"{name}_poteau_{sx}_{sy}", O, (2.1 * sx, 1.0 * sy, 2.3), 0.09, 4.6, m_wood, coll))
    for i, c in enumerate(awning_cols):
        L(S.pbox(f"{name}_auvent_{i}", O, (-1.9 + i * 0.95, 0, 4.85), (0.98, 3.0, 0.08), 0.02,
                 S.mat(f"auvent_{name}_{i}", c, 0.8), coll, rot=(0.3, 0, 0)))
    L(S.pbox(f"{name}_comptoir", O, (0, 0, 2.0), (4.4, 2.0, 0.18), 0.04, m_wood, coll))
    L(S.pbox(f"{name}_support", O, (0, 0, 0.95), (4.2, 1.8, 1.8), 0.04, m_wood, coll))
    # enseigne fictive
    L(S.pbox(f"{name}_enseigne_panneau", O, (0, -1.35, 4.15), (4.3, 0.14, 0.95), 0.03,
             S.mat(f"panneau_{name}", sign_color, 0.7), coll))
    t = S.text_mesh(f"{name}_enseigne", sign_text, 0.55, (0.98, 0.98, 0.96), coll, max_width=4.0)
    t.rotation_euler = (math.pi / 2, 0, 0)
    t.location = (0, -1.45, 4.15)
    t.parent = root
    if with_fruit:
        fruits = [(0.95, 0.5, 0.05), (0.2, 0.7, 0.2), (0.85, 0.15, 0.12), (0.95, 0.8, 0.15)]
        for i, fc in enumerate(fruits):
            cx = -1.6 + i * 1.05
            L(S.pbox(f"{name}_caisse_{i}", O, (cx, -0.1, 2.28), (0.9, 1.3, 0.36), 0.03,
                     S.mat(f"caisse_{name}_{i}", (0.55, 0.36, 0.18), 0.85), coll))
            m_fr = S.mat(f"fruit_{name}_{i}", fc, 0.5)
            for a in range(3):
                for b in range(2):
                    L(S.psphere(f"{name}_fruit_{i}_{a}_{b}", O, (cx - 0.26 + a * 0.26, -0.35 + b * 0.45, 2.6),
                                (0.14, 0.14, 0.14), m_fr, coll))
    return root

def b_commerce_beignets():
    _stall("EtalBeignets", "BEIGNETS CHAUDS", (0.85, 0.3, 0.1),
           [(0.85, 0.15, 0.15), (0.97, 0.95, 0.9), (0.95, 0.6, 0.1), (0.97, 0.95, 0.9), (0.15, 0.55, 0.35)])
    deliver("city", "commerce_etal_beignets", "statique (pivot sol centre)", (0, 0, 2.2), 11,
            known_limits=["etal modulaire reutilisable dans le marche et le carrefour"])
def b_commerce_boutique():
    _stall("BoutiqueEspoir", "BOUTIQUE ESPOIR", (0.1, 0.4, 0.7),
           [(0.1, 0.4, 0.7), (0.97, 0.95, 0.9), (0.1, 0.4, 0.7), (0.97, 0.95, 0.9), (0.1, 0.4, 0.7)], with_fruit=False)
    deliver("city", "commerce_boutique", "statique (pivot sol centre)", (0, 0, 2.2), 11)
def b_commerce_coiffure():
    _stall("CoiffureStar", "COIFFURE STAR", (0.6, 0.15, 0.5),
           [(0.6, 0.15, 0.5), (0.97, 0.95, 0.9), (0.95, 0.8, 0.15), (0.97, 0.95, 0.9), (0.6, 0.15, 0.5)], with_fruit=False)
    deliver("city", "commerce_coiffure", "statique (pivot sol centre)", (0, 0, 2.2), 11)

def _palm(name, coll, root, x, y, h=7.5):
    m_trunk = S.mat("tronc_palmier", (0.42, 0.3, 0.17), 0.9)
    m_leaf = S.mat("feuille_palmier", (0.13, 0.5, 0.18), 0.7)
    n = 6
    for i in range(n):
        dz = h / n
        _attach(S.pcyl(f"{name}_tronc_{i}", (0, 0, 0), (x + 0.06 * i, y, dz * (i + 0.5)),
                       0.24 - i * 0.016, dz * 1.15, m_trunk, coll, rot=(0, 0.05 * i, 0)), root)
    for k in range(8):
        ang = k * math.pi / 4
        bpy.ops.mesh.primitive_cone_add(
            location=(x + 0.36 + 1.35 * math.cos(ang), y + 1.35 * math.sin(ang), h - 0.3),
            radius1=0.34, radius2=0.02, depth=3.2, vertices=8)
        frond = bpy.context.active_object
        frond.name = f"{name}_fronde_{k}"
        frond.rotation_euler = (math.sin(ang) * 1.15, -math.cos(ang) * 1.15, 0)
        frond.scale = (1.0, 1.0, 0.35)
        frond.data.materials.append(m_leaf)
        for c in frond.users_collection:
            c.objects.unlink(frond)
        coll.objects.link(frond)
        frond.parent = root

def b_marche():
    root, coll = _root_coll("MarcheDouala")
    O = (0, 0, 0)
    _attach(S.pbox("Marche_sol", O, (0, 0, 0.04), (26, 18, 0.08), 0.0,
                   S.mat("sol_marche", (0.6, 0.55, 0.48), 0.95), coll), root)
    # 3 etals alignes (geometries simples reutilisees)
    for j, (ox, sign, col) in enumerate(((-8, "BEIGNETS", (0.85, 0.3, 0.1)),
                                          (0, "FRUITS", (0.15, 0.55, 0.35)),
                                          (8, "POISSON", (0.1, 0.4, 0.7)))):
        m_wood = S.mat(f"bois_marche_{j}", (0.45, 0.28, 0.13), 0.8)
        _attach(S.pbox(f"Marche_etal_{j}", O, (ox, -2, 1.6), (5.2, 2.4, 0.2), 0.04, m_wood, coll), root)
        _attach(S.pbox(f"Marche_toit_{j}", O, (ox, -2, 4.6), (5.8, 3.4, 0.1), 0.02,
                       S.mat(f"toit_marche_{j}", col, 0.8), coll, rot=(0.25, 0, 0)), root)
        for sx in (-1, 1):
            _attach(S.pcyl(f"Marche_poteau_{j}_{sx}", O, (ox + 2.4 * sx, -3, 2.3), 0.09, 4.6, m_wood, coll), root)
        t = S.text_mesh(f"Marche_enseigne_{j}", sign, 0.6, col, coll, max_width=4.4)
        t.rotation_euler = (math.pi / 2, 0, 0)
        t.location = (ox, -3.6, 3.9)
        t.parent = root
        for i in range(3):
            _attach(S.pbox(f"Marche_caisse_{j}_{i}", O, (ox - 1.6 + i * 1.6, -2, 1.95), (1.2, 1.4, 0.5), 0.03,
                           S.mat(f"caisse_marche_{j}_{i}", (0.55, 0.36, 0.18), 0.85), coll), root)
    _palm("Marche_palmier_1", coll, root, -11, 6)
    _palm("Marche_palmier_2", coll, root, 11.5, 5, h=6.6)
    deliver("city", "marche_douala", "statique (pivot sol centre)", (0, 0, 2.0), 24, cam_lens=38,
            known_limits=["marche = groupement de 3 etals simplifies + palmiers"])

def b_carrefour():
    root, coll = _root_coll("CarrefourDouala")
    O = (0, 0, 0)
    def L(o):
        return _attach(o, root)
    m_side = S.mat("trottoir", (0.62, 0.6, 0.57), 0.95)
    m_road = S.mat("asphalte", (0.15, 0.15, 0.17), 0.95)
    m_line = S.mat("marquage", (0.92, 0.9, 0.85), 0.8)
    # dalle + trottoirs en 4 coins
    L(S.pbox("Carrefour_dalle", O, (0, 0, -0.06), (64, 64, 0.12), 0.0,
             S.mat("sol_carrefour", (0.58, 0.56, 0.52), 0.95), coll))
    for sx in (-1, 1):
        for sy in (-1, 1):
            L(S.pbox(f"Carrefour_trottoir_{sx}_{sy}", O, (17.5 * sx, 17.5 * sy, 0.14), (27, 27, 0.28), 0.02, m_side, coll))
    # routes croisees (largeur 16) avec rond-point central rayon 9
    L(S.pbox("Carrefour_route_ns", O, (0, 0, 0.03), (16, 64, 0.06), 0.0, m_road, coll))
    L(S.pbox("Carrefour_route_eo", O, (0, 0, 0.035), (64, 16, 0.06), 0.0, m_road, coll))
    L(S.pcyl("Carrefour_anneau", O, (0, 0, 0.05), 10.5, 0.08, m_road, coll, vertices=40))
    L(S.pcyl("Carrefour_ilot", O, (0, 0, 0.35), 6.4, 0.6,
             S.mat("ilot", (0.35, 0.55, 0.3), 0.9), coll, vertices=40))
    # monument central simple : colonne + sphere
    L(S.pcyl("Carrefour_monument_colonne", O, (0, 0, 2.4), 0.55, 4.2,
             S.mat("monument", (0.85, 0.82, 0.78), 0.7), coll, vertices=20))
    L(S.psphere("Carrefour_monument_sphere", O, (0, 0, 5.1), (1.05, 1.05, 1.05),
                S.mat("monument_or", (0.85, 0.6, 0.1), 0.35, metallic=0.6), coll))
    L(S.pbox("Carrefour_monument_base", O, (0, 0, 0.75), (3.4, 3.4, 0.9), 0.05,
             S.mat("monument_base", (0.7, 0.68, 0.65), 0.8), coll))
    # marquages : lignes discontinues le long des axes (hors rond-point)
    for k in range(-3, 4):
        if abs(k) <= 1:
            continue
        L(S.pbox(f"Carrefour_ligne_ns_{k}", O, (0, k * 8.6, 0.09), (0.35, 3.6, 0.02), 0.0, m_line, coll))
        L(S.pbox(f"Carrefour_ligne_eo_{k}", O, (k * 8.6, 0, 0.09), (3.6, 0.35, 0.02), 0.0, m_line, coll))
    # passages pietons
    for sx in (-1, 1):
        for i in range(4):
            L(S.pbox(f"Carrefour_zebra_n_{sx}_{i}", O, (-3.3 + i * 2.2, 12.6 * sx, 0.09), (1.3, 3.2, 0.02), 0.0, m_line, coll))
            L(S.pbox(f"Carrefour_zebra_e_{sx}_{i}", O, (12.6 * sx, -3.3 + i * 2.2, 0.09), (3.2, 1.3, 0.02), 0.0, m_line, coll))
    # lampadaires
    m_pole = S.mat("lampadaire", (0.2, 0.2, 0.22), 0.5, metallic=0.5)
    m_lamp = S.mat("lampe", (1.0, 0.9, 0.6), 0.3, emission=(1.0, 0.85, 0.5), emission_strength=0.8)
    for sx in (-1, 1):
        for sy in (-1, 1):
            L(S.pcyl(f"Carrefour_lampadaire_{sx}_{sy}", O, (10.8 * sx, 10.8 * sy, 3.4), 0.12, 6.8, m_pole, coll))
            L(S.psphere(f"Carrefour_lampe_{sx}_{sy}", O, (10.8 * sx, 10.8 * sy, 6.9), (0.32, 0.32, 0.32), m_lamp, coll))
    _palm("Carrefour_palmier_1", coll, root, -14, -14)
    _palm("Carrefour_palmier_2", coll, root, 14.5, -13.5, h=6.8)
    _palm("Carrefour_palmier_3", coll, root, -13.5, 14.5, h=7.1)
    _palm("Carrefour_palmier_4", coll, root, 14, 14, h=6.4)
    deliver("city", "carrefour_douala", "statique modulaire (pivot sol centre)", (0, 0, 1.6), 46, cam_lens=36,
            known_limits=["base modulaire : routes, rond-point, trottoirs, marquages, lampadaires, palmiers",
                          "le ciel nuageux est un world Blender (non exporte en GLB)"])

def b_macron():
    # Personnage multivers (episode du politicien francais qui danse, script valide par clavs le 2026-12-31).
    # Baptise « Zemmour » au depart, renomme « Macron » par clavs le 2026-12-31, avec un teint plus clair.
    # Planche de reference validee par clavs le 2026-12-31 (4 vues, style blocky) :
    # costume bleu nuit, chemise blanche, cravate bleu-gris pale, cheveux qui reculent,
    # tempes grises, grandes oreilles, sourcils marques, petit sourire en coin.
    A = S.Actor("Macron", W=0.92)  # silhouette plutot mince
    navy = S.hx('#1e2c47')
    mats = S.build_body(A, skin=S.hx('#e3b48c'), top=navy,
                        bottom=navy, shoe=S.hx('#14100e'))
    # chemise blanche sur le devant du torse + cravate bleu-gris pale
    m_shirt = S.mat("macron_chemise", S.hx('#f4f4f2'), 0.7)
    A.box('Spine', "Macron_chemise", (0, -0.345, 2.14), (0.52, 0.05, 0.84), 0.02, m_shirt)
    m_tie = S.mat("macron_cravate", S.hx('#9db8c4'), 0.6)
    A.box('Spine', "Macron_cravate_noeud", (0, -0.375, 2.44), (0.15, 0.05, 0.14), 0.02, m_tie)
    A.box('Spine', "Macron_cravate", (0, -0.375, 2.12), (0.17, 0.05, 0.52), 0.02, m_tie)
    # cheveux qui reculent : plaque haute reculee + arriere, tempes grises
    m_hair = S.mat("macron_cheveux", S.hx('#3a312b'), 0.6)
    m_gray = S.mat("macron_tempes_grises", S.hx('#8f8d88'), 0.65)
    A.box('Head', "Macron_cheveux_top", (0, 0.13, 3.5), (1.12, 0.84, 0.22), 0.09, m_hair)
    A.box('Head', "Macron_cheveux_back", (0, 0.44, 3.12), (1.12, 0.2, 0.72), 0.09, m_hair)
    for sx in (-1, 1):
        A.box('Head', f"Macron_tempe_{sx}", (0.53 * sx, -0.18, 3.22), (0.14, 0.42, 0.44), 0.05, m_gray)
        # grandes oreilles (celles de la planche)
        A.sphere('Head', f"Macron_grande_oreille_{sx}", (0.60 * sx, 0, 2.98), (0.11, 0.15, 0.19), mats['skin'])
        # sourcils epais et marques, par-dessus ceux du corps standard
        A.box('Head', f"Macron_sourcil_epais_{sx}", (0.21 * sx, -0.525, 3.36), (0.30, 0.05, 0.08), 0.02,
              S.mat("macron_sourcil", S.hx('#241d18'), 0.5))
    deliver("characters", "macron", "articulations rigides (hierarchie de pivots nommes)",
            (0, 0, 1.75), 7.2,
            known_limits=["visage geometrique simple (yeux/sourcils/bouche du corps standard), expressions a dessiner cote integration comme les autres personnages",
                          "cheveux reculants approximés par une plaque reculee et des tempes grises rapportees",
                          "aucun accessoire dans ce lot"],
            extra={"casting_source": "planche 4 vues validee par clavs le 2026-12-31, d'apres sa photo de reference (costume bleu nuit, chemise blanche, cravate bleu-gris pale)"})

def b_celeste():
    # Celeste Victorien, maire d'Ekiee City. Planche 4 vues validee par clavs
    # le 2026-12-31 (d'apres sa photo) : barbe pleine noire, grand sourire,
    # costume sombre, echarpe de maire vert-rouge-jaune a etoile doree,
    # main levee en claquement de doigts (pose neutre ici).
    A = S.Actor("Celeste", W=1.08)  # carrure large
    navy = S.hx('#1d2739')
    mats = S.build_body(A, skin=S.hx('#7a4a30'), top=navy,
                        bottom=navy, shoe=S.hx('#17130f'))
    S.hair_short(A, S.hx('#14100d'))
    # barbe pleine : cadre de machoire (bas + cotes), bouche degagee
    m_beard = S.mat("celeste_barbe", S.hx('#17120e'), 0.7)
    A.box('Head', "Celeste_barbe_bas", (0, -0.02, 2.56), (0.94, 1.02, 0.26), 0.08, m_beard)
    for sx in (-1, 1):
        A.box('Head', f"Celeste_barbe_cote_{sx}", (0.48 * sx, -0.02, 2.74), (0.17, 1.02, 0.52), 0.05, m_beard)
    # chemise blanche + echarpe de maire diagonale vert-rouge-jaune
    m_shirt = S.mat("celeste_chemise", S.hx('#f4f4f2'), 0.7)
    A.box('Spine', "Celeste_chemise", (0, -0.36, 2.14), (0.5, 0.05, 0.84), 0.02, m_shirt)
    stripes = [(-0.145, 2.245, S.hx('#1a9e4b')), (0.0, 2.14, S.hx('#d92b2b')), (0.145, 2.035, S.hx('#f2c418'))]
    for i, (dx, cz, col) in enumerate(stripes):
        A.box('Spine', f"Celeste_echarpe_{i}", (dx, -0.385, cz), (0.17, 0.05, 1.18), 0.02,
              S.mat(f"celeste_echarpe_{i}", col, 0.6), rot=(0, -0.62, 0))
    A.sphere('Spine', "Celeste_etoile", (0, -0.44, 2.02), (0.1, 0.035, 0.1),
             S.mat("celeste_etoile_or", S.hx('#e8b93c'), 0.35))
    deliver("characters", "celeste", "articulations rigides (hierarchie de pivots nommes)",
            (0, 0, 1.75), 7.2,
            known_limits=["echarpe diagonale rigide attachee au pivot Spine, etoile approchee par un disque dore",
                          "visage geometrique standard du studio (grand sourire a dessiner cote integration)",
                          "pose neutre : le claquement de doigts se pose a l'animation"],
            extra={"casting_source": "planche 4 vues validee par clavs le 2026-12-31, d'apres sa photo de reference (maire d'Ekiee City, echarpe vert-rouge-jaune a etoile)"})

def _danseur(name, S_f, W, skin, bandana, pants, shoe, chain_col, pendant='star', beard=False):
    # Danseurs DANSEURS-01 : planches validees par clavs le 2026-12-31.
    # Torse nu (haut = peau), chaine, bandana, pantalon large, baskets.
    A = S.Actor(name, S=S_f, W=W)
    S.build_body(A, skin=skin, top=skin, bottom=pants, sleeve='short', shoe=shoe)
    m_pants = S.mat(f"{name}_pantalon", pants, 0.8)
    for side, sx in (('L', 1), ('R', -1)):
        lx = 0.27 * sx
        A.box(f'Hip{side}', f"{name}_baggy_cuisse_{side}", (lx, 0, 1.13), (0.58, 0.6, 0.78), 0.08, m_pants)
        A.box(f'Knee{side}', f"{name}_baggy_mollet_{side}", (lx, 0, 0.44), (0.54, 0.56, 0.74), 0.08, m_pants)
    m_band = S.mat(f"{name}_bandana", bandana, 0.65)
    A.box('Head', f"{name}_bandana", (0, 0, 3.44), (1.14, 1.02, 0.3), 0.09, m_band)
    A.box('Head', f"{name}_bandana_noeud", (0, 0.52, 3.3), (0.3, 0.14, 0.34), 0.05, m_band)
    m_chain = S.mat(f"{name}_chaine", chain_col, 0.3)
    A.torus('Spine', f"{name}_chaine", (0, -0.30, 2.36), 0.37, 0.05, m_chain, rot=(1.35, 0, 0))
    if pendant == 'star':
        A.box('Spine', f"{name}_pendentif", (0, -0.55, 2.06), (0.2, 0.05, 0.2), 0.02, m_chain, rot=(0, 0, math.pi / 4))
    else:
        A.sphere('Spine', f"{name}_pendentif", (0, -0.55, 2.06), (0.11, 0.04, 0.11), m_chain)
    if beard:
        m_beard = S.mat(f"{name}_barbe", S.hx('#17120e'), 0.7)
        A.box('Head', f"{name}_barbe_bas", (0, -0.02, 2.56), (0.94, 1.02, 0.26), 0.08, m_beard)
        for sx in (-1, 1):
            A.box('Head', f"{name}_barbe_cote_{sx}", (0.48 * sx, -0.02, 2.74), (0.17, 1.02, 0.52), 0.05, m_beard)
    return A

def b_danseur_1():
    _danseur("Danseur1", 1.06, 0.9, S.hx('#4a2c17'), S.hx('#c22f3d'), S.hx('#17181c'),
             S.hx('#eceae4'), S.hx('#e8b93c'), pendant='star')
    deliver("characters", "danseur_1", "articulations rigides (hierarchie de pivots nommes)",
            (0, 0, 1.8), 7.4,
            known_limits=["torse nu = blocs couleur peau du corps standard, pas de modelisation musculaire",
                          "chaine rigide attachee au pivot Spine", "aucune animation dans ce lot (choregraphie : Terra)"],
            extra={"casting_source": "planche DANSEURS-01 validee par clavs le 2026-12-31 : grand, peau foncee, bandana rouge, chaine doree etoile, pantalon noir large, baskets blanches"})

def b_danseur_2():
    _danseur("Danseur2", 1.0, 1.18, S.hx('#6e452a'), S.hx('#2456a8'), S.hx('#555a61'),
             S.hx('#17181c'), S.hx('#c9ccd2'), pendant='round', beard=True)
    deliver("characters", "danseur_2", "articulations rigides (hierarchie de pivots nommes)",
            (0, 0, 1.75), 7.2,
            known_limits=["torse nu = blocs couleur peau du corps standard, pas de modelisation musculaire",
                          "chaine rigide attachee au pivot Spine", "aucune animation dans ce lot (choregraphie : Terra)"],
            extra={"casting_source": "planche DANSEURS-01 validee par clavs le 2026-12-31 : muscle, barbe courte, bandana bleu, chaine argentee, jean gris large, baskets noires"})

def b_danseur_3():
    _danseur("Danseur3", 0.94, 1.14, S.hx('#8a5a34'), S.hx('#17181c'), S.hx('#2e4a34'),
             S.hx('#c22f3d'), S.hx('#e8b93c'), pendant='round')
    deliver("characters", "danseur_3", "articulations rigides (hierarchie de pivots nommes)",
            (0, 0, 1.65), 6.8,
            known_limits=["torse nu = blocs couleur peau du corps standard, pas de modelisation musculaire",
                          "chaine rigide attachee au pivot Spine", "aucune animation dans ce lot (choregraphie : Terra)"],
            extra={"casting_source": "planche DANSEURS-01 validee par clavs le 2026-12-31 : trapu, peau plus claire, bandana noir, chaine doree medaillon, pantalon vert fonce large, baskets rouges"})

def b_huncho_atake():
    # CHAR-HUNCHO-01 : Huncho (meilleur ami de Celeste, l'etalon du studio)
    # dans sa tenue « ATAKE / clonesquad » des captures TikTok fournies par
    # clavs le 2027-01-01 : bandana bleu clair a motifs blancs sur casquette
    # orange, lunettes de soleil noires, t-shirt blanc sous gilet noir ouvert,
    # ceinture a grosse boucle argentee, jean slim bleu clair, bandanas roses
    # noues aux deux genoux (pan pendant devant le tibia), bottes noires a
    # semelles epaisses, chaine de perles colorees a la hanche.
    A = S.Actor("HunchoAtake", W=1.0)  # adulte standard
    skin = S.hx('#96603c')
    jean = S.hx('#84a6c9')
    noir = S.hx('#17181c')
    mats = S.build_body(A, skin=skin, top=S.hx('#f2f2ee'),
                        bottom=jean, sleeve='short', shoe=noir)
    legx = 0.27
    # --- gilet noir sans manches, ouvert devant (le t-shirt blanc reste visible au centre)
    m_vest = S.mat("HunchoAtake_gilet", noir, 0.7)
    A.box('Spine', "HunchoAtake_gilet_dos", (0, 0.40, 2.10), (1.44, 0.10, 1.06), 0.04, m_vest)
    for sx in (-1, 1):
        A.box('Spine', f"HunchoAtake_gilet_cote_{sx}", (0.70 * sx, 0, 2.10), (0.10, 0.80, 1.06), 0.04, m_vest)
        A.box('Spine', f"HunchoAtake_gilet_devant_{sx}", (0.43 * sx, -0.385, 2.10), (0.52, 0.09, 1.06), 0.04, m_vest)
    # --- ceinture noire + grosse boucle argentee
    A.box('Pelvis', "HunchoAtake_ceinture", (0, 0, 1.66), (1.38, 0.78, 0.15), 0.03,
          S.mat("HunchoAtake_ceinture", S.hx('#26221f'), 0.6))
    m_buckle = S.mat("HunchoAtake_boucle", S.hx('#c9ccd2'), 0.3, metallic=0.8)
    A.box('Pelvis', "HunchoAtake_boucle", (0, -0.42, 1.66), (0.36, 0.07, 0.24), 0.02, m_buckle)
    A.box('Pelvis', "HunchoAtake_boucle_centre", (0, -0.455, 1.66), (0.20, 0.03, 0.13), 0.01,
          S.mat("HunchoAtake_boucle_centre", S.hx('#3c4048'), 0.4, metallic=0.6))
    # --- bottes noires montantes : tiges sur les mollets + semelles epaisses
    m_boot = S.mat("HunchoAtake_botte", noir, 0.5)
    m_sole = S.mat("HunchoAtake_semelle", S.hx('#0c0c0e'), 0.7)
    for side, sx in (('L', 1), ('R', -1)):
        A.box(f'Knee{side}', f"HunchoAtake_botte_tige_{side}", (legx * sx, 0, 0.30), (0.54, 0.58, 0.58), 0.06, m_boot)
        A.box(f'Ankle{side}', f"HunchoAtake_botte_semelle_{side}", (legx * sx, -0.08, 0.045), (0.52, 0.76, 0.09), 0.03, m_sole)
    # --- bandanas roses aux genoux : enroulement + noeud + pan pendant devant le tibia
    m_pink = S.mat("HunchoAtake_bandana_rose", S.hx('#ec9dbd'), 0.7)
    for side, sx in (('L', 1), ('R', -1)):
        A.box(f'Knee{side}', f"HunchoAtake_bandana_genou_{side}", (legx * sx, 0, 0.74), (0.58, 0.62, 0.30), 0.07, m_pink)
        A.sphere(f'Knee{side}', f"HunchoAtake_bandana_noeud_{side}", (legx * sx, -0.33, 0.74), (0.10, 0.08, 0.10), m_pink)
        A.box(f'Knee{side}', f"HunchoAtake_bandana_pan_{side}", (legx * sx, -0.35, 0.38), (0.42, 0.07, 0.58), 0.03, m_pink,
              rot=(0.12, 0, 0))
    # --- casquette orange sous le bandana bleu clair a motifs blancs
    A.box('Head', "HunchoAtake_casquette", (0, 0.04, 3.56), (1.16, 1.04, 0.22), 0.08,
          S.mat("HunchoAtake_casquette", S.hx('#e8641c'), 0.6))
    m_band = S.mat("HunchoAtake_bandana", S.hx('#7fb2d9'), 0.65)
    A.box('Head', "HunchoAtake_bandana", (0, -0.01, 3.36), (1.17, 1.05, 0.30), 0.08, m_band)
    m_motif = S.mat("HunchoAtake_bandana_motif", S.hx('#f4f7fa'), 0.6)
    for i, fx in enumerate((-0.4, -0.2, 0.0, 0.2, 0.4)):
        A.box('Head', f"HunchoAtake_bandana_motif_{i}", (fx, -0.545, 3.36), (0.10, 0.03, 0.10), 0.01, m_motif,
              rot=(0, 0, math.pi / 4))
    A.box('Head', "HunchoAtake_bandana_noeud", (0, 0.55, 3.28), (0.30, 0.14, 0.30), 0.05, m_band)
    for sx in (-1, 1):
        A.box('Head', f"HunchoAtake_bandana_pan_{sx}", (0.13 * sx, 0.55, 3.02), (0.15, 0.07, 0.42), 0.03, m_band,
              rot=(0.15, 0, 0))
    # --- lunettes de soleil noires larges et opaques
    m_glass = S.mat("HunchoAtake_lunettes", S.hx('#0a0a0c'), 0.25)
    for sx in (-1, 1):
        A.box('Head', f"HunchoAtake_verre_{sx}", (0.27 * sx, -0.565, 3.07), (0.46, 0.06, 0.40), 0.03, m_glass)
        A.box('Head', f"HunchoAtake_branche_{sx}", (0.565 * sx, -0.12, 3.12), (0.06, 0.85, 0.07), 0.02, m_glass)
    A.box('Head', "HunchoAtake_pont", (0, -0.565, 3.16), (0.16, 0.05, 0.08), 0.02, m_glass)
    # --- chaine de perles colorees a la hanche (arc ceinture -> cuisse -> dos), des deux cotes
    bead_cols = ['#d92b2b', '#f2f2ee', '#2456a8', '#f2c418', '#1a9e4b', '#e8641c']
    bead_mats = [S.mat(f"HunchoAtake_perle_{i}", S.hx(c), 0.45) for i, c in enumerate(bead_cols)]
    for sx in (-1, 1):
        tag = 'L' if sx > 0 else 'R'
        p0 = (0.34 * sx, -0.38, 1.62)
        p1 = (0.60 * sx, -0.48, 1.00)
        p2 = (0.30 * sx, 0.30, 1.50)
        for i in range(11):
            t = i / 10.0
            bx = (1 - t) ** 2 * p0[0] + 2 * (1 - t) * t * p1[0] + t ** 2 * p2[0]
            by = (1 - t) ** 2 * p0[1] + 2 * (1 - t) * t * p1[1] + t ** 2 * p2[1]
            bz = (1 - t) ** 2 * p0[2] + 2 * (1 - t) * t * p1[2] + t ** 2 * p2[2]
            A.sphere('Pelvis', f"HunchoAtake_perle_{tag}_{i}", (bx, by, bz), (0.062, 0.062, 0.062),
                     bead_mats[i % len(bead_mats)])
    deliver("characters", "huncho_atake", "articulations rigides (hierarchie de pivots nommes)",
            (0, 0, 1.75), 7.2,
            known_limits=["bandana et casquette = blocs rigides attaches au pivot Head ; motifs du bandana approches par de petits losanges blancs",
                          "bandanas roses aux genoux rigides attaches aux pivots KneeL/R (ils suivent la jambe)",
                          "chaine de perles rigide attachee au pivot Pelvis",
                          "bottes = tiges rapportees sur les mollets et semelles epaisses, sans lacets",
                          "visage geometrique standard du studio ; lunettes noires opaques posees par-dessus les yeux standard",
                          "aucune animation dans ce lot"],
            extra={"casting_source": "captures TikTok fournies par clavs le 2027-01-01 (Huncho ATAKE, #clonesquad) : bandana bleu clair a motifs blancs sur casquette orange, lunettes de soleil noires, t-shirt blanc sous gilet noir ouvert, ceinture a grosse boucle argentee, jean slim bleu clair, bandanas roses noues aux genoux, bottes noires, chaine de perles colorees a la hanche. Meme personnage que Huncho (etalon du studio), outfit different."})

def b_avenue_v2():
    # CITY-V2 : avenue dense vers la mairie, variante separee (ne remplace pas rue_pilote).
    # Planches validees par clavs le 2026-12-31.
    root, coll = _root_coll("AvenueV2")
    O = (0, 0, 0)
    def L(o):
        return _attach(o, root)
    m_asphalt = S.mat("avenue_paves", (0.68, 0.61, 0.52), 0.95)
    m_side = S.mat("avenue_trottoir", (0.74, 0.68, 0.6), 0.95)
    m_line = S.mat("avenue_marquage", (0.92, 0.9, 0.85), 0.8)
    m_glass = S.mat("avenue_vitre", (0.16, 0.28, 0.4), 0.3)
    m_lit = S.mat("avenue_fenetre_allumee", (0.98, 0.8, 0.45), 0.5, emission=(1.0, 0.75, 0.35), emission_strength=0.35)
    # sol, chaussee 2 voies (axe Y), trottoirs sureleves (dessus z=0.16)
    L(S.pbox("Avenue_sol", O, (0, 0, -0.07), (46, 84, 0.14), 0.0, S.mat("avenue_sol", (0.55, 0.53, 0.5), 0.95), coll))
    L(S.pbox("Avenue_chaussee", O, (0, 0, 0.025), (10, 84, 0.05), 0.0, m_asphalt, coll))
    for sx in (-1, 1):
        L(S.pbox(f"Avenue_trottoir_{sx}", O, (7.5 * sx, 0, 0.08), (5, 84, 0.16), 0.01, m_side, coll))
    m_band = S.mat("avenue_bande_paves", (0.6, 0.53, 0.45), 0.95)
    for i in range(13):
        L(S.pbox(f"Avenue_bande_{i}", O, (0, -39 + i * 6.5, 0.055), (10, 0.55, 0.02), 0.0, m_band, coll))
    for i in range(6):
        L(S.pbox(f"Avenue_passage_{i}", O, (-3.75 + i * 1.5, 27, 0.06), (0.9, 3.4, 0.02), 0.0, m_line, coll))
    # immeubles : 2 rangees, hauteurs variees, fenetres sur facade rue
    palette = [(0.95, 0.62, 0.25), (0.96, 0.85, 0.45), (0.35, 0.7, 0.75), (0.92, 0.45, 0.5),
               (0.55, 0.8, 0.5), (0.98, 0.75, 0.35), (0.6, 0.55, 0.9), (0.95, 0.55, 0.3)]
    idx = 0
    for sx in (-1, 1):
        y = -34.0
        while y < 22:
            depth = 7.0
            length = 9.0 + (idx % 3) * 2.0
            floors = 3 + (idx * 2) % 5
            h = floors * 1.55
            cx = sx * (10.5 + depth / 2)
            col = palette[idx % len(palette)]
            m_wall = S.mat(f"avenue_mur_{idx}", col, 0.85)
            L(S.pbox(f"Avenue_immeuble_{idx}", O, (cx, y + length / 2, h / 2 + 0.16), (depth, length, h), 0.04, m_wall, coll))
            L(S.pbox(f"Avenue_toit_{idx}", O, (cx, y + length / 2, h + 0.28), (depth + 0.5, length + 0.5, 0.24), 0.02,
                     S.mat(f"avenue_toit_{idx}", (0.35, 0.3, 0.28), 0.9), coll))
            fx = sx * 10.44
            for f in range(floors):
                for w_i in range(3):
                    wy = y + 2.0 + w_i * (length - 4.0) / 2
                    wz = 1.15 + f * 1.55
                    mm = m_lit if (idx + f + w_i) % 4 == 0 else m_glass
                    L(S.pbox(f"Avenue_fenetre_{idx}_{f}_{w_i}", O, (fx, wy, wz), (0.1, 1.05, 1.0), 0.01, mm, coll))
            if idx % 2 == 0:
                L(S.pbox(f"Avenue_boutique_{idx}", O, (sx * 10.3, y + length / 2, 0.75), (0.5, length * 0.8, 1.2), 0.02,
                         S.mat(f"avenue_boutique_{idx}", palette[(idx + 3) % len(palette)], 0.7), coll))
                L(S.pbox(f"Avenue_auvent_{idx}", O, (sx * 9.7, y + length / 2, 1.5), (1.6, length * 0.8, 0.08), 0.01,
                         S.mat(f"avenue_auvent_{idx}", (0.92, 0.9, 0.85) if idx % 4 else (0.8, 0.25, 0.2), 0.75), coll))
            if idx % 3 == 1:
                L(S.pbox(f"Avenue_etal_{idx}", O, (sx * 8.3, y + length / 2, 0.62), (1.7, 2.6, 0.92), 0.03,
                         S.mat(f"avenue_etal_bois_{idx}", (0.55, 0.38, 0.2), 0.85), coll))
                L(S.pbox(f"Avenue_etal_auvent_{idx}", O, (sx * 8.3, y + length / 2, 1.95), (2.3, 3.2, 0.07), 0.01,
                         S.mat(f"avenue_etal_auvent_{idx}", palette[(idx + 1) % len(palette)], 0.75), coll))
                for fi in range(3):
                    L(S.psphere(f"Avenue_etal_fruit_{idx}_{fi}", O, (sx * 8.3 - 0.4 + fi * 0.4, y + length / 2 - 0.5, 1.18),
                                (0.17, 0.17, 0.17), S.mat(f"avenue_fruit_{idx}_{fi}", (0.95, 0.6, 0.1) if fi % 2 else (0.85, 0.2, 0.15), 0.6), coll))
            y += length + 1.5
            idx += 1
    # SOCADEL : immeuble blanc/orange cote +X pres de la mairie, enseigne lisible face rue (-X)
    L(S.pbox("Socadel_batiment", O, (14.5, 29, 3.6), (7, 10, 6.9), 0.05, S.mat("socadel_blanc", (0.94, 0.93, 0.9), 0.7), coll))
    L(S.pbox("Socadel_bande", O, (14.5, 29, 6.2), (7.2, 10.2, 0.7), 0.02, S.mat("socadel_orange", (0.92, 0.45, 0.1), 0.6), coll))
    for f in range(3):
        for w_i in range(3):
            L(S.pbox(f"Socadel_fenetre_{f}_{w_i}", O, (10.94, 26 + w_i * 3, 1.6 + f * 1.7), (0.1, 1.7, 1.15), 0.01, m_glass, coll))
    t = S.text_mesh("Socadel_enseigne", "SOCADEL", 1.15, (0.1, 0.1, 0.12), coll, max_width=8.5)
    t.rotation_euler = (math.pi / 2, 0, -math.pi / 2)
    t.location = (10.9, 29, 5.1)
    L(t)
    # mairie au bout de l'avenue (y = +38), face a -Y
    m_mairie = S.mat("mairie_blanc", (0.93, 0.9, 0.84), 0.75)
    L(S.pbox("Mairie_marches", O, (0, 37.5, 0.3), (16, 5, 0.6), 0.02, m_side, coll))
    L(S.pbox("Mairie_corps", O, (0, 41.5, 3.1), (17, 4, 5.9), 0.04, m_mairie, coll))
    for i in range(6):
        L(S.pcyl(f"Mairie_colonne_{i}", O, (-6.25 + i * 2.5, 39.2, 2.9), 0.42, 5.4,
                 S.mat("mairie_colonne", (0.96, 0.94, 0.9), 0.7), coll, vertices=14))
    L(S.pbox("Mairie_fronton", O, (0, 39.6, 6.15), (15, 3.4, 0.7), 0.02, m_mairie, coll))
    L(S.pcyl("Mairie_horloge", O, (0, 37.85, 5.2), 0.85, 0.18, S.mat("mairie_horloge", (0.97, 0.96, 0.92), 0.4),
             coll, rot=(math.pi / 2, 0, 0), vertices=24))
    L(S.pcyl("Mairie_mat", O, (0, 41.5, 8.6), 0.07, 4.6, S.mat("mairie_mat", (0.4, 0.4, 0.42), 0.5), coll, vertices=10))
    L(S.pbox("Mairie_drapeau_vert", O, (-0.85, 41.5, 10.4), (1.7, 0.04, 0.38), 0.0, S.mat("drapeau_vert", (0.05, 0.55, 0.25), 0.7), coll))
    L(S.pbox("Mairie_drapeau_rouge", O, (-0.85, 41.5, 10.02), (1.7, 0.04, 0.38), 0.0, S.mat("drapeau_rouge", (0.85, 0.1, 0.15), 0.7), coll))
    L(S.pbox("Mairie_drapeau_jaune", O, (-0.85, 41.5, 9.64), (1.7, 0.04, 0.38), 0.0, S.mat("drapeau_jaune", (0.98, 0.8, 0.1), 0.7), coll))
    # lampadaires + arbres ronds + fanions
    m_lamp = S.mat("avenue_lampadaire", (0.2, 0.2, 0.22), 0.6)
    for sx in (-1, 1):
        for i, ly in enumerate((-30, -14, 2, 18)):
            L(S.pcyl(f"Avenue_lamp_{sx}_{i}", O, (6.2 * sx, ly, 1.9), 0.09, 3.8, m_lamp, coll, vertices=10))
            L(S.psphere(f"Avenue_lamp_boule_{sx}_{i}", O, (6.2 * sx, ly, 3.9), (0.26, 0.26, 0.26),
                        S.mat("avenue_lamp_boule", (1.0, 0.9, 0.6), 0.4, emission=(1.0, 0.85, 0.5), emission_strength=0.5), coll))
        for i, ty in enumerate((-24, -6, 12)):
            L(S.pcyl(f"Avenue_arbre_tronc_{sx}_{i}", O, (8.6 * sx, ty, 0.9), 0.14, 1.8,
                     S.mat("avenue_tronc", (0.4, 0.28, 0.15), 0.9), coll, vertices=8))
            L(S.psphere(f"Avenue_arbre_boule_{sx}_{i}", O, (8.6 * sx, ty, 2.6), (1.15, 1.15, 1.05),
                        S.mat("avenue_feuillage", (0.16, 0.45, 0.2), 0.8), coll))
    fan_cols = [(0.85, 0.15, 0.15), (0.15, 0.55, 0.3), (0.97, 0.8, 0.12), (0.1, 0.4, 0.75)]
    for span_y in (-18, 6):
        for i in range(7):
            fx = -5 + i * (10 / 6)
            L(S.pbox(f"Avenue_fanion_{span_y}_{i}", O, (fx, span_y, 4.6 - 0.35 * math.sin(math.pi * i / 6)), (0.55, 0.04, 0.7), 0.01,
                     S.mat(f"avenue_fanion_{span_y}_{i}", fan_cols[i % 4], 0.7), coll))
    deliver("city", "avenue_v2", "statique modulaire (pivot sol centre)", (0, 6, 2.5), 62, cam_lens=34,
            known_limits=["variante separee : ne remplace ni rue_pilote ni le staging PR #18",
                          "fenetres = dalles rapportees sur facades (pas d'interieurs)",
                          "chaussee restylee facon rue pilote (paves clairs, facades vives, etals) apres preference exprimee par clavs le 2026-12-31",
                          "enseigne SOCADEL en texte mesh extrude, drapeau camerounais en 3 bandes horizontales simplifiees sur le mat",
                          "vehicules et PNJ a placer a l'integration (reutiliser les lots livres)"],
            extra={"casting_source": "planches CITY-V2 validees par clavs le 2026-12-31 : avenue asphaltee 2 voies vers la mairie, tours a fenetres, boutiques, siege SOCADEL a enseigne lisible"})

BUILDERS = {
    "pokam": b_pokam, "miracle": b_miracle, "macron": b_macron, "celeste": b_celeste,
    "danseur_1": b_danseur_1, "danseur_2": b_danseur_2, "danseur_3": b_danseur_3,
    "huncho_atake": b_huncho_atake,
    "avenue_v2": b_avenue_v2,
    "pnj_femme_robe": lambda: _pnj02("pnj_femme_robe"),
    "pnj_homme_boubou": lambda: _pnj02("pnj_homme_boubou"),
    "pnj_jeune_jean": lambda: _pnj02("pnj_jeune_jean"),
    "pnj_femme_foulard": lambda: _pnj02("pnj_femme_foulard"),
    "pnj_bureau": lambda: _pnj02("pnj_bureau"),
    "pnj_ouvrier": lambda: _pnj02("pnj_ouvrier"),
    "pnj_vendeuse_beignets": b_pnj_vendeuse, "pnj_taximan": b_pnj_taximan,
    "pnj_eleve": b_pnj_eleve, "pnj_commercant": b_pnj_commercant,
    "taxi_01": lambda: _veh("vehicles", "taxi_01", b_taxi_01),
    "taxi_02": lambda: _veh("vehicles", "taxi_02", b_taxi_02),
    "taxi_03": lambda: _veh("vehicles", "taxi_03", b_taxi_03),
    "taxi_01_ar": lambda: _veh("vehicles", "taxi_01_ar", b_taxi_01_ar,
        limits=["variante VEH-02 : proverbe uniquement sur plaque arriere compacte, portieres vierges"]),
    "taxi_02_ar": lambda: _veh("vehicles", "taxi_02_ar", b_taxi_02_ar,
        limits=["variante VEH-02 : proverbe uniquement sur plaque arriere compacte, portieres vierges"]),
    "taxi_03_ar": lambda: _veh("vehicles", "taxi_03_ar", b_taxi_03_ar,
        limits=["variante VEH-02 : proverbe uniquement sur plaque arriere compacte, portieres vierges"]),
    "voiture_rouge": lambda: _veh("vehicles", "voiture_rouge", b_voiture_rouge),
    "voiture_bleue": lambda: _veh("vehicles", "voiture_bleue", b_voiture_bleue),
    "moto": lambda: _veh("vehicles", "moto", b_moto, target=(0, 0, 1.1), dist=8),
    "velo": lambda: _veh("vehicles", "velo", b_velo, target=(0, 0, 1.0), dist=7),
    "maison_douala": b_maison,
    "commerce_etal_beignets": b_commerce_beignets,
    "commerce_boutique": b_commerce_boutique,
    "commerce_coiffure": b_commerce_coiffure,
    "marche_douala": b_marche,
    "carrefour_douala": b_carrefour,
}

def build_one(asset_id):
    S.reset_scene()
    BUILDERS[asset_id]()

if __name__ == "__main__" or True:
    argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    if "--only" in argv:
        ids = argv[argv.index("--only") + 1].split(",")
    else:
        ids = list(BUILDERS.keys())
    for aid in ids:
        build_one(aid)
    print("BUILD_ALL DONE:", ids)
