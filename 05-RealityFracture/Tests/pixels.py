import json,numpy as np
from pathlib import Path
from PIL import Image
from concurrent.futures import ThreadPoolExecutor
D=Path(__file__).resolve().parent
out={}
for folder in ['Frames','Solo']:
 def get(f):
  with Image.open(D.parent/'Revision'/folder/('%04d.png'%f)) as a:
   assert a.size==(2160,3840)
   return np.array(a.resize((135,240),Image.Resampling.BOX),dtype=np.int16)
 with ThreadPoolExecutor(3) as pool:
  a=np.stack(list(pool.map(get,range(1,361))))
 d=abs(np.diff(a,axis=0)).mean((1,2,3))
 out[folder]=dict(peak=(d.argsort()[-10:][::-1]+2).tolist(),min_mean=float(a.mean((1,2,3)).min()),max_mean=float(a.mean((1,2,3)).max()),hold=d[30:32].tolist(),loop=float(abs(a[-1]-a[0]).mean()))
 print(folder,out[folder],flush=True)
(D/'pixels.json').write_text(json.dumps(out,indent=2))
