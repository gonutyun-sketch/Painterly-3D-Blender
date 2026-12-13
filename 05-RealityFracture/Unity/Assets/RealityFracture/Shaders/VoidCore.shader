Shader "Painterly/RealityFracture/VoidCore" {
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
 float2 flow=float2(.29*i.world.x,.17*i.world.y);
 float n=SAMPLE_TEXTURE2D(_Mask,sampler_Mask,flow+float2(.023,-.07)*_Phase).r;
 float ridge=exp(-45*abs(x-.36-.44*n));
 float edge=SAMPLE_TEXTURE2D(_Edge,sampler_Edge,i.uv).r;
 float pulse=pow(saturate(.5+.5*sin(v*34-3*_Phase)),5);
 float3 deep=float3(.002,.001,.005)+_Tint.rgb*(.018*n+ridge*.33+pow(x,5)*.67);
 return half4(deep+_Power*(edge+.53*(1-_Open))*(_Tint.rgb+.65)*(1+pulse),1);
 }
 ENDHLSL
 }
 }
}
