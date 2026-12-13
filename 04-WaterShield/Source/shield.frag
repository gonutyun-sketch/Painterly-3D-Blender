const float TAU=6.2831853;
const vec3 mint=vec3(.012,1.,.78);
const vec3 blue=vec3(.012,.12,1.);
const vec3 pearl=vec3(1.,.904,.57);
const vec3 ice=vec3(.57,1.,1.);
float sq(float x){return x*x;}
float sat(float x){return clamp(x,0.,1.);}
float bell(float x){return exp(-x*x);}
mat2 rot(float a){return mat2(cos(a),sin(a),-sin(a),cos(a));}
float thin(float x,float w){return 1.-smoothstep(w,w+max(.0002,fwidth(x)),abs(x));}
vec3 noiseAt(vec2 p){return texture(grain,fract(p)).rgb;}
float hexagon(vec2 p,out vec2 center){
    vec2 unit=vec2(1.7320508,1.);
    vec2 a=mod(p,unit)-unit*.5,b=mod(p+unit*.5,unit)-unit*.5;
    vec2 q=dot(a,a)<dot(b,b)?a:b;
    center=p-q;
    q=abs(q);
    return max(dot(q,vec2(.8660254,.5)),q.y);
}
void main(){
    if(gl_FragCoord.x<windowInfo.x || gl_FragCoord.x>=windowInfo.y)discard;
    float t=params.x, stage=params.y, age=hit.w;
    float life=1.-smoothstep(16.92,17.8,t);
    float activeSeal=smoothstep(4.,4.56,stage)*life;
    float lights=smoothstep(5.,6.,stage)*life;
    float hold=smoothstep(-.1,.04,age)*(1.-smoothstep(.215,.52,age));
    float redLight=smoothstep(-.94,-.04,age)*(1.-smoothstep(.14,.71,age));
    vec3 scarlet=vec3(1.,.017,.005);
    float flash=step(0.,age)*exp(-max(0.,age)*18.);
    float pulse=1.+.095*sin(3.*t)+flash*.48+hold*.31;
    vec3 col=vec3(0.);
    float alpha=1.;
    if(kind==0){
        vec2 p=wp.xy;
        float r=length(p);
        float angle=atan(p.y,p.x);
        vec2 cell=abs(fract(p+.5)-.5)/max(fwidth(p),vec2(.0001));
        float grid=1.-smoothstep(.21,1.08,min(cell.x,cell.y));
        float fade=1.-smoothstep(3.,17.,r);
        vec2 sub=abs(fract(p*2.+.5)-.5)/max(fwidth(p*2.),vec2(.0001));
        float minor=1.-smoothstep(.22,1.24,min(sub.x,sub.y));
        col=mix(vec3(.009,.012,.018),vec3(.041,.044,.051),exp(-.019*r*r))*(.87-.26*wp.y/10.);
        col=max(col,vec3(.007,.009,.013));
        col+=(.022*grid+.006*minor)*fade*(.18+.82*smoothstep(1.84,2.,r));
        if(stage<6.5){
            col=mix(col,vec3(.25,.04,.042),thin(p.y,.003)*.83*fade);
            col=mix(col,vec3(.047,.18,.05),thin(p.x,.003)*.83*fade);
        }
        col=mix(vec3(.007,.009,.013),col,1.-smoothstep(14.,32.,r));
        float foot=r-2.;
        float sweep=.63+.23*cos(5.*angle-2.*t)+.14*sin(8.*angle+3.*t);
        float lightBand=bell(foot*2.26)*sweep;
        float hitPool=exp(-1.65*dot(p-hit.xy*2.,p-hit.xy*2.));
        col*=1.-.78*bell(foot*9.)*(stage<4.?1.:activeSeal);
        col+=lights*(mint*(.24*lightBand+.008*bell(r*.7)) + blue*.104*bell(foot*1.36)+ice*.84*hitPool*flash);
        float arcDist=length(p-hit.xy*2.);
        float radial=bell((arcDist-3.8*max(0.,age-.13))*6.)*smoothstep(.13,.27,age)*(1.-smoothstep(.31,1.16,age));
        float sector=bell(length(normalize(p+.00001)-normalize(hit.xy))*1.9);
        col+=lights*(scarlet*.36*redLight*exp(-.68*sq(length(p-3.*hit.xy)))+mint*.28*radial+ice*.34*sector*hold*bell(foot*2.));
        pulse+=sector*(hold*1.5+radial);
        col+=lights*mint*.043*bell(foot*6.)*(.5+.5*cos(16.*angle+t));
        if(activeSeal>0. && r<2.40){
            vec2 q=p*(.927734375/4.40);
            float outer=texture(seal,rot(-.145*t)*q+.5).r;
            float inner=texture(seal,rot(.25*t)*q+.5).g;
            float central=texture(seal,rot(-.08*t)*q+.5).b;
            float spread=smoothstep(4.,4.28,stage+.34*(r-2.)-.08*sin(3.*angle));
            float spark=pow(.5+.5*cos(3.*angle-4.*t),10.);
            col+=.63*pulse*activeSeal*spread*(outer*mix(vec3(.54,.72,.67),pearl,.56+spark*.4)*(1.12+spark)+inner*mint*(.74+.68*spark)+central*vec3(.56,.82,.97)*.8);
            col+=ice*(thin(foot,.015)*1.24+.19*bell(foot*36.))*activeSeal*pulse;
        }
    }else if(kind==1 || kind==2){
        vec3 n=normalize(wp);
        float h=max(n.z,0.);
        float f=dot(n,normalize(eye-wp));
        float a=atan(n.y,n.x);
        float rim=pow(1.-abs(f),2.8);
        if(stage<=3.){
            if(f<0. || h>.27+smoothstep(-.19,.88,t)*.74)discard;
            float shade=.34+.68*max(0.,dot(n,normalize(vec3(-.5,-.5,.92))));
            vec2 st=tc*vec2(64.,24.);
            vec2 line=abs(fract(st+.5)-.5)/max(fwidth(st),vec2(.0001));
            float wire=(1.-smoothstep(.36,1.38,min(line.x,line.y)))*smoothstep(1.,2.,stage)*(1.-smoothstep(2.,2.93,stage));
            col=mix(vec3(.31,.328,.35)*shade,vec3(.009,.013,.02),wire);
            float tint=smoothstep(2.,3.,stage);
            outColor=vec4(mix(col,vec3(.012,.082,.32),tint),1.-.54*tint);return;
        }
        float paint=smoothstep(3.,4.,stage);
        vec2 uv=vec2(a/TAU,tc.y);
        vec3 nv=noiseAt(uv*vec2(3.,1.5)+vec2(.036*t,-.09*t));
        float wave=.13*sin(2.*a-1.29*t+3.*h)+.041*sin(3.*a+.73*t);
        vec3 stroke=texture(energy,fract(uv+vec2(-.048*t,.39*wave+.055*nv.g))).rgb;
        float grainy=stroke.r*.5+stroke.g*.3+stroke.b*.2;
        float jitter=.053*(nv.r-.5)+.047*grainy;
        float flow=0.;
        for(int i=0;i<3;i++){
            float k=float(i);
            float phase=a-.58*t+2.0944*k+.18*sin(t*1.3+k);
            float x=atan(sin(phase),cos(phase));
            float shape=max(0.,1.-sq(x/1.69));
            float y=h-.42-.245*x-wave*.65-jitter-.10*sin(phase*2.+k+t*.66);
            float w=.14*shape*(.61+.78*grainy)+.008;
            flow+=shape*(.5*bell(y/w)+.56*bell((y+w*.6)/(.21*w+.006))+.35*bell((y-w*.32)/(.45*w+.004)));
        }
        flow*=1.-smoothstep(.84,.99,h);
        float density=(.28+.72*nv.b+.7*grainy)*(.32+.68*rim+.5*exp(-h*4.));
        float base=exp(-h*11.);
        float visible=1.-smoothstep(16.72,17.24,t+.91*h-.38*grainy-.18*nv.r);
        if(kind==2){
            col=blue*(.095*grainy+.27*base)*paint*(1.-smoothstep(.68,.99,h));
        }else{
            col=blue*(.26*density+.47*rim)+mint*(.028*density+.41*base);
            col+=mix(mint,ice,.11+.46*stroke.g)*flow*(.55+1.62*grainy+.18*nv.g)*(1.+flash);
            col+=ice*pow(1.-abs(f),10.)*(.68+.87*grainy)+mint*rim*.23*nv.g;
            col*=visible*(f<0.?.145:1.);
            col=mix(f<0.?vec3(0.):vec3(.004,.026,.136),col,paint);
            float proximity=length(n-hit.xyz);
            col*=1.-.82*hold*bell(proximity*2.9);
            col+=redLight*vec3(1.,.045,.008)*.48*bell(proximity*3.7);
            col+=mint*.48*bell((proximity-.34)*8.)*smoothstep(-.23,.025,age)*(1.-smoothstep(.2,.53,age));
            
            if(age>=0. && age<2.8){
                float d=acos(clamp(dot(n,hit.xyz),-.999999,.999999));
                float front=.22*smoothstep(0.,.1,age)+max(0.,age-.18)*1.96;
                vec3 right=normalize(cross(vec3(0.,0.,1.),hit.xyz));
                vec2 q=vec2(dot(n,right),dot(n,cross(hit.xyz,right)));
                q*=d/max(.0001,length(q));
                vec2 center;
                float hx=hexagon(q*5.8,center);
                float delay=age-max(0.,length(center)-1.)/10.;
                float ignite=smoothstep(-.045,.045,delay)*exp(-max(delay-.14,0.)*5.85)*exp(-.92*d);
                float outline=thin(.5-hx,.02);
                col+=ice*ignite*(.12+outline*2.64)*smoothstep(-.02,.18,f);
                float az=atan(q.y,q.x);
                float u=smoothstep(.069,.36,age)*(1.-smoothstep(.35,.94,age));
                float r=.09+max(age-.087,0.)*1.38;
                float ribbons=0.;
                for(int k=0;k<5;k++){
                    float theta=az-1.25664*float(k)-.91*d-.16*sin(11.*d+float(k))-.095*(nv.g-.5);
                    float a0=atan(sin(theta),cos(theta));
                    float width=.19-.09*clamp(d,0.,1.);
                    ribbons+=bell(a0/width)*bell((d-r*(.8+.23*sin(float(k))))*4.4);
                }
                float red=u*ribbons*(.6+grainy)*smoothstep(-.075,.095,f);
                col=mix(col,vec3(2.5,.043,.003)*(1.+.7*stroke.r),sat(red*1.65));
                float ring=bell((d-front)*51.)+.32*bell((d-front)*13.)+.48*bell((d-front*.73)*73.);
                col+=visible*(mix(mint,ice,.47)*ring*exp(-1.48*age)*1.52+vec3(1.)*flash*2.55*bell(d*8.)+vec3(1.)*bell(d*22.)*flash*9.+ice*flash*bell(d*3.)*.42);
            }
        }
        col*=visible;
    }else{
        vec2 q=tc*2.-1.;
        vec3 spr=texture(sparkMap,tc).rgb;
        float radius=length(q);
        if(kind==3)col=(ice*spr.r*.35+pearl*spr.g*3.+mint*spr.b*.44)*strength;
        if(kind==4)col=((age>=0. && age<1.34?vec3(1.,.52,.12):mint)*(.55*spr.r+spr.g*5.)+pearl*spr.b)*strength;
        if(kind==6)col=(vec3(1.,.018,.002)*spr.r+vec3(1.,.37,.025)*spr.g*3.)*strength;
        if(kind==5){
            float squash=smoothstep(0.,.082,age);
            float y=tc.y*(7.02-2.8*squash)-1.;
            float x=q.x*1.65;
            float tail=max(0.,y);
            float w=1.-smoothstep(0.,5.94-2.8*squash,tail);
            vec3 nv=noiseAt(vec2(x*.59,y*.29-t*1.74));
            vec3 pigment=texture(energy,fract(vec2(y*.18-t*.84,x*.46+.13*nv.g))).rgb;
            x+=.18*sin(y*2.1-12.*t)*tail*.41+.18*(nv.r-.5);
            float a=atan(y,x);
            float d=length(vec2(x,y));
            float brush=.5*pigment.r+.34*pigment.g+.16*pigment.b;
            float z=d+.082*sin(4.*a+3.*d-13.*t)+.17*(nv.b-.5)-.23*brush;
            float coil=pow(.5+.5*cos(3.*a+6.*d-13.*t),4.)*bell((z-.63)*3.2);
            float core=bell(d*3.21);
            float plume=0.;
            for(int j=0;j<3;j++){
                float k=float(j)-1.;
                float b=x-k*(.56+.23*sin(3.*y+t*11.+k))*(.45+.55*w)-.22*(nv.g-.5);
                plume+=bell(b/(.055+w*(.15+.21*brush)))*w;
            }
            plume*=smoothstep(-.53,.47,y)*(.37+1.2*brush);
            float flame=bell(z*1.28)+.49*coil+.58*plume;
            col=vec3(2.1,.006,.002)*flame+vec3(2.1,.29,.007)*(coil+bell(z*2.)+.14*plume*plume)+vec3(5.,4.,2.)*core;
            alpha=sat(2.4*flame+core)*strength*smoothstep(0.,.08,tc.y)*(1.-smoothstep(.89,1.,abs(q.x)));
        }
    }
    outColor=vec4(max(col,vec3(0.)),alpha);
}
