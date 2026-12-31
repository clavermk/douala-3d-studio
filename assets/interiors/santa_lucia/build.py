# INT-01 — Interieur de la boulangerie SANTA LUCIA (episode 6, Ekiee City).
# Decor autonome reutilisable, a placer derriere la facade orange de la ruelle V3
# (l'exterieur n'est PAS modifie : seul l'interieur est modelise ici).
# Conventions studio : sol au niveau 0, adulte ~3,5 unites, aplats stylises.
# Blender Z-up a la construction ; export glTF Y-up (export_yup=True).
# Usage : blender -b --python assets/interiors/santa_lucia/build.py
# Produit dans le dossier de l'asset : source.blend, santa_lucia.glb,
# preview.png (plan general) et view_comptoir.png (plan rapproche comptoir).
import bpy, math, random, os
from mathutils import Vector

random.seed(41)
ROOT = os.path.dirname(os.path.abspath(__file__))
OUT = ROOT

bpy.ops.wm.read_factory_settings(use_empty=True)
scene = bpy.context.scene

# ---------------------------------------------------------------- materiaux
def mat(name, rgb, rough=0.9, metal=0.0, emission=None, estr=0.0, alpha=None):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    b = m.node_tree.nodes["Principled BSDF"]
    b.inputs["Base Color"].default_value = (*rgb, 1)
    b.inputs["Roughness"].default_value = rough
    b.inputs["Metallic"].default_value = metal
    if emission:
        b.inputs["Emission Color"].default_value = (*emission, 1)
        b.inputs["Emission Strength"].default_value = estr
    if alpha is not None:
        b.inputs["Alpha"].default_value = alpha
        try:
            m.surface_render_method = 'BLENDED'
        except Exception:
            try:
                m.blend_method = 'BLEND'
            except Exception:
                pass
    return m

CREAM   = mat("Mur_creme", (0.93, 0.88, 0.78), 0.95)
WHITE   = mat("Blanc", (0.97, 0.96, 0.94), 0.9)
ORANGE  = mat("Orange_SantaLucia", (0.98, 0.45, 0.08), 0.85)
ORANGE_D= mat("Orange_fonce", (0.85, 0.33, 0.05), 0.85)
WOOD    = mat("Bois", (0.55, 0.36, 0.18), 0.85)
WOOD_D  = mat("Bois_fonce", (0.40, 0.25, 0.11), 0.85)
CHROME  = mat("Chrome", (0.72, 0.75, 0.80), 0.3, metal=0.85)
DARK    = mat("Gris_fonce", (0.16, 0.16, 0.18), 0.6)
GLASS   = mat("Vitre", (0.82, 0.92, 0.98), 0.08, alpha=0.16)
GLASS_C = mat("Vitre_vitrine", (0.85, 0.94, 0.99), 0.06, alpha=0.13)
BREAD   = mat("Pain_croute", (0.74, 0.44, 0.17), 0.8)
BREAD_L = mat("Pain_clair", (0.84, 0.57, 0.26), 0.8)
CHOCO   = mat("Pain_chocolat", (0.45, 0.24, 0.10), 0.75)
WICKER  = mat("Osier", (0.62, 0.44, 0.22), 0.95)
PAPER   = mat("Papier_kraft", (0.76, 0.62, 0.42), 0.95)
BOARD   = mat("Ardoise", (0.10, 0.13, 0.11), 0.9)
BULB    = mat("Ampoule", (1.0, 0.82, 0.52), 0.4, emission=(1.0, 0.72, 0.38), estr=2.2)
SKY_E   = mat("Ciel_apercu", (0.72, 0.84, 1.0), 1.0, emission=(0.62, 0.78, 1.0), estr=1.1)
TILE_A  = mat("Carreau_creme", (0.90, 0.84, 0.72), 0.55)
TILE_B  = mat("Carreau_sable", (0.84, 0.76, 0.62), 0.55)
TILE_C  = mat("Carreau_terracotta", (0.78, 0.48, 0.30), 0.55)
GROUT   = mat("Joint_sol", (0.45, 0.40, 0.34), 0.95)

# ---------------------------------------------------------------- helpers
def box(name, loc, size, material, bevel=0.0, rot=(0, 0, 0)):
    bpy.ops.mesh.primitive_cube_add(location=loc)
    o = bpy.context.active_object
    o.name = name
    o.dimensions = size
    bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
    o.rotation_euler = rot
    if bevel > 0:
        mod = o.modifiers.new("b", 'BEVEL')
        mod.width = bevel
        mod.segments = 2
    if material:
        o.data.materials.append(material)
    return o

def cyl(name, loc, r, h, material, verts=20, r2=None):
    if r2 is None:
        bpy.ops.mesh.primitive_cylinder_add(vertices=verts, radius=r, depth=h, location=loc)
    else:
        bpy.ops.mesh.primitive_cone_add(vertices=verts, radius1=r, radius2=r2, depth=h, location=loc)
    o = bpy.context.active_object
    o.name = name
    if material:
        o.data.materials.append(material)
    return o

def sphere(name, loc, scale, material, rot=(0, 0, 0)):
    bpy.ops.mesh.primitive_uv_sphere_add(radius=1.0, location=loc)
    o = bpy.context.active_object
    o.name = name
    o.scale = scale
    bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
    o.rotation_euler = rot
    if material:
        o.data.materials.append(material)
    return o

def text_sign(name, body, height, material, loc, rot, max_width=None):
    """Texte 3D converti en mesh (recette studio_lib.text_mesh), centre sur loc."""
    bpy.ops.object.text_add(location=(0, 0, 0))
    o = bpy.context.active_object
    o.name = name
    o.data.body = body
    o.data.align_x = 'CENTER'
    o.data.align_y = 'CENTER'
    o.data.size = 1.0
    o.data.extrude = 0.03
    o.data.bevel_depth = 0.008
    bpy.context.view_layer.objects.active = o
    bpy.ops.object.convert(target='MESH')
    if o.dimensions.y > 0:
        s = height / o.dimensions.y
        if max_width and o.dimensions.x * s > max_width:
            s = max_width / o.dimensions.x
        o.scale = (s, s, s)
        bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
    if material:
        o.data.materials.append(material)
    o.rotation_euler = rot
    o.location = loc
    return o

# ---------------------------------------------------------------- pains
def baguette(name, loc, rot=(0, 0, 0), s=1.0, material=None):
    return sphere(name, loc, (0.085 * s, 0.40 * s, 0.085 * s), material or BREAD, rot)

def boule(name, loc, s=1.0, material=None):
    return sphere(name, loc, (0.30 * s, 0.30 * s, 0.19 * s), material or BREAD_L)

def pain_choco(name, loc, rot=(0, 0, 0)):
    return box(name, loc, (0.36, 0.24, 0.11), CHOCO, bevel=0.045, rot=rot)

def brioche(name, loc, s=1.0):
    boule(name, loc, 0.8 * s, BREAD_L)
    sphere(name + "_tete", (loc[0], loc[1], loc[2] + 0.13 * s), (0.11 * s, 0.11 * s, 0.09 * s), BREAD_L)

def jar(name, loc, lid_mat=None):
    cyl(name, loc, 0.11, 0.30, WHITE, verts=14)
    cyl(name + "_couvercle", (loc[0], loc[1], loc[2] + 0.18), 0.12, 0.06, lid_mat or ORANGE, verts=14)

def produit_box(name, loc, rot=(0, 0, 0)):
    box(name, loc, (0.52, 0.36, 0.68), PAPER, bevel=0.03, rot=rot)
    box(name + "_etiquette", (loc[0], loc[1] - 0.19, loc[2] + 0.08), (0.34, 0.02, 0.22), ORANGE, rot=rot)

# ================================================================ PIECE
# Interieur libre : X -7..+7 (14 u), Y -5 (vitrine/rue) .. +5 (mur du fond), plafond 4,4 u.
# ---- sol : dalle + carreaux (dessus a z = 0) ----
box("Sol_dalle", (0, 0, -0.10), (14.4, 10.4, 0.10), GROUT)
tile_mats = [TILE_A, TILE_A, TILE_B, TILE_B, TILE_C]
k = 0
for ix in range(10):
    for iy in range(8):
        tm = tile_mats[(ix * 3 + iy * 7 + random.randint(0, 2)) % len(tile_mats)]
        box(f"Carreau_{k}", (-6.3 + ix * 1.4, -4.375 + iy * 1.25, -0.025), (1.34, 1.19, 0.05), tm)
        k += 1

# ---- plafond + poutres ----
box("Plafond", (0, 0, 4.50), (14.4, 10.4, 0.20), WHITE)
for i, by in enumerate((-2.6, 0.4, 3.4)):
    box(f"Poutre_{i}", (0, by, 4.32), (14.0, 0.24, 0.16), WHITE)

# ---- murs lateraux et fond (creme) + bandeau bas orange + frise orange ----
box("Mur_gauche", (-7.10, 0, 2.20), (0.20, 10.4, 4.40), CREAM)
box("Mur_droit", (7.10, 0, 2.20), (0.20, 10.4, 4.40), CREAM)
box("Mur_fond", (0, 5.10, 2.20), (14.4, 0.20, 4.40), CREAM)
box("Bandeau_fond", (0, 4.97, 0.55), (14.0, 0.05, 1.10), ORANGE)
box("Bandeau_gauche", (-6.97, 0, 0.55), (0.05, 10.0, 1.10), ORANGE)
box("Bandeau_droit", (6.97, 0, 0.55), (0.05, 10.0, 1.10), ORANGE)
box("Frise_fond", (0, 4.97, 3.28), (14.0, 0.05, 0.14), ORANGE)
box("Frise_gauche", (-6.97, 0, 3.28), (0.05, 10.0, 0.14), ORANGE)
box("Frise_droite", (6.97, 0, 3.28), (0.05, 10.0, 0.14), ORANGE)

# ---- facade interieure / vitrine (mur avant, cote rue y = -5) ----
box("Vitrine_allege", (0, -5.05, 0.425), (14.4, 0.30, 0.85), CREAM)          # bande basse 0 -> 0,85
box("Vitrine_allege_orange", (0, -4.88, 0.80), (14.0, 0.04, 0.09), ORANGE)   # liseré orange interieur
box("Vitrine_bandeau", (0, -5.05, 3.85), (14.4, 0.30, 1.10), CREAM)          # bande haute 3,30 -> 4,40
box("Vitrine_rail_bas", (0, -5.0, 0.88), (14.0, 0.16, 0.08), CHROME)
box("Vitrine_rail_haut", (0, -5.0, 3.28), (14.0, 0.16, 0.08), CHROME)
mullions = [-7.0, -4.7, -2.4, -0.1, 2.2, 3.3, 5.5, 7.0]
for i, mx in enumerate(mullions):
    box(f"Vitrine_montant_{i}", (mx, -5.0, 2.08), (0.13, 0.16, 2.44), CHROME)
panes = [(-5.85, 2.16), (-3.55, 2.16), (-1.25, 2.16), (1.05, 2.16), (2.75, 0.96), (6.25, 1.36)]
for i, (px, pw) in enumerate(panes):
    box(f"Vitrine_vitre_{i}", (px, -5.0, 2.08), (pw, 0.05, 2.36), GLASS)
# porte vitree (x 3,3 -> 5,5) : vitre + barre de poussee orange + poignee
box("Porte_vitre", (4.4, -5.0, 2.08), (2.06, 0.05, 2.36), GLASS)
box("Porte_barre", (4.4, -4.93, 1.45), (1.70, 0.07, 0.09), ORANGE)
box("Porte_seuil", (4.4, -5.0, 0.90), (2.06, 0.16, 0.06), CHROME)
# enseigne interieure au-dessus de la vitrine (lisible depuis la salle)
text_sign("Enseigne_vitrine", "SANTA LUCIA", 0.52, ORANGE,
          (0, -4.86, 3.85), (math.radians(90), 0, math.radians(180)), max_width=9.5)
box("Enseigne_vitrine_soulignement", (0, -4.87, 3.52), (7.6, 0.03, 0.07), ORANGE)

# ================================================================ COMPTOIR
# Corps du comptoir : x -4,6..+4,6 ; face avant y = 0,15 ; arriere y = 1,65 ; dessus z = 1,05.
box("Comptoir_corps", (0, 0.90, 0.50), (9.2, 1.5, 1.0), WOOD)
box("Comptoir_face_orange", (0, 0.13, 0.52), (9.2, 0.06, 0.86), ORANGE)
for i in range(13):
    box(f"Comptoir_latte_{i}", (-4.15 + i * 0.69, 0.095, 0.52), (0.10, 0.03, 0.86), ORANGE_D)
box("Comptoir_plinthe", (0, 0.13, 0.06), (9.2, 0.06, 0.12), DARK)
box("Comptoir_plateau", (0, 0.90, 1.08), (9.36, 1.66, 0.07), WHITE)

# ---- vitrine refrigeree du comptoir (x -4,5..+2,5) : pains dedans ----
box("VitrineC_cadre_bas", (-1.0, 0.72, 1.14), (7.0, 0.95, 0.05), CHROME)
box("VitrineC_face", (-1.0, 0.26, 1.44), (7.0, 0.04, 0.62), GLASS_C)
box("VitrineC_dessus", (-1.0, 0.74, 1.78), (7.0, 1.0, 0.04), GLASS_C)
box("VitrineC_cote_g", (-4.48, 0.74, 1.44), (0.04, 0.95, 0.62), GLASS_C)
box("VitrineC_cote_d", (2.48, 0.74, 1.44), (0.04, 0.95, 0.62), GLASS_C)
box("VitrineC_etagere_1", (-1.0, 0.74, 1.17), (6.8, 0.85, 0.04), mat("Etagere_vitrine", (0.80, 0.77, 0.72), 0.7))
box("VitrineC_etagere_2", (-1.0, 0.74, 1.47), (6.8, 0.85, 0.04), mat("Etagere_vitrine2", (0.80, 0.77, 0.72), 0.7))
for j, ex in enumerate((-4.45, 2.45)):
    box(f"VitrineC_montant_{j}", (ex, 0.26, 1.44), (0.07, 0.06, 0.66), CHROME)
box("VitrineC_rail_haut", (-1.0, 0.26, 1.77), (7.0, 0.06, 0.06), CHROME)
# pains DANS la vitrine : niveau bas (boules + pains au chocolat), niveau haut (baguettes couchees)
n = 0
for i in range(7):
    boule(f"VitrineC_boule_{i}", (-3.9 + i * 0.62, 0.62, 1.36), 0.95)
    n += 1
for i in range(5):
    pain_choco(f"VitrineC_choco_{i}", (-3.6 + i * 0.75, 1.02, 1.25), rot=(0, 0, math.radians(90)))
for i in range(6):
    baguette(f"VitrineC_baguette_{i}", (-3.8 + i * 1.05, 0.74, 1.57),
             rot=(0, 0, math.radians(88)), s=0.95)
for i in range(4):
    brioche(f"VitrineC_brioche_{i}", (0.6 + i * 0.55, 1.0, 1.34))
# petites etiquettes prix devant les pains
for i in range(6):
    box(f"VitrineC_etiquette_{i}", (-3.8 + i * 1.05, 0.36, 1.30), (0.30, 0.02, 0.16), PAPER,
        rot=(math.radians(-18), 0, 0))

# ---- pains DESSUS : paniers de baguettes sur la vitrine ----
def panier(name, cx, cy, cz):
    cyl(name, (cx, cy, cz + 0.14), 0.30, 0.28, WICKER, verts=16, r2=0.44)
    for i in range(5):
        a = math.radians(-24 + i * 12)
        baguette(f"{name}_baguette_{i}",
                 (cx + math.sin(a) * 0.55, cy, cz + 0.52),
                 rot=(math.radians(72), 0, a), s=1.0)
panier("Panier_1", -3.4, 0.74, 1.80)
panier("Panier_2", -0.6, 0.74, 1.80)
# plateau de boules sur la partie droite de la vitrine
cyl("Plateau_dessus", (1.7, 0.74, 1.83), 0.42, 0.05, WOOD, verts=22)
for i, (dx, dy) in enumerate(((0, 0), (0.3, 0.18), (-0.28, 0.2), (0.05, -0.28))):
    boule(f"Plateau_boule_{i}", (1.7 + dx, 0.74 + dy, 2.01), 0.85)

# ---- zone caisse (x 2,7..4,5, plateau libre) ----
box("Caisse_corps", (3.65, 0.95, 1.27), (0.66, 0.52, 0.30), DARK, bevel=0.03)
box("Caisse_clavier", (3.65, 0.80, 1.44), (0.56, 0.30, 0.03), BOARD, rot=(math.radians(-16), 0, 0))
ecran = box("Caisse_ecran", (3.65, 1.22, 1.62), (0.58, 0.05, 0.40), DARK, rot=(math.radians(-14), 0, 0))
box("Caisse_ecran_face", (3.65, 1.185, 1.62), (0.50, 0.02, 0.32),
    mat("Ecran_allume", (0.65, 0.85, 0.95), 0.35, emission=(0.45, 0.70, 0.90), estr=0.7),
    rot=(math.radians(-14), 0, 0))
box("Caisse_tiroir", (3.65, 0.68, 1.13), (0.60, 0.04, 0.10), CHROME)
cyl("Caisse_lecteur", (4.25, 0.80, 1.20), 0.07, 0.16, DARK, verts=12)
for i in range(3):
    box(f"Sachets_{i}", (4.28 - i * 0.015, 1.35, 1.16 + i * 0.012), (0.34, 0.26, 0.02), PAPER,
        rot=(0, 0, math.radians(-4 + i * 3)))
# balance plateau a cote de la caisse
cyl("Balance_plateau", (2.95, 0.80, 1.13), 0.26, 0.04, CHROME, verts=20)
box("Balance_colonne", (2.95, 1.05, 1.28), (0.08, 0.08, 0.30), DARK)
box("Balance_afficheur", (2.95, 1.05, 1.46), (0.30, 0.04, 0.16), DARK, rot=(math.radians(-14), 0, 0))

# ================================================================ ETAGERES DU FOND
# Meuble d'etagere contre le mur du fond (y 4,55..5,0), x -6,6..+6,6.
for i, ux in enumerate((-6.55, -2.2, 2.2, 6.55)):
    box(f"Etagere_montant_{i}", (ux, 4.78, 1.70), (0.10, 0.45, 3.30), WOOD_D)
shelf_z = (0.45, 1.25, 2.05, 2.85)
for i, sz in enumerate(shelf_z):
    box(f"Etagere_planche_{i}", (0, 4.78, sz), (13.2, 0.45, 0.06), WOOD)
box("Etagere_couronne", (0, 4.78, 3.38), (13.2, 0.45, 0.10), WOOD_D)
# remplissage : rangees de pains, bocaux, boites produits, sacs en bas
n = 0
for i in range(11):
    x = -5.9 + i * 1.12
    if i % 3 == 2:
        jar(f"Etagere_bocal_{i}", (x, 4.78, 3.03))
    else:
        baguette(f"Etagere_baguette_h_{i}", (x, 4.78, 2.97), rot=(0, 0, math.radians(90)), s=0.9)
for i in range(12):
    x = -6.0 + i * 1.05
    if i % 4 == 3:
        produit_box(f"Etagere_boite_{i}", (x, 4.78, 2.42))
    else:
        boule(f"Etagere_boule_{i}", (x, 4.78, 2.26), 0.95)
for i in range(10):
    x = -5.8 + i * 1.25
    if i % 3 == 1:
        jar(f"Etagere_bocal2_{i}", (x, 4.78, 1.43), lid_mat=WOOD_D)
    else:
        baguette(f"Etagere_baguette_m_{i}", (x, 4.78, 1.37), rot=(0, 0, math.radians(90)), s=0.9)
for i in range(8):
    x = -5.6 + i * 1.5
    produit_box(f"Etagere_sac_{i}", (x, 4.78, 0.82))
# caisses de pains au sol, cote personnel (gauche du meuble)
for i, (cx, cz) in enumerate(((-5.9, 0.28), (-5.9, 0.86), (-4.9, 0.28))):
    box(f"Caisse_pains_{i}", (cx, 3.95, cz), (0.85, 0.55, 0.5), WICKER, bevel=0.02)
for i in range(3):
    baguette(f"Caisse_pains_baguette_{i}", (-5.7 + i * 0.22, 3.95, 1.20),
             rot=(0, 0, math.radians(90)), s=0.9)

# ---- etageres mur gauche (cote clients) ----
for i, sz in enumerate((1.25, 2.05)):
    box(f"EtagereG_planche_{i}", (-6.80, 0.6, sz), (0.38, 4.6, 0.06), WOOD)
    for j in range(5):
        y = -1.3 + j * 0.95
        if (i + j) % 2 == 0:
            boule(f"EtagereG_boule_{i}_{j}", (-6.80, y, sz + 0.21), 0.9)
        else:
            baguette(f"EtagereG_baguette_{i}_{j}", (-6.80, y, sz + 0.12),
                     rot=(0, 0, 0), s=0.85)

# ---- enseigne principale interieure : panneau + texte sur le mur du fond ----
box("Enseigne_panneau", (0, 4.80, 3.85), (9.2, 0.16, 0.92), WHITE)
box("Enseigne_panneau_bord", (0, 4.795, 3.85), (9.36, 0.03, 1.02), ORANGE)
text_sign("Enseigne_fond", "SANTA LUCIA", 0.55, ORANGE,
          (0, 4.70, 3.85), (math.radians(90), 0, 0), max_width=8.6)

# ---- tableau menu (mur droit) ----
box("Menu_panneau", (6.90, -0.6, 2.65), (0.06, 3.4, 1.7), BOARD)
box("Menu_titre", (6.86, -0.6, 3.28), (0.03, 3.0, 0.28), ORANGE)
for i in range(5):
    box(f"Menu_ligne_{i}", (6.86, -1.55 + (i % 2) * 1.9, 2.85 - (i // 2) * 0.38 - (i % 2) * 0.0),
        (0.03, 1.15, 0.07), WHITE)

# ---- petit coin cafe cote vitrine (2 tabourets + table ronde) ----
cyl("Table_ronde", (5.6, -2.9, 1.00), 0.58, 0.06, WHITE, verts=24)
cyl("Table_pied", (5.6, -2.9, 0.50), 0.06, 1.0, CHROME, verts=12)
cyl("Table_base", (5.6, -2.9, 0.03), 0.34, 0.06, CHROME, verts=20)
for i, (sx, sy) in enumerate(((4.7, -2.9), (6.5, -2.9))):
    cyl(f"Tabouret_assise_{i}", (sx, sy, 0.75), 0.33, 0.08, ORANGE, verts=18)
    cyl(f"Tabouret_pied_{i}", (sx, sy, 0.37), 0.05, 0.72, CHROME, verts=10)
    cyl(f"Tabouret_base_{i}", (sx, sy, 0.03), 0.26, 0.05, CHROME, verts=16)
boule("Table_pain", (5.45, -3.05, 1.13), 0.62)

# ================================================================ SUSPENSIONS
def pendant(name, x, y, with_light=False):
    cyl(name + "_cordon", (x, y, 3.88), 0.022, 1.04, DARK, verts=8)
    cyl(name + "_abatjour", (x, y, 3.22), 0.37, 0.30, ORANGE, verts=20, r2=0.09)
    sphere(name + "_ampoule", (x, y, 3.06), (0.10, 0.10, 0.13), BULB)
    if with_light:
        ld = bpy.data.lights.new(name + "_lum", 'POINT')
        ld.energy = 70
        ld.color = (1.0, 0.80, 0.55)
        lo = bpy.data.objects.new(name + "_lum", ld)
        lo.location = (x, y, 2.95)
        bpy.context.collection.objects.link(lo)

pendant("Suspension_1", -3.0, 0.85, with_light=True)
pendant("Suspension_2", 0.4, 0.85, with_light=True)
pendant("Suspension_3", 3.65, 0.85, with_light=True)
pendant("Suspension_4", -3.4, -3.0, with_light=False)
pendant("Suspension_5", 0.6, -3.0, with_light=True)

# ================================================================ LUMIERES D'APERCU
world = bpy.data.worlds.new("W")
scene.world = world
world.use_nodes = True
world.node_tree.nodes["Background"].inputs["Color"].default_value = (0.55, 0.70, 0.92, 1)
world.node_tree.nodes["Background"].inputs["Strength"].default_value = 0.35

sun_data = bpy.data.lights.new("Soleil", "SUN")
sun_data.energy = 1.1
sun_data.color = (1.0, 0.96, 0.88)
sun = bpy.data.objects.new("Soleil", sun_data)
bpy.context.collection.objects.link(sun)
sun.rotation_euler = (math.radians(52), 0, math.radians(18))

# grand flux de jour juste derriere la vitrine, dirige vers la salle
area_data = bpy.data.lights.new("Jour_vitrine", "AREA")
area_data.shape = 'RECTANGLE'
area_data.size = 12.5
area_data.size_y = 2.4
area_data.energy = 450
area_data.color = (1.0, 0.97, 0.90)
area = bpy.data.objects.new("Jour_vitrine", area_data)
area.location = (0, -4.45, 2.25)
area.rotation_euler = (math.radians(90), 0, 0)
bpy.context.collection.objects.link(area)

# fond lumineux exterieur (visible a travers la vitrine, hors export GLB)
fond = box("APERCU_fond_rue", (0, -8.6, 2.3), (20.0, 0.1, 6.4), SKY_E)
sol_rue = box("APERCU_sol_rue", (0, -6.9, -0.06), (20.0, 3.4, 0.06),
              mat("Rue_apercu", (0.62, 0.60, 0.57), 0.95))
APERCU = {"APERCU_fond_rue", "APERCU_sol_rue"}

# ================================================================ RENDUS
scene.render.engine = "BLENDER_EEVEE_NEXT"
scene.eevee.use_shadows = True
scene.eevee.taa_render_samples = 32
scene.view_settings.view_transform = "Standard"
scene.view_settings.look = "Medium Contrast"
scene.render.resolution_x = 720
scene.render.resolution_y = 1280
scene.render.resolution_percentage = 100

def look_at(cam, target):
    d = Vector(target) - Vector(cam.location)
    cam.rotation_euler = d.to_track_quat("-Z", "Y").to_euler()

def shot(name, loc, target, lens):
    cd = bpy.data.cameras.new("Cam")
    cam = bpy.data.objects.new("Cam", cd)
    bpy.context.collection.objects.link(cam)
    cam.location = loc
    cd.lens = lens
    look_at(cam, target)
    scene.camera = cam
    scene.render.filepath = os.path.join(OUT, name)
    bpy.ops.render.render(write_still=True)
    bpy.data.objects.remove(cam, do_unlink=True)

# plan general : depuis le coin avant-gauche, diagonale vers comptoir, fond et caisse
shot("preview.png", (-6.30, -4.55, 2.95), (0.8, 2.3, 1.30), 23)
# plan rapproche : vitrine du comptoir a hauteur des pains, paniers au-dessus
shot("view_comptoir.png", (1.3, -2.1, 1.75), (0.0, 0.9, 1.35), 28)

# ================================================================ EXPORT
bpy.ops.wm.save_as_mainfile(filepath=os.path.join(OUT, "source.blend"))
bpy.ops.object.select_all(action="DESELECT")
for ob in scene.objects:
    if ob.type == "MESH" and ob.name not in APERCU:
        ob.select_set(True)
bpy.ops.export_scene.gltf(filepath=os.path.join(OUT, "santa_lucia.glb"),
                          export_format="GLB", use_selection=True, export_yup=True)
print("INT-01 SANTA LUCIA OK")
