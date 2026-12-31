import bpy, math, random, json, hashlib, subprocess, os
from pathlib import Path
from mathutils import Vector
from mathutils.bvhtree import BVHTree
from bpy_extras.object_utils import world_to_camera_view
p=Path(__file__).resolve().parent
bpy.ops.wm.open_mainfile(filepath=os.environ.get('E05_STAGE_BLEND',str(p.parent/'episode5-stage/Ekiee-E05-Stage.blend')))
s=bpy.context.scene
random.seed(409)
base=s.camera
old={o.name: [list(v) for v in o.matrix_world] for o in s.objects if 'feet_surface_z' in o}
assert len(old)==15
for c in bpy.data.collections:
 if 'EXTENSION' in c.name: c.hide_render=True;c.hide_viewport=True
c=bpy.data.collections.new('CITY_V2_ORIGINAL');s.collection.children.link(c)
def mat(n,col):
 m=bpy.data.materials.new(n);m.diffuse_color=(*col,1);m.use_nodes=True;m.node_tree.nodes.get('Principled BSDF').inputs['Base Color'].default_value=(*col,1);return m
palette=[mat('Façade '+str(i),v) for i,v in enumerate([(.08,.47,.52),(.91,.42,.18),(.86,.67,.27),(.51,.28,.59),(.20,.55,.31),(.87,.64,.56),(.24,.45,.69)])]
asphalt=mat('Asphalte',(.09,.11,.14)); trim=mat('Corniches',(.82,.77,.64)); glass=mat('Vitrages',(.035,.13,.22));roadline=mat('Jaune routier',(.96,.57,.03)); plan=mat('Feuillage',(.17,.5,.13)); black=mat('Enseigne SOCADEL',(.026,.11,.24));white=mat('Lettres',(.94,.94,.86))
buffers={}
def box(m,x,y,z,w,l,h):
 v,f=buffers.setdefault(m,([],[]));i=len(v)
 v.extend([(x+a*w/2,y+b*l/2,z+d*h/2) for d in (-1,1) for a,b in [(-1,-1),(1,-1),(1,1),(-1,1)]])
 f.extend(tuple(i+j for j in q) for q in [(3,2,1,0),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)])
def text(n,xyz,sz,yaw,m=white):
 d=bpy.data.curves.new(n,'FONT');d.body=n;d.size=sz;d.align_x='CENTER';d.align_y='CENTER';d.extrude=.016;d.materials.append(m);o=bpy.data.objects.new(n,d);c.objects.link(o);o.location=xyz;o.rotation_euler=(math.pi/2,0,yaw);return o
box(asphalt,0,-28.5,.07,12,33,.18)
for j in range(10):box(roadline,0,-14-3.1*j,.163,.12,1.52,.005)
for y in (-15,-41):
 for j in range(9):box(white,-4.8+1.2*j,y,.164,.63,1.06,.006)
for sign in (-1,1):
 box(trim,sign*7.65,-28.5,.09,3.3,33,.18)
 box(trim,sign*5.96,-28.5,.186,.12,33,.036)
 for i in range(6):
  y=-15.2-i*5.65; x=sign*(11.7+.35*(i%2)); depth=5.1; width=4.8; floors=[4,5,7,6,8,5][(i+(sign>0))%6];h=floors*1.52
  m=palette[(i*2+(sign>0))%len(palette)];edge=x-sign*(depth/2+.03); yaw=-sign*math.pi/2
  box(m,x,y,h/2,depth,width,h)
  box(trim,x,y,h+.12,depth+.26,width+.26,.25)
  box(m,x,y,h+.35,depth-.8,width-.75,.45)
  for level in range(1,floors):
   z=level*1.52+.64
   for j in (-1,0,1):
    yy=y+j*1.35;box(trim,edge,yy,z,.13,.91,1.03);box(glass,edge-sign*.08,yy,z,.06,.73,.85)
    if i%2==0 and j!=0:
     box(trim,edge-sign*.20,yy,z-.49,.46,1.04,.10)
     box(m,edge-sign*.41,yy,z-.30,.05,.96,.29)
   box(trim,edge,y,z-.67,.22,width+.08,.06)
  for j in (-1,1):box(glass,edge,y+j*1.02,1.3,.16,1.55,1.85)
  for j in range(8):box((trim if j%2 else m),edge-sign*.46,y+(j-3.5)*.49,2.38,.98,.46,.13)
  box(black,edge-sign*.1,y,2.88,.16,3.7,.80)
  name='SOCADEL' if i==2 and sign>0 else ('CAFÉ','MARCHÉ','BOULANGERIE','ATELIER','ÉPICERIE','LIBRAIRIE')[i]
  text(name,(edge-sign*.205,y,2.88),.51 if name=='SOCADEL' else .31,yaw)
  if name=='SOCADEL':
   box(black,edge-sign*.25,y,h+.60,.4,4.35,1.25)
   text(name,(edge-sign*.49,y,h+.60),.70,yaw)
   text('SOCADEL',(x,y-2.45,h+.55),.66,0)
  for j in (-1,1):
   box(trim,sign*8.46,y+j*1.92,.34,.52,.52,.30);box(plan,sign*8.46,y+j*1.92,.64,.46,.46,.42)
 for i in range(9):
  x=sign*(16+5*(i%3)); y=-10-6*(i//3)-1.4*(i%3);h=random.uniform(14,26);w=4.3;m=palette[(i+2)%7]
  box(m,x,y,h/2,w,w,h);box(trim,x,y,h+.13,w+.22,w+.22,.26)
  for z in range(2,int(h),2):
   for j in range(-1,2):
    box(glass,x-sign*(w/2+.01),y+j*1.12,z,.035,.74,1.02)
    box(glass,x+j*1.12,y-w/2-.012,z,.74,.035,1.02)
for m,(v,f) in buffers.items():
 mesh=bpy.data.meshes.new(m.name);mesh.from_pydata(v,[],f);mesh.update();o=bpy.data.objects.new('CITY_BATCH_'+m.name,mesh);c.objects.link(o);mesh.materials.append(m)
def bb(obs):
 pts=[o.matrix_world@Vector(v) for o in obs if o.type=='MESH' for v in o.bound_box]
 return [[min(p[i] for p in pts) for i in range(3)],[max(p[i] for p in pts) for i in range(3)]]
qa=[]
piv=('Pelvis','Spine','Neck','Head','HipL','HipR','KneeL','KneeR','AnkleL','AnkleR','ShoulderL','ShoulderR','ElbowL','ElbowR','WristL','WristR')
def spawn(n,file,x,y,z,hd,length,is_pnj):
 fp=p/'assets'/file; pre=set(bpy.data.objects);bpy.ops.import_scene.gltf(filepath=str(fp)); os=set(bpy.data.objects)-pre
 for o in os:
  for col in list(o.users_collection):col.objects.unlink(o)
  c.objects.link(o)
  if o.animation_data:o.animation_data_clear()
 top=[o for o in os if not o.parent]
 r=bpy.data.objects.new(n,None);c.objects.link(r)
 for o in top:o.parent=r
 bpy.context.view_layer.update();b=bb(os)
 k=length/((b[1][2]-b[0][2]) if is_pnj else max(b[1][j]-b[0][j] for j in (0,1)))
 r.scale=(k,)*3;r.rotation_euler.z=math.radians(hd);bpy.context.view_layer.update();b=bb(os)
 r.location=(x-(b[0][0]+b[1][0])/2,y-(b[0][1]+b[1][1])/2,z-b[0][2]);bpy.context.view_layer.update();b=bb(os)
 nodes=[o.name.split('.')[0] for o in os if o.type=='EMPTY']
 n_piv=sum(nodes.count(j)==1 for j in piv); assert not is_pnj or n_piv==16,(file,nodes)
 assert abs(b[0][2]-z)<1e-5
 qa.append(dict(name=n,asset=file,bounds=b,pivots=n_piv,floor=z,sha256=hashlib.sha256(fp.read_bytes()).hexdigest()))
for i in range(3):spawn(f'TAXI_V2_{i+1}',f'taxi_0{i+1}.glb',2.9 if i%2==0 else -2.9,-19.5-9*i,.16,4.25,4.4,False)
for i,col in enumerate(('bleue','rouge')):spawn(f'VOITURE_{col}',f'voiture_{col}.glb',-2.9 if i==0 else 2.9,-23-10*i,.16,0,3.9,False)
for i in range(2):spawn(f'MOTOTAXI_{i}', 'moto.glb', (-1)**i*5.26,-22-i*10,.16,0,2.1,False)
people=sorted((p/'assets').glob('pnj_*.glb'))
assert len(people)==6
for i,f in enumerate(people):spawn('CITY_PNJ_'+str(i),f.name,(-1)**i*7.35,-18-4*i,.18,(-1)**i*38,2.35,True)
for i,a in enumerate(qa):
 for b in qa[i+1:]:
  aa=a['bounds'];bb_=b['bounds']
  assert not all(min(aa[1][j],bb_[1][j])-max(aa[0][j],bb_[0][j])>.02 for j in range(3)),(a['name'],b['name'])
assert all([list(v) for v in s.objects[n].matrix_world]==m for n,m in old.items())
def camera(n,pos,target,lens):
 d=bpy.data.cameras.new(n);o=bpy.data.objects.new(n,d);c.objects.link(o);o.location=pos;o.rotation_euler=(Vector(target)-o.location).to_track_quat('-Z','Y').to_euler();d.lens=lens;d.clip_end=350;return o
cams=[camera('CITY_AERIEN',(0,-54,34),(0,-13,4),29),camera('CITY_RUE',(1,-44,4),(1,-10,4.4),25),camera('CITY_SOCADEL',(1,-26,5),(9,-26.5,4),26)]
for o in bpy.data.collections.get('08_SKY_DAY',[]).objects:o.hide_render=False
sun=bpy.data.objects.get('Ambient_sun'); sun.data.energy=2.2
s.render.engine='BLENDER_EEVEE_NEXT'
if hasattr(s,'eevee') and hasattr(s.eevee,'taa_render_samples'):s.eevee.taa_render_samples=16
s.render.resolution_x=540;s.render.resolution_y=960;s.render.resolution_percentage=100
s.camera=cams[0];bpy.context.view_layer.update()
dg=bpy.context.evaluated_depsgraph_get()
rays={}
for cam in cams:
 result=s.ray_cast(dg,cam.location,cam.rotation_euler.to_quaternion()@Vector((0,0,-1)),distance=200)
 rays[cam.name]=result[4].name if result[0] else None
bpy.ops.file.pack_all()
bpy.ops.wm.save_as_mainfile(filepath=str(p/'Ekiee-E05-City-V2.blend'))
(p/'city-qa.json').write_text(json.dumps(dict(base_unchanged_slots=len(old),actors=qa,pairwise_aabb='no overlap >0.02 in XYZ',cameras=[o.name for o in cams],center_ray_hits=rays,caveats=['static camera presets only','no audio','no final collision validation for animation']),indent=2))
if not os.environ.get('E05_SKIP_RENDER'):
 for cam in cams:
  s.camera=cam;s.render.filepath=str(p/'previews'/(cam.name+'.png'));bpy.ops.render.render(write_still=True)
