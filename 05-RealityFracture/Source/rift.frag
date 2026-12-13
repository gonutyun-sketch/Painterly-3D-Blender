const vec3 purple=vec3(.24,.108,.61),blue=vec3(.14,.36,.96),lilac=vec3(.53,.36,1.),ice=vec3(1.,.88,1.);
float ga(float x){return exp(-x*x);}
float grid(vec2 xy){
 vec2 f=abs(fract(xy+.5)-.5)/max(fwidth(xy),vec2(.00001));
 return 1.-smoothstep(.18,1.15,min(f.x,f.y));
}
float N(vec2 m){return texture(maskTex,fract(m)).r;}
float stroke(vec2 q){
 float n=N(q*vec2(.13,.54));
 float s=N(q*vec2(.24,1.21)+.18*n);
 return .11+.42*s+.30*smoothstep(.52,.57,n+.3*s)+.19*smoothstep(.43,.52,s);
}
void main(){
 int k=int(data.x);bool raw=data.w<0.;
 float t=state.x,load=state.y,o=state.z,hit=state.w;
 float h=abs(resolution.y),cut=resolution.y<0.?h:round(h*.565);
 vec2 ss=gl_FragCoord.xy/vec2(resolution.x,h);
 vec2 p=(vec2(ss.x,(gl_FragCoord.y-(raw?cut:0.))/resolution.x)-vec2(.5,.5*(raw?h-cut:cut)/resolution.x))*12.6;
 vec2 a=vec2(p.x,p.y-.47*p.x);
 float second=smoothstep(1.64,1.81,t)*(1.-smoothstep(1.81,2.19,t));
 float closeIn=smoothstep(2.18,2.82,t)*(1.-smoothstep(2.82,3.06,t));
 float echo=step(3.03,t)*exp(-2.74*max(0.,t-3.03));
 float shear=tanh(5.*(a.y+.18*sin(a.x*3.)));
 vec3 c=vec3(0.);
 vec3 steps=bary/max(fwidth(bary),vec3(.0001));
 float wire=1.-smoothstep(.14,1.,min(min(steps.x,steps.y),steps.z));
 float action=smoothstep(.55,.85,t)*(1.-smoothstep(2.88,3.05,t));
 if(k==0){
   float d=length(wp.xy-vec2(0,4));
   float fade=1.-smoothstep(9.,59.,d);
   float dist=length(a*vec2(.51,1.));
   float pinch=load*exp(-.33*dist*dist);
   float crest=ga(.24*a.y)*ga(.16*a.x);
   float wave=.22*sin(a.x*2.1+t*5.)+.12*sin(3.*a.y+t*3.);
   vec2 g=wp.xy;
   vec2 def=pinch*(p*vec2(1.29,2.18)+vec2(.4*a.y,-.57*a.x));
   def+=shear*crest*(.37*action+.67*o+.54*hit+.51*second)*vec2(-.89+wave,2.2+wave);
   def+=crest*(o+echo)*vec2(.38*sin(a.y*2.+t*6.),wave*1.54);
   def+=echo*ga((dist-(t-3.03)*6.)*1.5)*vec2(.25,.86)*shear;
   g+=def*(raw?.23:1.);
   c=vec3(.018,.020,.026)+vec3(.018,.018,.023)*fade;
   c+=fade*(grid(g*1.19)*.065+grid(g*.238)*.024);
   if(raw)c+=vec3(.04,.14,.21)*grid((p+.41*def)*1.84)*(.61*pinch+.38*action*crest);
   else{
    c+=fade*crest*(purple*(.11*o+.18*pinch+.3*hit)+blue*.038*second);
    c+=(.13*o+.49*hit+.09*echo)*lilac*ga(.24*wp.x)*ga(.36*(wp.y-1.))*fade;
    c+=fade*ice*(.15*pinch+.61*hit)*ga(3.*a.y)*ga(.46*a.x);
   }
 }else if(k==1){
   vec2 r=vec2(wp.x,.413803*wp.y+.910366*(wp.z-6.));
   vec2 q=vec2(r.x,r.y-.47*r.x);
   c=vec3(.0006,.0004,.0024);
   float s=sign(q.y);
   for(int j=0;j<4;j++){
     float z=float(j);
     vec2 m=q*(1.+z*.18)-vec2(data.y*.42*z,.063*z*sin(4.*t));
     float X=m.x;float Y=m.y+.19*sin(1.6*X+z+t*2.7)+.07*sin(X*3.4+t*1.2);
     float u=abs(Y+.07*sin(4.*X+z))+.075*abs(X);
     float b=stroke(vec2(X-s*(1.44*t+z*3.),Y+.38*z));
     float f=u-(1.77-.227*z+.24*sin(z*3.+X*.84+t*1.7))*(1.-.43*closeIn)+.21*b;
     float edge=ga(f*21.)*smoothstep(.26,.74,b);
     float face=smoothstep(-.028,.016,f)*ga(f*2.6);
     vec3 ink=mix(purple,blue,.46+.41*sin(z*3.+X));
     c+=ink*(face*.42*b+edge*.58+ga(f*2.2)*.108)*exp(-.46*z);
     c+=ice*.96*edge*pow(b,4.)*exp(-.47*z);
   }
   c+=purple*(.32*hit+.095*second)*ga(q.y);
   c+=lilac*o*(.07+.31*stroke(vec2(q.x,q.y*2.)))*pow(uv.x,7.);
   if(raw)c=vec3(.018,.027,.047)+wire*vec3(.042,.067,.107)+vec3(.045,.11,.16)*pow(uv.x,5.);
 }else{
   float id=(data.x-6.)*32.,ph=id*2.399;
   float amt=clamp(data.z,0.,1.);
   float wall=step(uv.x,-.5);
   float v=wall>.5?-uv.x-1.:uv.x;
   float rim=wall>.5?v:min(v,1.-v);
   float side=min(uv.y,1.-uv.y);
   float pixel=max(.001,fwidth(v));
   float line=1.-smoothstep(.004,.016+pixel*1.2,rim);
   float joint=1.-smoothstep(.003,.008+fwidth(uv.y),side);
   float seam=wall>.5?1.:1.-step(.5,v);
   float sweep=smoothstep(.528,.582,t-.013*abs(wp.x));
   float delay=.628+.027*mod(id*7.,6.)+.032*cos(ph);
   float branch=smoothstep(delay,delay+.071,t-.036*uv.y);
   float first=.28*smoothstep(.22,.5,t)*ga(wp.x*1.65);
   float trace=max(first,sweep)*seam*(1.-smoothstep(3.055,3.49,t));
   float border=branch*(1.-smoothstep(3.04,3.17,t));
   float residual=step(3.03,t)*seam*(1.-smoothstep(3.56,5.,t))*(.066+.48*ga(1.3*(abs(wp.x)-max(0.,5.4-3.6*(t-3.13)))));
   float cutLine=line*max(trace,border)+joint*border*.34;
   float gleam=step(0.,data.y)*exp(-max(0.,data.y)*13.);
   vec2 offset=amt*vec2(.041*cos(ph),.022*sin(ph));
   vec2 at=clamp(ss+offset,vec2(.001,raw?cut/h+.002:.001),vec2(.999,raw?.999:cut/h-.002));
   vec3 bg=texture(under,at).rgb;
   float b=stroke(vec2(localP.x*.94+id*.41,(localP.y-.47*localP.x)*1.4));
   float flow=.5+.5*sin(localP.x*4.8+2.*b-t*6.+ph);
   vec3 normal=normalize(cross(dFdx(wp),dFdy(wp)));
   float light=.24+.76*abs(dot(normal,normalize(vec3(-.44,-.5,.84))));
   if(raw){
    c=mix(bg,vec3(.072,.127,.205)*light+vec3(.067,.1,.142)*wire,.82*(1.-smoothstep(3.12,3.77,t)));
    c+=vec3(.19,.4,.61)*line*.62*(1.-smoothstep(3.05,3.49,t));
    c+=ice*cutLine*.95+blue*line*residual;
    c=mix(bg,c,smoothstep(0.,.32,t));
   }else{
    c=mix(bg,bg*(.19+.45*light)+mix(vec3(.003,.004,.014),purple,.48*light*b)*(.23+.77*seam),amt);
    c+=amt*light*pow(b,3.)*blue*.19;
    if(wall>.5)c=mix(bg,vec3(.011,.005,.035)+mix(blue,purple,b)*(.82-.67*v)*light*b,amt);
    float strength=.54+1.55*hit+1.39*gleam+.66*flow;
    float plane=max(trace,border);
    c+=lilac*strength*plane*exp(-rim*12.)*(.065+.78*b*b)*(.36+.64*seam);
    c+=mix(lilac,ice,.38+.6*b)*cutLine*strength*(.33+.86*seam+.32*flow);
    c+=ice*(.72+.56*b)*pow(line,3.)*residual*2.;
    c+=lilac*ga((rim-.14)*18.)*gleam*b;
   }
 }
 outColor=vec4(c,1.);
}
