"""Re-rend les vues multi-angles de chaque asset depuis son source.blend,
avec un cadrage calcule depuis ses dimensions (asset.json), puis compose
preview.png (grille 2x2). A lancer hors Blender pour la composition PIL,
et dans Blender pour les rendus : ce script detecte le contexte.

Usage Blender : blender -b --python render_previews.py -- --only asset_id,...
Usage Python  : python3 render_previews.py --compose
"""
import os
import sys
import json
import math

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ASSETS_DIR = os.path.join(ROOT, "assets")

def list_assets():
    out = []
    for cat in sorted(os.listdir(ASSETS_DIR)):
        cdir = os.path.join(ASSETS_DIR, cat)
        if not os.path.isdir(cdir):
            continue
        for aid in sorted(os.listdir(cdir)):
            adir = os.path.join(cdir, aid)
            if os.path.exists(os.path.join(adir, "asset.json")):
                out.append((cat, aid, adir))
    return out

def compose():
    from PIL import Image
    for _cat, aid, adir in list_assets():
        views = []
        for label in ("face", "troisquart", "profil", "dos"):
            p = os.path.join(adir, f"view_{label}.png")
            if not os.path.exists(p):
                views = None
                break
            views.append(Image.open(p).convert("RGB"))
        if views is None:
            print("COMPOSE SKIP", aid)
            continue
        w, h = views[0].size
        sheet = Image.new("RGB", (w * 2, h * 2), (20, 20, 24))
        for i, img in enumerate(views):
            sheet.paste(img, ((i % 2) * w, (i // 2) * h))
        sheet.save(os.path.join(adir, "preview.png"))
        print("PREVIEW OK", aid)

def render():
    import bpy
    sys.path.append(os.path.dirname(os.path.abspath(__file__)))
    import studio_lib as S
    argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    only = None
    if "--only" in argv:
        only = set(argv[argv.index("--only") + 1].split(","))
    for _cat, aid, adir in list_assets():
        if only and aid not in only:
            continue
        meta = json.load(open(os.path.join(adir, "asset.json"), encoding="utf-8"))
        dims = meta["dimensions"]
        bpy.ops.wm.open_mainfile(filepath=os.path.join(adir, "source.blend"))
        scene = bpy.context.scene
        # couleurs viewport depuis les materiaux (au cas ou)
        for m in bpy.data.materials:
            if m.use_nodes:
                try:
                    c = m.node_tree.nodes["Principled BSDF"].inputs["Base Color"].default_value
                    m.diffuse_color = (c[0], c[1], c[2], c[3])
                except Exception:
                    pass
        dist = max(dims[0], dims[1]) * 1.55 + 5
        tz = dims[2] * 0.45
        S.cloudy_sky(scene)
        S.ground_disc(dist * 2.4)
        S.setup_workbench(520, 650)
        views = {
            "face": ((0, -dist, tz + dist * 0.10), 44),
            "troisquart": ((-dist * 0.68, -dist * 0.68, tz + dist * 0.38), 44),
            "profil": ((-dist, 0, tz + dist * 0.10), 44),
            "dos": ((0, dist, tz + dist * 0.10), 44),
        }
        cam = None
        for label, (loc, lens) in views.items():
            if cam is None:
                cam = S.add_camera(loc, (0, 0, tz), lens=lens)
            else:
                cam.location = loc
                S.look_at(cam, (0, 0, tz))
            scene.render.filepath = os.path.join(adir, f"view_{label}.png")
            bpy.ops.render.render(write_still=True)
        print("VIEWS OK", aid)

if "--compose" in sys.argv:
    compose()
else:
    render()
print("RENDER_PREVIEWS DONE")
