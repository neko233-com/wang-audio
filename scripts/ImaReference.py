#!/usr/bin/env python3
"""Independent small Microsoft IMA/DVI WAV fixtures and exact sample oracle."""
import struct
STEPS=(7,8,9,10,11,12,13,14,16,17,19,21,23,25,28,31,34,37,41,45,50,55,60,66,73,80,88,97,107,118,130,143,157,173,190,209,230,253,279,307,337,371,408,449,494,544,598,658,724,796,876,963,1060,1166,1282,1411,1552,1707,1878,2066,2272,2499,2749,3024,3327,3660,4026,4428,4871,5358,5894,6484,7132,7845,8630,9493,10442,11487,12635,13899,15289,16818,18500,20350,22385,24623,27086,29794,32767)
INDEX=(-1,-1,-1,-1,2,4,6,8)
def chunk(k,v):return k+struct.pack('<I',len(v))+v+(b'\0' if len(v)%2 else b'')
def channel(initial,index,payload):
    out=[initial]
    for byte in payload:
        for n in [byte&15,byte>>4]:
            step=STEPS[index];delta=sum(step>>shift for bit,shift in [(4,0),(2,1),(1,2)] if n&bit)+(step>>3)
            initial=max(-32768,min(32767,initial+(-delta if n&8 else delta)));index=max(0,min(88,index+INDEX[n&7]));out.append(initial)
    return out

def make(channels=2,trim=False):
    block=[];planes=[]
    for ch in range(channels):
        initial,index,payload=[(0,0,bytes.fromhex('107f8e42')),(-30000,88,bytes.fromhex('7f118e70'))][ch]
        block.append(struct.pack('<hBB',initial,index,0));planes.append((payload,channel(initial,index,payload)))
    block=b''.join(block)+b''.join(p[0] for p in planes);rate=8000;samples=9;frames=7 if trim else samples;align=len(block)
    fmt=struct.pack('<HHIIHHHH',17,channels,rate,rate*align//samples,align,4,2,samples)
    inner=b'WAVE'+chunk(b'fmt ',fmt)+chunk(b'JUNK',b'x')+chunk(b'fact',struct.pack('<I',frames))+chunk(b'data',block)
    wire=b'RIFF'+struct.pack('<I',len(inner))+inner
    pcm=struct.pack('<'+'h'*(frames*channels),*(planes[ch][1][i] for i in range(frames) for ch in range(channels)))
    q31=struct.pack('<'+'i'*(frames*channels),*(planes[ch][1][i]*65536 for i in range(frames) for ch in range(channels)))
    return wire,pcm,q31
