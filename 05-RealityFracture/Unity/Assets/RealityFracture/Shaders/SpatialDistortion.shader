Shader "Painterly/RealityFracture/SpatialDistortion" {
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
 Tags {"RenderPipeline"="UniversalPipeline" "RenderType"="Transparent" "Queue"="Transparent-20"}
 Pass {
 Cull Off
 ZWrite Off
 Blend SrcAlpha OneMinusSrcAlpha
 HLSLPROGRAM
 #pragma vertex vert
 #pragma fragment frag
 #include "Rupture.hlsl"
 #include "Packages/com.unity.render-pipelines.universal/ShaderLibrary/DeclareOpaqueTexture.hlsl"
 half4 frag(V i):SV_Target {
 float v=i.uv.y,x=abs(i.uv.x*2-1);
 float m=SAMPLE_TEXTURE2D(_Mask,sampler_Mask,i.uv).r*smoothstep(1,2,_Phase)*(1-smoothstep(14,14.8,_Phase));
 float2 q=GetNormalizedScreenSpaceUV(i.pos);
 float2 du=(i.uv-.5)*m*6*_Warp;
 return half4(SampleSceneColor(saturate(q+du)),saturate(5*m));
 }
 ENDHLSL
 }
 }
}
