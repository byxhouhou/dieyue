from glwin import *
import numpy as np
from PIL import Image
from pathlib import Path
import math,sys
W,H=1920,1080
if 'small' in sys.argv: W,H=960,540
GL_TEXTURE_2D=3553
fn('CreateShader',u,u);fn('ShaderSource',None,u,i,ptr,ptr);fn('CompileShader',None,u)
fn('GetShaderiv',None,u,u,ptr);fn('GetShaderInfoLog',None,u,i,ptr,ptr)
fn('CreateProgram',u);fn('AttachShader',None,u,u);fn('LinkProgram',None,u);fn('GetProgramiv',None,u,u,ptr)
fn('GetProgramInfoLog',None,u,i,ptr,ptr);fn('UseProgram',None,u)
fn('GetUniformLocation',i,u,b);fn('Uniform1i',None,i,i);fn('Uniform1f',None,i,f);fn('Uniform2f',None,i,f,f)
fn('Uniform3f',None,i,f,f,f);fn('Uniform4f',None,i,f,f,f,f);fn('Uniform4fv',None,i,i,ptr)
fn('GenTextures',None,i,ptr);fn('ActiveTexture',None,u);fn('BindTexture',None,u,u);fn('TexParameteri',None,u,u,i)
fn('TexImage2D',None,u,i,i,i,i,i,u,u,ptr);fn('GenerateMipmap',None,u)
fn('GenFramebuffers',None,i,ptr);fn('BindFramebuffer',None,u,u);fn('FramebufferTexture2D',None,u,u,u,u,i)
fn('CheckFramebufferStatus',u,u);fn('DrawArrays',None,u,i,i);fn('Viewport',None,i,i,i,i)
fn('PixelStorei',None,u,i);fn('ReadPixels',None,i,i,i,i,u,u,ptr);fn('GetError',u)
fn('Enable',None,u);fn('Disable',None,u);fn('BlendFunc',None,u,u);fn('DrawArraysInstanced',None,u,i,i,i)
fn('GenBuffers',None,i,ptr);fn('BindBuffer',None,u,u);fn('BufferData',None,u,c.c_ssize_t,ptr,u)
fn('EnableVertexAttribArray',None,u);fn('VertexAttribPointer',None,u,i,u,u,i,ptr);fn('VertexAttribDivisor',None,u,u)
import glwin;globals().update({k:v for k,v in vars(glwin).items() if not k.startswith("_")});PixelStorei(3317,1);PixelStorei(3333,1)
Viewport(0,0,W,H)
def gen(fun):
    x=u(0);fun(1,c.byref(x));return x.value
def check():
    err=GetError()
    if err:raise Exception(hex(err))
def attach(p,kind,src):
    sh=CreateShader(kind);sr=b(src.encode())
    ShaderSource(sh,1,c.byref(sr),None);CompileShader(sh)
    ok=i();GetShaderiv(sh,35713,c.byref(ok))
    buf=c.create_string_buffer(9000)
    GetShaderInfoLog(sh,8999,None,buf)
    if buf.value:print(buf.value.decode())
    if not ok.value:raise RuntimeError('compile error')
    AttachShader(p,sh)
vs="""#version 430
out vec2 uv;
void main(){
    vec2 p=vec2((gl_VertexID<<1)&2,gl_VertexID&2);
    uv=p;gl_Position=vec4(p*2.-1.,0.,1.);
}"""
class Program:
    def __init__(self,frag,v=vs):
        self.p=p=CreateProgram();attach(p,35633,v);attach(p,35632,frag)
        LinkProgram(p);ok=i();GetProgramiv(p,35714,c.byref(ok))
        if not ok.value:
            buf=c.create_string_buffer(4096);GetProgramInfoLog(p,4095,None,buf);raise RuntimeError(buf.value)
        self.loc={}
    def use(self):UseProgram(self.p)
    def uniform(self,key,*val):
        if key not in self.loc:self.loc[key]=GetUniformLocation(self.p,key.encode())
        l=self.loc[key]
        if type(val[0]) is str:Uniform1i(l,int(val[0]))
        else:[None,Uniform1f,Uniform2f,Uniform3f,Uniform4f][len(val)](l,*val)
    def run(self,**vals):
        self.use()
        for k,v in vals.items():
            self.uniform(k,*v) if isinstance(v,(list,tuple)) else self.uniform(k,v)
        DrawArrays(4,0,3)
def bind(x,unit=0):
    ActiveTexture(33984+unit);BindTexture(3553,x)
def tex(path=None,hdr=False):
    tx=gen(GenTextures);bind(tx)
    if path:
        im=Image.open(path).convert('RGB')
        TexImage2D(3553,0,32849,*im.size,0,6407,5121,im.tobytes())
    else:TexImage2D(3553,0,34842 if hdr else 32856,W,H,0,6408,5121,None)
    for k,v in [(10241,9987 if hdr else 9729),(10240,9729),(10242,33071),(10243,33071)]:TexParameteri(3553,k,v)
    if hdr:GenerateMipmap(3553)
    return tx
def fb(hdr):
    x=gen(GenFramebuffers);BindFramebuffer(36160,x)
    tx=tex(None,hdr);FramebufferTexture2D(36160,36064,3553,tx,0)
    assert CheckFramebufferStatus(36160)==36053
    return x,tx
scene,layer=fb(True);out,output=fb(False)
textures={k:tex(k+'.png') for k in 'ABCDEFGHIJKLMT'}
textures['Z']=tex(r'E:\浏览器下载\ChatGPT Image 2026年6月16日 21_45_10.png')
main=Program(Path('base.glsl').read_text())
post=Program(Path('post.glsl').read_text())
particles=Program(Path('bits.glsl').read_text(),Path('bits.vert').read_text())
vbo=gen(GenBuffers);BindBuffer(34962,vbo)
for index in range(3):
    EnableVertexAttribArray(index);VertexAttribPointer(index,4,5126,0,48,index*16);VertexAttribDivisor(index,1)
check()
frame=c.create_string_buffer(W*H*3)
def render(key,options,instances,after):
    BindFramebuffer(36160,scene)
    bind(textures[key[0]]);main.run(**options)
    if len(instances):
        particles.use();Enable(3042);BlendFunc(1,1)
        arr=np.ascontiguousarray(instances,dtype='f')
        BufferData(34962,arr.nbytes,arr.ctypes.data,35040);DrawArraysInstanced(5,0,4,len(instances));Disable(3042)
    BindFramebuffer(36160,out);bind(layer);GenerateMipmap(3553)
    post.run(**after);ReadPixels(0,0,W,H,6407,5121,frame);check()
    return frame.raw

