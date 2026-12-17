#version 430
layout (location=0) in vec4 xywh;
layout (location=1) in vec4 params;
layout (location=2) in vec4 rgb;
out vec2 q;flat out vec4 attr;flat out vec4 color;
void main(){
    vec2 d=vec2(gl_VertexID&1,gl_VertexID>>1)*2.-1.;
    float a=params.x;
    vec2 pos=xywh.xy+(mat2(cos(a),sin(a),-sin(a),cos(a))*(d*xywh.zw))*vec2(.5625,1.);
    gl_Position=vec4(pos*2.-1.,0.,1.);
    q=d;attr=params;color=rgb;
}