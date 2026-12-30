#!/usr/bin/env python3
"""Independent bit-oriented fixed predictor FLAC fixtures, synthetic PCM only."""
import hashlib
import struct
from pathlib import Path
from FlacReference import crc

class Bits:
    def __init__(self): self.items=[]
    def put(self,n,width): self.items += [(n>>i)&1 for i in range(width-1,-1,-1)]
    def bytes(self,pad=0):
        self.items += [pad]*((-len(self.items))%8)
        return bytes(sum(self.items[i+j]<<(7-j) for j in range(8)) for i in range(0,len(self.items),8))

def reference(method=0,bad=False,order=2,pad=0,overflow=False):
    # Small, exact varying signed16 samples and constant right channel.
    left=[-300+4*i+(i%3-1) for i in range(16)]
    right=[-800]*len(left)
    block=len(left)
    coeffs=((),(1,),(2,-1),(3,-3,1),(4,-6,4,-1))[order]
    residual=[left[i]-sum(c*left[i-j-1] for j,c in enumerate(coeffs)) for i in range(order,block)]
    payload=Bits();payload.put((8+order)*2,8)
    for x in left[:order]: payload.put(x&0xffff,16)
    payload.put(3 if bad else method,2);payload.put(1,4)
    width=4+method;k=20 if overflow else 2+method
    payload.put(k,width)
    for x in residual[:8-order]:
        folded=2*(1<<20) if overflow else (x*2 if x>=0 else -2*x-1)
        payload.put(0,folded>>k);payload.put(1,1);payload.put(folded,k)
    raw=16 if order==0 else 5
    payload.put((1<<width)-1,width);payload.put(raw,5)
    for x in residual[8-order:]:
        assert -(1<<(raw-1))<=x<(1<<(raw-1))
        payload.put(x&((1<<raw)-1),raw)
    # Right constant starts at the current bit position, not necessarily aligned.
    payload.put(0,8);payload.put(right[0]&0xffff,16)
    header=bytes.fromhex('fff86a18000f');frame=header+bytes([crc(header,8,7)])+payload.bytes(pad)
    frame+=struct.pack('>H',crc(frame,16,0x8005))
    pcm=b''.join(struct.pack('<hh',a,b) for a,b in zip(left,right))
    info=struct.pack('>HH',4096,4096)+len(frame).to_bytes(3,'big')*2+((48000<<44)|(1<<41)|(15<<36)|block).to_bytes(8,'big')+hashlib.md5(pcm).digest()
    return b'fLaC\x80\x00\x00\x22'+info+frame,pcm

if __name__=='__main__':
    for method in (0,1):
        f,pcm=reference(method);print(f.hex());print(pcm.hex())
    print(reference(0,True)[0].hex())

def equal_partition_invalid():
    # RFC9639 9.2.7: per-partition sample count must be larger than order.
    # Here 16/4==4, leaving no first residuals; every other field and CRC is valid.
    payload=Bits();payload.put(24,8)
    for _ in range(4):payload.put(0,16)
    payload.put(0,2);payload.put(2,4)
    for _ in range(4):payload.put(15,4);payload.put(0,5)
    payload.put(0,8);payload.put(0,16)
    header=bytes.fromhex('fff86a18000f');frame=header+bytes([crc(header,8,7)])+payload.bytes()
    frame+=struct.pack('>H',crc(frame,16,0x8005))
    info=struct.pack('>HH',4096,4096)+len(frame).to_bytes(3,'big')*2+((48000<<44)|(1<<41)|(15<<36)|16).to_bytes(8,'big')+hashlib.md5(bytes(64)).digest()
    return b'fLaC\x80\x00\x00\x22'+info+frame
