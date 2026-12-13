from math import *
from fracture import ease
def offsets(t,amount=1):
 x=y=z=d=0.
 for start,k,dur in [(.55,.58,.119),(.95,1,.226),(1.79,.29,.08),(3.033,.63,.171)]:
  u=t-start
  if 0<=u<dur:
   p=amount*k*exp(-16*u)*(1-ease(.65*dur,dur,u))
   x+=p*.122*cos(94*u);y-=p*.07*cos(80*u);z+=p*.016*cos(61*u);d+=p*1.82
 return x,y,z,33.7+1.65*ease(0,.5,t)*(1-ease(.58,.94,t))+d
def rig(bpy,scene):
 def add(name,parent=None,data=None):
  ob=bpy.data.objects.new(name,data);scene.collection.objects.link(ob);ob.parent=parent;return ob
 root=add('Camera Rig');base=add('Base Transform',root)
 base.location=(0,-11,11);base.rotation_euler.x=pi/2-atan2(5,11)
 move=add('Cinematic Motion',base);slide=add('Impact Translation',move);roll=add('Impact Rotation',slide)
 lens=add('Lens Adjustment',roll);cam=add('Final Camera',lens,bpy.data.cameras.new('Portrait'))
 scene.camera=cam;cam.data.sensor_fit='HORIZONTAL';cam.data.sensor_width=36
 for j in range(1,361):
  from fracture import clock
  t=clock((j-1)/60);x,y,z,f=offsets(t);power=ease(.54,1.63,t)*(1-ease(2.5,3.84,t))
  dx=.76*sin(1.8*t-1.62)*power
  move.location=(dx,.092*power,-.24*power);move.rotation_euler.y=atan2(dx,11.84)
  for prop in ['location','rotation_euler']:move.keyframe_insert(data_path=prop,frame=j)
  slide.location=(x,y,0);roll.rotation_euler.z=z;cam.data.lens=f
  for obj,prop in [(slide,'location'),(roll,'rotation_euler'),(cam.data,'lens')]:obj.keyframe_insert(data_path=prop,frame=j)
