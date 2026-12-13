from math import *
def ease(a,b,t):
 x=max(0,min(1,(t-a)/(b-a)));return x*x*(3-2*x)
def clock(t):return .5 if .5<=t<.55 else t
def event(t):
 pull=.09+.91*ease(.02,.5,t)**2
 return (pull*(1-ease(.55,.93,t))+.09*ease(4.7,6,t),ease(.94,1.07,t)*(1-ease(2.83,3.04,t)),ease(2.2,2.88,t))
def hit(t):
 return sum(v*exp(-19*(t-a)) for a,v in [(.55,.69),(.95,1),(1.79,.33),(3.033,.61)] if t>=a)
# Unequal stations along the cut. The two banks share their keel.
upper=[0,.15,.32,.34,.58,1.52,1.33,1.25,1.93,2.17,1.08,1.42,1.48,1.14,1.68,.8,.29,.61,.15,.13,0]
lower=[0,.12,.48,.85,.91,1.65,.91,1.21,1.47,1.31,1.57,2.08,1.46,1.42,.69,.25,.51,.32,.2,.07,0]
spine=[0,.01,-.07,-.01,-.26,.12,.18,.06,.37,.26,-.12,.18,.05,-.18,-.12,.23,.32,.22,.29,.03,0]
def point(j,side,r):
 k=min(19,j//6);a=j/6-k
 def line(l):return l[k]*(1-a)+l[k+1]*a
 x=j*.09-5.4
 m=sin(j*pi/120)
 y=line(spine)+m*(.06*sin(j*1.63)+.024*sin(j*5.7))
 w=line(upper if side>0 else lower)*(1+.092*sin(j*1.19+side)+.041*sin(3*j))
 y+=r*side*w
 return (x+(.12+.29*sin(.73*x+1.1))*y,.47*x+y,0.)
def geo(c,step=1):
 side=c['side'];lo,hi=c['ends'];x,y=c['center'];v=[];uv=[];f=[]
 rows=list(range(lo,hi+1,step))
 for j in rows:
  a=(j-lo)/(hi-lo)
  for r in (0,1):
   X,Y,_=point(j,side,r);v.append((X-x,Y-y,0));uv.append((r,a))
 for k,j in enumerate(rows[:-1]):
  a=2*k
  if j!=0:f.append((a,a+2,a+1))
  if rows[k+1]!=120:f.append((a+1,a+2,a+3))
 n=len(v);per=[i*2 for i in range(len(rows))]+[i*2+1 for i in reversed(range(len(rows))) if rows[i] not in (0,120)]
 for i in per:
  a,b,_=v[i]
  v.extend([(a,b,0),(a*.955,b*.955,-c['thick'])]);uv.extend([(-1,uv[i][1]),(-2,uv[i][1])])
 for i in range(len(per)):
  a=n+2*i;b=n+2*((i+1)%len(per))
  f.extend([(a,a+1,b),(b,a+1,b+1)])
 if side<0:f=[tuple(reversed(t)) for t in f]
 return v,f,uv
cells=[]
for side,bounds in [(1,[0,18,30,36,54,72,78,96,108,120]),(-1,[0,12,24,42,54,60,78,90,96,120])]:
 for lo,hi in zip(bounds,bounds[1:]):
  i=len(cells);mid=(lo+hi)//2;cx,cy,_=point(mid,side,.5);a=abs(mid-60)/60
  size=(hi-lo)/18;small=1-size
  launch=.946+.034*a+.011*(i%3)
  if i in (2,13):launch=.78 if i==2 else .85
  if i in (7,10):launch=1.72 if i==7 else 1.84
  finish=3.038-.104*a-.022*(i%3)
  if i in (16,17):launch+=.033;finish-=.037
  if i==4:finish=3.045
  launch=(floor(60*launch)+.5)/60;finish=(floor(60*finish)+.5)/60
  cells.append(dict(id=i,side=side,ends=[lo,hi],center=[cx,cy],mass=size,launch=launch,finish=finish,thick=.065+.116*size+.025*sin(i),shift=[side*(-.44+.29*cos(2*i))+.25*sin(i),side*(.82+.86*small+.24*cos(i*3.1)-.52*a),(.67+.65*small)*(1 if i%2==0 else -1)],angles=[side*(.64+.79*small+.24*cos(i*2)),.41*sin(5.3*i),.19*cos(i)*(.5+small)]))
def pose(c,t):
 i=c['id'];m=c['mass'];side=c['side'];u=t-c['launch'];end=c['finish']
 if u<=0 or t>=end:return (0,0,0),(0,0,0),0
 sec=ease(1.68,1.8,t)*(1-ease(1.81,2.2,t));ten=ease(2.2,2.79,t)
 back=1-ease(end-.091-.067*m,end,t)**1.47
 f=1-exp(-(u/(.032+.055*m))**2)
 spring=1-exp(-16*u)*(cos(32*u)+.5*sin(32*u))
 kick=(.62*f+.38*spring)*(1-.23*ten+.12*sec*cos(i))*back
 drift=ease(.08,.43,u)*back
 layer=1 if i%2==0 else -1
 lead=ease(0,.013,u)*ease(0,.013,end-t)
 planar=ease(.026,.060,u)*ease(.028,.061,end-t)
 pos=[a*kick*planar for a in c['shift']]
 pos[2]=layer*lead*(.46+abs(c['shift'][2])*.73*kick+.26*(i in (3,4))+.54*(i==7))
 drift*=planar
 pos[0]+=(.097*sin(t*4+i)+.27*sec*sin(i))*drift
 pos[1]+=side*(.082*cos(t*3.7+i)+.016*ten*sin(t*61))*drift
 pos[2]+=.18*drift*sin(t*3+2*i)
 rot=[(.56 if i in (3,4,17) else 1)*a*(.4*f+.6*spring)*back*planar*(1-.16*ten)+.092*drift*sin(3.3*t+i+j) for j,a in enumerate(c['angles'])]
 return pos,rot,kick
