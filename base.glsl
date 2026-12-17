#version 430
in vec2 uv;
out vec4 col;
uniform sampler2D img;
uniform vec4 cell;  // crop
uniform vec4 camera;
uniform vec4 fx; // time, progress, thrust, linevalue
uniform vec4 optic; // position, flare power, palette
uniform vec4 arc; // slant,t,color,curvature
uniform vec4 shock;
uniform vec4 ton; // lamp glow, gamma, cutoff, custom
uniform vec4 breeze;
const vec2 aspect=vec2(1.777777778,1.);
float sat(float x){return clamp(x,0.,1.);}
float sq(float x){return x*x;}
vec3 hue(float k){return mix(vec3(1.,.175,.024),vec3(.58,.18,1.0),k);}
float hash21(vec2 p){
    vec3 p3=fract(vec3(p.xyx)*vec3(.1031,.103,.0973));p3+=dot(p3,p3.yzx+33.33);return fract((p3.x+p3.y)*p3.z);
}
float noise(vec2 p){
    vec2 i=floor(p), f=fract(p);f=f*f*(3.-2.*f);
    return mix(mix(hash21(i),hash21(i+vec2(1,0)),f.x),mix(hash21(i+vec2(0,1)),hash21(i+1.),f.x),f.y);
}
vec3 sharp(vec2 coord){
    vec2 size=textureSize(img,0);
    vec2 pos=(cell.xy+clamp(coord,vec2(.0001),vec2(.9999))*cell.zw)*size;
    vec2 o=floor(pos-.5)+.5;
    vec2 f=pos-o,f2=f*f, f3=f2*f;
    vec2 w0=-.5*f+f2-.5*f3,w1=1.-2.5*f2+1.5*f3,w2=.5*f+2.*f2-1.5*f3,w3=-.5*f2+.5*f3;
    vec2 w12=w1+w2, a=(o-1.)/size, b=(o+w2/w12)/size, c=(o+2.)/size;
    return texture(img,vec2(a.x,a.y)).rgb*w0.x*w0.y+texture(img,vec2(b.x,a.y)).rgb*w12.x*w0.y+texture(img,vec2(c.x,a.y)).rgb*w3.x*w0.y+
    texture(img,vec2(a.x,b.y)).rgb*w0.x*w12.y+texture(img,b).rgb*w12.x*w12.y+texture(img,vec2(c.x,b.y)).rgb*w3.x*w12.y+
    texture(img,vec2(a.x,c.y)).rgb*w0.x*w3.y+texture(img,vec2(b.x,c.y)).rgb*w12.x*w3.y+texture(img,c).rgb*w3.x*w3.y;
}
mat2 rot(float a){return mat2(cos(a),sin(a),-sin(a),cos(a));}
vec3 star(vec2 delta,vec3 color,float gain){
    float r=length(delta);
    float a=.75/(1.+sq(r*18.))+.19*exp(-r*3.)+1.9/(1.+sq(r*86.));
    a+=1.26*exp(-abs(delta.y)*453.-abs(delta.x)*5.)+.24*exp(-abs(delta.y)*82.-abs(delta.x)*4.);
    vec2 q=rot(.66)*delta;
    a+=.66*exp(-min(abs(q.x),abs(q.y))*720.-abs(q.x+q.y)*17.);
    return (color*a+.61*pow(a,2.0))*gain;
}
vec3 cut(vec2 p,vec4 what){
    float t=what.y;
    if(t<0.||t>1.)return vec3(0);
    vec2 q=rot(-what.x)*p;
    vec3 color=hue(what.z);
    float curve=what.w;
    float x=q.x;
    float head=-1.22+3.26*(1.-sq(1.-t));
    float dx=head-x;
    float wide=sat(1.-abs(x)*.61);
    float m=noise(vec2(x*7.-t*25.,q.y*95.))*.65+noise(vec2(x*19.-t*36.,q.y*210.))*.35;
    float v=q.y+curve*(sq(x)-.14)+(.5-t)*.19;
    float trail=(.009+.059*abs(curve))*(.32+m*1.1)*wide*(.45+sat(dx*3.))*(1.-t*.85);
    float y=abs(v);
    float b=smoothstep(-.06,.06,dx)*(1.-smoothstep(.4,1.9,dx))*(1.-smoothstep(.58,1.,t));
    vec3 ret=(vec3(.87)*smoothstep(trail*.4+.002,0.,y)+color*(1.37*smoothstep(trail*1.85+.004,0.,y)+1.1*exp(-y*22.)+.26*exp(-y*5.)))*b;
    ret+=color*(smoothstep(.004,0.,abs(v+trail*2.+.033*dx))+.6*exp(-abs(v-.046*dx)*218.))*b;
    return ret+star(vec2(x-head,v),color,b*1.2);
}
void main(){
    float time=fx.x;
    vec2 p=(uv-.5)*aspect;
    vec2 q=rot(camera.w)*p/camera.z/aspect+camera.xy;
    vec2 ref=q;
    if(ton.w==5.){
        float div=.42+.16*fx.y;
        float a=uv.x+(uv.y-.5)*.115-div;
        q=vec2(.36*uv.x+.188,uv.y*.66+.17);
        if(a>=0.)q.x=.36*uv.x+.51;
        q.y*=.5;
        vec3 c=texture(img,q).rgb;
        c=mix(vec3(.014),c,smoothstep(.003,.005,abs(a)));
        c+=hue(.87)*.6*exp(-abs(a)*185.);
        col=vec4(c,1.);return;
    }
    vec3 c=max(vec3(0.),sharp(q));
    vec2 center=(ref-optic.xy)*aspect*camera.z;
    float f=length(center);
    float l=dot(c,vec3(.27,.63,.1));
    float ember=smoothstep(.28,.73,c.r-c.b*.9);
    float violet=smoothstep(.18,.5,c.b-c.g*.8);
    float pulse=sin(time*11.-p.x*6.+p.y*3.)*.5+.5;
    c+=ton.x*(.08+.22*pulse+.44*noise(vec2(q.x*14.+time*6.,q.y*39.-time*2.)))*c*(ember+.94*violet);
    if(ton.w==1.){ // Mask
        float a=smoothstep(.03,.64,fx.y);
        vec2 eye=(q-vec2(.528,.37))*aspect;eye.x=abs(eye.x)-.126*aspect.x;
        c*=mix(vec3(.1,.087,.17),vec3(.99,.86,.9),a);
        c+=star(eye,vec3(1.,.028,.006),(.28+.09*sin(time*9.))*a);
        c+=vec3(.37,.005,.004)*a*exp(-abs(eye.y)*138.-abs(eye.x)*4.);
    }
    if(ton.w==2.){
        float mist=noise(vec2(q.x*4.+time*.45,q.y*6.));
        c+=mix(vec3(.14,.022,.001),vec3(.06,.03,.18),1.-q.x)*mist*.62;
    }
    if(ton.w==3.){
        c*=smoothstep(-.2,.14,fx.y*5.-q.x+noise(q*12.)*.12);
        c+=vec3(.86,.63,.35)*c*exp(-sq((q.x-.09-fx.y*1.39)*11.));
    }
    c*=ton.y;
    if(ton.z>0.)c*=smoothstep(ton.z-.08,ton.z+.08,.5-abs(uv.y-.5));
    if(fx.w>.01){
        vec2 v=center;
        if(abs(fx.z)>0.)v=rot(fx.z)*p;
        float ang=(abs(fx.z)>0.?v.y:atan(v.y,v.x))*.15915494;
        float d=(abs(fx.z)>0.?abs(v.x):f);
        float et=floor(time*24.);
        float a=ang*1350.;
        float rnd=hash21(vec2(floor(a),et));
        float streak=smoothstep(.28,.0,abs(fract(a)-.5))*smoothstep(.85,1.,rnd)*smoothstep(.13+rnd*.28,.84,d);
        a*=.434;
        float rnd2=hash21(vec2(floor(a),et+2.));
        streak+=.5*smoothstep(.32,.0,abs(fract(a)-.5))*smoothstep(.81,1.,rnd2)*smoothstep(.18+rnd2*.38,.97,d);
        c+=(.4+.6*hue(optic.w))*fx.w*streak;
        c*=1.-.32*fx.w*smoothstep(.41,.97,d)*rnd2;
    }
    if(shock.z>=0.){
        float t=shock.z;
        float r=(1.-pow(1.-t,2.1))*1.15;
        vec2 v=(uv-shock.xy)*aspect;
        float a=atan(v.y,v.x);float d=length(v)-r;
        d+=.009*noise(vec2(a*32.,t*2.));
        c+=shock.w*mix(hue(optic.w),vec3(1.),.48)*(1.-t)*(.53*exp(-abs(d)*125.)+.32*exp(-abs(d)*26.));
    }
    c+=star(center,hue(optic.w),optic.z);
    c+=cut(p,arc);
    if(breeze.x>=0.)c+=cut(p,vec4(breeze.y,breeze.x,breeze.z,breeze.w));
    col=vec4(c,1.);
}
