#version 430
in vec2 uv;
out vec4 col;
uniform sampler2D src;
uniform vec4 motion;
uniform vec4 info;
uniform vec4 light;
uniform vec4 roll;
float lum(vec3 c){return dot(c,vec3(.27,.58,.15));}
float falloff(vec2 a){return dot(a,a);}
float rand(vec2 p){return fract(52.982*fract(dot(p,vec2(.06711056,.00583715))));}
vec3 halo(vec2 uv,float level){
    vec3 v=textureLod(src,uv,level).rgb;
    return v*smoothstep(.36,1.12,max(max(v.x,v.y),v.z));
}
vec3 softclip(vec3 x){
    vec3 a=max(x-.796,0.);
    return min(vec3(.796),x)+.216*(1.-exp(-a*4.85));
}
void main(){
    vec2 p=uv-.5;
    vec2 uv0=uv;
    float tm=info.x;
    float grain=rand(gl_FragCoord.xy+floor(tm*30.)*27.3)-.5;
    vec2 v=(uv0-roll.xy);
    float dist=length(v);
    vec2 stepv=v*motion.x+motion.yz;
    stepv+=vec2(-v.y*.564,v.x*1.777)*motion.w;
    float blur=length(stepv);
    vec3 c=textureLod(src,uv0,0.).rgb;
    if(blur>.0005){
        vec3 accum=vec3(0.);
        float ws=0.;
        for(int j=0;j<15;j++){
            float a=(float(j)+grain-7.)/15.;
            float w=1.-abs(a)*1.4;
            vec2 q=uv0+stepv*a;
            accum+=textureLod(src,q,0.).rgb*w;
            ws+=w;
        }
        c=mix(c,accum/ws,smoothstep(.0005,.005,blur)*.934);
    }
    vec2 chrom=p*info.y*dot(p,p);
    c.r=mix(c.r,textureLod(src,uv0+chrom,0.).r,.58);
    c.b=mix(c.b,textureLod(src,uv0-chrom,0.).b,.58);
    vec3 d=textureLod(src,uv0,1.45).rgb;
    c+=clamp(c-d,-.12,.12)*.215;
    vec3 warm=vec3(1.,.73,.46);
    vec3 bloom=.078*halo(uv0,2.6)+.135*halo(uv0,4.1)+.19*halo(uv0,5.8)+.16*halo(uv0,7.);
    c+=bloom*roll.z;
    c+=(c-lum(c))*.068;
    c=(c-.29)*1.041+.288;
    c+=vec3(.006,.013,.032)*(1.-smoothstep(.0,.43,lum(c)));
    c*=1.-.49*dot(p,p);
    c=softclip(max(vec3(0),c));
    if(info.z!=0.){
        float l=lum(c);
        float ink=smoothstep(.31,.42,l+grain*.085);
        vec3 black=vec3(.01,.008,.026),paper=vec3(1.,.92,.84);
        vec3 im=mix(black,paper,info.z<0.?1.-ink:ink);
        c=mix(c,im,abs(info.z));
    }
    c=mix(c,vec3(1.,.948,.925),light.x);
    c*=light.y;
    c+=vec3(grain*.016)*smoothstep(.011,.27,lum(c));
    col=vec4(c,1.);
}
