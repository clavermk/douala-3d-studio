"""E05 taxi slogan insert: real PR4 text geometry, optical zoom, camera rig follows taxi. Separate city scene."""
import bpy, json, os, math
from pathlib import Path
from mathutils import Vector
from bpy_extras.object_utils import world_to_camera_view
p=Path(__file__).resolve().parent
bpy.ops.wm.open_mainfile(filepath=os.environ.get('E05_CITY_BLEND',str(p.parent/'episode5-city-v3/Ekiee-E05-City-V3-Day.blend')))
s=bpy.context.scene
r=bpy.data.objects['TAXI_V2_3'];names=['Taxi03_proverbe_left_0','Taxi03_proverbe_left_1'];objs=[bpy.data.objects[n] for n in names];assert all(o in r.children_recursive for o in objs)
bpy.context.view_layer.update();pts=[o.matrix_world@Vector(v) for o in objs for v in o.bound_box];target=Vector(tuple((min(v[i] for v in pts)+max(v[i] for v in pts))/2 for i in range(3)))
# Camera moves with taxi, facing actual left-side black proverb plate. No copied/recreated slogan text.
c=bpy.data.collections.new('E05_TAXI_SLOGAN_INSERT');s.collection.children.link(c)
foc=bpy.data.objects.new('Taxi03_slogan_target',None);c.objects.link(foc);foc.location=target;foc.parent=r;foc.matrix_parent_inverse=r.matrix_world.inverted()
normal=(r.matrix_world.to_quaternion()@Vector((-1,0,0))).normalized();pos=target+normal*3.4+Vector((0,0,.33));d=bpy.data.cameras.new('S_TAXI_SLOGAN_ZOOM');cam=bpy.data.objects.new('S_TAXI_SLOGAN_ZOOM',d);c.objects.link(cam);cam.location=pos;cam.rotation_euler=(target-pos).to_track_quat('-Z','Y').to_euler();cam.parent=r;cam.matrix_parent_inverse=r.matrix_world.inverted();d.sensor_fit='VERTICAL';d.sensor_height=24;d.clip_start=.05;d.clip_end=350
s.camera=cam;s.render.resolution_x=540;s.render.resolution_y=960;s.render.resolution_percentage=100;s.render.fps=30;s.frame_start=1;s.frame_end=42;bpy.context.view_layer.update()
def proj(lens):
 d.lens=lens;bpy.context.view_layer.update();uv=[world_to_camera_view(s,cam,v) for v in pts];return [min(v.x for v in uv),max(v.x for v in uv),min(v.y for v in uv),max(v.y for v in uv),min(v.z for v in uv)]
start=14.;valid=[]
for lens in range(23,66):
 a=proj(lens)
 if a[0]>=.075 and a[1]<=.925 and a[2]>=.08 and a[3]<=.92 and a[4]>0:valid.append(lens)
assert valid,'no safe lens range';end=float(max(valid));a=proj(start);b=proj(end);assert end>start+5 and all(0<=v<=1 for v in b[:4]),(start,end,a,b)
# Smooth optical focal-length animation; hold the readable slogan for final frames.
for frame,lens in ((1,start),(30,end),(42,end)):
 d.lens=lens;d.keyframe_insert('lens',frame=frame,group='Optical zoom')
for fc in d.animation_data.action.fcurves:
 for kp in fc.keyframe_points:kp.interpolation='BEZIER';kp.handle_left_type='AUTO_CLAMPED';kp.handle_right_type='AUTO_CLAMPED'
# Verify image projection and central line-of-sight to the mesh at endpoints. The plate may be hit first if its surface is flush.
checks=[]
for f in (1,15,30,42):
 s.frame_set(f);bpy.context.view_layer.update();uv=[world_to_camera_view(s,cam,v) for v in pts];m=[min(v.x for v in uv),max(v.x for v in uv),min(v.y for v in uv),max(v.y for v in uv)];assert m[0]>.04 and m[1]<.96 and m[2]>.04 and m[3]<.96
 result=s.ray_cast(bpy.context.evaluated_depsgraph_get(),cam.matrix_world.translation,(target-cam.matrix_world.translation).normalized(),distance=(target-cam.matrix_world.translation).length+.3);hit=result[4].name if result[0] else None;checks.append({'frame':f,'lens_mm':float(d.lens),'text_bounds_uv':m,'center_hit':hit});assert hit and ('Taxi03' in hit),hit
s['slogan_insert']='Taxi03 optical zoom 42f/30fps, original left-side proverb mesh; final placement provisional';s.frame_set(30);s.render.filepath='//previews/';bpy.ops.file.pack_all();bpy.ops.wm.save_as_mainfile(filepath=str(p/'E05-City-Taxi-Zoom.blend'));(p/'taxi-zoom-qa.json').write_text(json.dumps({'text_objects':names,'lens_start_mm':start,'lens_end_mm':end,'fps':30,'frames':42,'checks':checks,'taxi_parent':r.name},indent=2));print('TAXI_ZOOM_QA',json.dumps(checks),flush=True)
