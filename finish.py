from edit import *
def one(f):
    ix=bisect_right(starts,f)-1
    st,key,za,zb,pt,to,r,pace,e,h,at,l,di,kind=shots[ix]
    n=f-st;end=starts[ix+1];length=end-st;u=n/max(1,length-1)
    if pace=='s':q=.48*u+.52*ease(u)
    if pace=='run':q=.42*u+.58*ease(u)
    if pace=='hit':q=.83*(1-(1-u)**6)+.17*u
    if pace=='out':q=.51*(1-(1-u)**3)+.49*u
    if pace=='in':q=.56*u+.44*u**4
    if pace=='spin':q=ease(u)
    z=mix(za,zb,q)
    cx=mix(pt[0],to[0],q);cy=mix(pt[1],to[1],q);rot=mix(*r,q)*pi/180
    punch=0;flash=0;rad=0;spin=0;shk=-1;strength=0;sx,sy=.5,.5
    power=0
    for hf,hx,hy,amp,pl in blows:
        dist=f-hf
        if 0<=dist<20:
            a=exp(-dist/4.2)*amp
            punch+=a
            power+=.44*a
            if dist<11 and hf in [151,199,246,309,350,690,704,836,960,994]:
                shk=dist/11;strength=amp*.85;sx,sy=hx,hy
            rad+=a*.146 if dist>0 else .044
            flash+=a**2*.13
    if f in [200,349,690,704,836,960,994]:flash+=.22
    if f in [343,198,309,380]:flash+=.09
    intensity=clamp(l*(.76+.36*cos(.432*f))+.47*power)
    if key=='A3':at=(.17+u*.68,.489);intensity=.19+.68*ease(u)
    if key=='I0':at=(.783-.119*u,.695-.04*u)
    if key in ('D0','D1','F0','L1','L2'):intensity=0
    if key=='T' and kind==4: intensity=0
    if key=='M0':at=(.502,.69-u*.61)
    if key=='M2':at=(.52,.78-u*.68)
    if key=='G3':intensity=.1+.24*ease(u)
    if di and length>7:
        cx+=.003*sin(f*.8);cy+=.006*sin(f*1.45)
    shake=.012*punch+.0028*e
    if kind not in [3,4]:
        cx+=sin(f*45)*shake;cy+=cos(f*32.68)*shake*1.85;rot+=shake*cos(f*13.52)*.74
    ca=abs(cos(rot));sa=abs(sin(rot))
    if key!='T':
        z=max(z,ca+sa*1.778+.007)
        mar=(ca+sa*.5625)*.5/z;cx=clamp(cx,mar,1-mar)
        mar=(ca+sa*1.778)*.5/z;cy=clamp(cy,mar,1-mar)
    cc=cos(rot);ss=sin(rot)
    x=(at[0]-cx)*1.778*z;y=(at[1]-cy)*z
    anchor=(.5+(x*cc+y*ss)*.5625,.5+y*cc-x*ss)
    if shk>=0 and abs(sx-at[0])<.08 and abs(sy-at[1])<.13:sx,sy=anchor
    grid=1 if key[0] in 'ZT' else 3 if key[0] in 'JK' else 2
    index=0 if grid==1 else int(key[1])
    xm=(index%grid)/grid;ym=(index//grid)/grid
    offset=4.25 if grid>1 else 2.
    cell=(xm+offset/1672,ym+offset/941,1/grid-2*offset/1672,1/grid-2*offset/941)
    arc=[0,-1,0,0];breeze=[-1,0,0,0]
    for sf,d,angle,tint,curve in slashes:
        if sf<=f<sf+d:
            if arc[1]==-1:arc=[angle,(f-sf+.25)/d,tint,curve]
            else:breeze=[(f-sf+.25)/d,angle,tint,curve]
    mult=1.
    if key=='Z':mult=1.16 if f<30 else .81
    if kind==4:mult=0
    if kind==3:mult=.99
    if key=='L3':mult=.88
    if key in ['M1','G0','F3','F1']:mult=.89
    iris=0.
    if f<10:iris=.45*(1.-ease(f/10))
    if 428<f<436:iris=.52*ease((f-428)/7)
    if 570<f<580:iris=.09
    if key=='B3':iris=.10*ease(u)
    if 1150<f<1157:iris=ease((f-1150)/6)*.578
    lines=e*.86
    if kind==1:lines=0
    opt=dict(cell=cell,camera=(cx,cy,z,rot),fx=(f/30,u,di,lines),optic=(*at,intensity,h),arc=arc,shock=(sx,sy,shk,strength),ton=(.18+e*.51,mult,iris,kind),breeze=breeze)
    if kind==3:opt['ton']=(.1,mult,0,kind)
    if pace=='in':rad+=.004*e+u**5*.152*max(e,.37)
    if pace=='hit' and key not in ('T',):rad+=.07*exp(-n/2.5)
    if pace=='spin':spin=.058*(sin(pi*u)**2+.4)
    if f<30:rad+=.018+.12*u**4
    if 420<=f<436:spin=.09*u;rad=.031+.175*u
    if 436<=f<480:rad=.033*exp(-n/8)
    if key in ('F0','L2'):rad+=.016
    if key=='D1':rad+=.018
    if kind==3:rad=.12*exp(-n/2.)
    dx,dy=0,0
    if di:
        dx=.0026*e*(1+cos(f*.63)*.52)
    for fr,vel in whip:
        if abs(f-fr)<=3:dx+=vel*exp(-((fr-f)/1.35)**2)
    if f in [431,432,433,434,435]:spin+=.04
    chrom=.0013+.017*punch+.012*e**2+.12*abs(dx)
    ink={198:-.95,246:.72,308:.75,349:-.87,350:.60,690:.43,704:.57,836:.74,943:.16,959:-.69,960:.58}.get(f,0.)
    fade=1.
    if f<9:fade=.43+ease(f/8)*.57
    if 1068<f<1076:flash=.15*sin((f-1068)*pi/8)
    if f>1190:fade=1.-ease((f-1190)/9)
    if key=='T':chrom=.001
    if kind==4:flash=0
    if key in ['L3','F3','M1','G0']:bloom=.61
    else:bloom=.86
    after=dict(motion=(min(rad,.24),dx,dy,spin),info=(f/30,chrom,ink,0),light=(min(.55,flash),fade,0,0),roll=(*anchor,bloom,0))
    return render(key,opt,part(f,st,e,h,key,kind,di),after)
if 'test' in sys.argv:
    frames=[st+max(0,(starts[i+1]-st)//2) for i,st in enumerate(starts[:-1])]
    if 'custom' in sys.argv:frames=list(map(int,sys.argv[-1].split(',')))
    sheet=Image.new('RGB',(352*4,198*((len(frames)+3)//4)))
    for j,f in enumerate(frames):
        im=Image.frombytes('RGB',(W,H),one(f))
        sheet.paste(im.resize((352,198),Image.Resampling.LANCZOS),((j%4)*352,(j//4)*198))
    sheet.save('thumb.jpg',quality=91)
elif 'still' in sys.argv:
    for f in map(int,sys.argv[-1].split(',')):
        Image.frombytes('RGB',(W,H),one(f)).save('shot%d.jpg'%f,quality=95)
else:
    ff=os.path.expanduser(r"~\AppData\Local\Temp\codex-speech-video-tools\node_modules\@ffmpeg-installer\win32-x64\ffmpeg.exe")
    name='draft.mp4' if W==960 else 'movie.mp4'
    args=[ff,'-y','-loglevel','error','-f','rawvideo','-vcodec','rawvideo','-pix_fmt','rgb24','-s',f'{W}x{H}','-r','30','-i','-','-i','mix.wav','-map','0:v','-map','1:a','-vf','scale=in_range=full:out_range=tv:out_color_matrix=bt709,format=yuv420p','-color_primaries','bt709','-color_trc','bt709','-colorspace','bt709','-threads','10','-c:v','libx264','-preset','veryfast' if W==960 else 'medium','-crf','18' if W==960 else '19.5','-c:a','aac','-b:a','256k','-af','volume=-2dB','-movflags','+faststart','-metadata','title=蝶月 | BLEACH × 鬼滅の刃',name]
    proc=subprocess.Popen(args,stdin=subprocess.PIPE)
    now=time.time()
    for f in range(1200):
        proc.stdin.write(one(f))
        if f%120==119:print(f+1,time.time()-now,flush=True)
    proc.stdin.close()
    assert proc.wait()==0


