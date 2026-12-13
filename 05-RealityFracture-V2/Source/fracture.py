from math import *
from random import Random
def ease(a,b,x):
 q=max(0,min(1,(x-a)/(b-a)));return q*q*(3-2*q)
def event(t):
 gate=ease(.5,1.5,t)*(1-ease(14,15,t))
 open_=(.43*ease(2.5,2.71,t)+.57*ease(2.9,5,t))*(1-ease(13,13.92,t))
 split=ease(3.07,5.02,t)*(1-ease(11,13,t))
 return gate,open_,split
# height, seam coordinate, left bank and right bank
spine=[
(-5.78,-1.6,-1.6,-1.6),(-4.82,-1.06,-1.16,-.93),(-4.44,-.99,-1.21,-.86),
(-4.09,-.83,-1.08,-.32),(-3.89,-.66,-.93,-.18),(-3.76,-.72,-1.13,.53),
(-3.14,-.39,-1.08,.35),(-2.94,-.44,-1.28,.78),(-2.37,-.21,-1.63,.92),
(-2.16,-.34,-1.59,1.3),(-2.03,-.41,-1.7,1.26),(-1.49,-.42,-1.58,1.61),
(-1.29,-.33,-1.84,1.48),(-1.02,-.11,-1.93,1.44),(-.77,.02,-1.56,1.62),
(-.38,.20,-1.39,1.78),(-.23,.05,-1.77,1.71),(0,0,-1.97,1.97),
(.32,.19,-1.87,1.73),(.77,.08,-1.71,1.56),(.96,.15,-1.78,1.72),
(1.43,.29,-1.36,1.61),(1.53,.24,-1.29,1.79),(1.89,.14,-1.14,1.86),
(2.33,.31,-1.41,1.49),(2.46,.25,-1.32,1.36),(2.75,.32,-.74,1.61),
(3.16,.63,-.34,1.48),(3.32,.57,-.58,1.26),(3.97,.87,.43,1.29),
(4.4,.77,.53,1.13),(4.31,.96,.49,1.26),(5.01,1.2,1.08,1.34),(5.63,1.8,1.8,1.8)]
spine.sort()
forks=[(3,-1,[(-1.49,-4.2),(-1.88,-4.82)]),(5,1,[(.92,-3.68),(1.22,-4.19),(1.64,-4.45)]),
 (10,-1,[(-1.95,-2.31),(-2.26,-2.89)]),(13,1,[(1.97,-.98),(2.33,-.41)]),
 (15,-1,[(-2.06,-.6),(-2.39,-.39)]),(19,1,[(1.85,.85),(2.34,1.39)]),
 (21,-1,[(-1.76,1.57),(-2.28,2.33)]),(27,-1,[(-1.36,3.24),(-1.46,3.73),(-2.02,4.16)]),
 (29,1,[(1.84,4.38),(2.27,5.02)])]
def xyz(x,v,d):return (x,.413803*v+.910366*d,6+.910366*v-.413803*d)
def geometry(t):
 rng=Random(802)
 gate,o,w=event(t)
 burst=exp(-6*(t-2.5)) if t>=2.5 else 0
 reach=(.08+5.98*ease(1.5,2.68,t))*(1-ease(13.6,14,t))
 if t<1.5:reach=0
 unstable=ease(9,10.6,t)*(1-ease(11,12.7,t))
 breath=1+.018*sin(2.8*t)+.046*unstable*sin(8*t)
 groups={}
 def polygon(name,v,uv):
  p,f,m=groups.setdefault(name,([],[],[]))
  f.append(tuple(range(len(p),len(p)+len(v))));p.extend(v);m.extend(uv)
 def strip(name,rows):
  p,f,m=groups.setdefault(name,([],[],[]));k=len(p)
  for j,(a,b,v) in enumerate(rows):
   p.extend((a,b));m.extend([(0,v),(1,v)])
   if j:f.append((k-2,k-1,k+1,k))
   k+=2
 def ribbon(name,points,widths):
  rows=[]
  for j,(x,h,d) in enumerate(points):
   x1,h1,_=points[max(0,j-1)];x2,h2,_=points[min(len(points)-1,j+1)]
   a=atan2(h2-h1,x2-x1);dx=-sin(a)*widths[j];dy=cos(a)*widths[j]
   rows.append((xyz(x-dx,h-dy,d),xyz(x+dx,h+dy,d),j/(len(points)-1)))
  strip(name,rows)
 banks=[[],[]];core=[];lips=[[],[]];walls=[[],[]]
 for i,(h,x,l,r) in enumerate(spine):
  g=ease(0,.25,reach-abs(h)+.14)*float(reach>0)
  q=(h+5.78)/11.41
  for j,(s,b) in enumerate([(-1,l),(1,r)]):
   tip=i in (0,len(spine)-1)
   depth=(-.22+.26*sin(i*5.91+j*2.3)+.12*sin(t+h*1.77))*o-.02 if not tip else -.02
   shift=(.061*sin(2.21*t+2.7*h+j)+.046*unstable*sin(8*t-i))*o
   offset=g*(s*(.012+.17*burst)+(.89*b-x)*o*breath+shift) if not tip else 0
   u=x+offset
   banks[j].append((u,h,depth))
   wid=g*(.74+.47*abs(sin(8*i+j)))*(.04 if tip else 1)
   lips[j].append((xyz(u-s*.054*wid,h,depth-.032),xyz(u+s*.04*wid,h,depth-.033),q))
   walls[j].append((xyz(u,h,depth-.008),xyz(x+.72*offset,h,.89),q))
  core.append((xyz(banks[0][-1][0],h,.80),xyz(banks[1][-1][0],h,.80),q))
 strip("Chasm",core)
 for j in range(2):
  strip("Escarpment",walls[j]);strip("Rim",lips[j])
 for i,(root,s,points) in enumerate(forks):
  a=banks[int(s>0)][root]
  line=[a]
  amount=ease(1.78+.1*(i%6),2.62+.035*(i%3),t)*(1-ease(12.9,13.68,t))
  for j,(x,h) in enumerate(points):
   u,v,d=line[-1]
   z=.073*sin(i*19+j*7.3)
   line.append((.47*x+.53*u+z,.47*h+.53*v-.73*z,d+.072))
   line.append((x,h,-.12+.16*sin(j*3+i)))
  widths=[(.026+.026*o*(i%3==0))*(1-j/len(line))**1.26*ease(j/len(line)-.13,j/len(line)+.09,amount)*min(1,amount*15) for j in range(len(line))]
  widths[-1]=0
  ribbon('Forks',line,widths)
  for j in (1,len(line)-2):
   x,h,d=line[j];z=rng.choice([-1,1])*.39
   ribbon('Hairline',[(x,h,d),(x+.19*s,h+z,d-.12),(x+.33*s,h+z*.85,d-.1),(x+.44*s,h+z*1.66,d+.16)],[widths[j]*.39,widths[j]*.2,widths[j]*.17,0])
 # Each convex polygon is a fan with a continuous local edge-distance attribute.
 facets=[(-1,6,.56,.78,.84),(1,7,.72,.66,1.24),(-1,10,.34,.37,.61),(1,12,.33,.54,.62),(-1,14,.29,.64,1.11),(1,19,.28,.53,.9),(-1,22,.42,.73,1.37),(1,26,.29,.68,.86),(-1,27,.35,.46,.64),(1,29,.36,.39,.81),(-1,3,.35,.28,.54)]
 for i,(s,k,dist,sx,sy) in enumerate(facets):
  a=i*2.39996
  x,h,d=banks[int(s>0)][k]
  phase=sin(t*(.59+.061*i)+a)
  x+=s*w*(dist+.09*phase);x=min(1.78,max(-1.78,x));h+=w*(.36*cos(a)+.19*sin(t+a));d-=w*(.28+.16*(i%5)+.27*phase)
  b=.17*phase+.48*sin(a)+.13*unstable*cos(6*t)
  pts=[];count=5+(i%3)
  for j in range(count):
   theta=tau*(j+rng.uniform(-.17,.17))/count
   size=rng.uniform(.56,.9)
   u=sx*size*cos(theta);v=sy*size*sin(theta)
   pts.append(xyz(x+w*(u*cos(b)-v*sin(b)),h+w*(v*cos(b)+u*sin(b)),d+w*(u*(.45+phase)+v*.26*sin(a+t))))
  for j in range(count):
   polygon('Facets',[xyz(x,h,d),pts[j],pts[(j+1)%count]],[(0,i+.5),(1,i+j/count),(1,i+(j+1)/count)])
 # Low-opacity vents rooted at the broken banks
 for i,k in enumerate([7,11,15,18,22,26]):
  s=(-1,1)[i%2];a=i*2.37
  x,h,d=banks[int(s>0)][k]
  power=w*(1-ease(11,12.86,t));pts=[];width=[]
  for j in range(24):
   u=j/23
   pts.append((x-s*(.05+.26*u)+.11*u*sin(u*7+a+t),h+u*(1.1+.31*sin(t+a)),d-.24-.38*u))
   width.append(power*(.18+.09*sin(u*6+a+t))*sin(pi*u)**.58)
  ribbon('Veil',pts,width)
 for i in range(38):
  s=(-1,1)[i%2];phase=(rng.random()+t*rng.uniform(.115,.237)+.29*ease(11,13,t))%1
  x,h,d=banks[int(s>0)][rng.randint(5,28)]
  x=(x+s*.38)*(1-phase*.93);h=h*(1-.62*phase)+.16*sin(phase*pi*2+i);d=-.51+.98*phase
  size=rng.uniform(.011,.042)*w*sin(pi*phase)
  polygon('Dust',[xyz(x+u*size,h+v*size,d) for u,v in [(-1,-1),(1,-1),(1,1),(-1,1)]],[(0,0),(1,0),(1,1),(0,1)])
 return groups
