using UnityEngine;
namespace Painterly.RealityFracture {
[RequireComponent(typeof(FractureShardController))]
public sealed class RealityFractureController:MonoBehaviour {
 public TextAsset partition;
 public Material crack,core,warp;
 public bool demo,loop=true,enableCameraShake=true;
 public FractureCameraShake cameraOffset;
 [Range(0,2)]public float cameraShakeIntensity=1;
 [Range(0,2)]public float shardSeparation=1,energyIntensity=1,particleIntensity=1;
 [Range(0,.08f)]public float distortionStrength=.026f;
 [Range(.25f,3)]public float crackWidth=1;
 public Color energyColor=new Color(.43f,.32f,.88f);
 [Range(.05f,3)]public float playbackSpeed=1;
 public float fractureSize=1;
 FractureShardController shards;
 GameObject surface,rig; Renderer lens; MaterialPropertyBlock mpb;
 [Range(-180,180)]public float directionDegrees;
 [Range(1,18)]public int shardCount=18;
 [Range(.1f,4)]public float openingSpeed=1,recoverySpeed=1;
 [Range(.05f,6)]public float holdDuration=1.7f;
 float clock,elapsed;
 public float Duration=>1.1f/openingSpeed+holdDuration+3.2f/recoverySpeed;
 Renderer Place(PrimitiveType type,Transform parent,Vector3 pos,Vector3 scale,Material mat){
 var g=GameObject.CreatePrimitive(type);g.transform.SetParent(parent,false);g.layer=gameObject.layer;
 g.transform.localPosition=pos;g.transform.localScale=scale;
 var col=g.GetComponent<Collider>();col.enabled=false;Destroy(col);
 var r=g.GetComponent<Renderer>();r.sharedMaterial=mat;return r;}
 void Awake(){
 rig=new GameObject("Rupture");rig.transform.SetParent(transform,false);
 surface=new GameObject("Partition");surface.transform.SetParent(rig.transform,false);
 if(demo){
 rig.transform.localRotation=Quaternion.Euler(24.44f,0,0);
 Place(PrimitiveType.Plane,transform,Vector3.down*6,Vector3.one*40,crack);
 var g=new GameObject("Demo Camera");g.transform.SetParent(transform,false);
 g.transform.localPosition=new Vector3(0,5,-11);g.transform.LookAt(transform);
 var cam=g.AddComponent<Camera>();cam.clearFlags=CameraClearFlags.SolidColor;cam.backgroundColor=new Color(.12f,.125f,.14f);
 cam.fieldOfView=2*Mathf.Rad2Deg*Mathf.Atan(Mathf.Max(.48f,.58f/cam.aspect));cameraOffset=g.AddComponent<FractureCameraShake>();}
 shards=GetComponent<FractureShardController>();shards.Build(partition,core,surface.transform);
 lens=Place(PrimitiveType.Quad,rig.transform,Vector3.forward*.05f,new Vector3(16,11,1),warp);
 mpb=new MaterialPropertyBlock();Seek(0);}
 public void Seek(float t){
 elapsed=Mathf.Clamp(t,0,Duration);
 float h=elapsed-1.1f/openingSpeed;
 clock=h<0?elapsed*openingSpeed:h<holdDuration?1.1f+h*1.7f/holdDuration:2.8f+(h-holdDuration)*recoverySpeed;
 if(clock>=.5f&&clock<.55f)clock=.5f;
 rig.transform.localRotation=Quaternion.Euler(demo?24.44f:0,0,directionDegrees);
 rig.transform.localScale=Vector3.one*Mathf.Max(.01f,fractureSize);
 surface.SetActive(clock>=.55f&&clock<5);
 if(surface.activeSelf)shards.Sample(clock,shardSeparation,energyIntensity,distortionStrength,energyColor,particleIntensity,crackWidth,shardCount);
 lens.enabled=clock>0&&clock<6;
 mpb.SetFloat("_Phase",clock);mpb.SetFloat("_Warp",distortionStrength);
 mpb.SetFloat("_Open",Mathf.InverseLerp(.95f,1.1f,clock)*(1-Mathf.InverseLerp(2.8f,3.05f,clock)));
 lens.SetPropertyBlock(mpb);}
 void Hit(float t,float p,float duration,float old){
 if(old<t&&clock>=t)cameraOffset.Hit(p,duration);}
 void Update(){
 float old=clock;float next=elapsed+Time.deltaTime*playbackSpeed;Seek(loop?next%Duration:next);
 if(!cameraOffset)return;
 cameraOffset.enableCameraShake=enableCameraShake;cameraOffset.cameraShakeIntensity=cameraShakeIntensity;
 Hit(.55f,.43f,.09f,old);Hit(.95f,1,.22f,old);Hit(1.8f,.34f,.12f,old);Hit(3.033f,.52f,.14f,old);}
 void OnDisable(){if(cameraOffset)cameraOffset.Clear();if(rig)rig.SetActive(false);}
 void OnEnable(){if(rig)rig.SetActive(true);}
}
}
