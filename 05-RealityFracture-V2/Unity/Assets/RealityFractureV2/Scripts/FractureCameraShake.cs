using UnityEngine;
using System.Collections.Generic;
namespace Painterly.RealityFractureV2 {

[DisallowMultipleComponent]
public sealed class FractureCameraShake : MonoBehaviour {
    public bool enableCameraShake=true;
    [Range(0,2)] public float cameraShakeIntensity=1;
    Vector3 home;
    Quaternion baseRotation;
    float life,span,amplitude;
    void OnEnable(){home=transform.localPosition;baseRotation=transform.localRotation;}
    public void Hit(float strength,float duration){
        if(!isActiveAndEnabled || !enableCameraShake)return;
        amplitude=strength;span=duration;life=0;
    }
    public void Clear(){
        span=0;transform.localPosition=home;transform.localRotation=baseRotation;
    }
    void LateUpdate(){
        if(!enableCameraShake || life>=span){Clear();return;}
        float w=amplitude*cameraShakeIntensity*Mathf.Exp(-9*life)*(1-Mathf.SmoothStep(0,1,life/span));
        transform.localPosition=home+w*new Vector3(.075f*Mathf.Cos(71*life),-.064f*Mathf.Cos(84*life),.37f);
        transform.localRotation=baseRotation*Quaternion.Euler(0,0,.8f*w*Mathf.Cos(54*life));
        life+=Time.unscaledDeltaTime;
    }
    void OnDisable()=>Clear();
}
}
