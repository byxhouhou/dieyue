import numpy as np, wave,time,math,functools
from pathlib import Path
from numpy import exp,sin,cos,pi,minimum,maximum,clip
R=48000; B=1/3; N=40*R; rng=np.random.default_rng(192)
t0=time.time()
def tsec(d):return np.arange(round(R*d))/R
def hz(n):return 440*2**((n-69)/12)
def env(t,a=0.003,r=0.03):return clip(t/a,0,1)*clip((t[-1]-t)/r,0,1)
def norm(v):return v/max(np.max(abs(v)),.01)
def rms(v):return np.mean(v**2)**.5
def filt(v,x,y):
    n=len(v); F=np.fft.rfft(v);F*=np.interp(np.fft.rfftfreq(n,1/R),x,y)
    return np.fft.irfft(F,n)
def ns(t,x,y):return norm(filt(rng.standard_normal(len(t)),x,y))
def sine(ph):return sin(2*pi*ph)
def white(t):return rng.standard_normal(len(t))
def trig(t,a,b,c):return sine(b*t+(a-b)*c*(1-exp(-t/c)))
dr,bs,gt,ld,st,fx,atm,aux=[np.zeros((2,N)) for k in range(8)]
def mix(bus,beat,x,amp=1,pan=0,rev=0):
    s=round(beat*R*B);k=max(0,-s);l=min(len(x),N-s)
    if l<=k:return
    sig=x[k:l]*amp
    for ch in (0,1):
        v=sig*((1+pan*(ch*2-1))**.5)
        bus[ch,s+k:s+l]+=v
        if rev:aux[ch,s+k:s+l]+=v*rev
def kick(b,g=1):
    t=tsec(.43)
    s=trig(t,180,49,.021)*exp(-t*10)+.46*trig(t,2100,77,.002)*exp(-t*180)+.28*white(t)*exp(-t*240)
    mix(dr,b,np.tanh(2*s)*env(t,.00035),.68*g)
def tom(b,n=45,g=.7,p=0):
    t=tsec(.8);F=hz(n);a=trig(t,F*1.7,F,.042)*exp(-t*6)+.37*trig(t,F*2.4,F*1.55,.038)*exp(-t*9)+.27*white(t)*exp(-t*52)
    mix(dr,b,np.tanh(1.9*a)*env(t,.0007),g*.7,p,.27)
def snare(b,g=1):
    t=tsec(.48);r=ns(t,[0,120,300,1600,7000,12300,24000],[0,0,.5,1,.68,.15,0])
    s=(.65*trig(t,340,182,.015)+.36*trig(t,520,320,.005))*exp(-t*23)+r*(2.3*exp(-t*14)+.34*exp(-t*6))
    mix(dr,b+.005,np.tanh(s*2.8)*env(t,.00025),g*.53,-.04,.32)
@functools.lru_cache(None)
def metal(long,v):
    t=tsec([.15,.34,1.8,2.5][long])
    s=ns(t,[0,1100,1900,2700,4800,5800,7000,10000,17000,23000],[0,0,.06,.21,.33,.9,.45,1,.7,0])
    s+=.05*sum(sine(k*t) for k in rng.uniform(4700,12000,6))
    return (s*(.5+exp(-t*37))*exp(-t*(29,12,2.95,2.2)[long])*env(t,.0007))
def crash(b,g=1):
    for p in [-.63,.75]:mix(dr,b,metal(3,rng.integers(3)),.44*g,p,.11)
def bell(b,n,g=.4,pan=.21):
    t=tsec(2.7);f=hz(n)
    for m in [-1,1]:
        a=sum(w*sine(f*mul*t*(1+m*.0016))*exp(-t*d) for w,mul,d in [(1,1,2.6),(.34,2.01,3.8),(.12,3.99,4),(.38,5.36,7),(.21,8.1,13)])
        mix(ld,b,a*env(t,.0015,.15),g*.31,pan+.4*m,.62)
@functools.lru_cache(None)
def string(n,dur,ch,muted):
    t=tsec(dur*.333333+.038);F=hz(n)*(1+ch*.0019+rng.uniform(-.0015,.0015))
    a=t*0;ph=F*(t+.00045*(1-exp(-t/.023))+.00012*sin(31*t))
    pick=.18+ch*.036
    for k in range(1,min(44,int(6700/F))):
        a+=np.sin(k*pick*pi)*np.cos(k*.082*pi)*sine(ph*k*(1+k*k*.000002)+k*.125+ch*.032)*exp(-t*(.33+k*.21+muted*9.8))/k**.88
    return a+(white(t)*.09*exp(-t*77))
def cab(a):
    return filt(a,[0,48,80,120,186,300,560,760,1160,1490,1720,2140,2490,2750,3150,3570,4100,5300,6200,8600,11300,24000],[0,.01,.36,.94,1.18,.71,.45,.52,.56,.51,.68,.56,.8,.62,.79,.68,.45,.18,.08,.02,0,0])
@functools.lru_cache(None)
def gnote(n,d,ch,m):
    t=tsec(d*B+.038)
    a=string(n,d,ch,m)+(.43 if m else .91)*string(n+7,d,ch,m)+(.17 if m else .57)*string(n+12,d,ch,m)
    a=np.tanh(a*4.3+np.roll(a,4)*.66+.11)
    a=cab(np.tanh((a-.78*np.roll(a,17))*3.15))
    return norm(a*env(t,.001,.038 if not m else .05))
def power(b,n,d=1,g=1,m=False):
    for ch in [-1,1]:
        mix(gt,b+rng.uniform(0,.022)+.009*ch,gnote(n,d,ch,m),(.46 if m else .42)*g,ch*.865,.048)
    t=tsec(d*B+.04);ph=hz(n-12)*(t+.0007*(1-exp(-t/.019)))
    a=(.67*sine(ph)+.38*np.tanh(2.3*(sine(ph)+.38*sine(ph*2)+.23*sine(ph*3)+.08*sine(ph*5))))*env(t,.005,.06)
    mix(bs,b,a,.39*g)
@functools.lru_cache(None)
def violin(n,d,ch,atk):
    t=tsec(d*B+.1);F=hz(n)*(1+.0023*ch);s=0
    for l in range(3):
        ph=t*F*(1+rng.uniform(-.005,.005))+F*.00021*sin(2*pi*rng.uniform(4.5,6.3)*t+l+ch)+rng.uniform(0,1)
        s+=sum(sine(ph*h)*np.interp(h*F,[0,270,430,630,1090,1470,2300,3050,5700,9800],[.2,.7,.8,.62,.83,.53,.82,.66,.15,0])/h**.88 for h in range(1,min(24,int(10500/F))))
    return norm(s)*env(t,atk,.115)
def strings(b,notes,d,g=.5,atk=.12):
    for j,n in enumerate(notes):
        for c in [-1,1]:
            mix(st,b,violin(n,d,c,atk),.21*g,c*.68,.38)
def lead(b,n,d,g=1,bend=0,harmony=False):
    t=tsec(d*B+.055);F=hz(n)
    v=F*2**((bend*exp(-t/.036)+.16*sin(t*35)*clip((t-.055)*9,0,1)+.04*exp(-t/.068))/12)
    ph=np.cumsum(v)/R
    a=sine(ph)+.47*sine(2*ph+.08)+.28*sine(3*ph+.15)+.11*sine(4*ph+.15)+white(t)*.083*exp(-t*63)
    a=norm(cab(np.tanh(a*2.3+.09)))*env(t,.004,.055)
    mix(ld,b,a,g*.234,(-.37 if harmony else .074),.29)
    mix(ld,b+.755,a,g*.053,.75,.12);mix(ld,b+1.5,a,g*.032,-.7,.1)
def koto(b,n,g,p):
    t=tsec(1.15);F=hz(n)
    a=sum(sine(F*k*(t+.0005*(1-exp(-t/.012)))*(1+k*k*.00005))*(.5+.5*cos(.75*k))*exp(-t*(3.7+k*.74))/k**.75 for k in range(1,17))+.05*white(t)*exp(-t*84)
    mix(ld,b,norm(a*env(t,.0015)),g*.42,p,.6)
print('intro',flush=True)
for j,n in enumerate([50,46,43,45]):
    b=j*4
    strings(b,[n-12,n,n+7,n+14],4,.41+j*.09,.56)
    for off in ([0,3.5],[0,2.75],[0,1.5,2.5,3.5],[0,.5,1,1.5,2,2.25,2.5])[j]:tom(b+off,38+int(off)*2,.72 if off==0 else .42,(off-1)*.18)
for b,n,g in [(0,62,1),(1.5,69,.84),(2.5,74,.9),(3,76,.5),(4,77,.94),(5.5,74,.72),(6.5,69,.6),(7,72,.52),(8,67,.85),(8.5,69,.5),(9,70,.7),(10,74,.9),(11,76,.6),(12,73,1),(12.5,76,.6),(13,81,.6),(13.5,85,.6)]:
    koto(b,n,g,-.27);bell(b,n+12,g*.32)
for j in range(3):power(12+j,45,.46,.52+j*.14,True)
for j in range(6):snare(13+.25*j,.22+j*.083)
print('rhythm',time.time()-t0,flush=True)
for j,n in enumerate([38,34,41,36,38,34,31,33,34,36,38,41,34,36,33,38]):
    b=16+j*4 if j<8 else 72+(j-8)*4
    third=4 if n in (34,36,41,33) else 3
    strings(b,[n+12,n+19,n+24+third],4,.57 if j<8 else .82,.13)
    for l,z in enumerate([0,7,12,14,12,7,12,7] if j<8 else [12,19,24,19,24,19,12,19]):
        strings(b+l*.5,[n+z+12],.38,.54,.027)
    beats=[[0,.75,1.5,2,2.5,3.25,3.5],[0,.5,1.5,1.75,2.5,3,3.5],[0,.5,1,1.5,2.5,2.75,3.5],[0,1,1.5,2,3,3.5]][j%4]
    if j>=8:beats=[0,1.5,2,2.5,3.5] if j%2==0 else [0,.5,1,1.5,2.5,3]
    if j in [7,15]:beats=[0,.5,1,1.5,2]
    for l,k in enumerate(beats):
        dur=(beats+[4])[l+1]-k
        power(b+k,n if j!=7 or k<1.5 else n+12,dur,1 if l==0 else .89,k>0 and dur<=.5 and j<12)
    if j%2==0 or j>=12:crash(b,.95)
    for l in range(8):mix(dr,b+.5*l,metal(1 if l%2==0 else 0,l%3),.24 if l%2==0 else .16,.42,.09)
    for off in ([0,.5,1.5,2,2.75,3.5],[0,.75,1.5,1.75,2.5,3.5,3.75],[0,.5,1,1.5,2,2.5,3,3.5],[0,.25,.5,1.5,2,2.25,2.5,3.5])[j%4]:
        kick(b+off,1 if off%1==0 else .81)
    snare(b+1);snare(b+3)
    if j in [3,7,11,14,15]:
        for l,n0 in enumerate([54,54,49,46,42,38]):tom(b+2.5+l*.25,n0,.63,.52-.18*l)
    elif j%2:snare(b+2.75,.28)
print('melody',time.time()-t0,flush=True)
def line(start,phr,g=1,h=False):
    for j,bar in enumerate(phr):
        bb=start+4*j
        for k,(n,d) in enumerate(bar):
            if n:lead(bb,n,d,g*(1 if d>=1 else .83),-2 if k==0 or d>=1.5 else -.19,h)
            bb+=d
line(16,[[(74,1.5),(69,.5),(72,.5),(74,.5),(76,.5),(77,.5)],[(77,1),(76,.5),(74,1),(72,.5),(69,1)],[(72,1.5),(69,.5),(65,.5),(67,.5),(69,1)],[(67,1),(72,1),(76,1.5),(72,.5)],[(74,1),(69,.5),(74,.5),(77,1),(81,1)],[(82,1.5),(81,.5),(77,1),(74,1)],[(79,.75),(77,.75),(76,.5),(74,1),(70,.5),(67,.5)],[(69,.5),(73,.5),(76,.5),(81,.5),(85,1.5)]],.95)
for j,n in enumerate([26,22,19,21,22,24]):
    b=48+j*4
    strings(b,[n,n+12,n+19,n+26],4,.61 if j<3 else .8,.33)
    tom(b,38,.88)
    if j<=2:bell(b,74-j*5,.58)
    else:
        for k,a in enumerate([12,19,24,26,31,26,24,19]):
            koto(b+.5*k,n+a+12,.82,.29 if k%2 else -.32)
            strings(b+.5*k,[n+a+12],.41,.56,.035)
for l in range(16):
    snare(66+l*.25,.19+l*.047)
    if l%2==0:tom(66+l*.25,49-int(l/2),.52)
for l in [0,1.5,2.5,3.5,4,4.5,5]:power(64+l,34 if l<4 else 36,.46,.78,True);kick(64+l,.77)
line(72,[[(77,1.5),(76,.5),(74,.5),(77,.5),(81,1)],[(79,1.5),(76,.5),(72,1),(76,.5),(79,.5)],[(81,1.5),(84,.5),(86,1),(84,.5),(81,.5)],[(79,1),(77,1.5),(76,.5),(77,.5),(81,.5)],[(82,1.5),(81,.5),(77,.5),(74,.5),(77,1)],[(79,1.5),(81,.5),(84,1),(86,1)],[(85,1),(81,.5),(79,.5),(76,.5),(79,.5),(81,1)],[(86,3.5)]],1.18)
line(72,[[(74,1.5),(72,.5),(70,.5),(74,.5),(77,1)],[(76,1.5),(72,.5),(67,1),(72,.5),(76,.5)],[(77,1.5),(81,.5),(81,1),(81,.5),(77,.5)],[(76,1),(72,1.5),(72,.5),(72,.5),(77,.5)],[(77,1.5),(77,.5),(74,.5),(70,.5),(74,1)],[(76,1.5),(77,.5),(79,1),(82,1)],[(81,1),(76,.5),(76,.5),(73,.5),(76,.5),(76,1)],[(81,3)]],.62,True)
for b in [104,105.5,108]:
    power(b,38,1 if b!=108 else 4,.92);tom(b,36,.91);kick(b);crash(b,.75)
strings(104,[38,50,57,65,69,76],11,.72,.3)
for j,n in enumerate([62,69,74,77,76,69,74]):
    koto(108+j, n,.82,-.26);bell(108+j,n+12,.36)
print('effects',time.time()-t0,flush=True)
