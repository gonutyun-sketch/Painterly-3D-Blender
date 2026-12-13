Shader "Painterly/RealityFracture/FractureEnergy" {
 Properties {
 _Mask("Mask",2D)="white"{}
 _Edge("Edge",2D)="black"{}
 _Tint("Energy",Color)=(.32,.085,1,1)
 _Power("Power",Float)=1
 _Warp("Warp",Float)=.019
 _Open("Open",Float)=1
 _Phase("Seconds",Float)=1.15
 _Seed("Index",Float)=0
 _Reach("Extent",Float)=1
 _Particle("Atlas",Float)=0
 }
 SubShader {
 Tags {"RenderPipeline"="UniversalPipeline" "RenderType"="Transparent" "Queue"="Transparent+5"}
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
 float flow=SAMPLE_TEXTURE2D(_Mask,sampler_Mask,float2(i.uv.x,v-.26*_Phase)).r;
 if(_Particle>.5)flow=SAMPLE_TEXTURE2D(_Mask,sampler_Mask,i.uv).r;
 float beam=exp(-6*x*x)*sin(3.14159*v);
 float power=lerp(beam*.22*flow*flow,flow*flow,_Particle);
 return half4(_Power*power*(_Tint.rgb+power*.65),1);
 }
 ENDHLSL
 }
 }
}
