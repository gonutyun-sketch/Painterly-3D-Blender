using UnityEngine;

public sealed class WaterShieldDriver : MonoBehaviour
{
    public Renderer dome, seal;
    public Light impactLight;
    public ParticleSystem burst;
    public bool startActive = true;
    private MaterialPropertyBlock block;
    private float elapsed, clock, hitAge;
    private Vector3 dir = new Vector3(.4f,.6f,-.7f).normalized;

    void OnEnable() {
        block = new MaterialPropertyBlock();
        clock = startActive ? 2.1f : 0f;
        hitAge = 8f;
    }
    public void RaiseShield() { clock = 0f; hitAge = 8f; }
    public void LowerShield() { clock = 15.88f; }
    public void Pulse(Vector3 worldPoint) {
        if (!dome || clock >= 15.88f) return;
        Vector3 v = dome.transform.InverseTransformPoint(worldPoint);
        if (v.sqrMagnitude < .00001f || v.y < 0) return;
        dir = v.normalized;
        hitAge = 0;
        if (burst) {
            burst.transform.position = dome.transform.TransformPoint(dir*2);
            burst.transform.up = dome.transform.TransformDirection(dir);
            burst.Emit(24);
        }
    }
    void Apply(Renderer target) {
        if (!target) return;
        target.GetPropertyBlock(block);
        block.SetFloat("_Clock",clock);
        block.SetFloat("_Elapsed",elapsed);
        block.SetFloat("_HitAge",hitAge);
        block.SetVector("_HitDir",dir);
        target.SetPropertyBlock(block);
    }
    void LateUpdate() {
        elapsed += Time.deltaTime;
        clock = clock < 15.88f ? Mathf.Min(clock+Time.deltaTime,15.87f) : Mathf.Min(clock+Time.deltaTime,18f);
        Apply(dome); Apply(seal);
        if (impactLight && dome) {
            impactLight.transform.position = dome.transform.TransformPoint(dir*2);
            impactLight.intensity = 5f*Mathf.Exp(-7.6f*hitAge);
        }
        hitAge += Time.deltaTime;
    }
    void OnDisable() { if (impactLight) impactLight.intensity=0; }
}
