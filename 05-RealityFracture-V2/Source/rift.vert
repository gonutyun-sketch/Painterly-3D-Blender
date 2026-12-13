void main(){
 wp=(model*vec4(pos,1.)).xyz;
 uv=texCoord;
 bary=normalIn;
 gl_Position=projection*vec4(wp,1.);
}
