import ctypes as c
from ctypes import wintypes as w
import os, time
gl=c.windll.opengl32
gdi=c.windll.gdi32
user=c.windll.user32
ptr=c.c_void_p
i=c.c_int
u=c.c_uint
f=c.c_float
b=c.c_char_p
def native(lib,name,res,*args):
    fn=getattr(lib,name);fn.restype=res;fn.argtypes=list(args);return fn
win=native(user,"CreateWindowExW",ptr,u,c.c_wchar_p,c.c_wchar_p,u,i,i,i,i,ptr,ptr,ptr,ptr)(0,'STATIC','',0x80000000,0,0,16,16,None,None,None,None)
dc=native(user,'GetDC',ptr,ptr)(win)
pfd=(c.c_ubyte*40)()
pfd[0]=40;pfd[2]=1;pfd[4]=36;pfd[9]=32;pfd[23]=24
pf=native(gdi,'ChoosePixelFormat',i,ptr,ptr)(dc,pfd)
assert native(gdi,'SetPixelFormat',i,ptr,i,ptr)(dc,pf,pfd)
rc=native(gl,'wglCreateContext',ptr,ptr)(dc)
assert native(gl,'wglMakeCurrent',i,ptr,ptr)(dc,rc)
wgl=native(gl,'wglGetProcAddress',ptr,b)
def fn(name,res,*args):
    n='gl'+name
    if hasattr(gl,n):func=native(gl,n,res,*args)
    else:func=c.WINFUNCTYPE(res,*args)(wgl(n.encode()))
    globals()[name]=func
fn("GetString",b,u)
print(GetString(0x1F01),GetString(0x1F02),flush=True)
