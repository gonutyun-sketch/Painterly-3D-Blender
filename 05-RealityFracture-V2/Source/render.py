import numpy as np
import bpy,gpu,sys,struct,zlib,time
from pathlib import Path
from mathutils import Vector,Matrix,Euler
from gpu_extras.batch import batch_for_shader
from gpu.types import GPUShaderCreateInfo,GPUStageInterfaceInfo,GPUOffScreen
D=Path(__file__).resolve().parent
sys.path.insert(0,str(D))
from math import *
import fracture as fr
gpu.init()
scene=bpy.context.scene;cam=scene.camera
args=sys.argv[sys.argv.index('--')+1:]
W=int(args[0]);H=W*16//9
work=D.parent/'Revision'
for sub in ['Frames','Proof']:(work/sub).mkdir(parents=True,exist_ok=True)
io=GPUStageInterfaceInfo('rupture_uv')
info=GPUShaderCreateInfo()
for i,(a,b,k) in enumerate([('pos','wp','VEC3'),('normalIn','bary','VEC3'),('texCoord','uv','VEC2')]):
 info.vertex_in(i,k,a);io.smooth(k,b)
for k,n in [('MAT4','projection'),('MAT4','model'),('VEC4','data'),('VEC4','state')]:info.push_constant(k,n)
info.sampler(0,'FLOAT_2D','maskTex')
info.sampler(1,'FLOAT_2D','under');info.push_constant('VEC2','resolution')
info.vertex_out(io);info.fragment_out(0,'VEC4','outColor')
info.vertex_source((D/'rift.vert').read_text());info.fragment_source((D/'rift.frag').read_text())
sh=gpu.shader.create_from_info(info)
maskImage=bpy.data.images.load(str(D.parent/'Unity/Assets/RealityFractureV2/Textures/VoidNoise.png'))
maskImage.colorspace_settings.name='Non-Color';maskTex=gpu.texture.from_image(maskImage)
def getbatch(ob):
 me=ob.data;me.calc_loop_triangles()
 ix=np.empty(3*len(me.loop_triangles),dtype='i')
 me.loop_triangles.foreach_get('vertices',ix)
 v=np.empty(len(me.vertices)*3,dtype='f');me.vertices.foreach_get('co',v)
 u=np.empty(len(me.loops)*2,dtype='f');me.uv_layers.active.data.foreach_get('uv',u)
 inds=np.empty(len(me.loops),dtype='i');me.loops.foreach_get('vertex_index',inds)
 uv=np.zeros((len(me.vertices),2),'f');uv[inds]=u.reshape(-1,2)
 return batch_for_shader(sh,'TRIS',{'pos':v.reshape(-1,3)[ix],'normalIn':np.tile(np.eye(3,dtype='f'),(len(ix)//3,1)),'texCoord':uv[ix]})
atlas=bpy.data.images.load(str(D/'Type.png'))
atlas.colorspace_settings.name='Non-Color'
atlasGPU=gpu.texture.from_image(atlas)
def postprocess():
    info=GPUShaderCreateInfo()
    io=GPUStageInterfaceInfo('pass_uv')
    io.smooth('VEC2','q')
    info.vertex_in(0,'VEC2','pos')
    info.vertex_out(io)
    info.push_constant('VEC4','settings')
    info.push_constant('VEC2','eventData')
    info.sampler(0,'FLOAT_2D','sourceTex')
    info.sampler(1,'FLOAT_2D','bloomTex')
    info.sampler(2,'FLOAT_2D','letters')
    info.fragment_out(0,'VEC4','outColor')
    info.vertex_source('void main(){q=.5*pos+.5;gl_Position=vec4(pos,0.,1.);}')
    info.fragment_source("""
    void main(){
        vec2 delta=settings.xy;
        float mode=settings.z;
        vec3 c=vec3(0.);
        if(mode<.5){
            for(int i=-2;i<=2;i++)for(int j=-2;j<=2;j++){
                vec3 a=texture(sourceTex,q+vec2(i,j)*delta).rgb;
                c+=max(a-.16,vec3(0.))*.04;
            }
        }else if(mode<1.5){
            float w=0.;
            for(int i=-10;i<=10;i++){
                float k=exp(-.023*i*i);
                c+=texture(sourceTex,q+delta*float(i)).rgb*k;
                w+=k;
            }
            c/=w;
        }else{
            float h=eventData.x;
            vec2 off=vec2(.0009,.00019)*h*step(.5,q.x)*smoothstep(.06,.24,abs(q.x-.75));
            c=texture(sourceTex,q).rgb;
            if(h>.005){
              c.r=texture(sourceTex,q-off).r;
              c.b=texture(sourceTex,q+off).b;
            }
            c*=1.+.24*h;
            vec3 b=texture(bloomTex,q).rgb;
            c+=min(b,vec3(1.25))*.235;
            c=pow(1.-exp(-c*1.24),vec3(.48));
            float op=smoothstep(.32,.5,settings.w);
            float line=(1.-smoothstep(.00071,.00097+delta.x*.66,abs(q.x-settings.w)))*(1.-smoothstep(.316,.333,abs(q.y-.5)));
            c=mix(c,vec3(.81,.83,.87),line*op*.94);
            c=mix(c,vec3(.97,.983,1.),texture(letters,q).r*op);
            c+=.0036*(fract(52.982*fract(dot(gl_FragCoord.xy,vec2(.06711,.00583))))-.5);
        }
        outColor=vec4(c,1.);
    }""")
    return gpu.shader.create_from_info(info)
post=postprocess()
quad=batch_for_shader(post,'TRIS',{'pos':[(-1,-1),(3,-1),(-1,3)]})
main=GPUOffScreen(W,H,format='RGBA16F')
small=[GPUOffScreen(W//6,H//6,format='RGBA16F') for _ in range(2)]
output=GPUOffScreen(W,H)
back=GPUOffScreen(W,H,format='RGBA16F')
copyinfo=GPUShaderCreateInfo()
copyio=GPUStageInterfaceInfo('copy_uv')
copyio.smooth('VEC2','q')
copyinfo.vertex_in(0,'VEC2','pos');copyinfo.vertex_out(copyio)
copyinfo.sampler(0,'FLOAT_2D','sceneTex');copyinfo.fragment_out(0,'VEC4','outColor')
copyinfo.vertex_source('void main(){q=pos*.5+.5;gl_Position=vec4(pos,0.,1.);}')
copyinfo.fragment_source('void main(){outColor=texture(sceneTex,q);}')
copier=gpu.shader.create_from_info(copyinfo)
copytri=batch_for_shader(copier,'TRIS',{'pos':[(-1,-1),(3,-1),(-1,3)]})
names=['Ground','Chasm','Escarpment','Rim','Forks','Hairline','Facets','Veil','Dust']
def draw(f):
 scene.frame_set(f);t=(f-1)/60;gate,o,w=fr.event(t)
 hit=sum(k*exp(-12*(t-at)) for at,k in [(1.5,.14),(2.5,1),(13.89,.32)] if t>=at)
 M=cam.matrix_world
 dg=bpy.context.evaluated_depsgraph_get()
 proj=cam.calc_matrix_camera(dg,x=W//2,y=H)@M.inverted()
 obs=[bpy.data.objects[n].evaluated_get(dg) for n in names]
 batches=[getbatch(ob) for ob in obs]
 def setup():
  sh.bind();sh.uniform_sampler('under',back.texture_color);sh.uniform_sampler('maskTex',maskTex)
  sh.uniform_float('resolution',(W,H));sh.uniform_float('projection',proj)
  sh.uniform_float('state',(t,gate,o,hit))
 def put(i):
  ob=obs[i]
  if ob.hide_render:return
  sh.uniform_float('model',ob.matrix_world)
  sh.uniform_float('data',(i,M.translation.x,ob.get('Energy',1.),panel*2-1))
  batches[i].draw(sh)
 with main.bind():
    gpu.state.viewport_set(0,0,W,H);gpu.state.depth_mask_set(True)
    gpu.state.active_framebuffer_get().clear(color=(.01,.011,.0135,1),depth=1)
    setup()
    for panel in (0,1):
     gpu.state.viewport_set(panel*W//2,0,W//2,H)
     gpu.state.depth_mask_set(True);gpu.state.depth_test_set('LESS_EQUAL');gpu.state.blend_set('ALPHA')
     put(0)
     if 1.5<=t<14:
      put(1)
      if o>.001:put(2)
      for i in (3,4,5,7,8):put(i)
 gpu.state.depth_test_set('NONE');gpu.state.depth_mask_set(False)
 if w>0:
    with back.bind():
     gpu.state.viewport_set(0,0,W,H);gpu.state.blend_set('NONE')
     copier.bind();copier.uniform_sampler('sceneTex',main.texture_color);copytri.draw(copier)
    with main.bind():
     gpu.state.depth_mask_set(True);gpu.state.depth_test_set('LESS_EQUAL');gpu.state.blend_set('ALPHA')
     setup()
     for panel in (0,1):
      gpu.state.viewport_set(panel*W//2,0,W//2,H);put(6)
    gpu.state.depth_test_set('NONE');gpu.state.depth_mask_set(False)
 split=.5
 gpu.state.blend_set('NONE')
 for i,(dst,src,delta) in enumerate([(small[0],main,(1.2/W,1.2/H)),(small[1],small[0],(6/W,0)),(small[0],small[1],(0,6/H)),(output,main,(0,0))]):
     with dst.bind():
         gpu.state.viewport_set(0,0,dst.width,dst.height)
         post.bind()
         post.uniform_float('eventData',(hit,o))
         post.uniform_sampler('letters',atlasGPU)
         post.uniform_sampler('sourceTex',src.texture_color)
         post.uniform_sampler('bloomTex',(small[0] if i==3 else src).texture_color)
         post.uniform_float('settings',(*delta,[0,1,1,2][i],split))
         quad.draw(post)
         if i==3:
             buf=gpu.state.active_framebuffer_get().read_color(0,0,W,H,3,0,'UBYTE')
             return np.asarray(buf,dtype=np.uint8).reshape(H,W,3)[::-1].copy()
def png(path,pix):
    def chunk(k,v):return struct.pack('>I',len(v))+k+v+struct.pack('>I',zlib.crc32(k+v))
    raw=np.zeros((H,W*3+1),dtype='uint8')
    raw[:,1:]=pix.reshape(H,-1)
    tmp=path.with_suffix('.tmp')
    tmp.write_bytes(b'\x89PNG\r\n\x1a\n'+chunk(b'IHDR',struct.pack('>2I5B',W,H,8,2,0,0,0))+chunk(b'IDAT',zlib.compress(raw,1))+chunk(b'IEND',b''))
    tmp.replace(path)
from concurrent.futures import ThreadPoolExecutor
start=time.time()
with ThreadPoolExecutor(2) as pool:
    pending=[]
    for f in (range(1,901) if args[1]=='all' else range(210,316) if args[1]=='hit' else list(range(237,311))+list(range(654,737)) if args[1]=='check' else map(int,args[1:])):
        path=work/('Frames' if W==2160 else 'Proof')/('%04d.png'%f) if W==2160 or args[1] in ('all','hit','check') else work/('p%d.png'%f)
        if path.exists() and args[1]=="all":continue
        pending.append(pool.submit(png,path,draw(f)))
        if len(pending)>3:pending.pop(0).result()
        if f%10==0 or args[1]!='all':print(f,round(time.time()-start,1),flush=True)
    for future in pending:future.result()
for surface in [main,output,back,*small]:surface.free()
