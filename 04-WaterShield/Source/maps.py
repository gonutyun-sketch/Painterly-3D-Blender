from PIL import Image,ImageDraw,ImageFilter
import numpy as np, math,random
from pathlib import Path
D=Path(__file__).resolve().parents[1]/'Game'
R=random.Random(714)
T=math.tau
N=4096
plates=[]
for channel in range(3):
    im=Image.new('L',(N,N))
    d=ImageDraw.Draw(im)
    def polar(a,r):
        return (2048+1900*r*math.cos(a),2048+1900*r*math.sin(a))
    def arc(r,w,start=0,end=T,v=255):
        d.line([polar(a,r) for a in np.linspace(start,end,1+int(380*r*(end-start)))],fill=v,width=w)
    def mark(a,r,points,w=6,v=255):
        d.line([polar(a+x/r,r+y) for x,y in points],fill=v,width=w,joint='curve')
    if channel==0:
        for r,w in [(1,7),(.975,3),(.864,6),(.849,3)]:arc(r,w)
        for i in range(32):
            a=T*i/32
            if i%4==0:
                mark(a,.92,[(0,-.083),(-.031,0),(0,.108),(.031,0),(0,-.083)],7)
                mark(a,.92,[(0,-.034),(0,.052)],14)
                continue
            f=R.choice([-1,1])
            mark(a,.92,[(-.025*f,-.024),(0,.029),(.024*f,-.012)],10)
            mark(a,.92,[(0,.029),(0,-.032),(R.choice([-.016,.016]),-.019)],10)
            if i%3:mark(a,.92,[(-.026,.009),(.023,.009)],7)
            if i%2:mark(a,.92,[(.03,.03),(.03,.023)],6)
    if channel==1:
        arc(.78,4)
        for i in range(8):
            a=i*T/8
            arc(.807,12,a+.035,a+.49)
            arc(.807,4,a+.51,a+.74)
            mark(a,.67,[(0,-.16),(-.044,.02),(0,.14),(.044,.02),(0,-.16)],6)
            for j in [-1,1]:
                mark(a,.67,[(0,-.065),(.115*j,.046),(.211*j,.068)],7)
            mark(a,.67,[(0,-.042),(0,.069)],9)
            for j in range(1,8):mark(a+j*T/64,.76,[(0,0),(0,-.022 if j%2 else -.01)],7)
    if channel==2:
        for i in range(4):
            a=T*i/4
            mark(a,.29,[(0,.19),(-.04,-.065),(-.119,-.121),(0,-.086),(.119,-.121),(.04,-.065),(0,.19)],10)
            arc(.515,4,a+.16,a+1.41)
        for j in range(8):
            a=j*T/8
            mark(a,.35,[(0,-.30),(-.106,-.04),(0,.2 if j%2==0 else .08),(.106,-.04),(0,-.30)],10)
            mark(a,.65,[(0,-.14),(-.032,.0),(0,.18),(.032,0),(0,-.14)],13)
            arc(.57,14,a+.11,a+.56)
        arc(.143,10)
        arc(.106,3)
    plates.append(im.resize((2048,2048),Image.Resampling.LANCZOS))
Image.merge('RGB',plates).save(D/'Seal.png')
rng=np.random.default_rng(33)
def noise():
    field=np.zeros((1024,2048))
    for k in range(7):
        a=rng.random((8*2**k,16*2**k))
        pad=np.pad(a,1,mode='wrap')
        step=128//2**k
        field+=.65**k*np.array(Image.fromarray(pad.astype('f')).resize((2048+step*2,1024+step*2),Image.Resampling.BICUBIC))[step:-step,step:-step]
    return Image.fromarray(np.clip((field-field.mean())*135+128,0,255).astype('uint8'))
maps=[noise() for i in range(3)]
Image.merge('RGB',maps).save(D/'Noise.png')
channels=[]
for ch in range(3):
    im=Image.new('L',(4096,2048))
    d=ImageDraw.Draw(im)
    for i in range(48):
        x=R.uniform(0,4096)
        y=R.uniform(0,2048)
        length=R.uniform(100,1450)
        w=R.uniform(28,96) if i>25 else R.uniform(82,218)
        v=R.randint(75,245)
        if i<24:v=R.randint(50,136)
        slope=R.uniform(-.15,.15)
        for strand in range(4):
            off=0 if not strand else R.uniform(-w,w)
            width=w if not strand else R.uniform(6,22)
            points=[]
            for side in (1,-1):
                for k in range(65):
                    u=side*(k/32-1)
                    xx=x+u*length*.5
                    yy=y+off+slope*(xx-x)+45*math.sin(T*xx/2048+ch)+19*math.sin(T*xx/1024+y*.002)+side*width*.5*(1-u*u)**1.35*R.uniform(.72,1.12)
                    points.append((xx,yy))
            for dx in (-4096,0,4096):
                for dy in (-2048,0,2048):
                    if -1200<x+dx<5296 and -500<y+dy<2548:d.polygon([(a+dx,b+dy) for a,b in points],fill=v)
    channels.append(im.resize((2048,1024),Image.Resampling.LANCZOS))
Image.merge('RGB',channels).save(D/'Energy.png')
y,x=np.mgrid[-1:1:256j,-1:1:256j]
def mask(a):return Image.fromarray((255*np.clip(a,0,1)).astype('uint8'))
Image.merge('RGB',[mask(np.exp(-6*(x*x+y*y))),mask(4*(1-np.abs(x)*3-np.abs(y))),mask(np.exp(-42*x*x-4*y*y)+np.exp(-42*y*y-4*x*x))]).save(D/'Spark.png')
u=np.linspace(0,1,512)[None,:]
Image.merge('RGB',[mask(np.tile((1-u)**2.8,(32,1))),mask(np.tile((1-u)**9,(32,1))),mask(np.tile(np.exp(-12*u),(32,1)))]).save(D/'Fresnel.png')
uv=Image.new('L',(2048,1024))
d=ImageDraw.Draw(uv)
for i in range(65):d.line((i*32,0,i*32,1023),255)
for i in range(25):d.line((0,i*1023/24,2047,i*1023/24),255)
uv.save(D/'Shield_UV.png')

from PIL import ImageFont
im=Image.new('L',(2160,3840))
d=ImageDraw.Draw(im)
def label(s,x,y,size,space,bold,v):
    font=ImageFont.truetype('C:/Windows/Fonts/'+('seguisb.ttf' if bold else 'segoeui.ttf'),size)
    x-=sum(font.getlength(ch)+space for ch in s)*.5-space*.5
    for ch in s:
        d.text((x,y),ch,font=font,anchor='ls',fill=v)
        x+=font.getlength(ch)+space
label('WATER SHIELD',1080,814,129,14,True,247)
label('Stylized Game VFX',1080,960,77,3,False,186)
for x,s in [(540,'PROCESS'),(1620,'FINAL')]:label(s,x,1344,75,8,True,226)
label('BLENDER   ·   VFX 001',1080,2970,62,8,True,170)
im.save(D.parent/'Source'/'Type.png')

