"""Approved correction: rear licence-style proverb plate only, full taxi reveal then optical/dolly zoom. Separate city scene."""
import bpy, json, os, math
from pathlib import Path
from mathutils import Vector, Matrix
from bpy_extras.object_utils import world_to_camera_view
p=Path(__file__).resolve().parent
bpy.ops.wm.open_mainfile(filepath=os.environ.get('E05_CITY_BLEND',str(p.parent/'episode5-city-v3/Ekiee-E05-City-V3-Day.blend')))
s=bpy.context.scene;c=bpy.data.collections.new('E05_TAXI_REAR_INSERT');s.collection.children.link(c)
def boxpts(objs,transform=None):return [((transform@o.matrix_world) if transform is not None else o.matrix_world)@Vector(v) for o in objs for v in o.bound_box]
def minmax(pts):return [[min(x[i] for x in pts) for i in range(3)],[max(x[i] for x in pts) for i in range(3)]]
def center(bb):return Vector([(bb[0][i]+bb[1][i])/2 for i in range(3)])
qa=[];roots=[]
for i in range(1,4):
 prefix=f'Taxi0{i}';r=bpy.data.objects[f'TAXI_V2_{i}'];roots.append(r);bpy.context.view_layer.update();inv=r.matrix_world.inverted();scale=r.matrix_world.to_scale().x
 rear=[bpy.data.objects[prefix+'_panneau_arriere'],bpy.data.objects[prefix+'_proverbe_ar_0'],bpy.data.objects[prefix+'_proverbe_ar_1']];bumper=bpy.data.objects[prefix+'_parechoc_ar'];old=minmax(boxpts(rear,inv));bump=minmax(boxpts([bumper],inv));oldc=center(old);bc=center(bump)
 # Compact plate centred on the rear bumper, rather than a banner across the rear window/doors.
 factor=1.11/((old[1][0]-old[0][0])*scale);assert .3<factor<1.2
 h=(old[1][2]-old[0][2])*factor;depth=(old[1][1]-old[0][1])*factor
 target=Vector((bc.x,bump[1][1]+depth/2+.018/scale,bc.z+.055/scale));xf=Matrix.Translation(target-factor*oldc)@Matrix.Scale(factor,4)
 for o in rear:o.matrix_world=r.matrix_world@xf@(inv@o.matrix_world)
 hidden=[]
 for o in r.children_recursive:
  if any(k in o.name for k in ('plaque_left','plaque_right','proverbe_left','proverbe_right')):
   o.hide_render=True;o.hide_set(True);hidden.append(o.name)
 bpy.context.view_layer.update();nb=minmax(boxpts(rear,inv));assert nb[0][1]>bump[1][1]+.005/scale,(i,nb,bump);assert abs(center(nb).x-bc.x)<.001
 qa.append({'taxi':r.name,'side_panels_hidden':hidden,'rear_plate_world_width':round((nb[1][0]-nb[0][0])*scale,5),'rear_plate_world_height':round((nb[1][2]-nb[0][2])*scale,5),'rear_clearance':round((nb[0][1]-bump[1][1])*scale,5),'rear_parent':rear[0].parent.name if rear[0].parent else None})
# Shot-specific traffic placement: move red car to other lane to clear the optical path.
red=bpy.data.objects['VOITURE_rouge'];red.location.x=-2.9
# Keep all other cars, crowd, streets, original models and lighting unchanged.
r=roots[2];bpy.context.view_layer.update();txt=[bpy.data.objects['Taxi03_proverbe_ar_0'],bpy.data.objects['Taxi03_proverbe_ar_1']];allvisible=[o for o in r.children_recursive if o.type=='MESH' and not o.hide_render];taxi_pts=boxpts(allvisible);text_pts=boxpts(txt);target=center(minmax(text_pts));body=center(minmax(taxi_pts));q=r.matrix_world.to_quaternion();rear=q@Vector((0,1,0));left=q@Vector((-1,0,0));
d=bpy.data.cameras.new('S_TAXI_REAR_ZOOM');cam=bpy.data.objects.new('S_TAXI_REAR_ZOOM',d);c.objects.link(cam);cam.parent=r;cam.matrix_parent_inverse=r.matrix_world.inverted();cam.rotation_mode='QUATERNION';d.sensor_fit='VERTICAL';d.sensor_height=24;d.clip_start=.05;d.clip_end=350
s.camera=cam;s.render.resolution_x=540;s.render.resolution_y=960;s.render.resolution_percentage=100;s.render.fps=30;s.frame_start=1;s.frame_end=48
# Full vehicle seen diagonally from the rear, then the lens travels to the plate.
startpos=target+rear*6.4+left*4.1+Vector((0,0,2.2));midpos=target+rear*3.8+left*1.5+Vector((0,0,1.15));endpos=target+rear*2.2+left*.09+Vector((0,0,.26))
def place(pos,look,lens):
 cam.location=pos;cam.rotation_quaternion=(look-pos).to_track_quat('-Z','Y');d.lens=lens;bpy.context.view_layer.update()
def proj(pts):
 uv=[world_to_camera_view(s,cam,v) for v in pts];return [min(v.x for v in uv),max(v.x for v in uv),min(v.y for v in uv),max(v.y for v in uv)]
def bestlens(pos,look,pts,lim):
 good=[]
 for lens in range(10,65):
  place(pos,look,lens);a=proj(pts)
  if a[0]>=lim and a[1]<=1-lim and a[2]>=lim and a[3]<=1-lim:good.append(lens)
 assert good,('no safe lens',pos);return float(max(good))
startlens=bestlens(startpos,body,taxi_pts,.075);endlens=bestlens(endpos,target,text_pts,.085)
print('lens',startlens,endlens,flush=True)
# The dolly move and optical zoom together make the plate readable without clipping either line.
for frame,position,look,lens in [(1,startpos,body,startlens),(18,midpos,(body+target)/2,(startlens+endlens)/2),(36,endpos,target,endlens),(48,endpos,target,endlens)]:
 place(position,look,lens);cam.keyframe_insert('location',frame=frame);cam.keyframe_insert('rotation_quaternion',frame=frame);d.keyframe_insert('lens',frame=frame)
for anim in (cam.animation_data.action,d.animation_data.action):
 for fc in anim.fcurves:
  for kp in fc.keyframe_points:kp.interpolation='BEZIER';kp.handle_left_type='AUTO_CLAMPED';kp.handle_right_type='AUTO_CLAMPED'
checks=[]
for f in (1,18,36,48):
 s.frame_set(f);bpy.context.view_layer.update();a=proj(taxi_pts if f==1 else text_pts);hit=s.ray_cast(bpy.context.evaluated_depsgraph_get(),cam.matrix_world.translation,(target-cam.matrix_world.translation).normalized(),distance=(target-cam.matrix_world.translation).length+.3);hitname=hit[4].name if hit[0] else None;checks.append({'frame':f,'lens':float(d.lens),'bbox_uv':a,'ray_to_plate':hitname});assert a[0]>.02 and a[1]<.98 and a[2]>.02 and a[3]<.98,(f,a);assert hitname and hitname.startswith('Taxi03'),(f,hitname)
s['taxi_rear_insert']='Rear licence plate only (all 3 taxicabs); shot-specific red car placement; 48f/30fps three-quarter rear to close-up, no final vehicle animation';s.frame_set(1)
(p/'qa-rear.json').write_text(json.dumps({'taxis':qa,'camera':checks,'duration_frames':48,'fps':30,'no_original_change':True},indent=2));print('QA_REAR',json.dumps({'taxi_qa':qa,'camera_qa':checks}),flush=True);bpy.ops.file.pack_all();bpy.ops.wm.save_as_mainfile(filepath=str(p/'E05-City-Taxi-Rear.blend'))
