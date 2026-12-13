Shader "Water Shield/Dome"
{
 Properties
 {
  _Paint("Energy RGB",2D)="gray"{}
  _Grain("Noise",2D)="gray"{}
  _Elapsed("Flow time",Float)=0
  _Clock("Time in seconds",Float)=3
  _HitAge("Seconds since contact",Float)=5
  _HitDir("Local contact direction",Vector)=(0,0.55,-0.835,0)
  _Power("Gain",Range(0,3))=1
 }
 SubShader
 {
  Tags { "RenderPipeline"="UniversalPipeline" "Queue"="Transparent" "RenderType"="Transparent" }
  Pass
  {
   Blend One One
   ZWrite Off
   Cull Off
   HLSLPROGRAM
   #pragma vertex vert
   #pragma fragment frag
   #pragma target 3.5
   #include "Packages/com.unity.render-pipelines.universal/ShaderLibrary/Core.hlsl"
   #include "WaterShield.hlsl"
   TEXTURE2D(_Paint); SAMPLER(sampler_Paint);
   TEXTURE2D(_Grain); SAMPLER(sampler_Grain);
   CBUFFER_START(UnityPerMaterial)
    float4 _HitDir;
    float _Elapsed,_Clock,_HitAge,_Power;
   CBUFFER_END
   struct Input {float3 p:POSITION;float2 uv:TEXCOORD0;};
   struct Vary {float4 clipPos:SV_POSITION;float2 uv:TEXCOORD0;float3 p:TEXCOORD1;};
   Vary vert(Input v){
    Vary o;
    float3 n=normalize(v.p);
    float d=acos(clamp(dot(n,normalize(_HitDir.xyz)),-.999999,.999999));
    float t=max(_HitAge,0);
    float e=d-1.55*t;
    float deform=.031*sin(21*e)*exp(-5*abs(e)-1.5*t); 
    float strain=smoothstep(0.,.143,t)*(1-smoothstep(.225,.52,t));
    float rebound=.046*sin(17*(t-.39))*exp(-5*max(0.,t-.39))*smoothstep(.39,.51,t);
    deform+=(-.22*strain+rebound)*exp(-9*d*d)+.038*strain*exp(-78*(d-.49)*(d-.49));
    o.p=v.p*(1+deform*saturate(n.y*12)*step(0,_HitAge));
    o.clipPos=TransformObjectToHClip(o.p);
    o.uv=v.uv;
    return o;
   }
   half4 frag(Vary i):SV_Target{
    float3 n=normalize(i.p);
    float f=dot(TransformObjectToWorldNormal(n),GetWorldSpaceNormalizeViewDir(TransformObjectToWorld(i.p)));
    float t=_Elapsed,h=saturate(n.y),a=(i.uv.x-.5)*6.283185;
    float2 uv=float2(i.uv.x-.5,i.uv.y);
    float3 nv=SAMPLE_TEXTURE2D(_Grain,sampler_Grain,uv*float2(3,1.5)+float2(.036,-.09)*t).rgb;
    float wave=.13*sin(2*a-1.29*t+3*h)+.041*sin(3*a+.73*t);
    float3 paint=SAMPLE_TEXTURE2D(_Paint,sampler_Paint,uv+float2(-.048*t,.39*wave+.055*nv.g)).rgb;
    float g=dot(paint,float3(.5,.3,.2)),flow=0;
    [unroll] for(int k=0;k<3;k++){
      float ph=a-.58*t+2.0944*k+.18*sin(t*1.3+k);
      float x=atan2(sin(ph),cos(ph));
      float s=saturate(1-x*x/2.8561);
      float y=h-.42-.245*x-wave*.65-.053*(nv.r-.5)-.047*g-.1*sin(ph*2+k+t*.66);
      float w=.14*s*(.61+.78*g)+.008;
      float u=y/w,v=(y+.6*w)/(.21*w+.006),b=(y-.32*w)/(.45*w+.004);
      flow+=s*(.5*exp(-u*u)+.56*exp(-v*v)+.35*exp(-b*b));
    }
    float vis,edge,rim,ring,cells,dis;
    WaterShield_float(n,_HitDir.xyz,i.uv.y,_Clock,_HitAge,nv.r,f,vis,edge,rim,ring,cells,dis);
    float3 mint=float3(.012,1,.78),ice=float3(.57,1,1);
    float density=(.28+.72*nv.b+.7*g)*(.32+.68*rim+.5*exp(-h*4));
    float3 c=float3(.012,.12,1)*(.26*density+.47*rim)+mint*(.028*density+.41*exp(-h*11));
    c+=lerp(mint,ice,.11+.46*paint.g)*flow*(.55+1.62*g+.18*nv.g)*(1-smoothstep(.84,1.,h));
    c+=ice*pow(saturate(1-abs(f)),10)*(.68+.87*g)+mint*rim*.23*nv.g;
    c+=ice*(cells*smoothstep(.06,.3,f)+1.85*ring);
    return half4(_Power*(c*vis+edge*mint)*(f < 0 ? 0.145 : 1.0),0);
   }
   ENDHLSL
  }
 }
}
