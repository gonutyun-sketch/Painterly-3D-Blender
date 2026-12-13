import bpy,json,sys
from mathutils.bvhtree import BVHTree
from pathlib import Path
D=Path(__file__).resolve().parent;sys.path.insert(0,str(D.parent/'Source'))
from fracture import *
from mathutils import Vector,Euler
s=bpy.context.scene
out={}
for step in [1,3]:
 G=[geo(c,step) for c in cells]
 events={}; area=1e9; bad=0
 for v,f,uv in G:
  for a,b,d in f:
   cross=(Vector(v[b])-Vector(v[a])).cross(Vector(v[d])-Vector(v[a]))
   area=min(area,cross.length*.5)
   if uv[a][0]>=0 and cross.z<=0:bad+=1
 for frame in range(47,185):
  trees=[];active=[]
  for c,(v,f,uv) in zip(cells,G):
   p,r,k=pose(c,(frame-1)/60);a=Euler(r).to_matrix()
   pts=[a@Vector(q)+Vector(p)+Vector((*c['center'],0)) for q in v]
   tree=BVHTree.FromPolygons(pts,f,all_triangles=True)
   for i,t in enumerate(trees):
    if (active[i] or k>0) and t.overlap(tree):events.setdefault(str((i,c['id'])),[]).append(frame)
   trees.append(tree);active.append(k>0)
 out[step]=dict(vertices=sum(len(g[0]) for g in G),triangles=sum(len(g[1]) for g in G),minArea=area,flipped=bad,intersections={k:[min(v),max(v),len(v)] for k,v in events.items()})
print(json.dumps(out))
(D/'geometry.json').write_text(json.dumps(out,indent=2))
