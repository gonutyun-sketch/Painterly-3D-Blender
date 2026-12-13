from pathlib import Path
import numpy as np
from PIL import Image
d=Path(__file__).resolve().parents[1]/'Game'
def save(name,*channels):
 a=np.stack(channels,-1)
 Image.fromarray((255*np.clip(a,0,1)).astype('uint8')).save(d/(name+'.png'))
y,x=np.mgrid[-1:1:512j,-1:1:512j]
r=np.hypot(x,y)
a=np.arctan2(y,x)
def g(v):return np.exp(-v*v)
save('Shock',g((r-.67)*69),g((r-.47)*43),g((r-.64)*10))
h=np.maximum(.8660254*abs(x)+.5*abs(y),abs(y))
save('Hex',g((h-.83)*76),np.clip((.84-h)*150,0,1),g((h-.83)*10))
y,x=np.mgrid[5.95:-1:1024j,-1.65:1.65:512j]
mask=np.array(Image.open(d/'Energy.png').resize((512,1024)))/255
s=np.clip(y,0,None)
x+=.13*np.sin(2.1*y)*s*.5+.18*(mask[:,:,1]-.35)
a=np.arctan2(y,x)
r=np.hypot(x,y)
z=r+.082*np.sin(4*a+3*r)-.23*mask[:,:,0]
w=np.clip(1-s/5.94,0,1)
p=sum(g((x-k*(.56+.23*np.sin(3*y+k))*(.45+.55*w))/(.055+w*(.15+.21*mask[:,:,0])))*w for k in [-1,0,1])
end=np.clip((y+1)*5,0,1)*np.clip((1.65-abs(x))*4,0,1)
save('Crimson',g(r*3.21)*end,(.5+.5*np.cos(3*a+6*r))**4*g((z-.63)*3.2)*end,(g(z*1.28)+.62*p*np.clip(y+.4,0,1))*end)
