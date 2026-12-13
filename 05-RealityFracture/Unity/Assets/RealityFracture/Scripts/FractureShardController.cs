using UnityEngine;
using System.Collections.Generic;
namespace Painterly.RealityFracture {
public sealed class FractureShardController : MonoBehaviour {
 [System.Serializable] public class Vertex {public float x,y,z,u,w;}
 [System.Serializable] public class Shape {public Vertex[] v;public int[] indices;}
 [System.Serializable] public class Key {public int f;public float[] p,q;public float a;
 public Vector3 P=>new Vector3(p[0],p[1],p[2]);
 public Quaternion Q=>new Quaternion(q[0],q[1],q[2],q[3]);}
 [System.Serializable] public class Cell {
 public int id; public float[] center; public Shape mesh; public Key[] keys;
 public float launch,finish;
 public Vector3 Origin=>new Vector3(center[0],center[1],0);}
 [System.Serializable] public class Data {public Cell[] cells;}
 public Material shardMaterial;
 Cell[] cells;
 MeshRenderer[] plates;
 MeshRenderer abyss;
 readonly List<Mesh> owned=new List<Mesh>();
 MaterialPropertyBlock props;
 MeshRenderer Create(Transform parent,string label,Material mat,Cell[] group,bool rest){
 var go=new GameObject(label);go.transform.SetParent(parent,false);go.layer=gameObject.layer;
 var v=new List<Vector3>();var idx=new List<int>();var uv=new List<Vector2>();
 foreach(var c in group){
 var remap=new Dictionary<int,int>();
 for(int j=0;j<c.mesh.indices.Length;j+=3){
 if(rest && c.mesh.v[c.mesh.indices[j]].u<0)continue;
 for(int h=0;h<3;h++){
 int src=c.mesh.indices[j+h];
 if(!remap.TryGetValue(src,out int dest)){
 var p=c.mesh.v[src];dest=v.Count;remap.Add(src,dest);
 v.Add(new Vector3(p.x,p.y,p.z)+(rest?c.Origin:Vector3.zero));
 uv.Add(new Vector2(p.u,p.w));}
 idx.Add(dest);}}}
 var mesh=new Mesh{name=label};owned.Add(mesh);mesh.SetVertices(v);mesh.SetUVs(0,uv);mesh.SetTriangles(idx,0);
 go.AddComponent<MeshFilter>().sharedMesh=mesh;
 var r=go.AddComponent<MeshRenderer>();r.sharedMaterial=mat; r.shadowCastingMode=UnityEngine.Rendering.ShadowCastingMode.Off;return r;}
 public void Build(TextAsset file,Material core,Transform parent){
 cells=JsonUtility.FromJson<Data>(file.text).cells;props=new MaterialPropertyBlock();
 abyss=Create(parent,"Exposed space",core,cells,true);plates=new MeshRenderer[cells.Length];
 for(int j=0;j<cells.Length;j++)plates[j]=Create(parent,"Plate "+cells[j].id,shardMaterial,new[]{cells[j]},false);}
 public void Sample(float t,float separation,float power,float warp,Color tint,float dust,float width,int count){
 props.Clear();props.SetFloat("_Phase",t);props.SetFloat("_Power",power);props.SetFloat("_Warp",warp);
 props.SetColor("_Tint",tint);props.SetFloat("_Dust",dust);props.SetFloat("_Reach",width);
 abyss.SetPropertyBlock(props);
 float f=t*60+1;
 for(int j=0;j<cells.Length;j++){
 var c=cells[j];var r=plates[j];bool active=(c.id*7+3)%18<count;var k=c.keys;int a=0,b=k.Length-1;
 while(b-a>1){int m=(a+b)/2;if(k[m].f>f)b=m;else a=m;}
 float s=Mathf.InverseLerp(k[a].f,k[b].f,f);
 r.transform.localPosition=c.Origin+(active?separation:0)*Vector3.Lerp(k[a].P,k[b].P,s);
 r.transform.localRotation=active?Quaternion.Lerp(k[a].Q,k[b].Q,s):Quaternion.identity;
 props.SetFloat("_Open",active?Mathf.Clamp01(Mathf.Lerp(k[a].a,k[b].a,s)):0);
 props.SetFloat("_Seed",c.id);props.SetFloat("_Launch",c.launch);r.SetPropertyBlock(props);}}
 void OnDestroy(){foreach(var mesh in owned)Destroy(mesh);}
}
}
