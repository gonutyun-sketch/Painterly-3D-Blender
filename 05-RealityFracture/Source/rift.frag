const vec3 violet=vec3(.236,.053,1.);
const vec3 lilac=vec3(.565,.32,1.);
const vec3 ice=vec3(.87,.76,1.);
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
    float l=length(p*vec2(1.,1./(1.+2.5*o)));
    float ripple=exp(-l*1.35)*gate;
    vec2 bend=(p+vec2(.14*sin(p.y*4.-t),.15*cos(t+p.x*3.)))*ripple*(.94+1.4*hit);
    vec2 g=wp.xy;
    if(!raw)g+=vec2(bend.x,bend.y*2.4)+vec2(.085*sin(p.y*5.+t),.18*sign(p.x))*ripple;
    float d=length(wp.xy-vec2(0,2.));float fade=1.-smoothstep(8.,48.,d);
    c=vec3(.010,.011,.0135)+vec3(.005)*fade;
    c+=fade*(grid(g*.97)*.022+grid(g*.194)*.016);
    if(raw){
     c+=fade*(ring(g.x,.004)*vec3(.01,.036,.018)+ring(g.y,.004)*vec3(.061,.013,.009));
     c+=vec3(.036,.065,.092)*grid((p+bend)*3.8)*ripple*3.*(1.-smoothstep(3.5,5.15,abs(p.y)));
    }else{
     c+=violet*(.096*o*ga((wp.y-1.)*.32)*ga(wp.x*.7)+.061*ripple+.16*hit*ga(l));
     c*=1.-.44*ripple;
    }
 }else if(raw){
   if(k==8){alpha=ga(a.x*3.)*ga(a.y*2.);c=vec3(.7);}
   else if(k==6){
    c=mix(vec3(.036,.053,.072),vec3(.55,.68,.81),wire);
    alpha=.48+.52*wire;
   }else if(k==7){c=vec3(.23,.47,.61);alpha=.51+.46*wire;}
   else if(k==3 || k==4 || k==5){c=vec3(.39,.47,.56)*(.45+.55*wire);}
   else if(k==1){c=vec3(.035,.044,.06)+wire*vec3(.3,.41,.53);}
   else {c=vec3(.125,.175,.208)+.18*wire;alpha=o;}
 }else if(k==1){
   vec2 q=wp.xz*vec2(.38,.16);
   vec3 z=texture(maskTex,q+vec2(.04*t,-.09*t)).rgb;
   vec3 h=texture(maskTex,2.2*q+z.rg*.34-vec2(.05*t,.04*t)).rgb;
   float strand=ga((h.r-.52)*24.)*z.g;
   c=vec3(.0011,.0007,.0034)+violet*(.027*strand+.011*h.b+.054*pow(x,4.));
   c+=lilac*ga((v-.56-.19*sin(t*.8))*89.)*ga((a.x-.39)*6.)*.92;
   float ridge=abs(a.x+.21*sin(v*20.-t*1.7)+.35*(z.g-.53)+.26*(h.r-.4));
   float envelope=smoothstep(.08,.78,x)*(.4+.6*ga(4.*(v-.51)));
   float surge=.3+.7*pow(.5+.5*sin(22.*v+3.*t+z.y*3.),2.);
   float contour=abs(ridge-.59+.19*(z.x-.6));
   c+=o*violet*(envelope*(.11+.43*surge)+.3*ga(contour*10.)+.24*ga((ridge-.37)*22.)*surge);
   c+=o*lilac*(.66*ga(contour*57.)*surge+.12*ga((ridge-.48)*49.));
   c+=o*ice*ga(contour*102.)*pow(surge,6.)*.78;
   float stars=texture(maskTex,wp.xz*3.2+vec2(.0,-.23*t)).g;
   c+=ice*pow(clamp((stars-.58)*2.62,0.,1.),9.)*.44;
 }else if(k==2){
   float a0=texture(maskTex,vec2(uv.x*.17+v,4.*v-.14*t)).r;
   float wave=.6+.4*sin(32.*v-2.*t+a0*3.);
   c=violet*(.014+.68*exp(-5.1*uv.x)*(.67+wave)+.23*ga((uv.x-.34-.21*a0)*25.));
   c+=lilac*.27*ga((uv.x-.81)*61.)*wave;
   alpha=smoothstep(.0,.23,o);
 }else if(k==3 || k==4 || k==5){
   float dist=k==3?abs(uv.x-.38)*2.:x;
   float flash=pow(.5+.5*cos(v*29.-t*4.4+sin(13.*v)),6.);
   float b=(k==3?1.86:k==4?1.06:.66)*(.62+flash*1.51+hit*1.4);
   float slit=k==4?ga((dist-.46)*8.):ga(dist*4.7);
   c=violet*(.25+.99*ga(dist*2.7))*b+ice*(1.33*slit+.19*ga(dist*3.))*b;
   if(k==4)c*=.055+.945*smoothstep(.16,.38,x);
   alpha=1.-smoothstep(.52,1.,dist);
 }else if(k==6){
   float id=floor(float(gl_PrimitiveID)+.5);
   float ph=id*2.39996;
   vec2 du=vec2(cos(ph+.4*sin(t+ph)),sin(ph+.29*t));
   vec2 off=du*vec2(.021,.008)*(.64+.34*cos(ph)+.34*uv.x);
   vec2 dest=clamp(ss+off,vec2(.501,0.),vec2(.999,1.));
   vec3 bg=texture(under,dest).rgb;
   bg.b=texture(under,dest+off*.05).b;
   float shine=ga((uv.y+.6*uv.x-.53-.49*sin(t+ph))*8.);
   c=bg*(.63+.45*cos(ph))+violet*(.028+.052*uv.y+.21*shine);
   c+=mix(violet,ice,.35+.34*sin(ph+t))*wire*(.79+shine);
   alpha=.88;
 }else if(k==7){
   float flow=.5+.5*cos(v*16.-t*4.+sin(7.*v));
   c=violet*(.57+1.36*flow)+ice*ga(a.x*5.)*2.15;
   alpha=(1.-smoothstep(.0,1.,x))*(.54+.46*flow);
 }else{
   c=ice*2.8;alpha=ga(a.x*4.1)*ga(a.y*2.8);
 }
 outColor=vec4(c*boost,alpha);
}
