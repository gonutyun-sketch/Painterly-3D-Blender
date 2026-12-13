Shader "Water Shield/Seal"
{
 Properties { _Seal("Seal RGB",2D)="black"{} _Elapsed("Flow time",Float)=0
  _Clock("Time",Float)=3 _HitAge("Hit age",Float)=5 }
 SubShader {
  Tags { "RenderPipeline"="UniversalPipeline" "Queue"="Transparent-1" "RenderType"="Transparent" }
  Pass {
   Cull Off ZWrite Off Blend One One
   HLSLPROGRAM
   #pragma vertex vert
   #pragma fragment frag
   #include "Packages/com.unity.render-pipelines.universal/ShaderLibrary/Core.hlsl"
   #include "WaterShield.hlsl"
   TEXTURE2D(_Seal); SAMPLER(sampler_Seal);
   CBUFFER_START(UnityPerMaterial)
    float _Elapsed,_Clock,_HitAge;
   CBUFFER_END
   struct V {float4 p:SV_POSITION;float2 uv:TEXCOORD0;};
   V vert(float3 p:POSITION,float2 uv:TEXCOORD0){V o;o.p=TransformObjectToHClip(p);o.uv=uv;return o;}
   half4 frag(V i):SV_Target {
    float2 a,b,c;
    WaterRing_float(i.uv,_Elapsed,a,b,c);
    float r=length(i.uv-.5)*4.744;
    float gate=smoothstep(0.,.37,_Clock-.2*(2.2-r))*(1-smoothstep(16.92,17.8,_Clock));
    float pulse=1+.095*sin(3*_Elapsed)+1.9*step(0,_HitAge)*exp(-7.6*max(0,_HitAge));
    float3 col=SAMPLE_TEXTURE2D(_Seal,sampler_Seal,a).r*float3(1.24,1.2,.94)
      +SAMPLE_TEXTURE2D(_Seal,sampler_Seal,b).g*float3(.012,1,.78)
      +SAMPLE_TEXTURE2D(_Seal,sampler_Seal,c).b*float3(.45,.66,.78);
    col+=float3(.57,1,1)*2*exp(-2200*(r-2)*(r-2));
    return half4(.63*gate*pulse*col,0);
   }
   ENDHLSL
  }
 }
}
