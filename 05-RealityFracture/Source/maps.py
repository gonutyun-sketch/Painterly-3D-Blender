from PIL import Image,ImageDraw
from pathlib import Path
D=Path(__file__).resolve().parent
from PIL import ImageFont
im=Image.new('L',(2160,3840))
d=ImageDraw.Draw(im)
def label(s,x,y,size,space,bold,v):
    font=ImageFont.truetype('C:/Windows/Fonts/'+('seguisb.ttf' if bold else 'segoeui.ttf'),size)
    x-=sum(font.getlength(ch)+space for ch in s)*.5-space*.5
    for ch in s:
        d.text((x,y),ch,font=font,anchor='ls',fill=v)
        x+=font.getlength(ch)+space
label('REALITY FRACTURE',1080,186,104,14,True,250)
label('STYLIZED GAME VFX   /   002',1080,284,43,8,False,179)
for y,s in [(433,'PROCESS'),(1830,'FINAL')]:
 label(s,285,y,48,9,True,232)
 d.line((110,y+39,225,y+39),fill=192,width=5)
label('BLENDER   /   SPATIAL DESTRUCTION',1080,3700,40,7,True,167)
im.save(D/'Type.png')
import numpy as np
T=D.parent/'Unity/Assets/RealityFracture/Textures'
y,x=np.mgrid[1:-1:512j,-1:1:512j];r=np.hypot(x,y)
rng=np.random.default_rng(56)
def save(n,a):Image.fromarray(np.uint8(255*np.clip(a,0,1))).save(T/(n+'.png'))
def noise():
 out=0
 for i,k in enumerate([4,8,16,32,64,128]):
  tile=rng.random((k,k)).astype('float32')
  out+=np.array(Image.fromarray(np.tile(tile,(3,3))).resize((1536,1536),3))[512:1024,512:1024]*(.59**i)
 return out/out.max()
a=noise();b=noise()
save('VoidNoise',np.stack([a,b,a*b],2))
save('FractureMask',np.clip((1-abs(x))*(.74+.26*a),0,1))
save('EdgeMask',np.exp(-32*(1-abs(x))))
save('EnergyFlow',np.exp(-11*(x+.29*np.sin(6.283*y)+.52*(a-.5))**2))
save('DistortionMask',np.maximum(1-r,0)**2)
u,v=x*2%2-1,y*2%2-1
save('ParticleAtlas',np.where(x<0,np.where(y<0,np.exp(-8*(u*u+v*v)),np.exp(-12*abs(u)-3*abs(v))),np.where(y<0,np.exp(-30*abs(u*v)-3*(u*u+v*v)),np.maximum(0,1-abs(u)*3-abs(v)))))
