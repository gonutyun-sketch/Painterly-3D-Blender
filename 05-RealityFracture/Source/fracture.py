from math import *
from random import Random
def ease(a,b,x):
 q=max(0,min(1,(x-a)/(b-a)));return q*q*(3-2*q)
def event(t):
 return (ease(1,2,t)*(1-ease(14,14.85,t)),ease(4,4.85,t)*(1-ease(12.3,13.95,t)),ease(5,6.84,t)*(1-ease(12,13.73,t)))
# height, offset, west and east limits in the plane of the tear
spine=[(-5.28,-1.34,0,0),(-4.49,-.74,.052,.02),(-4.24,-.86,.04,.12),(-3.11,-.32,.27,.094),(-3.43,-.18,.06,.023),(-2.32,-.47,.19,.49),(-2.56,-.16,.07,.4),(-1.88,-.29,.21,.51),(-1.23,.04,.65,.24),(-1.46,-.04,.49,.63),(-.7,-.10,.61,.62),(-.38,-.33,.24,.85),(.14,.09,.99,.61),(.38,.14,.92,.72),(.83,.02,.46,.77),(.64,.13,.51,.54),(1.39,.16,.39,.52),(2.08,.52,.77,.38),(1.94,.44,.48,.18),(2.51,.30,.39,.36),(3.47,.91,.24,.16),(3.26,.78,.03,.15),(4.13,.76,.04,.045),(5.14,1.37,0,0)]
# monotonic sampling keeps the closed slit continuous
spine=sorted(spine)
forks=[(2,-1,[(-1.32,-3.8),(-1.29,-3.29),(-1.88,-2.81)]),(5,1,[(.55,-2.09),(.96,-2.74),(.89,-3.02),(1.57,-3.93)]),(7,-1,[(-1.46,-1.39),(-1.36,-1.74),(-2.27,-2.52)]),(10,1,[(.99,-.52),(1.4,-1.47),(1.84,-1.59),(2.25,-2.41)]),(12,-1,[(-1.17,.61),(-1.87,.38),(-1.73,.29),(-2.42,-.35)]),(13,1,[(1.39,1.07),(1.35,.83),(2.33,1.81)]),(16,-1,[(-.81,2.08),(-1.16,1.94),(-2.28,3.52)]),(17,1,[(1.18,2.28),(1.98,3.35)]),(19,-1,[(-.51,3.49),(-.44,3.78),(-.87,4.69)]),(21,1,[(1.47,3.91),(2.17,4.43)])]
def xyz(x,v,d):return (x,.413803*v+.910366*d,6+.910366*v-.413803*d)
def geometry(t):
 rng=Random(802)
 gate,o,w=event(t)
 burst=exp(-5*(t-4)) if t>=4 else 0
 reach=(.05+1.9*ease(2,3,t)+3.55*ease(3,4,t))*(1-ease(13.42,14.4,t))
 if t<2:reach=0
 breath=1+.051*sin(2.8*t)+.022*sin(8*t)+.11*ease(10,12,t)*sin(10*t)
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
  q=(h+5.28)/10.6
  for j,(s,b) in enumerate([(-1,l),(1,r)]):
   depth=(-.19+.22*sin(i*7.31+j*2.3))*o-.02 if i not in [0,23] else -.02
   offset=g*(.009+b*o*breath+.073*burst)*s*(0 if i in [0,23] else 1)
   u=x+offset
   banks[j].append((u,h,depth))
   lips[j].append((xyz(u-s*.053*g,h,depth-.031),xyz(u+s*.084*g,h,depth-.033),q))
   walls[j].append((xyz(u,h,depth-.01),xyz(x+.70*offset,h,.64),q))
  core.append((xyz(banks[0][-1][0],h,.8),xyz(banks[1][-1][0],h,.8),q))
 strip("Chasm",core)
 for j in range(2):
  strip("Escarpment",walls[j]);strip("Rim",lips[j])
 for i,(root,s,points) in enumerate(forks):
  a=banks[int(s>0)][root]
  line=[a]
  amount=ease(3+.085*(i%6),3.95+.05*(i%3),t)*(1-ease(12.7,13.79,t))
  for j,(x,h) in enumerate(points):
   u,v,d=line[-1]
   z=.073*sin(i*19+j*7.3)
   line.append((.47*x+.53*u+z,.47*h+.53*v-.73*z,d+.072))
   line.append((x,h,-.16+.21*sin(j*3+i)))
  widths=[(.044+.061*o*(i%3==0))*(1-j/len(line))**1.26*ease(j/len(line)-.13,j/len(line)+.09,amount)*min(1,amount*15) for j in range(len(line))]
  widths[-1]=0
  ribbon('Forks',line,widths)
  for j in (1,len(line)-2):
   x,h,d=line[j];z=rng.choice([-1,1])*.39
   ribbon('Hairline',[(x,h,d),(x+.19*s,h+z,d-.12),(x+.33*s,h+z*.85,d-.1),(x+.44*s,h+z*1.66,d+.16)],[widths[j]*.39,widths[j]*.2,widths[j]*.17,0])
 # Detached scalene facets, with a different hinge and phase for every face
 for i in range(26):
  s=(-1,1)[i%2];a=i*2.39996
  size=rng.uniform(.67,1.06) if i<5 else rng.uniform(.31,.65) if i<14 else rng.uniform(.09,.28)
  k=[12,10,16,17,6][i] if i<5 else rng.randrange(3,21)
  x,h,d=banks[int(s>0)][k]
  shift=w*(.46+.54*rng.random())
  phase=sin(t*(.58+.05*i)+a)
  x+=s*shift*(1.01+.14*phase);h+=shift*(.76*cos(a)+.18*sin(t+a));d-=shift*(.46+1.27*rng.random()+.22*phase)
  b=.28*phase+.54*sin(a)
  points=[]
  for u,v,z in [(-.34,-.43,.04),(.31,-.25,-.05),(.08,.82,.17)]:
   points.append(xyz(x+size*w*(u*cos(b)-v*sin(b)),h+size*w*(v*cos(b)+u*sin(b)),d+size*w*(z+u*phase)))
  polygon('Facets',points,[(0,0),(1,0),(0,1)])
 # Curled trails flowing off the lips
 for i in range(8):
  s=(-1,1)[i%2];a=i*2.37
  x,h,d=banks[int(s>0)][[9,7,15,12,11,16,6,10][i]]
  power=ease(4.71+.13*(i%4),6.65,t)*(1-ease(10.48+.16*(i%4),12.6,t))
  pts=[];width=[]
  for j in range(42):
   u=j/41;theta=6.1*u+a+1.53*t
   pts.append((x+power*s*(.87*sin(3.15*u)+.56*u+.39*u*sin(theta)),h+power*(u*(2.37+sin(a))+.47*sin(theta)*u),d-.29-u*.81-.41*u*cos(theta)))
   width.append(power*(.054+.049*(i%3==0))*sin(pi*u)**.61)
  ribbon('Threads',pts,width)
 # A sparse cloud of pointed motes
 for i in range(55):
  s=(-1,1)[i%2];phase=(rng.random()+t*rng.uniform(.12,.36))%1
  if i%3==0 or t>11:phase=1-phase
  x,y,d=banks[int(s>0)][rng.randint(2,21)]
  x+=phase*s*rng.uniform(.51,1.32);y+=phase*rng.uniform(-2.1,2.2);d-=phase*1.7
  size=rng.uniform(.011,.049)*w*sin(pi*phase)
  polygon('Dust',[xyz(x+u*size,y+v*size,d) for u,v in [(-1,-2),(1,-2),(1,2),(-1,2)]],[(0,0),(1,0),(1,1),(0,1)])
 return groups
