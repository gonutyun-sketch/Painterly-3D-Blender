Shader "Painterly/RealityFracture/VoidCore" {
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
 Tags {"RenderPipeline"="UniversalPipeline" "RenderType"="Transparent" "Queue"="Transparent-5"}
 Pass {
 Cull Off
 ZWrite Off
 Blend Off
 HLSLPROGRAM
 #pragma vertex vert
 #pragma fragment frag
 #include "Rupture.hlsl"
 #include "Packages/com.unity.render-pipelines.universal/ShaderLibrary/DeclareOpaqueTexture.hlsl"
 half4 frag(V i):SV_Target {
 
 float3 view=GetWorldSpaceNormalizeViewDir(i.world);
 float3 c=float3(.0007,.001,.004);
 [unroll] for(int j=0;j<3;j++){
 float2 q=float2(i.world.x,i.world.y-.46*i.world.x)*float2(.11,.47)+view.xy*(.23+j*.39)+j*.32+float2(.13,-.038)*_Phase;
 float n=SAMPLE_TEXTURE2D(_Mask,sampler_Mask,q).r;
 float v=abs(q.y-.32*j+.23*n+.06*sin(12*q.x+_Phase));
 c+=float3(.048,.053,.18)*(.4+n)*exp(-7*v)+_Dust*.13*exp(-120*v)*smoothstep(.41,.85,n);
 }
 float flash=step(.95,_Phase)*exp(-16*max(0,_Phase-.95));
 return half4(c+_Power*_Tint.rgb*(flash+.13*pow(saturate(i.uv.x),15)),1);
  }
 ENDHLSL
 }
 }
}
