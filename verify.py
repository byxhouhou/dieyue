import os,struct,sys,shutil,subprocess
from pathlib import Path
name=Path('movie.mp4')
dest=Path('../蝶月_黑崎一护×蝴蝶忍.mp4')
def verify(name):
    marks={}
    def inner(fp,stop):
        while fp.tell()<stop-7:
            start=fp.tell()
            n,tag=struct.unpack('>I4s',fp.read(8))
            if n==1:n=struct.unpack('>Q',fp.read(8))[0]
            if not n:break
            if tag in (b'moov',b'trak',b'mdia',b'edts',b'minf',b'stbl'):inner(fp,start+n)
            if tag in (b'mvhd',b'mdhd',b'tkhd',b'elst',b'stts'):marks.setdefault(tag,[]).append((start,struct.unpack('>6I',fp.read(24))))
            fp.seek(start+n)
    with open(name,'rb') as fp:inner(fp,os.path.getsize(name))
    assert [r[1][2] for r in marks[b'elst']]==[40000,40000]
    assert marks[b'mvhd'][0][1][3]==1000
    assert marks[b'stts'][0][1][2]==1200
    assert marks[b'mdhd'][0][1][4]==40*15360
    assert marks[b'mdhd'][1][1][4]-marks[b'elst'][1][1][3]==40*48000
    return marks
m=verify(name)
assert not dest.exists()
shutil.copyfile(name,dest)
with open(dest,'r+b') as fp:
    for key,offset in ((b'mvhd',24),(b'tkhd',28)):
        for pos,values in m[key]:
            assert values[(offset-8)//4] in (40022,40000)
            fp.seek(pos+offset);fp.write(struct.pack('>I',40000))
verify(dest)
print(dest.resolve(),dest.stat().st_size)
ff=os.path.expanduser(r"~\AppData\Local\Temp\codex-speech-video-tools\node_modules\@ffmpeg-installer\win32-x64\ffmpeg.exe")
cmd=[ff,'-xerror','-hide_banner','-i',str(dest),'-af','ebur128=peak=true','-f','null','-']
out=subprocess.run(cmd,capture_output=True,check=True).stderr.decode('utf-8',errors='replace').splitlines()
print(*out[:15],*out[-18:],sep='\n')
