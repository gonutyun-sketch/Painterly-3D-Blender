Shader "Painterly/RealityFractureV2/FractureShard" {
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
 Tags {"RenderPipeline"="UniversalPipeline" "RenderType"="Transparent" "Queue"="Transparent+2"}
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
 float d=1-i.uv.x;
 float edge=1-smoothstep(0,.01+fwidth(d),d);
 float2 q=GetNormalizedScreenSpaceUV(i.pos);
 float2 du=float2(cos(_Seed),sin(_Seed))*(.82+.24*cos(_Phase+_Seed))*_Warp;
 float3 c=0;
 if(_Warp>.00001)c=SampleSceneColor(saturate(q+du));
 return half4(c+_Tint.rgb*(.011+.009*sin(_Seed)+edge*_Power*smoothstep(-.24,.88,cos(v*6.283+_Seed+.57*_Phase))),_Warp>.00001 ? .86 : .22+.69*edge);
 }
 ENDHLSL
 }
 }
}
