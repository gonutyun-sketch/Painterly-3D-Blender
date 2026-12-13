import bpy,gpu,sys,math,random,struct,zlib,time
from pathlib import Path
from math import sin,cos,pi,exp,sqrt
from mathutils import Vector
from gpu_extras.batch import batch_for_shader
from gpu.types import GPUShaderCreateInfo,GPUStageInterfaceInfo,GPUOffScreen
import numpy as np
gpu.init()
D=Path(__file__).resolve().parent
work=D.parent/'Output'
args=sys.argv[sys.argv.index('--')+1:]
W=int(args[0])
H=W*16//9
scene=bpy.context.scene
cam=scene.camera
work.mkdir(exist_ok=True)
(work/'Proof').mkdir(exist_ok=True)
(work/'Frames').mkdir(exist_ok=True)
def shader():
    io=GPUStageInterfaceInfo('vary_arc')
    for ty,n in [('VEC3','wp'),('VEC2','tc'),('FLOAT','strength')]:io.smooth(ty,n)
    info=GPUShaderCreateInfo()
    for i,(ty,n) in enumerate([('VEC3','pos'),('VEC2','uv'),('FLOAT','amp')]):info.vertex_in(i,ty,n)
    for ty,n in [('MAT4','projection'),('VEC4','params'),('VEC4','hit'),('VEC3','eye'),('INT','kind'),('VEC2','windowInfo')]:info.push_constant(ty,n)
    for i,n in enumerate(['grain','energy','seal','sparkMap']):info.sampler(i,'FLOAT_2D',n)
    info.vertex_out(io)
    info.fragment_out(0,'VEC4','outColor')
    info.vertex_source((D/'shield.vert').read_text())
    info.fragment_source((D/'shield.frag').read_text())
    return gpu.shader.create_from_info(info)
sh=shader()
textures={k:gpu.texture.from_image(bpy.data.images[v+'.png']) for k,v in [('grain','Noise'),('energy','Energy'),('seal','Seal'),('sparkMap','Spark')]}
def geometry(name):
    mesh=scene.objects[name].data
    mesh.calc_loop_triangles()
    uv=[(0,0)]*len(mesh.vertices)
    for l in mesh.loops:uv[l.vertex_index]=tuple(mesh.uv_layers.active.data[l.index].uv)
    return batch_for_shader(sh,'TRIS',{'pos':[tuple(v.co) for v in mesh.vertices],'uv':uv,'amp':[1.]*len(uv)},indices=[tuple(t.vertices) for t in mesh.loop_triangles])
models={n:geometry(n) for n in ['Shield','Echo','Ground','Shield_Game']}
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
                c+=max(a-.24,vec3(0.))*.04;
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
            c=texture(sourceTex,q).rgb;
            vec3 b=texture(bloomTex,q).rgb;
            c+=min(b,vec3(1.25))*.29;
            c=pow(1.-exp(-c*1.24),vec3(.48));
            float op=smoothstep(.32,.5,settings.w);
            float line=(1.-smoothstep(.00071,.00097+delta.x*.66,abs(q.x-settings.w)))*(1.-smoothstep(.167,.194,abs(q.y-.5)));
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
def blend(a,b):
    gpu.state.blend_set(b)
    sh.uniform_int('kind',a)
def smooth(a,b,t):
    u=max(0,min(1,(t-a)/(b-a)))
    return u*u*(3-2*u)
def impact(t):
    second=t>11
    angle=(2.34 if second else (-1.11 if t>9 else -1.58))
    height=1.09 if second else 1.12
    n=Vector((sin(angle)*cos(height),-cos(angle)*cos(height),sin(height)))
    return n,t-(12.85 if second else (9.86 if 9<t<11 else 5.30))
def particles(t,n,age,stage):
    right=cam.matrix_world.to_3x3().col[0].copy()
    up=cam.matrix_world.to_3x3().col[1].copy()
    side=Vector((-n.y,n.x,0)).normalized()
    tangent=n.cross(side)
    records={3:[],4:[],6:[],5:[]}
    rng=random.Random(103)
    u=rng.random
    def sprite(k,p,axis,w,h,v):
        if v<.005 or p.z<0:return
        a=math.atan2(axis.dot(right),axis.dot(up))
        x=(right*cos(a)-up*sin(a))*w
        y=(right*sin(a)+up*cos(a))*h
        if k in (3,4) and age>1.34:v*=smooth(4,5,stage)
        records[k].append((p,x,y,v))
    if stage>4:
        for i in range(34):
            a=2*pi*(i+u())/34+.18*t
            phase=(t/(1.7+u()*2)+u())%1
            height=phase*(.4+u()*1.23)
            radius=2.02+.25*u()-height*height*.23
            v=sin(pi*phase)**1.3*1*(1-smooth(16.02,17.3,t))
            sprite(3,Vector((radius*cos(a),radius*sin(a),height)),Vector((-.2*sin(a),.2*cos(a),1)),.014+.026*u(),.022+.066*u(),v*(.25+u()))
        for i in range(26):
            a=2*pi*u()+t*.42
            phi=u()*1.43
            b=Vector((cos(a)*cos(phi),sin(a)*cos(phi),sin(phi)))
            off=max(0,t-15.30-.59*u())
            power=exp(-((t-15.95-.48*u())/.32)**2)+.34*(.5+.5*sin(t*5+i))**8
            sprite(4,b*(2.01+off*.25)+Vector((0,0,off*.53)),Vector((-sin(a),cos(a),.36+off*3)),.022+.014*u(),.04+.094*u(),power*(1-smooth(16.67,17.37,t))*1)
    if stage>=5 and -1.13<age<1.52:
        sign=1 if t>11 else -1
        direction=(up+right*((.19 if t>11 else .295)*sign)).normalized()
        span=.84 if t>11 or stage<6 else 1.04
        u0=min(1,max(0,-age/span))
        dist=(3.12 if t>11 else 1.72)*(1-(1-u0)**1.82)
        squash=smooth(0,.082,age)
        strain=smooth(0,.143,age)*(1-smooth(.225,.52,age))
        release=smooth(.195,.42,age)
        h=.325*(1-.48*squash)
        center=n*(2-.44*strain)+direction*(dist+h*.93)
        radius=(.356 if t>11 else .312)*(1+.58*squash)*(1-.45*u0)*(1+.046*sin(36*t))
        power=smooth(-span,-span+.18,age)*(1-release)
        if power>0:
            length=(1.14 if t>11 else .87)*(1-.62*squash)*(1-.62*u0)
            sprite(5,center+direction*(length-h),direction,radius*1.65,length,power)
        for i in range(16):
            phase=(u()+t*1.84)%1
            p=center+direction*(phase*1.54)+right*(u()-.5)*(.62+phase*.46)
            sprite(6,p,direction,.012+.017*u(),.045+.105*u(),power*sin(phase*pi)*(1-squash))
        for i in range(38):
            theta=i*2.39996
            ray=side*cos(theta)+tangent*sin(theta)
            a=age-.055*u()-(.095 if i%3 else 0)
            if a<=0:continue
            phi=(1-exp(-a*3.8))*(.32+.74*u())
            axis=n*cos(phi)+ray*sin(phi)
            v=ray*cos(phi)-n*sin(phi)
            rr=(2.04-.43*strain*exp(-9*phi**2))+.34*a*u()
            sprite(6 if i%3 else 4,axis*rr,v,.014+.037*u(),.06+.18*u(),smooth(0,.034,a)*(1-smooth(.04,.46+u()*.69,a))*1.55)
    for k,group in records.items():
        if not group:continue
        pts=[];uv=[];amps=[]
        for p,x,y,v in group:
            for a,b in [(-1,-1),(1,-1),(1,1),(-1,-1),(1,1),(-1,1)]:
                pts.append(tuple(p+a*x+b*y))
                uv.append(((a+1)/2,(b+1)/2))
                amps.append(v)
        blend(k,'ALPHA' if k==5 else 'ADDITIVE')
        batch_for_shader(sh,'TRIS',{'pos':pts,'uv':uv,'amp':amps}).draw(sh)
def draw(f):
    scene.frame_set(f)
    t=(f-1)/60
    n,age=impact(t)
    projection=cam.calc_matrix_camera(bpy.context.evaluated_depsgraph_get(),x=W,y=H)@cam.matrix_world.inverted()
    projection[1]*=16/9
    reveal=smooth(11,12,t)
    split=.5-.5*reveal
    gpu.state.depth_test_set('NONE')
    with main.bind():
        gpu.state.viewport_set(0,0,W,H)
        gpu.state.active_framebuffer_get().clear(color=(.007,.009,.013,1))
        sh.bind()
        sh.uniform_float('projection',projection)
        sh.uniform_float('hit',(*n,age))
        sh.uniform_float('eye',cam.location)
        for k,tex in textures.items():sh.uniform_sampler(k,tex)
        for top in [False,True]:
            if top and reveal>=1:continue
            n,age=impact(t)
            if 9<t<11 and not top:age=t-5.30
            if top and t<9:age=5
            if top and t>=11:n,age=impact(10.99);age=t-9.86
            if 0<age<.21:age-=.032*smooth(.018,.062,age)*(1-smooth(.07,.21,age))
            sh.uniform_float('hit',(*n,age))
            stage=1+smooth(.86,1.7,t)+smooth(2.95,4.92,t)+smooth(5,6.98,t)+smooth(7,8.88,t)+smooth(9,10.44,t) if top else 7
            sh.uniform_float('params',(t,stage,.5+.49*reveal if not top else .5,split-1 if top else split))
            sh.uniform_float('windowInfo',(0,W*split) if top else (W*split,W))
            blend(0,'NONE')
            models['Ground'].draw(sh)
            if stage>3:
                blend(2,'ADDITIVE')
                models['Echo'].draw(sh)
            blend(1,'ALPHA' if stage<=3 else 'ADDITIVE')
            models['Shield_Game' if stage<=3 else 'Shield'].draw(sh)
            particles(t,n,age,stage)
    gpu.state.blend_set('NONE')
    for i,(dst,src,delta) in enumerate([(small[0],main,(1.2/W,1.2/H)),(small[1],small[0],(6/W,0)),(small[0],small[1],(0,6/H)),(output,main,(0,0))]):
        with dst.bind():
            gpu.state.viewport_set(0,0,dst.width,dst.height)
            post.bind()
            post.uniform_sampler('letters',atlasGPU)
            post.uniform_sampler('sourceTex',src.texture_color)
            post.uniform_sampler('bloomTex',(small[0] if i==3 else src).texture_color)
            post.uniform_float('settings',(*delta,[0,1,1,2][i],split if reveal<1 else 0))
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
    for f in (range(1,901) if args[1]=='all' else map(int,args[1:])):
        path=work/('Frames' if W==2160 else 'Proof')/('%04d.png'%f) if W==2160 or args[1]=='all' else work/('p%d.png'%f)
        if W==2160 and path.exists() and args[1]=="all":continue
        pending.append(pool.submit(png,path,draw(f)))
        if len(pending)>3:pending.pop(0).result()
        if f%10==0 or args[1]!='all':print(f,round(time.time()-start,1),flush=True)
    for future in pending:future.result()
for surface in [main,output,*small]:surface.free()
