import bpy,json
from pathlib import Path
s=bpy.context.scene
c=s.camera
os=[s.objects['Plate_%02d'%i] for i in range(18)]
res={}
for h in [2170,3840,1670]:
 bounds=[0,0];reset=0
 for f in range(1,361):
  s.frame_set(f)
  m=c.calc_matrix_camera(bpy.context.evaluated_depsgraph_get(),x=2160,y=h)
  if h==1670:m[0][0]*=.845;m[1][1]*=.845;m[1][2]+=.103
  m=m@c.matrix_world.inverted()
  if f==1:initial=[o.matrix_world.copy() for o in os]
  for o,ref in zip(os,initial):
   if f>=184:reset=max(reset,max(abs(a-b) for ra,rb in zip(o.matrix_world,ref) for a,b in zip(ra,rb)))
   mat=m@o.matrix_world
   for v in o.data.vertices:
    p=mat@v.co.to_4d()
    for j in range(2):bounds[j]=max(bounds[j],abs(p[j]/p.w))
 res[h]=dict(ndc=bounds,returnError=reset)
res['materials']=len({o.active_material.name for o in os+[s.objects['Ground'],s.objects['Chasm']] if o.active_material})
print(res)
Path(__file__).with_name("bounds.json").write_text(json.dumps(res,indent=2))
