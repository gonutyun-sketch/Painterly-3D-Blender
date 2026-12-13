from pathlib import Path
import hashlib,tarfile,io,re
P=Path(__file__).resolve().parents[1]
U=P/'Unity/Assets/RealityFracture'
def guid(p):return hashlib.md5(('Painterly-R002-RealityFracture/'+str(p)).encode()).hexdigest()
def ref(p,id,t=3):return '{fileID: %s, guid: %s, type: %s}'%(id,guid(p),t)
header='%YAML 1.1\n%TAG !u! tag:unity3d.com,2011:\n'
mats=["RealityFracture","VoidCore","SpatialDistortion","FractureEnergy","FractureShard"]+['VoidMotes']
for n,tex in zip(mats,['FractureMask','VoidNoise','DistortionMask','VoidNoise','EdgeMask','ParticleAtlas']):
 shader=n if n!='VoidMotes' else 'FractureEnergy'
 (U/'Materials'/(n+'.mat')).write_text(header+f"""--- !u!21 &2100000
Material:
  serializedVersion: 8
  m_ObjectHideFlags: 0
  m_Name: {n}
  m_Shader: {ref('Shaders/'+shader+'.shader',4800000)}
  m_CustomRenderQueue: -1
  m_SavedProperties:
    serializedVersion: 3
    m_TexEnvs:
    - _Mask:
        m_Texture: {ref('Textures/'+tex+'.png',2800000)}
        m_Scale: {{x: 1, y: 1}}
        m_Offset: {{x: 0, y: 0}}
    - _Edge:
        m_Texture: {ref('Textures/EdgeMask.png',2800000)}
        m_Scale: {{x: 1, y: 1}}
        m_Offset: {{x: 0, y: 0}}
    m_Ints: []
    m_Floats:
    - _Particle: {int(n=='VoidMotes')}
    m_Colors: []
""")
for demo in (0,1):
 s=header+"""--- !u!1 &1000
GameObject:
  m_ObjectHideFlags: 0
  serializedVersion: 6
  m_Component:
  - component: {fileID: 1001}
  - component: {fileID: 1002}
  - component: {fileID: 1004}
  m_Layer: 0
  m_Name: RealityFracture
  m_TagString: Untagged
  m_IsActive: 1
--- !u!4 &1001
Transform:
  m_GameObject: {fileID: 1000}
  serializedVersion: 2
  m_LocalRotation: {x: 0, y: 0, z: 0, w: 1}
  m_LocalPosition: {x: 0, y: 6, z: 0}
  m_LocalScale: {x: 1, y: 1, z: 1}
  m_Children: []
  m_Father: {fileID: 0}
"""
 for j in [0,2]:
  n=['RealityFractureController','RealityFractureDemo','FractureShardController'][j]
  s+=f"""--- !u!114 &{1002+j}
MonoBehaviour:
  m_ObjectHideFlags: 0
  m_GameObject: {{fileID: 1000}}
  m_Enabled: 1
  m_Script: {ref('Scripts/'+n+'.cs',11500000)}
  m_Name:
  m_EditorClassIdentifier:
"""
  if j==0:
   s+='  demo: '+str(demo)+'\n'
   s+='  partition: '+ref('Partition.json',4900000)+'\n'
   for key,index in [('crack',0),('core',1),('warp',2)]:
    s+='  '+key+': '+ref('Materials/'+mats[index]+'.mat',2100000,2)+'\n'
  else:
   s+='  shardMaterial: '+ref('Materials/FractureShard.mat',2100000,2)+'\n'
 if demo:s+='--- !u!1660057539 &9223372036854775807\nSceneRoots:\n  m_ObjectHideFlags: 0\n  m_Roots:\n  - {fileID: 1001}\n'
 (U/('Scenes/RealityFracture_Demo.unity' if demo else 'Prefabs/RealityFracture.prefab')).write_text(s)
paths=[U]+[p for p in U.rglob('*') if p.suffix!='.meta']
ids=set()
with tarfile.open(P/'Unity/RealityFracture.unitypackage','w:gz') as tar:
 for p in paths:
  g=guid(p.relative_to(U).as_posix());assert g not in ids;ids.add(g)
  kind={'.json':'TextScript','.shader':'Shader','.cs':'Mono','.mat':'NativeFormat','.png':'Texture','.fbx':'Model','.hlsl':'ShaderInclude','.prefab':'Prefab'}.get(p.suffix,'Default')
  meta='fileFormatVersion: 2\nguid: '+g+'\n'+('folderAsset: yes\n' if p.is_dir() else '')+kind+'Importer:\n  externalObjects: {}\n'
  if kind=='Texture':meta+='  mipmaps:\n    enableMipMap: 1\n    sRGBTexture: 0\n  textureType: 0\n'
  if kind=='NativeFormat':meta+='  mainObjectFileID: 2100000\n'
  if kind=='Model':meta+='  serializedVersion: 22200\n  materials:\n    materialImportMode: 0\n  meshes:\n    globalScale: 1\n    useFileUnits: 1\n    useFileScale: 1\n'
  m=Path(str(p)+'.meta');m.write_bytes(meta.encode())
  for name,b in [('pathname',p.relative_to(P/'Unity').as_posix().encode()),('asset.meta',m.read_bytes())]+([] if p.is_dir() else [('asset',p.read_bytes())]):
   inf=tarfile.TarInfo(g+'/'+name);inf.size=len(b);tar.addfile(inf,io.BytesIO(b))
refs=[]
for p in paths:
 if p.suffix in ['.prefab','.unity','.mat']:refs+=re.findall(r'guid: (\w+)',p.read_text())
assert set(refs)<=ids
with tarfile.open(P/'Unity/RealityFracture.unitypackage') as t:
 for n in t.getnames():
  if n.endswith('/pathname'):
   p=P/'Unity'/t.extractfile(n).read().decode()
   if p.is_file():assert p.read_bytes()==t.extractfile(n[:-8]+'asset').read()
print(len(paths),len(refs))
