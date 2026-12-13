import bpy,sys,json
from pathlib import Path
D=Path(__file__).resolve().parent;P=D.parent
sys.path.insert(0,str(D))
from fracture import *
from camera import rig
bpy.ops.wm.read_factory_settings(use_empty=True)
s=bpy.context.scene;s.render.engine='BLENDER_EEVEE';s.render.fps=60;s.frame_end=900
s.render.resolution_x=2160;s.render.resolution_y=3840;s.render.resolution_percentage=100
s.world=bpy.data.worlds.new('Graphite');s.world.color=(.014,.015,.018)
rig(bpy,s)
def collection(n):
 c=bpy.data.collections.new(n);s.collection.children.link(c);return c
effects=collection('Rupture');game=collection('Exports');floor=collection('Stage')
def make(n,pack,col,color):
 p,f,uv=pack
 me=bpy.data.meshes.new(n);me.from_pydata(p,[],f);me.update()
 layer=me.uv_layers.new()
 for l in me.loops:layer.data[l.index].uv=uv[l.vertex_index]
 o=bpy.data.objects.new(n,me);col.objects.link(o)
 m=bpy.data.materials.new(n);m.diffuse_color=(*color,1);m.use_nodes=True
 b=m.node_tree.nodes.get('Principled BSDF');b.inputs[0].default_value=(*color,1)
 b.inputs['Emission Color'].default_value=(*color,1);b.inputs['Emission Strength'].default_value=1.3
 me.materials.append(m);return o
quad=([(-1,-1,0),(1,-1,0),(1,1,0),(-1,1,0)],[(0,1,2,3)],[(0,0),(1,0),(1,1),(0,1)])
ground=make('Ground',quad,floor,(.014,.015,.018));ground.scale=(180,180,1)
hero=geometry(8)
colors=[(.002,.001,.005),(.131,.031,.36),(.56,.28,1),(.45,.22,.89),(.53,.32,1),(.10,.07,.19),(.45,.13,.98),(.71,.37,1)]
objects={}
for (n,geo),col in zip(hero.items(),colors):
 o=make(n,geo,effects,col);objects[n]=o;o.shape_key_add(name='Open pose')
 o['Energy']=1.;o['Seed']=len(objects)
frames=sorted(set([1,120,121,122,240,241,242,243,244,246,835,900]+list(range(90,870,6))+list(range(90,198,3))))
for ix,f in enumerate(frames):
 for n,(p,_,_) in geometry((f-1)/60).items():
  o=objects[n];key=o.shape_key_add(name='Pose %04d'%f,from_mix=False)
  key.data.foreach_set('co',[v for point in p for v in point])
  for h in range(max(ix-1,0),min(len(frames),ix+2)):
   key.value=float(ix==h);key.keyframe_insert(data_path='value',frame=frames[h])
for o in objects.values():
 act=o.data.shape_keys.animation_data.action
 for lay in act.layers:
  for strip in lay.strips:
   for bag in strip.channelbags:
    for fc in bag.fcurves:
     for k in fc.keyframe_points:k.interpolation='LINEAR'
# Game meshes use local pivots. UV.y stores the axial coordinate on the slit.
pack={}
for n,group in [('RealityFracture','Chasm'),('FractureShard','Facets'),('EnergyRibbon','Veil')]:
 v,faces,uv=hero[group];count={'Chasm':len(v),'Facets':15,'Veil':48}[group]
 vec=[(x,.910366*y-.413803*(z-6),.413803*y+.910366*(z-6)) for x,y,z in v[:count]]
 if group!='Chasm':
  center=[sum(row[j] for row in vec)/count for j in range(3)]
  vec=[tuple(q-r for q,r in zip(row,center)) for row in vec]
 pack[n]=(vec,[f for f in faces if max(f)<count],uv[:count])
pack['ParticleQuad']=quad
pack['DistortionMesh']=([(-2.4,0,-5.4),(2.4,0,-5.4),(2.4,0,5.4),(-2.4,0,5.4)],quad[1],quad[2])
for n,geo in pack.items():
 o=make(n,geo,game,colors[2]);o.select_set(True);bpy.context.view_layer.objects.active=o
 bpy.ops.export_scene.fbx(filepath=str(P/'Unity/Assets/RealityFractureV2/Meshes'/(n+'.fbx')),object_types={'MESH'},axis_forward='-Z',axis_up='Y',use_selection=True,use_triangles=True,bake_anim=False)
 o.select_set(False);o.hide_set(True);o.hide_render=True
for f,n in [(1,'Blank'),(31,'Pressure'),(91,'First cut'),(151,'Rupture'),(181,'Open'),(301,'Drift'),(541,'Unstable'),(661,'Reclaim'),(781,'Join'),(841,'Seal')]:s.timeline_markers.new(n,frame=f)
for file in D.iterdir():
 if file.suffix in ['.py','.vert','.frag']:bpy.data.texts.new(file.name).write(file.read_text('utf8'))
s.frame_set(481)
for a in bpy.context.screen.areas:
 if a.type=='VIEW_3D':a.spaces.active.region_3d.view_perspective='CAMERA';a.spaces.active.shading.color_type='MATERIAL'
bpy.context.preferences.filepaths.save_version=0
bpy.ops.wm.save_as_mainfile(filepath=str(P/'RealityFracture_V2.blend'),compress=True)
