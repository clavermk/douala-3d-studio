import bpy
import sys
import os

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.append(os.path.join(ROOT, "tools"))
import studio_lib as S

bpy.ops.wm.open_mainfile(filepath=os.path.join(ROOT, "assets", "vehicles", "taxi_01", "source.blend"))
scene = bpy.context.scene
for n in ('Taxi01_WheelFL', 'Taxi01_WheelFR'):
    bpy.data.objects[n].rotation_euler = (0, 0, 0.45)  # direction
for n in ('Taxi01_WheelFL', 'Taxi01_WheelFR', 'Taxi01_WheelRL', 'Taxi01_WheelRR'):
    for ch in bpy.data.objects[n].children:
        ch.rotation_euler.z += 0.9  # roulement (mode YXZ : Z = essieu local)
S.cloudy_sky(scene)
S.ground_disc(40)
S.setup_workbench(640, 480)
S.add_camera((-7.5, -8.5, 2.2), (0, 0, 1.2), lens=42)
scene.render.filepath = os.path.join(ROOT, "assets", "vehicles", "taxi_01", "roues_test.png")
bpy.ops.render.render(write_still=True)
print("WHEEL TEST OK")
