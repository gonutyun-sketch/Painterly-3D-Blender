from math import *
from fracture import ease
def offsets(t,amount=1):
 x=y=z=d=0.
 for start,k,dur in [(2,.23,.16),(4,1,.35),(13.91,.37,.22)]:
  u=t-start
  if 0<=u<dur:
   p=amount*k*exp(-9*u)*(1-ease(.65*dur,dur,u))
   x+=p*.075*cos(71*u);y-=p*.064*cos(84*u);z+=p*.014*cos(54*u);d+=p*4.0
 return x,y,z,81+1.85*ease(1,4,t)*(1-ease(12,14,t))+d
def rig(bpy,scene):
 def add(name,parent=None,data=None):
  ob=bpy.data.objects.new(name,data);scene.collection.objects.link(ob);ob.parent=parent;return ob
 root=add('Camera Rig');base=add('Base Transform',root)
 base.location=(0,-11,11);base.rotation_euler.x=pi/2-atan2(5,11)
 move=add('Cinematic Motion',base);slide=add('Impact Translation',move);roll=add('Impact Rotation',slide)
 lens=add('Lens Adjustment',roll);cam=add('Final Camera',lens,bpy.data.cameras.new('Portrait'))
 scene.camera=cam;cam.data.sensor_fit='HORIZONTAL';cam.data.sensor_width=36
 for j in range(1,901):
  x,y,z,f=offsets((j-1)/60)
  slide.location=(x,y,0);roll.rotation_euler.z=z;cam.data.lens=f
  for obj,prop in [(slide,'location'),(roll,'rotation_euler'),(cam.data,'lens')]:obj.keyframe_insert(data_path=prop,frame=j)
