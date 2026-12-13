import bpy,math
from math import sin,cos,pi
from mathutils import Vector
from pathlib import Path
D=Path(__file__).resolve().parent
P=D.parent
bpy.ops.wm.read_factory_settings(use_empty=True)
s=bpy.context.scene
s.render.engine='BLENDER_EEVEE'
s.render.fps=60
s.frame_end=900
s.render.resolution_x=2160
s.render.resolution_y=3840
s.render.resolution_percentage=100
s.world=bpy.data.worlds.new('Slate')
s.world.color=(.038,.04,.047)
def link(name,data):
    o=bpy.data.objects.new(name,data)
    s.collection.objects.link(o)
    return o
def dome(name,N,M,radius):
    vertices=[]
    faces=[]
    uv=[]
    for j in range(M+1):
        phi=pi*.5*j/M
        for i in range(N+1):
            a=(i/N-.5)*2*pi
            vertices.append((radius*cos(phi)*cos(a),radius*cos(phi)*sin(a),radius*sin(phi)))
            uv.append((i/N,j/M))
            k=len(vertices)-1
            if i*j:
                faces.append((k-N-2,k-N-1,k,k-1) if j<M else (k-N-2,k-N-1,k))
    mesh=bpy.data.meshes.new(name)
    mesh.from_pydata(vertices,[],faces)
    mesh.update()
    layer=mesh.uv_layers.new()
    for l in mesh.loops:layer.data[l.index].uv=uv[l.vertex_index]
    for poly in mesh.polygons:poly.use_smooth=True
    return link(name,mesh)
low=dome('Shield_Game',64,24,2)
low.select_set(True)
bpy.context.view_layer.objects.active=low
bpy.ops.export_scene.fbx(filepath=str(P/'Game'/'Shield.fbx'),use_selection=True,object_types={'MESH'},use_triangles=True,axis_forward='-Z',axis_up='Y',bake_anim=False,add_leaf_bones=False)
low.hide_render=True
low.hide_set(True)
outer=dome('Shield',160,56,2)
inner=dome('Echo',96,32,1.83)
bpy.ops.mesh.primitive_plane_add(size=240)
floor=bpy.context.object
floor.name='Ground'
images={}
for name in ['Seal','Energy','Fresnel','Noise','Spark']:
    im=bpy.data.images.load(str(P/'Game'/(name+'.png')))
    im.colorspace_settings.name='Non-Color'
    im.use_fake_user=True
    im.filepath_raw='//Game/'+name+'.png'
    raw=(P/'Game'/(name+'.png')).read_bytes()
    im.pack(data=raw,data_len=len(raw))
    images[name]=im
def material(o):
    global tree
    m=bpy.data.materials.new(o.name+' | Preview')
    m.use_nodes=True
    o.data.materials.append(m)
    tree=m.node_tree
    tree.nodes.clear()
    return m
def node(ty,x,y,*values):
    n=tree.nodes.new('ShaderNode'+ty)
    n.location=(x*210,y)
    for i,v in enumerate(values):
        if isinstance(v,bpy.types.NodeSocket):tree.links.new(v,n.inputs[i])
        elif v!=None:n.inputs[i].default_value=v
    return n
def mathop(op,x,y,a,b):
    n=node('Math',x,y,a,b)
    n.operation=op
    return n.outputs[0]
def image(name,uv):
    n=node('TexImage',2,0,uv)
    n.image=images[name]
    return n.outputs[0]
def glow(o,name,factor):
    m=material(o)
    m.surface_render_method='BLENDED'
    uv=node('TexCoord',0,0).outputs['UV']
    shift=node('VectorMath',1,0,uv)
    shift.operation='ADD'
    if name=='Energy':shift.inputs[1].driver_add('default_value',0).driver.expression='frame*0.0007'
    v=image(name,shift.outputs[0])
    value=mathop('MULTIPLY',4,100,v,factor)
    if name=='Energy':
        facing=node('Fresnel',3,380,1.21).outputs[0]
        value=mathop('ADD',5,180,value,facing)
    em=node('Emission',6,200,(.012,.48,1,1),value)
    add=node('AddShader',7,200,node('BsdfTransparent',6,-20).outputs[0],em.outputs[0])
    node('OutputMaterial',8,200,add.outputs[0])
glow(outer,'Energy',1.42)
glow(inner,'Energy',.6)
material(floor)
p=node('BsdfPrincipled',0,0,(.062,.065,.07,1))
p.inputs['Roughness'].default_value=.84
node('OutputMaterial',1,0,p.outputs[0])
bpy.ops.mesh.primitive_plane_add(size=4.744,location=(0,0,.002))
sigil=bpy.context.object
sigil.name='Seal preview'
glow(sigil,'Seal',3)
sigil.driver_add('rotation_euler',2).driver.expression='frame*.00242'
cam=link('Orbit',bpy.data.cameras.new('Orbit'))
cam.data.lens=66
cam.data.sensor_fit='VERTICAL'
cam.data.sensor_height=64
s.camera=cam
for f in range(1,902,3):
    t=(f-1)/60
    a=-.54+.091*t
    el=math.radians(29+3*sin(t*.48)-7*max(0,min(1,(t-10)/2.6))**2*(3-2*max(0,min(1,(t-10)/2.6))))
    cam.location=Vector((sin(a)*cos(el),-cos(a)*cos(el),sin(el)))*8.9+Vector((0,0,.71))
    cam.rotation_euler=(pi/2-el,0,a)
    cam.keyframe_insert(data_path='location',frame=f)
    cam.keyframe_insert(data_path='rotation_euler',frame=f)
for i in range(4):
    a=i*pi/2
    lamp=link('Seal glow',bpy.data.lights.new('Teal','POINT'))
    lamp.data.color=(.04,1,.82)
    lamp.data.shadow_soft_size=.72
    lamp.location=(1.86*cos(a),1.86*sin(a),.36)
    lamp.data.driver_add('energy').driver.expression=f'1*(45+14*sin(frame/26+{a}))'
for f,n in [(1,'Mesh'),(61,'Wire'),(181,'Tint'),(301,'Fresnel'),(319,'Impact A'),(421,'Seal'),(541,'Light'),(661,'Reveal'),(772,'Impact B'),(872,'Hold')]:s.timeline_markers.new(n,frame=f)
s.timeline_markers.new('Resistance',frame=782)
s.timeline_markers.new('Release',frame=795)
bpy.ops.object.select_all(action="DESELECT")
bpy.ops.mesh.primitive_plane_add(size=2)
card=bpy.context.object
card.name='Crimson_VFX_Card'
card.data.transform(__import__('mathutils').Matrix.Rotation(pi/2,4,'X'))
bpy.ops.export_scene.fbx(filepath=str(P/'Game'/'Crimson.fbx'),use_selection=True,object_types={'MESH'},use_triangles=True,axis_forward='-Z',axis_up='Y',bake_anim=False,add_leaf_bones=False)
card.hide_render=True
card.hide_set(True)
s.frame_set(780)
for path in D.iterdir():
    if path.suffix in ('.vert','.frag','.py'):
        txt=bpy.data.texts.new(path.name)
        txt.write(path.read_text(encoding='utf8'))
for a in bpy.context.screen.areas:
    if a.type=='VIEW_3D':
        a.spaces.active.region_3d.view_perspective='CAMERA'
        a.spaces.active.overlay.show_overlays=False
        a.spaces.active.shading.type='RENDERED'
bpy.context.preferences.filepaths.save_version=0
s.render.filepath='//Output/'
bpy.ops.wm.save_as_mainfile(relative_remap=False,filepath=str(P/'WaterShield.blend'),compress=True)
