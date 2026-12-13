#include "Packages/com.unity.render-pipelines.universal/ShaderLibrary/Core.hlsl"
TEXTURE2D(_Mask); SAMPLER(sampler_Mask);
TEXTURE2D(_Edge); SAMPLER(sampler_Edge);
CBUFFER_START(UnityPerMaterial)
float4 _Tint;
float _Power,_Warp,_Open,_Phase,_Seed,_Reach,_Particle,_Launch,_Dust;
CBUFFER_END
struct A{float4 pos:POSITION;float2 uv:TEXCOORD0;};
struct V{float4 pos:SV_POSITION;float2 uv:TEXCOORD0;float3 world:TEXCOORD1;};
V vert(A a){
 V i;i.world=TransformObjectToWorld(a.pos.xyz);i.pos=TransformWorldToHClip(i.world);
 i.uv=lerp(a.uv,a.uv*.5,_Particle);return i;
}
