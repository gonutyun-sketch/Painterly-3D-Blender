void main(){
    float t=params.x;
    vec3 p=pos;
    if(kind==1 || kind==2){
        vec3 n=normalize(p);
        float d=acos(clamp(dot(n,hit.xyz),-.999999,.999999));
        float age=max(hit.w,0.);
        float strain=smoothstep(0.,.143,age)*(1.-smoothstep(.225,.52,age));
        float rebound=.046*sin(17.*(age-.39))*exp(-5.*max(0.,age-.39))*smoothstep(.39,.51,age);
        float ripple=age>0.? sin(21.*(d-1.55*age))*exp(-5.*abs(d-1.55*age)-1.5*age):0.;
        p*=1.+(.0028*sin(6.*p.z+3.*p.y+2.8*t)*sin(4.*p.x-2.*t)+.031*ripple+(-.22*strain+rebound)*exp(-9.*d*d)+.038*strain*exp(-78.*(d-.49)*(d-.49)))*min(1.,p.z*6.)*smoothstep(3.,4.,params.y);
    }
    wp=p;
    tc=uv;
    strength=amp;
    vec4 clip=projection*vec4(p,1.);
    clip.x=clip.x*params.z+clip.w*params.w;
    clip.y*=params.z*.5625;gl_Position=clip;
}
