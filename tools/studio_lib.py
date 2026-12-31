"""Studio Douala 3D — bibliotheque de construction (contrat V1).

- Echelle : adulte ~= 3.5 unites (etalon Papatchè/Huncho). Sol a Z=0 (Blender),
  Y=0 apres export glTF. Personnages : origine au sol entre les pieds.
- Avant du personnage : -Y en Blender -> +Z en glTF (Y up). 
- Articulations RIGIDES : hierarchie d'objets vides nommes exactement
  Pelvis, Spine, Neck, Head, ShoulderL/R, ElbowL/R, WristL/R, HipL/R,
  KneeL/R, AnkleL/R. Chaque mesh est enfant d'un joint, origine au pivot.
- Style : cubes arrondis (bevel), couleurs solides, visages geometriques.
"""
import bpy
import math
from mathutils import Vector, Matrix, Euler

FRONT = -1.0

def hx(code):
    """Couleur hex sRGB (#rrggbb) -> RGB lineaire pour Blender."""
    code = code.lstrip('#')
    out = []
    for i in (0, 2, 4):
        c = int(code[i:i + 2], 16) / 255.0
        out.append(c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4)
    return tuple(out)

# ---------------------------------------------------------------- materiaux
def mat(name, color, roughness=0.65, metallic=0.0, alpha=1.0, emission=None, emission_strength=0.0):
    m = bpy.data.materials.get(name)
    if m is None:
        m = bpy.data.materials.new(name)
        m.use_nodes = True
    bsdf = m.node_tree.nodes["Principled BSDF"]
    bsdf.inputs["Base Color"].default_value = (*color, 1.0)
    m.diffuse_color = (*color, alpha)  # couleur viewport / workbench
    bsdf.inputs["Roughness"].default_value = roughness
    bsdf.inputs["Metallic"].default_value = metallic
    bsdf.inputs["Alpha"].default_value = alpha
    if emission is not None:
        try:
            bsdf.inputs["Emission Color"].default_value = (*emission, 1.0)
            bsdf.inputs["Emission Strength"].default_value = emission_strength
        except KeyError:
            pass
    if alpha < 1.0:
        m.surface_render_method = 'DITHERED'
    return m

# ---------------------------------------------------------------- primitives a pivot
def _link(obj, material, collection):
    if material is not None:
        obj.data.materials.append(material)
    if collection is not None:
        for c in obj.users_collection:
            c.objects.unlink(obj)
        collection.objects.link(obj)
    return obj

def _local_offset(rot, center, pivot):
    R = Euler(rot, 'XYZ').to_matrix()
    return R.inverted() @ (Vector(center) - Vector(pivot))

def pbox(name, pivot, center, size, radius=0.05, material=None, collection=None, rot=(0, 0, 0)):
    bpy.ops.mesh.primitive_cube_add(location=pivot, rotation=rot)
    obj = bpy.context.active_object
    obj.name = name
    obj.dimensions = size
    bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
    if radius > 0:
        mod = obj.modifiers.new("arrondi", 'BEVEL')
        mod.width = radius
        mod.segments = 3
        bpy.context.view_layer.objects.active = obj
        bpy.ops.object.modifier_apply(modifier=mod.name)
    obj.data.transform(Matrix.Translation(_local_offset(rot, center, pivot)))
    return _link(obj, material, collection)

def psphere(name, pivot, center, radii, material=None, collection=None):
    bpy.ops.mesh.primitive_uv_sphere_add(location=pivot, segments=24, ring_count=16)
    obj = bpy.context.active_object
    obj.name = name
    obj.dimensions = (radii[0] * 2, radii[1] * 2, radii[2] * 2)
    bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
    for p in obj.data.polygons:
        p.use_smooth = True
    obj.data.transform(Matrix.Translation(Vector(center) - Vector(pivot)))
    return _link(obj, material, collection)

def pcyl(name, pivot, center, radius, depth, material=None, collection=None, rot=(0, 0, 0), vertices=24):
    bpy.ops.mesh.primitive_cylinder_add(location=pivot, rotation=rot, radius=radius, depth=depth, vertices=vertices)
    obj = bpy.context.active_object
    obj.name = name
    obj.data.transform(Matrix.Translation(_local_offset(rot, center, pivot)))
    return _link(obj, material, collection)

def pcone(name, pivot, center, r_bottom, r_top, depth, material=None, collection=None, rot=(0, 0, 0), vertices=4):
    bpy.ops.mesh.primitive_cone_add(location=pivot, rotation=rot, radius1=r_bottom, radius2=r_top,
                                    depth=depth, vertices=vertices)
    obj = bpy.context.active_object
    obj.name = name
    obj.data.transform(Matrix.Translation(_local_offset(rot, center, pivot)))
    return _link(obj, material, collection)

def ptorus(name, pivot, center, major, minor, material=None, collection=None, rot=(0, 0, 0)):
    bpy.ops.mesh.primitive_torus_add(location=pivot, rotation=rot, major_radius=major, minor_radius=minor,
                                     major_segments=24, minor_segments=10)
    obj = bpy.context.active_object
    obj.name = name
    obj.data.transform(Matrix.Translation(_local_offset(rot, center, pivot)))
    return _link(obj, material, collection)

def text_mesh(name, body, height, color, collection, max_width=None):
    """Texte converti en mesh, hauteur de lettre = height, centre a l'origine locale."""
    bpy.ops.object.text_add(location=(0, 0, 0))
    obj = bpy.context.active_object
    obj.name = name
    obj.data.body = body
    obj.data.align_x = 'CENTER'
    obj.data.align_y = 'CENTER'
    obj.data.size = 1.0
    obj.data.extrude = 0.02
    obj.data.bevel_depth = 0.006
    bpy.context.view_layer.objects.active = obj
    bpy.ops.object.convert(target='MESH')
    if obj.dimensions.y > 0:
        s = height / obj.dimensions.y
        if max_width and obj.dimensions.x * s > max_width:
            s = max_width / obj.dimensions.x
        obj.scale = (s, s, s)
        bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
    m = mat(f"texte_{name}", color, 0.95)
    obj.data.materials.append(m)
    if collection is not None:
        for c in obj.users_collection:
            c.objects.unlink(obj)
        collection.objects.link(obj)
    return obj

# ---------------------------------------------------------------- personnage rigide
# positions des joints (x = cote, L = +X car le personnage fait face a -Y)
def joint_positions(S=1.0):
    base = {
        'Pelvis': (0, 0, 1.47), 'Spine': (0, 0, 1.80), 'Neck': (0, 0, 2.45), 'Head': (0, 0, 2.65),
        'ShoulderL': (0.78, 0, 2.38), 'ElbowL': (0.84, 0, 1.72), 'WristL': (0.84, 0, 1.13),
        'ShoulderR': (-0.78, 0, 2.38), 'ElbowR': (-0.84, 0, 1.72), 'WristR': (-0.84, 0, 1.13),
        'HipL': (0.27, 0, 1.47), 'KneeL': (0.27, 0, 0.80), 'AnkleL': (0.27, 0, 0.10),
        'HipR': (-0.27, 0, 1.47), 'KneeR': (-0.27, 0, 0.80), 'AnkleR': (-0.27, 0, 0.10),
    }
    return {k: tuple(v * S for v in pos) for k, pos in base.items()}

PARENTS = {
    'Pelvis': None, 'Spine': 'Pelvis', 'Neck': 'Spine', 'Head': 'Neck',
    'ShoulderL': 'Spine', 'ElbowL': 'ShoulderL', 'WristL': 'ElbowL',
    'ShoulderR': 'Spine', 'ElbowR': 'ShoulderR', 'WristR': 'ElbowR',
    'HipL': 'Pelvis', 'KneeL': 'HipL', 'AnkleL': 'KneeL',
    'HipR': 'Pelvis', 'KneeR': 'HipR', 'AnkleR': 'KneeR',
}

class Actor:
    """Personnage a articulations rigides. S = facteur d'echelle (1.0 = adulte 3.5)."""
    def __init__(self, name, S=1.0, W=1.0, collection=None):
        if collection is None:
            collection = bpy.context.scene.collection
        self.name = name
        self.S = S
        self.W = W  # facteur de largeur : stout ~1.12, adult ~0.96
        self.coll = bpy.data.collections.new(name)
        collection.children.link(self.coll)
        self.root = bpy.data.objects.new(name, None)
        self.coll.objects.link(self.root)
        self.root.empty_display_type = 'PLAIN_AXES'
        self.root.empty_display_size = 0.3
        self.J = {}
        pos = joint_positions(S)
        for jname, parent in PARENTS.items():
            e = bpy.data.objects.new(jname, None)
            self.coll.objects.link(e)
            e.empty_display_type = 'SPHERE'
            e.empty_display_size = 0.12 * S
            if parent is None:
                e.parent = self.root
                e.location = pos[jname]
            else:
                e.parent = self.J[parent]
                e.location = Vector(pos[jname]) - Vector(pos[parent])
            self.J[jname] = e
        self.pos = pos

    def part(self, joint, obj):
        """Attache un mesh (origine deja placee au pivot du joint) au joint.
        La rotation de creation est conservee (orientation de repos de la piece)."""
        obj.parent = self.J[joint]
        obj.location = (0, 0, 0)
        return obj

    # raccourcis geometrie a l'echelle S, centre/pivot en coordonnees non scalees
    def box(self, joint, name, center, size, radius=0.05, material=None, rot=(0, 0, 0)):
        S = self.S
        c = tuple(v * S for v in center)
        p = self.pos[joint]
        sz = tuple(v * S for v in size)
        return self.part(joint, pbox(name, p, c, sz, radius * S, material, self.coll, rot))

    def sphere(self, joint, name, center, radii, material=None):
        S = self.S
        c = tuple(v * S for v in center)
        r = tuple(v * S for v in radii)
        return self.part(joint, psphere(name, self.pos[joint], c, r, material, self.coll))

    def cyl(self, joint, name, center, radius, depth, material=None, rot=(0, 0, 0)):
        S = self.S
        c = tuple(v * S for v in center)
        return self.part(joint, pcyl(name, self.pos[joint], c, radius * S, depth * S, material, self.coll, rot))

    def torus(self, joint, name, center, major, minor, material=None, rot=(0, 0, 0)):
        S = self.S
        c = tuple(v * S for v in center)
        return self.part(joint, ptorus(name, self.pos[joint], c, major * S, minor * S, material, self.coll, rot))

def build_body(actor, skin, top, bottom, shoe=(0.05, 0.05, 0.06), robe=False, dress=False,
               sleeve='long', dress_color=None):
    """Corps standard. Retourne les materiaux."""
    m_skin = mat(f"{actor.name}_peau", skin, 0.55)
    m_top = mat(f"{actor.name}_haut", top, 0.7)
    m_bottom = mat(f"{actor.name}_bas", bottom, 0.75)
    m_shoe = mat(f"{actor.name}_chaussure", shoe, 0.4)
    A = actor
    W = A.W
    if robe:
        A.box('Pelvis', f"{A.name}_robe", (0, 0, 0.95), (1.5 * W, 0.88, 1.9), 0.1, m_top)
        A.box('Pelvis', f"{A.name}_robe_bas", (0, 0, 0.34), (1.62 * W, 0.97, 0.66), 0.1, m_top)
        A.box('Spine', f"{A.name}_robe_haut", (0, 0, 2.14), (1.36 * W, 0.75, 0.82), 0.09, m_top)
    else:
        A.box('Pelvis', f"{A.name}_bassin", (0, 0, 1.52), (1.3 * W, 0.7, 0.5), 0.07, m_bottom)
        A.box('Spine', f"{A.name}_torse", (0, 0, 2.12), (1.34 * W, 0.72, 0.92), 0.09, m_top)
        if dress:
            m_skirt = mat(f"{A.name}_jupe_mat", dress_color, 0.7) if dress_color else m_top
            A.part('Pelvis', pcone(f"{A.name}_jupe", A.pos['Pelvis'],
                                   tuple(v * A.S for v in (0, 0, 0.92)), 0.92 * A.S * W, 0.7 * A.S * W,
                                   0.85 * A.S, m_skirt, A.coll, rot=(0, 0, math.pi / 4), vertices=4))
    legx = 0.27 * (1 + (W - 1) * 0.7)
    armx = 0.84 * W
    if not robe:
        for side, sx in (('L', 1), ('R', -1)):
            A.box(f'Hip{side}', f"{A.name}_cuisse_{side}", (legx * sx, 0, 1.13), (0.44, 0.48, 0.75), 0.07, m_bottom)
            A.box(f'Knee{side}', f"{A.name}_mollet_{side}", (legx * sx, 0, 0.44), (0.42, 0.46, 0.72), 0.07,
                  m_bottom if not dress else m_skin)
            A.box(f'Ankle{side}', f"{A.name}_chaussure_{side}", (legx * sx, -0.08, 0.09), (0.44, 0.68, 0.18), 0.05, m_shoe)
    for side, sx in (('L', 1), ('R', -1)):
        A.box(f'Shoulder{side}', f"{A.name}_bras_{side}", (armx * sx, 0, 2.05), (0.36, 0.44, 0.72), 0.07, m_top)
        A.box(f'Elbow{side}', f"{A.name}_avantbras_{side}", (armx * sx, 0, 1.42), (0.34, 0.42, 0.62), 0.07,
              m_top if sleeve == 'long' else m_skin)
        A.box(f'Wrist{side}', f"{A.name}_main_{side}", (armx * sx, 0, 1.0), (0.34, 0.42, 0.28), 0.07, m_skin)
    # tete + visage
    hw = 1 + (W - 1) * 0.5
    A.box('Head', f"{A.name}_tete", (0, 0, 3.0), (1.1 * hw, 1.0, 1.06), 0.14, m_skin)
    m_white = mat("oeil_blanc", (0.97, 0.97, 0.97), 0.25)
    m_black = mat("noir_doux", (0.03, 0.03, 0.03), 0.35)
    fy = FRONT * 0.51
    for side, sx in (("L", 1), ("R", -1)):
        A.sphere('Head', f"{A.name}_oeil_{side}", (0.21 * sx, fy, 3.08), (0.12, 0.05, 0.16), m_white)
        A.sphere('Head', f"{A.name}_pupille_{side}", (0.21 * sx, fy - 0.035, 3.08), (0.06, 0.03, 0.09), m_black)
        A.box('Head', f"{A.name}_sourcil_{side}", (0.21 * sx, fy - 0.015, 3.34), (0.27, 0.05, 0.055), 0.02, m_black)
    A.box('Head', f"{A.name}_bouche", (0, fy - 0.008, 2.78), (0.21, 0.04, 0.05), 0.02, m_black)
    # oreilles
    for side, sx in (("L", 1), ("R", -1)):
        A.sphere('Head', f"{A.name}_oreille_{side}", (0.56 * sx, 0, 3.0), (0.09, 0.12, 0.14), m_skin)
    return {'skin': m_skin, 'top': m_top, 'bottom': m_bottom, 'shoe': m_shoe}

def hair_short(actor, color):
    m = mat(f"{actor.name}_cheveux", color, 0.6)
    actor.box('Head', f"{actor.name}_cheveux_top", (0, 0.05, 3.5), (1.12, 1.0, 0.22), 0.09, m)
    actor.box('Head', f"{actor.name}_cheveux_back", (0, 0.44, 3.12), (1.12, 0.2, 0.72), 0.09, m)
    return m

def hair_bun(actor, color):
    m = hair_short(actor, color)
    actor.sphere('Head', f"{actor.name}_chignon", (0, 0.28, 3.66), (0.26, 0.26, 0.26), m)
    return m

def hair_two_buns(actor, bun, highlight, fringe, fringe2, gold):
    """Miracle : deux chignons roses, reflets, frange tressee, anneaux dores."""
    m = mat(f"{actor.name}_cheveux", bun, 0.6)
    m_hi = mat(f"{actor.name}_cheveux_reflet", highlight, 0.55)
    m_fr = mat(f"{actor.name}_frange", fringe, 0.6)
    m_fr2 = mat(f"{actor.name}_frange2", fringe2, 0.6)
    actor.box('Head', f"{actor.name}_cheveux_top", (0, 0.05, 3.5), (1.12, 1.0, 0.22), 0.09, m)
    actor.box('Head', f"{actor.name}_cheveux_dos", (0, 0.45, 2.62), (1.1, 0.2, 1.75), 0.09, m)
    m_gold = mat("anneau_or", gold, 0.3, metallic=0.8)
    # frange tressee : rangee de petites spheres alternees sur le front
    for i, fx in enumerate((-0.4, -0.24, -0.08, 0.08, 0.24, 0.4)):
        actor.sphere('Head', f"{actor.name}_tresse_{i}", (fx, -0.47, 3.44), (0.1, 0.09, 0.11),
                     m_fr if i % 2 == 0 else m_fr2)
    for side, sx in (("L", 1), ("R", -1)):
        actor.sphere('Head', f"{actor.name}_chignon_{side}", (0.52 * sx, 0.1, 3.56), (0.25, 0.25, 0.25), m)
        actor.sphere('Head', f"{actor.name}_chignon_reflet_{side}", (0.47 * sx, 0.02, 3.66), (0.15, 0.15, 0.15), m_hi)
        actor.torus('Head', f"{actor.name}_anneau_chignon_{side}", (0.52 * sx, 0.1, 3.38), 0.18, 0.04, m_gold,
                    rot=(math.pi / 2, 0, 0))
        actor.box('Head', f"{actor.name}_cheveux_cote_{side}", (0.56 * sx, 0.0, 2.68), (0.22, 0.7, 1.6), 0.08, m)
        # tresse laterale
        actor.cyl('Head', f"{actor.name}_tresse_cote_{side}", (0.56 * sx, -0.3, 3.05), 0.07, 0.75,
                  m_fr2, rot=(0.25, 0, 0))
        # boucle d'oreille anneau
        actor.torus('Head', f"{actor.name}_boucle_oreille_{side}", (0.6 * sx, 0, 2.82), 0.11, 0.03, m_gold,
                    rot=(0, math.pi / 2, 0))
    return m

def face_text(obj, direction):
    """Oriente un texte (cree face a +Z) pour etre lisible depuis `direction`
    ('front' = -Y, 'rear' = +Y, 'right' = +X, 'left' = -X), haut vers +Z."""
    from mathutils import Matrix
    basis = {
        'front': ((1, 0, 0), (0, 0, 1), (0, -1, 0)),
        'rear': ((-1, 0, 0), (0, 0, 1), (0, 1, 0)),
        'right': ((0, 1, 0), (0, 0, 1), (1, 0, 0)),
        'left': ((0, -1, 0), (0, 0, 1), (-1, 0, 0)),
    }
    xi, yi, zi = basis[direction]
    m = Matrix(((xi[0], yi[0], zi[0]),
                (xi[1], yi[1], zi[1]),
                (xi[2], yi[2], zi[2])))
    obj.rotation_euler = m.to_euler()
    return obj

# ---------------------------------------------------------------- vehicules
def _wheel(coll, root, name, center, radius=0.68, width=0.42, tire_mat=None, hub_mat=None):
    pivot = bpy.data.objects.new(name, None)
    coll.objects.link(pivot)
    pivot.parent = root
    pivot.location = center
    pivot.empty_display_type = 'PLAIN_AXES'
    pivot.empty_display_size = 0.3
    # axe du cylindre -> X (essieu) via rotation Y 90 degres ; mode YXZ :
    # la composante Z de l'euler fait alors tourner la roue sur son essieu.
    t = pcyl(f"{name}_pneu", center, center, radius, width, tire_mat, coll, rot=(0, math.pi / 2, 0))
    t.parent = pivot
    t.location = (0, 0, 0)
    t.rotation_mode = 'YXZ'
    t.rotation_euler = (0, math.pi / 2, 0)
    h = pcyl(f"{name}_enjoliveur", center, center, radius * 0.5, width + 0.04, hub_mat, coll, rot=(0, math.pi / 2, 0))
    h.parent = pivot
    h.location = (0, 0, 0)
    h.rotation_mode = 'YXZ'
    h.rotation_euler = (0, math.pi / 2, 0)
    return pivot

def build_car(name, body_color, collection=None, taxi=False, proverb=None, variant=0, plaque_arriere=False):
    """Voiture le long de Y (avant = -Y Blender = +Z glTF). Pivot sol centre.
    Roues : pivots separes WheelFL/FR (orientables) et WheelRL/RR."""
    if collection is None:
        collection = bpy.context.scene.collection
    coll = bpy.data.collections.new(name)
    collection.children.link(coll)
    root = bpy.data.objects.new(name, None)
    coll.objects.link(root)
    m_body = mat(f"{name}_carrosserie", body_color, 0.35, metallic=0.15)
    m_glass = mat(f"{name}_vitres", (0.08, 0.12, 0.16), 0.12, metallic=0.4)
    m_tire = mat("pneu", (0.02, 0.02, 0.02), 0.9)
    m_hub = mat("enjoliveur", (0.75, 0.75, 0.78), 0.3, metallic=0.7)
    m_light = mat("phare", (1.0, 0.95, 0.75), 0.2, emission=(1.0, 0.9, 0.6), emission_strength=1.2)
    m_dark = mat(f"{name}_parechoc", (0.06, 0.06, 0.07), 0.6)
    m_red = mat("feu_arriere", (0.8, 0.08, 0.08), 0.3, emission=(0.8, 0.05, 0.05), emission_strength=0.8)
    O = (0, 0, 0)
    def L(o):
        o.parent = root
        o.location = (0, 0, 0)
        return o
    wagon = (variant == 2)
    L(pbox(f"{name}_caisse", O, (0, 0, 1.05), (3.5, 8.6, 1.15), 0.24, m_body, coll))
    if wagon:
        L(pbox(f"{name}_habitacle", O, (0, 0.5, 2.0), (3.2, 5.6, 1.05), 0.2, m_body, coll))
        L(pbox(f"{name}_vitres", O, (0, 0.5, 2.02), (3.26, 5.66, 0.72), 0.16, m_glass, coll))
        L(pbox(f"{name}_toit", O, (0, 0.5, 2.58), (3.1, 5.4, 0.12), 0.05, m_body, coll))
    else:
        L(pbox(f"{name}_habitacle", O, (0, 0.3, 2.0), (3.2, 4.4, 1.05), 0.2, m_body, coll))
        L(pbox(f"{name}_vitres", O, (0, 0.3, 2.02), (3.26, 4.46, 0.72), 0.16, m_glass, coll))
        L(pbox(f"{name}_toit", O, (0, 0.3, 2.58), (3.1, 4.2, 0.12), 0.05, m_body, coll))
    L(pbox(f"{name}_parechoc_av", O, (0, -4.36, 0.72), (3.4, 0.3, 0.55), 0.1, m_dark, coll))
    L(pbox(f"{name}_parechoc_ar", O, (0, 4.36, 0.72), (3.4, 0.3, 0.55), 0.1, m_dark, coll))
    for sx in (-1, 1):
        L(psphere(f"{name}_phare_{sx}", O, (1.15 * sx, -4.28, 1.18), (0.14, 0.12, 0.2), m_light, coll))
        L(psphere(f"{name}_feu_{sx}", O, (1.15 * sx, 4.3, 1.18), (0.14, 0.1, 0.18), m_red, coll))
        L(pbox(f"{name}_retro_{sx}", O, (1.82 * sx, -1.6, 2.05), (0.16, 0.3, 0.24), 0.04, m_body, coll))
    if variant == 1:  # galerie de toit
        for sx in (-1, 1):
            L(pbox(f"{name}_galerie_{sx}", O, (1.1 * sx, 0.3, 2.78), (0.12, 3.6, 0.14), 0.04, m_dark, coll))
        for i in range(4):
            L(pbox(f"{name}_barre_{i}", O, (0, -1.2 + i * 1.0, 2.78), (2.3, 0.12, 0.12), 0.04, m_dark, coll))
    if taxi:
        L(pbox(f"{name}_enseigne", O, (0, -0.4, 2.86), (1.1, 0.6, 0.34), 0.05,
               mat("enseigne_taxi", (0.98, 0.98, 0.95), 0.4, emission=(1, 1, 0.9), emission_strength=0.5), coll))
        t = text_mesh(f"{name}_enseigne_texte", "TAXI", 0.24, (0.9, 0.6, 0.0), coll)
        t.rotation_euler = (math.pi / 2, 0, 0)
        t.location = (0, -0.72, 2.86)
        t.parent = root
        if proverb and plaque_arriere:
            # VEH-02 (correction clavs 2026-12-31) : proverbe UNIQUEMENT a l'arriere,
            # panneau compact a l'emplacement de la plaque d'immatriculation,
            # deux lignes blanches sur noir bien lisibles, rien sur les portieres.
            L(pbox(f"{name}_plaque_arriere", O, (0, 4.44, 1.28), (2.3, 0.08, 0.92), 0.03,
                   mat("panneau_noir", (0.03, 0.03, 0.035), 0.9), coll))
            for j, line in enumerate(proverb):
                txt = text_mesh(f"{name}_proverbe_ar_{j}", line, 0.34, (0.96, 0.96, 0.94), coll, max_width=2.1)
                face_text(txt, 'rear')
                txt.location = (0, 4.50, 1.51 - j * 0.46)
                txt.parent = root
        elif proverb:
            # proverb = (ligne1, ligne2) facon TAXI_PHRASES du code source.
            # 1) panneau decoratif noir ARRIERE + texte blanc effet craie (demande utilisateur)
            L(pbox(f"{name}_panneau_arriere", O, (0, 4.34, 1.62), (3.3, 0.1, 1.0), 0.03,
                   mat("panneau_noir", (0.03, 0.03, 0.035), 0.9), coll))
            for j, line in enumerate(proverb):
                txt = text_mesh(f"{name}_proverbe_ar_{j}", line, 0.36, (0.96, 0.96, 0.94), coll, max_width=3.0)
                face_text(txt, 'rear')
                txt.location = (0, 4.41, 1.86 - j * 0.48)
                txt.parent = root
            # 2) plaques craie laterales comme dans douala-assets.ts (addChalkPlate)
            for side, sx in (('left', -1), ('right', 1)):
                L(pbox(f"{name}_plaque_{side}", O, (1.77 * sx, 0, 1.05), (0.06, 5.4, 1.0), 0.02,
                       mat("panneau_noir", (0.03, 0.03, 0.035), 0.9), coll))
                for j, line in enumerate(proverb):
                    txt = text_mesh(f"{name}_proverbe_{side}_{j}", line, 0.34, (0.96, 0.96, 0.94), coll, max_width=4.9)
                    face_text(txt, 'right' if sx > 0 else 'left')
                    txt.location = (1.81 * sx, 0, 1.28 - j * 0.46)
                    txt.parent = root
    wheels = {}
    for label, cx, cy in (("WheelFL", -1.32, -2.85), ("WheelFR", 1.32, -2.85),
                          ("WheelRL", -1.32, 2.85), ("WheelRR", 1.32, 2.85)):
        wheels[label] = _wheel(coll, root, f"{name}_{label}", (cx, cy, 0.68), 0.68, 0.44, m_tire, m_hub)
    return root, coll, wheels

def build_moto(name="Moto", collection=None):
    if collection is None:
        collection = bpy.context.scene.collection
    coll = bpy.data.collections.new(name)
    collection.children.link(coll)
    root = bpy.data.objects.new(name, None)
    coll.objects.link(root)
    m_body = mat(f"{name}_carrosserie", (0.1, 0.35, 0.7), 0.4, metallic=0.2)
    m_dark = mat(f"{name}_noir", (0.04, 0.04, 0.05), 0.6)
    m_tire = mat("pneu_moto", (0.02, 0.02, 0.02), 0.9)
    m_metal = mat("metal", (0.7, 0.7, 0.72), 0.3, metallic=0.7)
    O = (0, 0, 0)
    def L(o):
        o.parent = root
        o.location = (0, 0, 0)
        return o
    L(pbox(f"{name}_reservoir", O, (0, -0.3, 1.55), (0.62, 1.5, 0.55), 0.16, m_body, coll))
    L(pbox(f"{name}_selle", O, (0, 0.85, 1.62), (0.55, 1.3, 0.3), 0.1, m_dark, coll))
    L(pcyl(f"{name}_fourche", O, (0, -1.25, 1.25), 0.07, 1.9, m_metal, coll, rot=(0.5, 0, 0)))
    L(pcyl(f"{name}_guidon", O, (0, -1.5, 2.05), 0.055, 1.15, m_metal, coll, rot=(0, 0, math.pi / 2)))
    L(psphere(f"{name}_phare", O, (0, -1.42, 1.8), (0.2, 0.14, 0.24),
              mat("phare_moto", (1, 0.95, 0.75), 0.2, emission=(1, 0.9, 0.6), emission_strength=1.2), coll))
    L(pbox(f"{name}_gardeboue_ar", O, (0, 1.55, 1.25), (0.5, 0.9, 0.16), 0.05, m_body, coll, rot=(0.5, 0, 0)))
    wf = _wheel(coll, root, f"{name}_WheelF", (0, -1.55, 0.62), 0.62, 0.2, m_tire, m_metal)
    wr = _wheel(coll, root, f"{name}_WheelR", (0, 1.6, 0.62), 0.62, 0.24, m_tire, m_metal)
    return root, coll

def build_velo(name="Velo", collection=None):
    if collection is None:
        collection = bpy.context.scene.collection
    coll = bpy.data.collections.new(name)
    collection.children.link(coll)
    root = bpy.data.objects.new(name, None)
    coll.objects.link(root)
    m_frame = mat(f"{name}_cadre", (0.75, 0.15, 0.12), 0.4, metallic=0.3)
    m_dark = mat(f"{name}_noir", (0.04, 0.04, 0.05), 0.6)
    m_metal = mat("metal_velo", (0.7, 0.7, 0.72), 0.3, metallic=0.7)
    O = (0, 0, 0)
    def L(o):
        o.parent = root
        o.location = (0, 0, 0)
        return o
    # cadre : tubes inclines
    L(pcyl(f"{name}_tube_diag", O, (0, -0.15, 0.95), 0.06, 1.9, m_frame, coll, rot=(0.95, 0, 0)))
    L(pcyl(f"{name}_tube_sup", O, (0, -0.55, 1.42), 0.06, 1.5, m_frame, coll, rot=(math.pi / 2 - 0.12, 0, 0)))
    L(pcyl(f"{name}_tube_selle", O, (0, 0.55, 1.05), 0.06, 1.3, m_frame, coll, rot=(-0.35, 0, 0)))
    L(pcyl(f"{name}_fourche", O, (0, -1.2, 0.95), 0.05, 1.6, m_frame, coll, rot=(0.42, 0, 0)))
    L(pcyl(f"{name}_guidon", O, (0, -1.38, 1.68), 0.05, 1.0, m_metal, coll, rot=(0, 0, math.pi / 2)))
    L(pbox(f"{name}_selle", O, (0, 0.68, 1.68), (0.5, 0.65, 0.14), 0.05, m_dark, coll))
    L(pcyl(f"{name}_pedalier", O, (0, 0.05, 0.62), 0.16, 0.14, m_metal, coll, rot=(0, 0, math.pi / 2)))
    for label, cy in (("WheelF", -1.45), ("WheelR", 1.35)):
        pivot = bpy.data.objects.new(f"{name}_{label}", None)
        coll.objects.link(pivot)
        pivot.parent = root
        pivot.location = (0, cy, 0.74)
        ring = ptorus(f"{name}_{label}_jante", (0, cy, 0.74), (0, cy, 0.74), 0.68, 0.055, m_dark, coll, rot=(0, math.pi / 2, 0))
        ring.parent = pivot
        ring.location = (0, 0, 0)
        ring.rotation_euler = (0, math.pi / 2, 0)
        hub = pcyl(f"{name}_{label}_moyeu", (0, cy, 0.74), (0, cy, 0.74), 0.09, 0.12, m_metal, coll, rot=(0, math.pi / 2, 0))
        hub.parent = pivot
        hub.location = (0, 0, 0)
        hub.rotation_euler = (0, math.pi / 2, 0)
    return root, coll

# ---------------------------------------------------------------- rendu / scene
def reset_scene():
    bpy.ops.wm.read_factory_settings(use_empty=True)

def look_at(obj, target):
    obj.rotation_euler = (Vector(target) - obj.location).to_track_quat('-Z', 'Y').to_euler()

def add_camera(loc, target, lens=44, name="Camera"):
    cam_data = bpy.data.cameras.new(name)
    cam_data.lens = lens
    cam = bpy.data.objects.new(name, cam_data)
    bpy.context.scene.collection.objects.link(cam)
    cam.location = loc
    look_at(cam, target)
    bpy.context.scene.camera = cam
    return cam

def cloudy_sky(scene, strength=0.9):
    world = bpy.data.worlds.new("CielNuageux")
    scene.world = world
    world.use_nodes = True
    bg = world.node_tree.nodes["Background"]
    bg.inputs[0].default_value = (0.62, 0.72, 0.86, 1.0)
    bg.inputs[1].default_value = strength
    sun_data = bpy.data.lights.new("Soleil", 'SUN')
    sun_data.energy = 2.6
    sun_data.color = (1.0, 0.9, 0.75)
    sun_data.angle = 0.6
    sun = bpy.data.objects.new("Soleil", sun_data)
    scene.collection.objects.link(sun)
    sun.rotation_euler = (math.radians(52), math.radians(6), math.radians(-35))
    return sun

def ground_disc(radius=60, color=(0.55, 0.53, 0.5)):
    pcyl("Sol", (0, 0, 0), (0, 0, -0.06), radius, 0.1, mat("sol_preview", color, 0.95), None, vertices=48)

def setup_workbench(width=520, height=650, filepath=""):
    scene = bpy.context.scene
    scene.render.engine = 'BLENDER_WORKBENCH'
    scene.display.shading.light = 'STUDIO'
    scene.display.shading.color_type = 'MATERIAL'
    scene.display.shading.show_shadows = True
    scene.display.shading.show_cavity = True
    scene.display.shading.cavity_type = 'WORLD'
    scene.render.resolution_x = width
    scene.render.resolution_y = height
    scene.render.resolution_percentage = 100
    scene.render.image_settings.file_format = 'PNG'
    scene.render.filepath = filepath
    return scene

def setup_eevee(width=1080, height=1920, filepath=""):
    scene = bpy.context.scene
    scene.render.engine = 'BLENDER_EEVEE_NEXT'
    scene.render.resolution_x = width
    scene.render.resolution_y = height
    scene.render.resolution_percentage = 100
    scene.render.image_settings.file_format = 'PNG'
    scene.render.filepath = filepath
    return scene

def bbox_of(objects):
    mins = Vector((1e9, 1e9, 1e9))
    maxs = Vector((-1e9, -1e9, -1e9))
    dg = bpy.context.evaluated_depsgraph_get()
    for o in objects:
        if o.type not in ('MESH', 'FONT'):
            continue
        for corner in o.bound_box:
            w = o.matrix_world @ Vector(corner)
            mins = Vector(map(min, mins, w))
            maxs = Vector(map(max, maxs, w))
    return [round(maxs[i] - mins[i], 2) for i in range(3)], [round(v, 2) for v in mins], [round(v, 2) for v in maxs]
