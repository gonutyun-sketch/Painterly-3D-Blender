import bpy,sys,json
from pathlib import Path
D=Path(__file__).resolve().parent;P=D.parent
sys.path.insert(0,str(D))
from fracture import *
from camera import rig
bpy.ops.wm.read_factory_settings(use_empty=True)
s=bpy.context.scene;s.render.engine='BLENDER_EEVEE';s.render.fps=60;s.frame_end=360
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
from mathutils import Matrix,Euler,Quaternion,Vector
U=P/'Unity/Assets/RealityFracture'
basis=Matrix.Rotation(atan2(11,5),3,'X')
origin=Vector((0,0,6))
combined=([],[],[])
gamepack=([],[],[])
def extend(pack,pts,tris,uv):
 v,f,m=pack;start=len(v);v.extend(pts);f.extend(tuple(j+start for j in face) for face in tris);m.extend(uv)
samples=list(range(1,191))+[360]
for c in cells:
 x,y=c['center'];verts,faces,uv=geo(c)
 name='Plate_%02d'%c['id']
 ob=make(name,(verts,faces,uv),effects,(.076,.09,.13))
 ob.rotation_mode='QUATERNION';ob['release_s']=c['launch'];ob['return_s']=c['finish']
 fixed=[(x+a,y+b,z) for a,b,z in verts]
 extend(combined,[origin+basis@Vector(v) for v in fixed],[tri for tri in faces if uv[tri[0]][0]>=0],uv)
 gv,gf,gu=geo(c,3)
 extend(gamepack,[(x+a,-z,y+b) for a,b,z in gv],gf,gu)
 c['mesh']=dict(v=[dict(x=a,y=b,z=-z,u=r,w=t) for (a,b,z),(r,t) in zip(gv,gu)],indices=[i for tri in gf for i in reversed(tri)])
 keys=[]
 for f in samples:
  pos,angles,factor=pose(c,(f-1)/60)
  rot=Euler(angles).to_quaternion()
  ob.location=origin+basis@Vector((x+pos[0],y+pos[1],pos[2]))
  ob.rotation_quaternion=basis.to_quaternion()@rot
  for prop in ('location','rotation_quaternion'):ob.keyframe_insert(data_path=prop,frame=f)
  keys.append(dict(f=f,p=[round(v,6) for v in (pos[0],pos[1],-pos[2])],q=[round(v,7) for v in (-rot.x,-rot.y,rot.z,rot.w)],a=round(factor,6)))
 c['keys']=keys
 for lay in ob.animation_data.action.layers:
  for strip in lay.strips:
   for bag in strip.channelbags:
    for fc in bag.fcurves:
     for key in fc.keyframe_points:key.interpolation='LINEAR'
void=make('Chasm',combined,effects,(.002,.004,.011))
void.display_type='WIRE';void.hide_render=True;void.hide_set(True)
(U/'Partition.json').write_text(json.dumps(dict(cells=cells),separators=(',',':')))
pack={'RealityFracture':gamepack,'FractureShard':([(a,-z,b) for a,b,z in gv],gf,gu),'EnergyRibbon':([(-.08,0,-1),(.08,0,-1),(.08,0,1),(-.08,0,1)],quad[1],quad[2])}
colors=[(.01,.01,.02),(.03,.05,.09),(.31,.32,.45)]
pack['ParticleQuad']=quad
pack['DistortionMesh']=([(-2.4,0,-5.4),(2.4,0,-5.4),(2.4,0,5.4),(-2.4,0,5.4)],quad[1],quad[2])
for n,geo in pack.items():
 o=make(n,geo,game,colors[2]);o.select_set(True);bpy.context.view_layer.objects.active=o
 bpy.ops.export_scene.fbx(filepath=str(P/'Unity/Assets/RealityFracture/Meshes'/(n+'.fbx')),object_types={'MESH'},axis_forward='-Z',axis_up='Y',use_selection=True,use_triangles=True,bake_anim=False)
 o.select_set(False);o.hide_set(True);o.hide_render=True
for f,n in [(1,'Tension'),(31,'Hold'),(34,'First cut'),(58,'Break'),(106,'Second pull'),(169,'Close'),(184,'Seal'),(223,'Echo')]:s.timeline_markers.new(n,frame=f)
for file in D.iterdir():
 if file.suffix in ['.py','.vert','.frag']:bpy.data.texts.new(file.name).write(file.read_text('utf8'))
s.frame_set(84)
for a in bpy.context.screen.areas:
 if a.type=='VIEW_3D':a.spaces.active.region_3d.view_perspective='CAMERA';a.spaces.active.shading.color_type='MATERIAL'
bpy.context.preferences.filepaths.save_version=0
bpy.ops.wm.save_as_mainfile(filepath=str(P/'RealityFracture.blend'),compress=True)
