#!/usr/bin/env python3
"""Independent bounded PCM24/variable-block FLAC arithmetic fixtures."""
import hashlib,struct
from FlacReference import crc
from FlacRiceReference import Bits

def frame(number,rows,bits,variable,assignment):
    block=len(rows);channels=len(rows[0]);width=4 if bits==16 else 6
    number_bytes=chr(number).encode('utf-8') # selected fixtures have Unicode-safe values below 2048
    header=bytes([255,249 if variable else 248,0x6a,assignment*16+width*2])+number_bytes+bytes([block-1])
    p=Bits()
    for ch in range(channels):
        coded=bits+(1 if (assignment==8 and ch==1 or assignment==9 and ch==0 or assignment==10 and ch==1) else 0)
        p.put(2,8)
        for row in rows:
            x=row[ch]
            if assignment==8 and ch==1:x=row[0]-row[1]
            if assignment==9 and ch==0:x=row[0]-row[1]
            if assignment==10:x=(row[0]+row[1])//2 if ch==0 else row[0]-row[1]
            p.put(x&((1<<coded)-1),coded)
    wire=header+bytes([crc(header,8,7)])+p.bytes();return wire+struct.pack('>H',crc(wire,16,0x8005))
def make(bits=24,variable=True,wrong=None):
    scale=1<<(bits-1); rows=[(-scale,scale-1)]+[(i*127-1000,1000-i*129) for i in range(1,160)]+[(scale-1,-scale)]*3
    sizes=[128,32,3] if variable else [128,35]
    chunks=[];pos=0
    for i,n in enumerate(sizes):
        number=pos if variable else i;strategy=variable
        if wrong=='number' and i==1:number+=1
        if wrong=='strategy' and i==1:strategy=not variable
        chunks.append(frame(number,rows[pos:pos+n],bits,strategy,[8,9,10][i]));pos+=n
    pcm=b''.join(x.to_bytes(bits//8,'little',signed=True) for row in rows for x in row)
    q31=b''.join((x<<(32-bits)).to_bytes(4,'little',signed=True) for row in rows for x in row)
    minimum=32 if variable else 128;maximum=128
    if wrong=='min':minimum=64
    fmt=(48000<<44)|(1<<41)|((bits-1)<<36)|len(rows)
    lengths=[len(c) for c in chunks];meta=struct.pack('>HH',minimum,maximum)+min(lengths).to_bytes(3,'big')+max(lengths).to_bytes(3,'big')+fmt.to_bytes(8,'big')+hashlib.md5(pcm).digest()
    if wrong=='md5':meta=meta[:-1]+bytes([meta[-1]^1])
    return b'fLaC\x80\x00\x00\x22'+meta+b''.join(chunks),pcm,q31
