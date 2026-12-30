#!/usr/bin/env python3
"""Independent direct (non-FFT) synthetic IMDCT oracle, exact Q30 inputs."""
import math,struct,hashlib
Q=1<<30
SIZES=(120,240,480,960)
def inputs(n,dense):
 if dense:return [((i*17)%23-11)*(Q//16) for i in range(n)]
 a=[0]*n;a[0]=Q;a[7]=-Q//2;a[-1]=Q//4;return a
def direct(n,c):
 nz=[(k,x/Q) for k,x in enumerate(c) if x];out=[]
 for t in range(2*n):
  v=math.fsum(x*math.cos(math.pi/n*(t+0.5+n/2)*(k+0.5)) for k,x in nz)*2/n*Q
  q=int(v+0.5) if v>=0 else int(v-0.5);out.append(min(2**31-1,max(-2**31,q)))
 return struct.pack('<'+'i'*len(out),*out)
if __name__=='__main__':
 for n in SIZES:
  for dense in (False,True):
   b=direct(n,inputs(n,dense));print(n,dense,len(b),hashlib.sha256(b).hexdigest(),b.hex())
