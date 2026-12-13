using UnityEngine;
using System.Collections.Generic;
namespace Painterly.RealityFractureV2 {

[DisallowMultipleComponent]
public sealed class FractureShardController : MonoBehaviour {
    [Range(0,40)] public int shardCount=11;
    [Range(0,2)] public float shardSeparation=1,shardMovementSpeed=1;
    public GameObject shardModel;
    public Material shardMaterial;
    readonly List<Renderer> pieces=new();
    public void Pose(Transform parent,MaterialPropertyBlock props,float t,float split){
        int total=Mathf.Clamp(shardCount,0,40);
        if(!shardModel || !shardMaterial || split<=0){Hide();return;}
        while(pieces.Count<total){
            var obj=Instantiate(shardModel,parent,false);
            var r=obj.GetComponentInChildren<MeshRenderer>();
            r.sharedMaterial=shardMaterial;
            r.shadowCastingMode=UnityEngine.Rendering.ShadowCastingMode.Off;
            pieces.Add(r);
        }
        for(int i=0;i<pieces.Count;i++){
            var r=pieces[i]; r.enabled=i<total;
            float angle=i*2.39996f,sgn=i%2==0?-1:1;
            float a=t*shardMovementSpeed*(.61f+i*.045f)+angle;
            float h=7.43f*((i+.5f)/Mathf.Max(1,total)-.5f);
            float size=.70f+.32f*Mathf.Cos(angle);
            float u=split*shardSeparation;
            var tr=r.transform;
            tr.localPosition=new Vector3(h*.09f+sgn*(1.12f+u*(.87f+.23f*Mathf.Cos(a))),h+u*.29f*Mathf.Sin(a),-u*(.87f+.41f*Mathf.Sin(a*.75f)));
            tr.localRotation=Quaternion.Euler(21*Mathf.Sin(a),40*Mathf.Cos(a),32*Mathf.Cos(angle)+17*Mathf.Sin(a));
            tr.localScale=size*split*new Vector3(.74f+.36f*Mathf.Sin(angle),1+.37f*Mathf.Cos(angle),1);
            props.SetFloat("_Seed",angle);r.SetPropertyBlock(props);
        }
        props.SetFloat("_Seed",0);
    }
    public void Hide(){foreach(var p in pieces)if(p)p.enabled=false;}
    void OnDisable()=>Hide();
}
}
