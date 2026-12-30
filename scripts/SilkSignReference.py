#!/usr/bin/env python3
"""Independent SILK Table51/52 exact two passes, synthetic range bytes."""
from SilkShellReference import *
import struct,hashlib
SIGN=[[2, 207, 189, 179, 174, 163, 157], [58, 245, 238, 232, 225, 220, 211], [1, 210, 190, 178, 169, 162, 152], [48, 242, 235, 224, 214, 205, 190], [1, 162, 152, 147, 144, 141, 138], [8, 203, 187, 176, 168, 161, 154]]
def full(data,signal,rate,ms,offset):
 d=Ref(data);level,n,blocks=decode_counts(d,signal,rate,ms);locations=[split(d,16,c) for c,_ in blocks];magn=[]
 for (_,extra),vec in zip(blocks,locations):
  for v in vec:
   for _ in range(extra):v=2*v+d.symbol([136,120])
   magn.append(v)
 mags=struct.pack('<'+'i'*len(magn),*magn);after=d.snapshot();signed=[]
 for i,(count,_) in enumerate(blocks):
  p=SIGN[signal*2+offset][min(count,6)]
  for v in magn[i*16:(i+1)*16]:signed.append(-v if v and d.symbol([p,256-p])==0 else v)
 return n,mags,struct.pack('<'+'i'*len(signed),*signed),after,d.snapshot()
if __name__=='__main__':
 for raw,signal,rate,ms,offset in [(bytes(16),0,8000,10,0),(bytes.fromhex('12ab34cd56ef7890'*8),2,12000,10,1),(bytes([255])*256,2,16000,20,0)]:
  n,a,b,x,y=full(raw,signal,rate,ms,offset);print(n,len(a),hashlib.sha256(a).hexdigest(),hashlib.sha256(b).hexdigest(),x,y)
