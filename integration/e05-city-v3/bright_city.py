"""Daylight polish and detailed skyline on verified CITY-V2. Separate variant; no source overwrite."""
import bpy, math, json, os
from pathlib import Path
from mathutils import Vector
p=Path(__file__).resolve().parent
bpy.ops.wm.open_mainfile(filepath=os.environ.get('E05_CITY_V2_BLEND',str(p/'Ekiee-E05-City-V2.blend')))
s=bpy.context.scene
# Preserve character/vehicle base transforms and camera locations. No physics or animation changes.
slot_before={o.name: [list(v) for v in o.matrix_world] for o in s.objects if 'feet_surface_z' in o}
col=bpy.data.collections.new('CITY_V3_DAY_SKYLINE');s.collection.children.link(col)
def mat(name,c):
 m=bpy.data.materials.new(name);m.diffuse_color=(*c,1);m.use_nodes=True;bs=m.node_tree.nodes.get('Principled BSDF');bs.inputs['Base Color'].default_value=(*c,1);bs.inputs['Roughness'].default_value=.68;return m
cream=mat('V3 sky tower trim',(.87,.86,.75));blues=[mat('V3 window azure',(.12,.34,.64)),mat('V3 window indigo',(.07,.22,.46)),mat('V3 window pale blue',(.28,.53,.76))]
facades=[mat('V3 tower ivory',(.84,.88,.90)),mat('V3 tower pastel sky',(.37,.60,.82)),mat('V3 tower sand',(.86,.74,.43)),mat('V3 tower mint',(.43,.71,.64)),mat('V3 tower light coral',(.87,.52,.45)),mat('V3 tower lavender',(.61,.53,.76)),mat('V3 tower blue',(.53,.71,.88)),mat('V3 tower pearl',(.92,.89,.76))]
buffers={}
def box(m,x,y,z,w,l,h):
 v,f=buffers.setdefault(m,([],[]));i=len(v);v.extend([(x+a*w/2,y+b*l/2,z+d*h/2) for d in (-1,1) for a,b in [(-1,-1),(1,-1),(1,1),(-1,1)]]); f.extend(tuple(i+j for j in q) for q in [(3,2,1,0),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)])
def bbox(o):
 pts=[o.matrix_world@Vector(v) for v in o.bound_box];return [(min(v[i] for v in pts),max(v[i] for v in pts)) for i in range(3)]
towers=sorted([o for o in bpy.data.collections['01_CITY_PILOTE'].objects if o.type=='MESH' and o.name.startswith('Tour')],key=lambda o:o.name);assert len(towers)==8
count=0
for k,o in enumerate(towers):
 ((x0,x1),(y0,y1),(z0,z1))=bbox(o);w=x1-x0;l=y1-y0;xx=(x0+x1)/2;yy=(y0+y1)/2
 # Material override only on the editable copy; original GLB and V2 remain unchanged.
 o.data=o.data.copy();o.data.materials.clear();o.data.materials.append(facades[k%len(facades)])
 z=z0+2.25;floor=0
 while z<z1-1.0:
  for j in range(4):
   x=x0+(j+.5)*w/4;y=y0+(j+.5)*l/4;m=blues[(floor+j+k)%3]
   box(m,x,y0-.035,z,w/4*.65,.06,1.30);box(m,x,y1+.035,z,w/4*.65,.06,1.30)
   box(m,x0-.035,y,z,.06,l/4*.65,1.30);box(m,x1+.035,y,z,.06,l/4*.65,1.30);count+=4
  if floor%4==3:
   box(cream,xx,yy,z-.88,w+.12,l+.12,.11)
  z+=2.05;floor+=1
 box(cream,xx,yy,z1+.12,w+.28,l+.28,.24)
for m,(v,f) in buffers.items():
 mesh=bpy.data.meshes.new(m.name);mesh.from_pydata(v,[],f);mesh.update();o=bpy.data.objects.new('V3_BATCH_'+m.name,mesh);col.objects.link(o);mesh.materials.append(m)
# Daylight for aerial opening only. Retain independent stage blackout rig from V2.
for o in bpy.data.collections['08_SKY_DAY'].objects:o.hide_render=False
bg=s.world.node_tree.nodes.get('Background');bg.inputs['Color'].default_value=(.32,.52,.78,1);bg.inputs['Strength'].default_value=.8
sun=bpy.data.objects['Ambient_sun'];sun.data.energy=3.0;sun.data.color=(1,.95,.87);sun.data.angle=.22;sun.location=(0,-32,60);sun.rotation_euler=(Vector((0,0,0))-sun.location).to_track_quat('-Z','Y').to_euler()
def area(name,pos,target,power,size,color):
 d=bpy.data.lights.new(name,'AREA');d.shape='DISK';d.energy=power;d.size=size;d.color=color;o=bpy.data.objects.new(name,d);col.objects.link(o);o.location=pos;o.rotation_euler=(Vector(target)-o.location).to_track_quat('-Z','Y').to_euler();return o
area('DAY_avenue_fill_south',(0,-32,24),(0,-26,1),14500,24,(.75,.87,1));area('DAY_avenue_fill_north',(0,-10,21),(0,3,1),12500,22,(.89,.94,1));area('DAY_skyline_fill',(0,20,45),(0,25,15),16000,30,(1,.94,.85))
s['city_v3_day']='Aerial daytime only; deactivate DAY_* lights and use stage lighting preset at blackout';s.camera=bpy.data.objects['CITY_AERIEN'];s.render.engine='BLENDER_EEVEE_NEXT';s.render.resolution_x=540;s.render.resolution_y=960;s.render.resolution_percentage=100
if hasattr(s,'eevee') and hasattr(s.eevee,'taa_render_samples'):s.eevee.taa_render_samples=8
bpy.context.view_layer.update();assert all([list(v) for v in s.objects[n].matrix_world]==m for n,m in slot_before.items());q={'base_slots_unchanged':len(slot_before),'detailed_original_towers':len(towers),'individual_window_panes':count,'new_day_lights':3,'camera':s.camera.name,'preserves_city_v2':True,'audio':False};print('V3_QA',json.dumps(q),flush=True);(p/'qa-v3.json').write_text(json.dumps(q,indent=2));bpy.ops.file.pack_all();bpy.ops.wm.save_as_mainfile(filepath=str(p/'Ekiee-E05-City-V3-Day.blend'))
