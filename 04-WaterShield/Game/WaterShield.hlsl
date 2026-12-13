#ifndef WATER_SHIELD_INCLUDED
#define WATER_SHIELD_INCLUDED
// Shader Graph Custom Function node, File mode, Float precision.
// LocalDir and HitDir share the same space. Use UV0.y for height.
void WaterShield_float(float3 LocalDir, float3 HitDir, float Height01,
                        float Clock, float HitAge, float Noise, float Facing,
                        out float Visibility, out float Edge, out float Rim,
                        out float Wave, out float Cells, out float Displacement)
{
    float3 n = normalize(LocalDir);
    float3 pole = HitDir * rsqrt(max(dot(HitDir, HitDir), 0.000001));
    float h = sin(saturate(Height01) * 1.5707963);
    float angle = atan2(n.z, n.x);
    float sway = 0.105 * sin(3 * angle + 4 * h - 1.35 * Clock)
               + 0.049 * cos(5 * angle - 5 * h + 0.94 * Clock);
    float delta = 1.53 * smoothstep(0.42, 2.03, Clock) - 0.30 - h
                + 0.62 * sway + 0.23 * (Noise - 0.5)
                - 1.5 * smoothstep(15.88, 17.24, Clock);
    Visibility = smoothstep(-0.034, 0.04, delta);
    Edge = exp(-1600 * delta * delta) + 0.37 * exp(-169 * delta * delta);
    Rim = pow(1 - saturate(abs(Facing)), 2.8);
    float d = acos(clamp(dot(n, pole), -0.999999, 0.999999));
    float t = max(0, HitAge);
    float gate = step(0, HitAge) * (1 - step(2.8, HitAge));
    float waveRadius = .22*smoothstep(0.,.1,t)+max(0.,t-.18)*1.96;
    float front = d - waveRadius;
    float tail = d - waveRadius * 0.73;
    Wave = gate * exp(-1.32 * t) * (exp(-2601 * front * front)
         + 0.32 * exp(-169 * front * front) + 0.48 * exp(-5329 * tail * tail));
    Displacement = gate * saturate(12 * h) *
        (0.031 * sin(21 * (d - 1.55 * t)) * exp(-5 * abs(d - 1.55 * t) - 1.5 * t)
        + (-.22*smoothstep(0.,.143,t)*(1-smoothstep(.225,.52,t))+.046*sin(17*(t-.39))*exp(-5*max(0.,t-.39))*smoothstep(.39,.51,t))*exp(-9*d*d)+.038*smoothstep(0.,.143,t)*(1-smoothstep(.225,.52,t))*exp(-78*(d-.49)*(d-.49)));
    float3 reference = abs(pole.y) > 0.98 ? float3(1,0,0) : float3(0,1,0);
    float3 tangent = cross(reference, pole);
    tangent *= rsqrt(max(dot(tangent,tangent), 0.000001));
    float2 q = float2(dot(n,tangent), dot(n,cross(pole,tangent)));
    q *= 5.8 * d / max(length(q), 0.0001);
    float2 cell = float2(1.7320508,1);
    float2 a = (frac(q/cell)-0.5)*cell;
    float2 b = (frac(q/cell+0.5)-0.5)*cell;
    float2 offset = dot(a,a)<dot(b,b) ? a:b;
    float delay = t - max(0.,length(q-offset)-1.)/10.;
    float2 local = abs(offset);
    float edgeDistance = 0.5 - max(dot(local,float2(0.8660254,0.5)),local.y);
    Cells = gate * smoothstep(-0.045,0.045,delay) * exp(-5.85*max(delay-.14,0)-0.92*d)
          * (0.24 + 3.18 * (1 - smoothstep(0.02,0.044,edgeDistance)));
}

void WaterRing_float(float2 UV, float Clock, out float2 Outer, out float2 Inner, out float2 Star)
{
    float2 p = UV - 0.5;
    float3 angles = float3(-0.145,0.25,-0.08)*Clock;
    float3 x = cos(angles)*p.x + sin(angles)*p.y;
    float3 y = cos(angles)*p.y - sin(angles)*p.x;
    Outer = float2(x.x,y.x)+0.5;
    Inner = float2(x.y,y.y)+0.5;
    Star = float2(x.z,y.z)+0.5;
}
#endif
