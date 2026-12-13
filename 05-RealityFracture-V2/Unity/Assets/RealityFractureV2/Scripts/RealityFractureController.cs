using UnityEngine;
using System.Collections.Generic;
namespace Painterly.RealityFractureV2 {

[RequireComponent(typeof(FractureShardController))]
public sealed class RealityFractureController : MonoBehaviour {
    [Min(.01f)] public float fractureSize=1;
    [Range(.1f,2)] public float crackWidth=1;
    [Range(0,18)] public int crackBranchCount=9;
    [Min(.1f)] public float openingDuration=2.5f,holdDuration=6,closingDuration=4;
    [ColorUsage(false,true)] public Color energyColor=new Color(.44f,.38f,.72f);
    [Range(0,4)] public float energyIntensity=1;
    [Range(0,.08f)] public float distortionStrength=.039f;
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
        for(int i=0;i<6;i++)strands.Add(Spawn(ribbonModel,energy));
        var g=new GameObject("Void sparks");g.transform.SetParent(root,false);
        motes=g.AddComponent<ParticleSystem>();motes.Stop(true,ParticleSystemStopBehavior.StopEmittingAndClear);
        var main=motes.main;main.startLifetime=1.9f;main.startSize=.063f;main.maxParticles=38;
        main.startSpeed=0;main.playOnAwake=false;main.useUnscaledTime=true;
        var shape=motes.shape;shape.shapeType=ParticleSystemShapeType.Box;shape.scale=new Vector3(3.9f,7,.85f);
        var pulling=motes.velocityOverLifetime;pulling.enabled=true;pulling.radial=-.84f;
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
        float u=Seconds-2.5f;
        float t=u<0?Seconds:u<a?2.5f+2.5f*u/a:u<a+b?5+6*(u-a)/b:11+4*(u-a-b)/c;
        if(t>=15){Stop();return;}
        Draw(t);
    }
    static float Ease(float a,float b,float t)=>Mathf.SmoothStep(0,1,Mathf.InverseLerp(a,b,t));
    void Draw(float t){
        if(cameraOffset){
            cameraOffset.enableCameraShake=enableCameraShake;
            cameraOffset.cameraShakeIntensity=cameraShakeIntensity;
            if(previous<1.5f && t>=1.5f)cameraOffset.Hit(.23f,.16f);
            if(previous<2.5f && t>=2.5f)cameraOffset.Hit(1,.32f);
            if(previous<13.89f && t>=13.89f)cameraOffset.Hit(.37f,.22f);
        }
        previous=t;
        root.localScale=Vector3.one*fractureSize;
        float open=(.43f*Ease(2.5f,2.71f,t)+.57f*Ease(2.9f,5,t))*(1-Ease(13,13.92f,t));
        float split=Ease(3,5,t)*(1-Ease(11,13,t));
        float grow=Ease(1.5f,2.68f,t)*(1-Ease(13.6f,14,t));
        float pulse=t>=2.5f?Mathf.Exp(-10*(t-2.5f)):0;
        props.SetColor("_Tint",energyColor);props.SetFloat("_Power",energyIntensity);
        props.SetFloat("_Phase",t);props.SetFloat("_Open",open);props.SetFloat("_Reach",grow);
        props.SetFloat("_Warp",distortionStrength*(1+pulse));props.SetFloat("_Seed",0);
        slit.enabled=grow>0;slit.transform.localScale=new Vector3((.018f+.982f*open*(1+.025f*Mathf.Sin(3*t)+.045f*Ease(9,10,t)*(1-Ease(11,12,t))*Mathf.Sin(9*t)))*crackWidth,1,1);
        slit.SetPropertyBlock(props);
        lens.enabled=t>.5f && t<15 && distortionStrength>0;lens.SetPropertyBlock(props);
        int count=Mathf.Clamp(crackBranchCount,0,18);
        while(forks.Count<count){
            var g=new GameObject("Fissure");g.transform.SetParent(root,false);
            g.AddComponent<MeshFilter>().sharedMesh=fork;
            var r=g.AddComponent<MeshRenderer>();r.sharedMaterial=crack;forks.Add(r);
        }
        for(int j=0;j<forks.Count;j++){
            var r=forks[j];r.enabled=j<count && t>1.8f && t<13.8f;
            float y=7.1f*((j+.5f)/Mathf.Max(1,count)-.5f), side=j%2==0?1:-1;
            r.transform.localPosition=new Vector3((.105f*y+.86f*side)*open*crackWidth,y,.06f);
            r.transform.localRotation=Quaternion.Euler(0,0,Mathf.Sin(1.71f*j)*44);
            r.transform.localScale=new Vector3(side*(.96f+.27f*Mathf.Cos(j)),crackWidth,1);
            props.SetFloat("_Seed",j);r.SetPropertyBlock(props);
        }
        for(int i=0;i<strands.Count;i++){
            var r=strands[i]; r.enabled=split>0;
            r.transform.localPosition=new Vector3((i%2==0?1:-1)*(1.21f+.21f*Mathf.Cos(t+i)),2.47f*Mathf.Sin(i*2.4f),-.5f);
            r.transform.localRotation=Quaternion.Euler(0,0,14*Mathf.Sin(i+t*.51f));
            r.transform.localScale=Vector3.one*split;
            props.SetFloat("_Seed",i);r.SetPropertyBlock(props);
        }
        shards.Pose(root,props,t,split);
        props.SetFloat("_Seed",0);motes.GetComponent<Renderer>().SetPropertyBlock(props);
        var em=motes.emission;em.rateOverTime=15*particleIntensity*split*(1-Ease(11,12,t));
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
