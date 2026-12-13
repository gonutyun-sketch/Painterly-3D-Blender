const vec3 violet=vec3(.183,.086,.51);
const vec3 lilac=vec3(.44,.32,.86);
const vec3 ice=vec3(.859,.90,1.);
float ga(float a){return exp(-a*a);}
float grid(vec2 xy){
 vec2 f=abs(fract(xy+.5)-.5)/max(fwidth(xy),vec2(.00001));
 return 1.-smoothstep(.22,1.05,min(f.x,f.y));
}
float ring(float a,float w){return 1.-smoothstep(w,w+fwidth(a)+.0001,abs(a));}
void main(){
 int k=int(data.x);bool raw=data.w<0.;
 float t=state.x,gate=state.y,o=state.z,hit=state.w;
 vec2 ss=gl_FragCoord.xy/resolution;
 vec2 p=(vec2(fract(ss.x*2.),ss.y)-.5)*vec2(5.25,18.67);
 vec2 a=uv*2.-1.;
 vec3 c=vec3(0);float alpha=1.;
 float v=uv.y;
 float x=abs(a.x);
 vec3 steps=bary/max(fwidth(bary),vec3(.0001));
 float wire=1.-smoothstep(.22,1.18,min(min(steps.x,steps.y),steps.z));
 float boost=data.z;
 if(k==0){
    vec2 axis=vec2(p.x-.17*p.y,p.y);
   float l=length(axis*vec2(1.,1./(1.+2.24*o)));
   float wave=sin(t*1.82+p.y*2.4)+.34*cos(p.x*6.+p.y*4.-t);
   float pinch=exp(-l*(1.24-.69*o))*gate;
   float flank=tanh(7.*axis.x);
   vec2 bend=pinch*(axis*(1.67+.69*hit)+o*vec2(.44*wave,.58*sin(2.*t+p.y)));
   vec2 g=wp.xy;
   float within=1.-smoothstep(4.15,6.48,abs(p.y));
   if(!raw){
     g+=bend*vec2(.97,2.1)+within*o*flank*vec2(.37+.15*sin(t),.77+.25*cos(1.6*t));
     g.y+=o*pinch*.47*wave;
   }
   float d=length(wp.xy-vec2(0,3));float fade=1.-smoothstep(10.,52.,d);
   c=vec3(.010,.011,.0135)+vec3(.009)*fade;
   c+=fade*(grid(g*1.13)*.042+grid(g*.226)*.024);
   if(raw){
     c+=fade*(ring(g.x,.004)*vec3(.01,.03,.018)+ring(g.y,.004)*vec3(.061,.013,.009));
     c+=vec3(.08,.15,.21)*grid((axis+bend)*2.35)*pinch*.81*within*fade;
   }else{
     c+=vec3(.018,.031,.061)*pinch*fade*(.53+.19*wave+.78*hit);
     c+=lilac*.041*o*ga((wp.y-1.)*.46)*ga(wp.x*.62);
   }
 }else if(raw){
   if(k==8){alpha=ga(a.x*3.)*ga(a.y*3.);c=vec3(.7);}
   else if(k==6){
    c=mix(vec3(.036,.053,.072),vec3(.55,.68,.81),wire);
    alpha=.48+.52*wire;
   }else if(k==7){c=vec3(.23,.47,.61);alpha=.51+.46*wire;}
   else if(k==3 || k==4 || k==5){c=vec3(.54,.61,.69)*(.45+.55*wire);}
   else if(k==1){c=vec3(.035,.044,.06)+wire*vec3(.3,.41,.53);}
   else {c=vec3(.125,.175,.208)+.18*wire;alpha=o;}
 }else if(k==1){
   vec2 coord=vec2(wp.x,.413803*wp.y+.910366*(wp.z-6.));
   vec2 ray=coord-vec2(.21*v,.16);
   vec3 fog=vec3(0.);
   float deep=0.;
   for(int j=0;j<3;j++){
     float layer=float(j);
     vec2 plane=ray*(1.+.29*layer)-vec2(data.y*(.12+.29*layer),.03*t);
     vec2 m=plane*vec2(.17,.087)+vec2(.016*t,-.021*t)+layer*.31;
     vec3 seed=texture(maskTex,m).rgb;
     float n=texture(maskTex,2.21*m+seed.rg*.41).r;
     float belt=abs(plane.x-.22*plane.y+.63*sin(.75*plane.y+layer+.3*t)+.31*(seed.y-.5));
     float edge=ga((belt-1.32-.47*n)*2.8);
     fog+=mix(vec3(.04,.12,.29),violet,n)*edge*(.021+.26*pow(n,3.))*(1.-.25*layer);
     vec2 sky=plane*(2.7+layer*.29)+layer*51.;
     vec2 cell=floor(sky);vec2 id=fract(sin(vec2(dot(cell,vec2(13.271,59.37)),dot(cell,vec2(74.28,45.94))))*12437.5);
     float star=length((fract(sky)-.15-.7*id)/max(vec2(.014),min(vec2(.042),fwidth(sky))));
     deep+=ga(star*1.04)*smoothstep(.84,.99,id.x)*(.21+id.y)*(1.-.22*layer);
   }
   float voidMask=smoothstep(.24,1.69,length(ray*vec2(1.,.53)));
   c=vec3(.00038,.00061,.0017)+fog*(.11+.89*voidMask)+ice*deep*o;
   c+=vec3(.008,.016,.052)*pow(x,4.);
 }else if(k==2){
   vec2 pos=vec2(wp.x,wp.z);
   float n=texture(maskTex,vec2(uv.x*.42+v,4.*v-.081*t)).r;
   float wave=.54+.45*sin(39.*v-2.*t+n*4.);
   float cut=ga((uv.x-.15-.54*n)*38.);
   c=vec3(.004,.008,.019)+vec3(.052,.069,.114)*pow(1.-uv.x,2.)*(.2+wave);
   c+=lilac*(.09*cut+.32*exp(-11.*uv.x))*(.23+wave);
   float grain=texture(maskTex,pos*vec2(.57,.35)+t*.023).r;
   float film=ga((uv.x-.32-.49*grain-.055*sin(v*23.+t))*26.);
   c+=vec3(.12,.145,.28)*(.33+wave)*film+.12*vec3(.24,.35,.62)*pow(grain,3.);
   alpha=smoothstep(.0,.19,o);
 }else if(k==3 || k==4 || k==5){
   float dist=k==3?abs(uv.x-.54)*2.:x;
   float flash=pow(.5+.5*cos(v*28.-t*3.3+sin(17.*v)),7.);
   float b=(k==3?1.73:k==4?.79:.43)*(.28+flash*1.29+hit*1.5);
   float slit=ga(dist*6.);
   c=(lilac*.73*ga(dist*2.42)+ice*1.88*slit)*b;
   alpha=1.-smoothstep(.39,1.,dist);
 }else if(k==6){
   float id=floor(v);float phase=id*2.39996;
   vec2 shift=vec2(cos(phase+.26*sin(t)),sin(phase+.41*cos(t+phase)));
   vec2 off=shift*vec2(.032,.015)*(.74+.28*cos(phase)+.25*uv.x);
   vec2 dest=clamp(ss+off,vec2(.502,.0),vec2(.998,1.));
   vec3 bg=texture(under,dest).rgb;
   float side=smoothstep(.16,.83,cos(fract(v)*6.283185+phase+.62*t));
   float rim=smoothstep(1.-max(.018,1.4*fwidth(uv.x)),1.,uv.x);
   bg.b=texture(under,dest+off*.044*rim).b;
   c=bg*(.59+.51*sin(phase))+.009*vec3(.28,.59,.96);
   c+=ice*rim*(.07+.87*side)+vec3(.036,.054,.097)*pow(uv.x,6.)*side;
   alpha=.98;
 }else if(k==7){
   float n=texture(maskTex,wp.xz*vec2(.74,.39)-vec2(.09,.31)*t).g;
   c=lilac*(.1+.27*n);
   alpha=ga(1.87*a.x)*sin(v*3.14159)*pow(n,2.)*.71;
 }else{
   c=ice*1.88;alpha=ga(a.x*3.1)*ga(a.y*3.1);
 }
 outColor=vec4(c*boost,alpha);
}
