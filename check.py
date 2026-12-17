import os,struct,sys
def probe(path):
    print(path,os.path.getsize(path))
    def inner(fp,stop,level=0):
        while fp.tell()<stop-7:
            start=fp.tell()
            n,tag=struct.unpack('>I4s',fp.read(8))
            if n==1:n=struct.unpack('>Q',fp.read(8))[0]
            if not n:break
            if tag in (b'moov',b'trak',b'mdia',b'edts',b'minf',b'stbl'):inner(fp,start+n,level+1)
            if tag in (b'mvhd',b'mdhd',b'tkhd',b'elst',b'stts'):print(tag,start,struct.unpack('>6I',fp.read(24)))
            fp.seek(start+n)
    with open(path,'rb') as fp:inner(fp,os.path.getsize(path))
probe(sys.argv[1])
