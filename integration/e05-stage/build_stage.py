"""Ekiee City E05 staging only. No dance actions, no narration/music, no final timings.
Run: blender -b -t 4 --python build_stage.py
"""
import bpy, math, json, os, random
from mathutils import Vector
from bpy_extras.object_utils import world_to_camera_view
from pathlib import Path
ROOT=Path(__file__).resolve().parent
A=ROOT/'assets';P=ROOT/'previews';P.mkdir(exist_ok=True)
bpy.ops.wm.read_factory_settings(use_empty=True)
scene=bpy.context.scene
# Separate editable ownership boundaries. Stage geometry never replaces source GLBs.
def collection(name):
 c=bpy.data.collections.new(name);scene.collection.children.link(c);return c
CITY=collection('01_CITY_PILOTE'); CAST=collection('02_CAST_SLOTS'); CROWD=collection('03_CROWD_SLOTS'); PROPS=collection('04_STAGE_PROPS'); FX=collection('05_FX_NON_COLLISION'); LIGHT=collection('06_LIGHT_RIG'); CAM=collection('07_CAMERAS'); SKY=collection('08_SKY_DAY')
def put(obj,coll):
 for co in list(obj.users_collection):co.objects.unlink(obj)
 coll.objects.link(obj)
 return obj
def imported(file,coll):
 before=set(bpy.data.objects);bpy.ops.import_scene.gltf(filepath=str(A/file));objs=list(set(bpy.data.objects)-before)
 for o in objs:put(o,coll)
 bpy.context.view_layer.update();return objs
def bounds(objs):
 pts=[o.matrix_world@Vector(v) for o in objs if o.type=='MESH' for v in o.bound_box]
 return [[min(p[i] for p in pts) for i in range(3)],[max(p[i] for p in pts) for i in range(3)]]
def empty(name,coll):
 o=bpy.data.objects.new(name,None);coll.objects.link(o);o.empty_display_size=.4;return o
city=imported('rue_pilote.glb',CITY);sky=imported('ciel_ekiee.glb',SKY)
# Correct road surface established by prior GLB QA, not assumed universal.
ROAD_Z=.16;STAGE_Z=.68
actor_rows=[];actor_objects={}
def actor(name,file,position,height,heading,coll):
 objs=imported(file,coll);b=bounds(objs);root=empty(name,coll)
 for o in objs:
  if o.parent not in objs:
   m=o.matrix_world.copy();o.parent=root;o.matrix_world=m
 s=height/(b[1][2]-b[0][2]);root.scale=(s,s,s);root.rotation_euler.z=heading
 root.location=(*position[:2],position[2]-s*b[0][2]);bpy.context.view_layer.update()
 b2=bounds(objs);root.location.x+=position[0]-(b2[0][0]+b2[1][0])/2;root.location.y+=position[1]-(b2[0][1]+b2[1][1])/2
 bpy.context.view_layer.update();b2=bounds(objs)
 root['asset_file']=file;root['feet_surface_z']=position[2];root['role']=name;root['animation_owner']='Terra / Sol, no animation here';actor_objects[name]=(root,objs)
 assert abs(b2[0][2]-position[2])<.001,(name,b2)
 actor_rows.append({'slot':name,'asset':file,'position':list(position),'height':height,'heading_deg':round(math.degrees(heading)), 'bounds':[[round(v,5) for v in p] for p in b2]})
 return root

def mat(name,c,emit=0):
 m=bpy.data.materials.new(name);m.diffuse_color=(*c,1);m.use_nodes=True
 bs=m.node_tree.nodes.get('Principled BSDF');bs.inputs['Base Color'].default_value=(*c,1);bs.inputs['Roughness'].default_value=.72
 if emit:bs.inputs['Emission Color'].default_value=(*c,1);bs.inputs['Emission Strength'].default_value=emit
 return m
wood=mat('Tribune_wood',(.32,.17,.08));blue=mat('Tribune_navy',(.025,.075,.19));gold=mat('Brass',(.72,.45,.12));dark=mat('Charcoal',(.025,.035,.05));grey=mat('Metal_grey',(.19,.22,.25));cream=mat('Cream',(.92,.9,.76));proxy=mat('PLACEHOLDER_NEUTRAL',(.28,.35,.42)); screen=mat('Power_screen',(.025,.075,.22),.6);screen_off=mat('Screen_off',(.015,.02,.025));green=mat('Cameroon_green',(.035,.36,.15));red=mat('Cameroon_red',(.75,.05,.06));yellow=mat('Cameroon_yellow',(.9,.65,.025));crack_mat=mat('Crack_overlay',(.035,.028,.023));
def box(name,pos,size,m,coll=PROPS,bevel=.025):
 bpy.ops.mesh.primitive_cube_add(size=1,location=pos);o=bpy.context.object;o.name=name;o.dimensions=size;bpy.ops.object.transform_apply(location=False,rotation=False,scale=True);o.data.materials.append(m);put(o,coll)
 if bevel:
  mod=o.modifiers.new('Soft_block_edge','BEVEL');mod.width=bevel;mod.segments=2
 return o

def cyl(name,pos,r,depth,m,coll=PROPS,rot=(0,0,0)):
 bpy.ops.mesh.primitive_cylinder_add(vertices=16,radius=r,depth=depth,location=pos,rotation=rot);o=bpy.context.object;o.name=name;o.data.materials.append(m);put(o,coll);return o

def text(name,string,pos,size,m,rotation=(math.pi/2,0,0),coll=PROPS):
 d=bpy.data.curves.new(name,'FONT');d.body=string;d.align_x='CENTER';d.align_y='CENTER';d.size=size;d.extrude=.003;d.materials.append(m);o=bpy.data.objects.new(name,d);coll.objects.link(o);o.location=pos;o.rotation_euler=rotation;return o
# Newly built reverse-angle backdrop on the south end only. The original pilot GLB remains unchanged.
EXT=collection('01B_CITY_REVERSE_EXTENSION')
backwall=[mat('Reverse_peach',(.64,.31,.23)),mat('Reverse_teal',(.12,.45,.44)),mat('Reverse_ochre',(.68,.47,.16)),mat('Reverse_lilac',(.36,.34,.58))]
background_road=mat('Road_extension',(.30,.35,.40));frame_mat=mat('Facade_trim',(.85,.76,.55));window=mat('Facade_windows',(.055,.105,.17));foliage=mat('Facade_foliage',(.15,.43,.20));plantmat=mat('Facade_planter',(.50,.25,.13))
box('South_extension_ground',(0,-17,-.01),(23,10,.18),background_road,EXT,0)
for i,(x,h) in enumerate(zip((-7.1,-2.35,2.35,7.1),(6.1,7.3,5.9,6.6))):
 c=backwall[i];box('Reverse_house_'+str(i),(x,-17,h/2),(4.5,4.9,h),c,EXT,.05)
 box('Reverse_roof_'+str(i),(x,-17,h+.12),(4.74,5.14,.24),frame_mat,EXT)
 box('Reverse_cornice_'+str(i),(x,-14.51,3.8),(4.54,.20,.16),frame_mat,EXT)
 for level in (2.9,4.65):
  for dx in (-1.25,1.25):
   box('Reverse_window_trim',(x+dx,-14.47,level),(.92,.10,1.27),frame_mat,EXT)
   box('Reverse_window',(x+dx,-14.40,level),(.74,.08,1.09),window,EXT)
 box('Reverse_door',(x,-14.41,1.05),(1.05,.10,2.0),window,EXT)
 for dx in (-1.7,1.7):box('Reverse_sign',(x+dx,-14.40,1.82),(.85,.12,.34),backwall[(i+2)%4],EXT)
 for k in range(5):box('Reverse_awning',(x-1.8+k*.9,-13.95,2.37),(.88,.9,.13),cream if k%2 else red,EXT)
 for dx in (-1.7,1.7):
  box('Reverse_planter',(x+dx,-13.3,.22),(.64,.59,.44),plantmat,EXT)
  bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=2,radius=.43,location=(x+dx,-13.3,.77));o=bpy.context.object;o.name='Reverse_shrub';o.data.materials.append(foliage);put(o,EXT)
# Stage top .68, stage front y=5.5, width 8.6. Contact surfaces remain untouched.
box('Stage_platform',(0,7.45,(ROAD_Z+STAGE_Z)/2),(8.6,3.8,STAGE_Z-ROAD_Z),blue)
box('Stage_deck',(0,7.45,STAGE_Z-.045),(8.5,3.7,.09),wood)
box('Stage_front_trim',(0,5.55,.47),(8.65,.12,.19),gold)
box('Stair_1',(0,5.1,.29),(2.0,.62,.26),blue)
box('Stair_2',(0,5.38,.42),(1.85,.58,.52),blue)
for i,m in enumerate([green,red,yellow]):box(f'Stage_flag_strip_{i}',(-.44+.44*i,5.465,.40),(.44,.07,.17),m)
# Podium in front of Macron, speech microphone stays in stage prop lane.
box('Podium_base',(-1.35,6.65,STAGE_Z+.12),(1.35,.8,.24),dark)
box('Podium_body',(-1.35,6.65,STAGE_Z+.72),(1.0,.64,1.05),blue)
box('Podium_top',(-1.35,6.65,STAGE_Z+1.30),(1.42,.88,.17),wood)
box('Podium_panel',(-1.35,6.18,STAGE_Z+.83),(1.08,.055,.85),blue)
text('Podium_ekiee','EKIEE CITY',(-1.35,6.145,STAGE_Z+.98),.16,cream)
cyl('Micro_stand',(-1.35,6.58,STAGE_Z+1.73),.035,.75,dark);cyl('Micro_head',(-1.35,6.60,STAGE_Z+2.10),.12,.28,dark,rot=(math.pi/2,0,0))
# Decorative back screen and two loudspeakers. No fabricated official insignia.
box('Screen_frame',(0,9.3,STAGE_Z+2.15),(4.9,.26,2.1),dark)
panel=box('Screen_powered',(0,9.145,STAGE_Z+2.15),(4.66,.025,1.88),screen,bevel=0)
board=text('Screen_ekiee','EKIEE CITY',(0,9.12,STAGE_Z+2.34),.49,cream)
sub=text('Screen_event','RENCONTRE POUR LA PAIX',(0,9.12,STAGE_Z+1.83),.19,cream)
for x in (-3.82,3.82):
 box('Speaker',(x,5.82,.16+.78),(.80,.64,1.56),dark)
 for y in (.63,1.12):cyl('Speaker_cone',(x,5.48,.16+y),.235,.07,grey,rot=(math.pi/2,0,0))
# Generator and phone, safe visual gag prop, no technical internals.
box('Generator_case',(4.92,7.3,.16+.47),(1.53,.85,.94),yellow)
box('Generator_control',(4.92,6.845,.72),(1.16,.06,.36),dark)
for x in (4.39,5.46):cyl('Generator_wheel',(x,7.3,.35),.24,.15,dark,rot=(0,math.pi/2,0))
box('Phone_stand',(4.75,6.15,.42),(.76,.55,.52),grey)
phone=box('Phone_BT',(4.75,6.15,.725),(.28,.46,.075),dark)
box('Phone_display',(4.75,6.15,.767),(.235,.40,.017),screen,bevel=.008)
# Stage cast and planned dance zones. Rest pose only.
actor('MACRON','macron.glb',(-1.35,7.52,STAGE_Z),3.12,0,CAST)
actor('HUNCHO','Huncho.glb',(-3.55,3.52,ROAD_Z),2.9,math.pi,CROWD)
# Céleste delivered by Leo (PR #17). Replace the earlier neutral stand-in with the real tested GLB.
actor('CELESTE','celeste.glb',(1.65,7.58,STAGE_Z),3.12,0,CAST)
from mathutils import Quaternion
def test_pivots(slot):
 _,objs=actor_objects[slot];names=['Pelvis','Spine','Neck','Head','HipL','HipR','KneeL','KneeR','AnkleL','AnkleR','ShoulderL','ShoulderR','ElbowL','ElbowR','WristL','WristR'];checks={}
 for name in names:
  obj=next(o for o in objs if o.name.split('.')[0]==name and o.type=='EMPTY');desc=[o for o in obj.children_recursive if o.type=='MESH'];assert desc
  mode=obj.rotation_mode;old_q=obj.rotation_quaternion.copy();old_e=obj.rotation_euler.copy();old_matrix=obj.matrix_basis.to_quaternion();before=[o.matrix_world.copy() for o in desc]
  obj.rotation_mode='QUATERNION';obj.rotation_quaternion=old_matrix@Quaternion((1,0,0),.3);bpy.context.view_layer.update()
  changed=sum(any(abs(a[r][c]-o.matrix_world[r][c])>1e-5 for r in range(4) for c in range(4)) for a,o in zip(before,desc));assert changed==len(desc),(slot,name,changed,len(desc)); checks[name]=changed
  obj.rotation_mode=mode
  if mode=='QUATERNION':obj.rotation_quaternion=old_q
  else:obj.rotation_euler=old_e
  bpy.context.view_layer.update()
 return checks
rig_qa={slot:test_pivots(slot) for slot in ('MACRON','CELESTE')}
row_assets=[('PAPATCHE','Papatche.glb'),('MIRACLE','miracle.glb'),('POKAM','pokam.glb'),('PNJ_COM_1','pnj_commercant.glb'),('PNJ_ELEVE_1','pnj_eleve.glb'),('PNJ_TAXI_1','pnj_taximan.glb'),('PNJ_VENDEUSE_1','pnj_vendeuse_beignets.glb'),('PNJ_COM_2','pnj_commercant.glb'),('PNJ_ELEVE_2','pnj_eleve.glb'),('PNJ_TAXI_2','pnj_taximan.glb'),('PNJ_VENDEUSE_2','pnj_vendeuse_beignets.glb'),('PNJ_ELEVE_3','pnj_eleve.glb')]
coords=[(-3.9,.3),(-1.28,.3),(1.28,.3),(3.9,.3),(-3.9,-3.3),(-1.28,-3.3),(1.28,-3.3),(3.9,-3.3),(-3.9,-6.9),(-1.28,-6.9),(1.28,-6.9),(3.9,-6.9)]
for k,((name,file),(x,y)) in enumerate(zip(row_assets,coords)):
 actor(name,file,(x,y,ROAD_Z),2.65+(.12 if k%3==0 else 0),math.pi+(.05 if k%2 else -.05),CROWD)
# FX meshes are geometry overlays, not physics/foot contact. Hide until the musical impact cue.
rng=random.Random(501);crack_objects=[]
def crack(points,width=.035):
 verts=[];faces=[]
 for i,(x,y) in enumerate(points):
  prev=Vector(points[max(0,i-1)]);nxt=Vector(points[min(len(points)-1,i+1)]);d=(nxt-prev).normalized();normal=Vector((-d.y,d.x))*width
  verts += [(x+normal.x,y+normal.y,ROAD_Z+.008),(x-normal.x,y-normal.y,ROAD_Z+.008)]
  if i:faces.append((2*i-2,2*i-1,2*i+1,2*i))
 mesh=bpy.data.meshes.new('Crack_strip');mesh.from_pydata(verts,[],faces);mesh.update();o=bpy.data.objects.new('Impact_crack',mesh);FX.objects.link(o);o.data.materials.append(crack_mat);o['no_collision']=True;crack_objects.append(o)
for x in (-2.2,0,2.2):
 crack([(x+rng.uniform(-.45,.45),-7+i*.65) for i in range(16)],.065)
 crack([(x,-3),(x+.7,-2.3),(x+1.2,-2.1),(x+1.9,-1.7)],.045)
# Camera and light rigs. All timings provisional; Sol owns the final word/beat table.
def camera(name,pos,target,lens):
 d=bpy.data.cameras.new(name);o=bpy.data.objects.new(name,d);CAM.objects.link(o);o.location=pos;o.rotation_euler=(Vector(target)-o.location).to_track_quat('-Z','Y').to_euler();d.lens=lens;d.clip_end=400;return o
cams={
 'S01_ESTABLISH':camera('S01_ESTABLISH',(0,-11.3,11.3),(0,6.0,2.7),25),
 'S02_DISCOURS':camera('S02_DISCOURS',(0,1.35,3.8),(.05,7.6,2.55),26),
 'S03_HUNCHO':camera('S03_HUNCHO',(-4.15,6.25,2.85),(-3.55,3.52,1.85),43),
 'S04_GENERATEUR':camera('S04_GENERATEUR',(6.0,4.2,2.45),(4.75,6.72,.84),34),
 'S05_COUPURE':camera('S05_COUPURE',(0,1.35,3.8),(.05,7.6,2.55),26),
 'S06_PIEDS':camera('S06_PIEDS',(.25,7.26,1.10),(-1.35,7.55,.92),45),
 'S07_DANSE_FOULE':camera('S07_DANSE_FOULE',(0.7,5.0,6.1),(0,-3.9,2.0),24),
 'S08_FINALE':camera('S08_FINALE',(0,-10.7,8.0),(0,4.1,2.4),25),
}
scene.render.resolution_x=540;scene.render.resolution_y=960;scene.render.resolution_percentage=100;scene.render.fps=30
scene.render.engine='BLENDER_EEVEE_NEXT'
if hasattr(scene,'eevee') and hasattr(scene.eevee,'taa_render_samples'):scene.eevee.taa_render_samples=16
scene.world=bpy.data.worlds.new('World');scene.world.use_nodes=True;bg=scene.world.node_tree.nodes.get('Background')
def light(name,typ,position,target,energy,color,size=5):
 d=bpy.data.lights.new(name,typ);o=bpy.data.objects.new(name,d);LIGHT.objects.link(o);o.location=position;o.rotation_euler=(Vector(target)-o.location).to_track_quat('-Z','Y').to_euler();d.energy=energy;d.color=color
 if typ=='AREA':d.shape='DISK';d.size=size
 return o
sun=light('Ambient_sun','SUN',(-8,-7,14),(0,5,0),2.2,(1,.89,.76));sun.data.angle=.13
fill=light('Ambient_fill','AREA',(0,-7,9),(0,4,0),900,(.55,.72,1),12)
spots=[light('Powered_stage_key','AREA',(-4.5,3.7,6.3),(0,7.4,2.2),1100,(1,.88,.65),4),light('Powered_stage_fill','AREA',(4.5,4.7,5.6),(0,7.4,2.2),700,(.72,.85,1),4)]

def lighting(preset,fx=False):
 day=preset=='day';off=preset=='blackout';sky_enabled=day
 for o in sky:o.hide_render=not sky_enabled
 bg.inputs['Color'].default_value=(.24,.42,.7,1) if day else (.06,.10,.22,1);bg.inputs['Strength'].default_value=.55 if day else .28
 sun.data.energy=2.2 if day else .32;fill.data.energy=900 if day else 230
 for i,s in enumerate(spots):s.data.energy=(0 if off else [1100,700][i])
 panel.data.materials[0]=screen_off if off else screen;board.hide_render=off;sub.hide_render=off
 for o in crack_objects:o.hide_render=not fx
 scene['lighting_preset']=preset;scene['stage_power']=not off;scene['crack_overlay']=fx
 bpy.context.view_layer.update()
# QA: contacts and actor pairwise rectangle overlap; all crowd actors road interior.
qa={'contacts':[],'overlaps':[],'camera_surfaces':[],'asset_count':len(list(A.glob('*.glb'))),'rig_pivots':rig_qa}
for a in actor_rows:
 b=a['bounds'];z=a['position'][2];off=abs(b[0][2]-z);qa['contacts'].append([a['slot'],off]);assert off<.002
 if z==ROAD_Z:assert b[0][0]>-6 and b[1][0]<6 and b[0][1]>-12 and b[1][1]<12,a
for i,a in enumerate(actor_rows):
 for b in actor_rows[i+1:]:
  aa=a['bounds'];bb=b['bounds'];ix=min(aa[1][0],bb[1][0])-max(aa[0][0],bb[0][0]);iy=min(aa[1][1],bb[1][1])-max(aa[0][1],bb[0][1]);iz=min(aa[1][2],bb[1][2])-max(aa[0][2],bb[0][2]);
  if min(ix,iy,iz)>.01:qa['overlaps'].append([a['slot'],b['slot'],ix,iy,iz])
assert not qa['overlaps'],qa['overlaps']
# Hero visibility in principal speech camera: head and upper torso centre project inside frame.
for key in ('S02_DISCOURS','S05_COUPURE'):
 cam=cams[key];scene.camera=cam;bpy.context.view_layer.update();
 for name in ['MACRON','CELESTE']:
  row=next(a for a in actor_rows if a['slot']==name);b=row['bounds'];head=Vector(((b[0][0]+b[1][0])/2,(b[0][1]+b[1][1])/2,b[1][2]-.30));uv=world_to_camera_view(scene,cam,head);qa['camera_surfaces'].append([key,name,round(uv.x,4),round(uv.y,4)]);assert uv.z>0 and 0<uv.x<1 and 0<uv.y<1,(key,name,list(uv))
# Save fully editable stage before previews. No real scene timings or animation baked.
scene['episode']='Ekiee City E05 image staging';scene['timings']='PROVISIONAL, wait for narration + provided musical extracts';scene['celeste']='Leo PR17 real asset; no animation baked';scene.camera=cams['S02_DISCOURS'];lighting('dusk',False)
scene.frame_start=1;scene.frame_end=240;scene.render.filepath='//previews/'
# GLB importer may select an old animation Action; preserve it as a datablock but detach/mute all tracks.
scene.frame_set(1);bpy.context.view_layer.update();all_objects=list(scene.objects);before={o.name:o.matrix_world.copy() for o in all_objects}
def matrix_delta(a,b):return max(abs(a[r][c]-b[r][c]) for r in range(4) for c in range(4))
for o in all_objects:
 ad=o.animation_data
 if not ad:continue
 pose=o.matrix_basis.copy()
 if ad.action:ad.action.use_fake_user=True;ad.action=None
 for tr in ad.nla_tracks:
  tr.mute=True
  for strip in tr.strips:
   if strip.action:strip.action.use_fake_user=True
 o.matrix_basis=pose
bpy.context.view_layer.update();after={o.name:o.matrix_world.copy() for o in all_objects};pose_error=max(matrix_delta(before[n],after[n]) for n in before);assert pose_error<1e-4
scene.frame_set(240);bpy.context.view_layer.update();frame_drift=max(matrix_delta(after[o.name],o.matrix_world) for o in all_objects);assert frame_drift<1e-4
scene.frame_set(1);bpy.context.view_layer.update();active=sum(bool(o.animation_data and (o.animation_data.action or any(not t.mute for t in o.animation_data.nla_tracks))) for o in all_objects);assert active==0
qa['inactive_imported_actions']={'retained_datablocks':len(bpy.data.actions),'active_objects':active,'pose_restore_error':pose_error,'frame_1_to_240_drift':frame_drift}
scene['animation_state']='All imported actions muted and detached; libraries retained. Terra owns new dance.'
bpy.ops.file.pack_all();bpy.ops.wm.save_as_mainfile(filepath=str(ROOT/'Ekiee-E05-Stage.blend'))
(ROOT/'stage-slots.json').write_text(json.dumps({'road_z':ROAD_Z,'stage_z':STAGE_Z,'cast':actor_rows,'cameras':list(cams),'cue_timing':'symbolic only','power_states':['day','dusk','blackout'],'crack_collision':False},indent=2))
(ROOT/'qa.json').write_text(json.dumps(qa,indent=2));print('QA',json.dumps({'actors':len(actor_rows),'overlap_count':len(qa['overlaps']),'max_contact_error':max(v for _,v in qa['contacts']),'hero_projection':qa['camera_surfaces']}),flush=True)
# Still review only: six distinct viewpoints. Use actual EEVEE lighting, no full render.
for key,preset,fx in [('S02_DISCOURS','dusk',False),('S05_COUPURE','blackout',False),('S07_DANSE_FOULE','dusk',True),('S04_GENERATEUR','blackout',False),('S03_HUNCHO','dusk',False),('S06_PIEDS','dusk',False),('S01_ESTABLISH','day',False),('S08_FINALE','dusk',True)]:
 if os.environ.get('E05_PREVIEW_KEYS') and key not in os.environ['E05_PREVIEW_KEYS'].split(','):continue
 scene.camera=cams[key];lighting(preset,fx);scene.render.filepath=str(P/(key+'.png'));bpy.ops.render.render(write_still=True);print('PREVIEW',key,flush=True)
