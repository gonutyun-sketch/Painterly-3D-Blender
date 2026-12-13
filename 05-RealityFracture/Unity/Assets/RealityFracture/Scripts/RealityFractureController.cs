using UnityEngine;
using System.Collections.Generic;
namespace Painterly.RealityFracture {

[RequireComponent(typeof(FractureShardController))]
public sealed class RealityFractureController : MonoBehaviour {
    [Min(.01f)] public float fractureSize=1;
    [Range(.1f,2)] public float crackWidth=1;
    [Range(0,18)] public int crackBranchCount=10;
    [Min(.1f)] public float openingDuration=3,holdDuration=5,closingDuration=3;
    [ColorUsage(false,true)] public Color energyColor=new Color(.32f,.085f,1);
    [Range(0,4)] public float energyIntensity=1.3f;
    [Range(0,.08f)] public float distortionStrength=.019f;
    [Range(0,3)] public float particleIntensity=1;
    public bool enableCameraShake=true;
    [Range(0,2)] public float cameraShakeIntensity=1;
    public bool playOnStart=true, demo;
    public FractureCameraShake cameraOffset;
    public GameObject fractureModel, ribbonModel, distortionModel;
    public Material crack, core, energy, warp, particles;
    public bool Playing {get;private set;}
    public float Seconds {get;private set;}
    FractureShardController shards;
    Transform root;
    Renderer slit, lens;
    ParticleSystem motes;
    readonly List<Renderer> forks=new(),strands=new();
    readonly MaterialPropertyBlock props=new();
    Mesh fork;
    float previous;
    Renderer Spawn(GameObject model,Material material){
        var r=Instantiate(model,root,false).GetComponentInChildren<MeshRenderer>();
        r.sharedMaterial=material;
        r.shadowCastingMode=UnityEngine.Rendering.ShadowCastingMode.Off;
        r.receiveShadows=false;
        return r;
    }
    void Awake(){
        root=new GameObject("Spatial rupture").transform;root.SetParent(transform,false);
        shards=GetComponent<FractureShardController>();
        slit=Spawn(fractureModel,core);
        lens=Spawn(distortionModel,warp);
        fork=new Mesh{name="Branch strip"};
        var points=new List<Vector3>();var uv=new List<Vector2>();var tris=new List<int>();
        for(int j=0;j<=8;j++){
            float u=j/8f,y=j==0?0:.11f*Mathf.Sin(j*4.17f)+.39f*u;
            for(int k=0;k<2;k++){
                points.Add(new Vector3(1.5f*u,y+(k-.5f)*.088f*(1-u),-.06f));
                uv.Add(new Vector2(k,u));
            }
            int v=2*j;
            if(j>0)tris.AddRange(new[]{v-2,v-1,v,v,v-1,v+1});
        }
        fork.SetVertices(points);fork.SetUVs(0,uv);fork.SetTriangles(tris,0);
        for(int i=0;i<8;i++)strands.Add(Spawn(ribbonModel,energy));
        var g=new GameObject("Void sparks");g.transform.SetParent(root,false);
        motes=g.AddComponent<ParticleSystem>();motes.Stop(true,ParticleSystemStopBehavior.StopEmittingAndClear);
        var main=motes.main;main.startLifetime=1.9f;main.startSize=.093f;main.maxParticles=72;
        main.startSpeed=.69f;main.playOnAwake=false;main.useUnscaledTime=true;
        var shape=motes.shape;shape.shapeType=ParticleSystemShapeType.Box;shape.scale=new Vector3(1,6,.5f);
        motes.GetComponent<ParticleSystemRenderer>().sharedMaterial=particles;
        if(demo)MakeStage();
        root.gameObject.SetActive(false);
    }
    void MakeStage(){
        var rig=new GameObject("Impulse offset").transform;rig.SetParent(transform,false);
        rig.localPosition=new Vector3(0,5,-14);rig.LookAt(transform);
        cameraOffset=rig.gameObject.AddComponent<FractureCameraShake>();
        var go=new GameObject("Preview camera");go.transform.SetParent(rig,false);
        var cam=go.AddComponent<Camera>();cam.backgroundColor=new Color(.125f,.13f,.14f);
        cam.clearFlags=CameraClearFlags.SolidColor;cam.fieldOfView=53;
        var floor=GameObject.CreatePrimitive(PrimitiveType.Plane);
        floor.transform.SetParent(transform,false);floor.transform.localPosition=Vector3.down*6;
        floor.transform.localScale=Vector3.one*27;Destroy(floor.GetComponent<Collider>());
        var r=floor.GetComponent<Renderer>();r.sharedMaterial=core;
        props.SetFloat("_Seed",-99);r.SetPropertyBlock(props);props.Clear();
    }
    void Start(){if(playOnStart)Play();}
    public void Play(){
        if(!isActiveAndEnabled)return;
        Stop();Seconds=0;previous=-1;Playing=true;root.gameObject.SetActive(true);
        Draw(0);motes.Play();
    }
    public void Stop(){
        Playing=false;
        if(motes)motes.Stop(true,ParticleSystemStopBehavior.StopEmittingAndClear);
        if(root)root.gameObject.SetActive(false);
        if(cameraOffset && cameraOffset.isActiveAndEnabled)cameraOffset.Clear();
    }
    void OnDisable()=>Stop();
    void OnDestroy(){if(fork)Destroy(fork);}
    void Update(){
        if(!Playing)return;
        Seconds+=Time.unscaledDeltaTime;
        float a=Mathf.Max(.1f,openingDuration),b=Mathf.Max(.1f,holdDuration),c=Mathf.Max(.1f,closingDuration);
        float u=Seconds-4;
        float t=u<0?Seconds:u<a?4+3*u/a:u<a+b?7+5*(u-a)/b:12+3*(u-a-b)/c;
        if(t>=15){Stop();return;}
        Draw(t);
    }
    static float Ease(float a,float b,float t)=>Mathf.SmoothStep(0,1,Mathf.InverseLerp(a,b,t));
    void Draw(float t){
        if(cameraOffset){
            cameraOffset.enableCameraShake=enableCameraShake;
            cameraOffset.cameraShakeIntensity=cameraShakeIntensity;
            if(previous<2 && t>=2)cameraOffset.Hit(.23f,.16f);
            if(previous<4 && t>=4)cameraOffset.Hit(1,.35f);
            if(previous<13.91f && t>=13.91f)cameraOffset.Hit(.37f,.22f);
        }
        previous=t;
        root.localScale=Vector3.one*fractureSize;
        float open=Ease(4,4.85f,t)*(1-Ease(12.3f,13.95f,t));
        float split=Ease(5,6.84f,t)*(1-Ease(12,13.73f,t));
        float grow=Ease(2,4,t)*(1-Ease(13.45f,14.4f,t));
        float pulse=t>=4?Mathf.Exp(-10*(t-4)):0;
        props.SetColor("_Tint",energyColor);props.SetFloat("_Power",energyIntensity);
        props.SetFloat("_Phase",t);props.SetFloat("_Open",open);props.SetFloat("_Reach",grow);
        props.SetFloat("_Warp",distortionStrength*(1+pulse));props.SetFloat("_Seed",0);
        slit.enabled=grow>0;slit.transform.localScale=new Vector3((.028f+.972f*open)*crackWidth,1,1);
        slit.SetPropertyBlock(props);
        lens.enabled=t>1 && t<14.8f && distortionStrength>0;lens.SetPropertyBlock(props);
        int count=Mathf.Clamp(crackBranchCount,0,18);
        while(forks.Count<count){
            var g=new GameObject("Fissure");g.transform.SetParent(root,false);
            g.AddComponent<MeshFilter>().sharedMesh=fork;
            var r=g.AddComponent<MeshRenderer>();r.sharedMaterial=crack;forks.Add(r);
        }
        for(int j=0;j<forks.Count;j++){
            var r=forks[j];r.enabled=j<count && t>3 && t<13.8f;
            float y=7.1f*((j+.5f)/Mathf.Max(1,count)-.5f), side=j%2==0?1:-1;
            r.transform.localPosition=new Vector3(.16f*y*open*crackWidth,y,-.03f);
            r.transform.localRotation=Quaternion.Euler(0,0,Mathf.Sin(1.71f*j)*44);
            r.transform.localScale=new Vector3(side*(.96f+.27f*Mathf.Cos(j)),crackWidth,1);
            props.SetFloat("_Seed",j);r.SetPropertyBlock(props);
        }
        for(int i=0;i<strands.Count;i++){
            var r=strands[i]; r.enabled=split>0;
            r.transform.localPosition=new Vector3((i%2==0?1:-1)*(.68f+.32f*Mathf.Cos(t+i)),2.47f*Mathf.Sin(i*2.4f),-.5f);
            r.transform.localRotation=Quaternion.Euler(0,0,34*Mathf.Sin(i+t*.51f));
            r.transform.localScale=Vector3.one*split;
            props.SetFloat("_Seed",i);r.SetPropertyBlock(props);
        }
        shards.Pose(root,props,t,split);
        props.SetFloat("_Seed",0);motes.GetComponent<Renderer>().SetPropertyBlock(props);
        var em=motes.emission;em.rateOverTime=24*particleIntensity*split*(1-Ease(10,12,t));
    }
    void OnGUI(){
        if(!demo)return;
        GUILayout.BeginArea(new Rect(16,16,220,180),GUI.skin.box);
        if(GUILayout.Button("Replay"))Play();
        if(GUILayout.Button("Close"))Stop();
        enableCameraShake=GUILayout.Toggle(enableCameraShake,"Camera impulse");
        GUILayout.Label("Refraction");
        distortionStrength=GUILayout.HorizontalSlider(distortionStrength,0,.06f);
        GUILayout.EndArea();
    }
}
}
