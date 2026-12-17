#version 430
in vec2 q;flat in vec4 attr;flat in vec4 color;
out vec4 col;
float wing(vec2 d){return length(d);}
void main(){
    float r=length(q);
    float v=0.;
    vec3 rgb=color.rgb;
    if(attr.y==0.){
        float d=abs(q.x)*.65+abs(q.y);
        v=pow(max(0.,1.-r),2.7)+.81*smoothstep(.365,.012,d);
    }else if(attr.y==1.){
        v=(smoothstep(.88,.43,r)*.27+.45*exp(-r*3.)+.26*exp(-r*26.));
    }else if(attr.y==2.){
        vec2 p=q;
        p.x=abs(p.x);
        p.x/=attr.z;
        float x=p.x,y=p.y;
        vec2 k=mat2(.74,.67,-.67,.74)*vec2(x-.376,y+.33);
        vec2 m=mat2(.86,-.51,.51,.86)*vec2(x-.26,y-.135);
        float a=wing(k*vec2(2.13,4.87)), b=wing(m*vec2(3.1,5.4));
        float d=min(a,b);
        float body=length(vec2(x*24.,y*3.55));
        v=smoothstep(1.05,.93,d)*(.31+.28*smoothstep(.62,.91,d)+.61*smoothstep(.75,.54,d));
        v+=.56*smoothstep(1.1,.3,body);
        v+=.57*exp(-r*3.5);
        rgb+=.35*smoothstep(.9,.02,d);
    }else if(attr.y==3.){
        float a=abs(q.x)+abs(q.y)*1.35;
        v=smoothstep(.89,.79,a)*(.48+.44*q.x);
    }
    col=vec4(rgb*(v*color.w),0);
}