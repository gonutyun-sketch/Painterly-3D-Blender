Shader "Painterly/RealityFractureV2/VoidCore" {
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
 Tags {"RenderPipeline"="UniversalPipeline" "RenderType"="Opaque" "Queue"="Geometry"}
 Pass {
 Cull Off
 ZWrite On
 Blend Off
 HLSLPROGRAM
 #pragma vertex vert
 #pragma fragment frag
 #include "Rupture.hlsl"
 
 half4 frag(V i):SV_Target {
 float v=i.uv.y,x=abs(i.uv.x*2-1);
 if(_Seed < -90){
 float2 g=i.world.xz;
 float2 d=abs(frac(g+.5)-.5)/max(fwidth(g),.0001);
 float bars=(1-smoothstep(.2,1.1,min(d.x,d.y)))*exp(-.045*length(g));return half4(float3(.014,.015,.019)+.033*bars,1);
 }
 clip(_Reach-abs(2*v-1));
 float3 view=GetWorldSpaceNormalizeViewDir(i.world);
 float2 plane=i.world.xy*float2(.31,.15);
 float3 c=float3(.00045,.00072,.002);
 [unroll] for(int j=0;j<3;j++){
   float2 q=plane+view.xy*(.18+j*.34)+j*.32+float2(.01,-.014)*_Phase;
   float n=SAMPLE_TEXTURE2D(_Mask,sampler_Mask,q).r;
   float mist=exp(-13*abs(x-.76+.22*n));
   c+=float3(.021,.027,.064)*mist*n*n;
   float2 sky=13*q;
   float2 cell=floor(sky);
   float id=frac(sin(dot(cell,float2(52.7,131.8)))*12213.);
   float2 coord=frac(sky)-float2(.2+.6*id,frac(8*id));
   c+=smoothstep(.91,1.,id)*exp(-280*dot(coord,coord))*.46;
 }
 float edge=SAMPLE_TEXTURE2D(_Edge,sampler_Edge,i.uv).r;
 float pulse=pow(saturate(.5+.5*sin(v*34-3*_Phase)),5);
 return half4(c+_Power*(edge+.11*(1-_Open))*(_Tint.rgb+.53)*(.41+pulse),1);
 }
 ENDHLSL
 }
 }
}
