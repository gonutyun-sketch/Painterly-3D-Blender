Shader "Painterly/RealityFracture/FractureShard" {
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
 Tags {"RenderPipeline"="UniversalPipeline" "RenderType"="Transparent" "Queue"="Transparent+2"}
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
 
 float2 uv=GetNormalizedScreenSpaceUV(i.pos);
 float ph=_Seed*2.39996;
 float2 delta=float2(cos(ph),sin(ph))*_Open*_Warp;
 float3 bg=SampleSceneColor(saturate(uv+delta));
 bg.b=SampleSceneColor(saturate(uv+delta*1.04)).b;
 float dt=_Phase-_Launch;
 float2 a=i.uv;
 float wall=1-step(0,a.x);
 a.x=abs(a.x)-wall;
 float2 d=min(a,1-a)/max(.00001,fwidth(a));
 float gate=smoothstep(.55,.63,_Phase)*(1-smoothstep(3.04,5,_Phase));
 float flash=step(0,dt)*exp(-16*max(0,dt));
 float flow=.5+.5*sin(i.world.y*3.5+ph+_Phase*5);
 float rim=1-smoothstep(.05,1.48*_Reach+flash,min(d.x,d.y));
 float3 c=bg*(1-_Open*(.48+.27*cos(ph)))+float3(.008,.012,.04)*_Open;
 c=lerp(c,c*.23,wall*_Open);
 float grain=SAMPLE_TEXTURE2D(_Mask,sampler_Mask,a).r;
 c+=gate*_Power*(rim*(.32+flash+flow*.39)+_Open*(.09+grain*.19)*exp(-.14*d.x))*lerp(_Tint.rgb,float3(.9,.93,1),.48);
 return half4(c,1);
  }
 ENDHLSL
 }
 }
}
