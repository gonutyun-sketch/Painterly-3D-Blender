Shader "Painterly/RealityFracture/RealityFracture" {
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
 _Launch("Release",Float)=.95
 _Dust("Trace",Float)=1
 _Particle("Atlas",Float)=0
 }
 SubShader {
 Tags {"RenderPipeline"="UniversalPipeline" "RenderType"="Opaque" "Queue"="Geometry"}
 Pass {
 Cull Off
 ZWrite On
 Blend Off
 HLSLPROGRAM
 #pragma vertex vert
 #pragma fragment frag
 #include "Rupture.hlsl"
 #include "Packages/com.unity.render-pipelines.universal/ShaderLibrary/DeclareOpaqueTexture.hlsl"
 half4 frag(V i):SV_Target {
 
 float2 g=i.world.xz*1.13;
 float2 d=abs(frac(g+.5)-.5)/max(fwidth(g),.0001);
 float bars=(1-smoothstep(.2,1.1,min(d.x,d.y)))*exp(-.04*length(g));
 return half4(float3(.014,.015,.019)+.042*bars,1);
 }
 ENDHLSL
 }
 }
}
