#!/usr/bin/env python3
# Independent prior original synthetic encoder plus explicit virtual header math.
from pathlib import Path
import hashlib,json,struct,sys
assert __debug__
sys.dont_write_bytecode=True
p=Path(__file__).with_name("ImaEncodeReference.py")
assert hashlib.sha256(p.read_bytes()).hexdigest()=="a51f9d37395407e5eca64c3d5584173a52c29bc9762d4074344fe8016e0f5729"
from ImaEncodeReference import encode
mono=[(x,) for x in [0,100,-200,32767,-32768,2,-4,10000,-12000,25,-30]]
stereo=[(x,y) for (x,),y in zip(mono,[32767,-32768,1024,-2048,7,-8,0,100,-100,30000,30001])]
def head(rate,ch,align,n):
    spb=1+8*((align-4*ch)//(4*ch));blocks=(n+spb-1)//spb;size=blocks*align
    assert 1<=n<=0xffffffff and size+52<=0xffffffff
    return b"RIFF"+struct.pack("<I",size+52)+b"WAVEfmt "+struct.pack("<IHHIIHHHH",20,17,ch,rate,rate*align//spb,align,4,2,spb)+b"fact"+struct.pack("<II",4,n)+b"data"+struct.pack("<I",size)
rows=[]
for name,source,ch,align in [("mono",mono,1,8),("stereo",stereo,2,16),("fractional",[(0,),(0,),(-32767,)],1,8)]:
    raw,wav,decoded,_,_=encode(source,ch,8000,align)
    if name=="fractional":raw=struct.pack("<iii",65535,-65535,-2147483647)
    hdr=head(8000,ch,align,len(source));assert len(hdr)==60 and wav[:60]==hdr
    rows.append(dict(name=name,channels=ch,align=align,frames=len(source),input=raw.hex(),header=hdr.hex(),blocks=[wav[x:x+align].hex() for x in range(60,len(wav),align)],wire=wav.hex(),decoded=decoded.hex()))
stereo_frames=((0xffffffff-52)//16)*9
assert stereo_frames==2415919068
print(json.dumps(dict(scope="nonmusical integer diagnostic fixtures; old algorithm exact, virtual classic header only",fixtures=rows,virtual_mono_frames=0xffffffff,virtual_mono=head(8000,1,8,0xffffffff).hex(),virtual_stereo_frames=stereo_frames,virtual_stereo=head(8000,2,16,stereo_frames).hex()),sort_keys=True))
