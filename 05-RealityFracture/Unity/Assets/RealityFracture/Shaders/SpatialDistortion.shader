Shader "Painterly/RealityFracture/SpatialDistortion" {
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
 float m=smoothstep(0,.48,_Phase)*(1-smoothstep(3.05,5.96,_Phase));
 float2 a=i.uv*2-1;
 float2 q=GetNormalizedScreenSpaceUV(i.pos);
 float depth=SAMPLE_TEXTURE2D(_Mask,sampler_Mask,i.uv).r;
 float falloff=1-smoothstep(.65,1,max(abs(a.x),abs(a.y)));
 float2 du=(a*(.63+depth)+float2(.13*sin(a.y*13+_Phase),.39*sign(a.x)*_Open))*_Warp*m*falloff;
 float3 c=SampleSceneColor(saturate(q+du));
 c.b=SampleSceneColor(saturate(q+du*1.026)).b;
 return half4(c,m*falloff);
 }
 ENDHLSL
 }
 }
}
