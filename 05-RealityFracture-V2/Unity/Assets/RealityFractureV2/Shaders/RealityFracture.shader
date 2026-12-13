Shader "Painterly/RealityFractureV2/RealityFracture" {
 Properties {
 _Mask("Mask",2D)="white"{}
 _Edge("Edge",2D)="black"{}
 _Tint("Energy",Color)=(.32,.085,1,1)
 _Power("Power",Float)=1
 _Warp("Warp",Float)=.019
 _Open("Open",Float)=1
 _Phase("Seconds",Float)=8
 _Seed("Index",Float)=0
 _Reach("Extent",Float)=1
 _Particle("Atlas",Float)=0
 }
 SubShader {
 Tags {"RenderPipeline"="UniversalPipeline" "RenderType"="Transparent" "Queue"="Transparent-2"}
 Pass {
 Cull Off
 ZWrite Off
 Blend One One
 HLSLPROGRAM
 #pragma vertex vert
 #pragma fragment frag
 #include "Rupture.hlsl"
 
 half4 frag(V i):SV_Target {
 float v=i.uv.y,x=abs(i.uv.x*2-1);
 float grow=smoothstep(1.8+.055*fmod(_Seed,9),2.72,_Phase)*(1-smoothstep(12.4,13.76,_Phase));
 clip(grow-v-.0001);
 float beam=exp(-10*x*x)*SAMPLE_TEXTURE2D(_Mask,sampler_Mask,i.uv).r;
 return half4(_Power*.42*beam*(_Tint.rgb+0.65*beam)*(.8+.4*sin(v*22-4*_Phase)),1);
 }
 ENDHLSL
 }
 }
}
