#!/usr/bin/env python3
"""Independent rational reference of explicit Q24-rounded RFC6716 §4.2.7.9.1.
Original numeric synthetic inputs only. No voiced PCM or packet decoder."""
import hashlib,json,struct
from fractions import Fraction as F
from math import floor
from SilkLsfLpcReference import convert
from SilkGainReference import gain
from SilkLtpReference import TAPS
ONE=2**24;BOUND=2**40-1
LSF={10:'df05ab0db01d7f25b3368d3c224efb53ab613d73',16:'2608940a5e11d71bce286d322c3c02404046724c7d5201587b5e0068806e0077'}
def clamp(v):return max(-ONE,min(ONE,v))
def value(i,profile):
 if profile==0:return ((i+400)*104729%33554431)-16777215
 if profile==1:return ((i+400)*999983%134217727)-67108863
 return BOUND if i%2==0 else -BOUND
def excitation(t):return (t*7919+13)%8193-4096
def digest(v):return hashlib.sha256(struct.pack('<%dq'%len(v),*v)).hexdigest()
def ref(rate,ms,s,w,lag,scale,log,p,index,profile):
 n=rate//200;j=s*n;order=16 if rate==16000 else 10;past=lag+2
 lsf=struct.unpack('<%dh'%order,bytes.fromhex(LSF[order]));a=convert(lsf)[0];g=gain(log);taps=TAPS[p][index]
 clamped={i:clamp(value(i,profile)) for i in range(j-past-order,j)}
 unclamped={i:value(i,profile) for i in range(-order,j)}
 out_end=2*n if ms==20 and s>=2 and w<4 else 0;effective=16384 if out_end else scale
 old=0;r={}
 for i in range(j-past,j):
  if i<out_end:
   diff=floor(F(clamped[i])-sum(F(clamped[i-k-1]*a[k],4096) for k in range(order)))
   v=floor(F(clamp(diff)*4*effective,g));old+=1
  else:
   diff=floor(F(unclamped[i])-sum(F(unclamped[i-k-1]*a[k],4096) for k in range(order)))
   v=floor(F(diff*65536,g))
  if abs(v)>BOUND:return None
  r[i]=v
 for t in range(n):
  i=j+t;v=floor(F(2*excitation(t))+sum(F(r[i-lag+2-k]*taps[k],128) for k in range(5)))
  if abs(v)>BOUND:return None
  r[i]=v
 h=[r[i] for i in range(j-past,j)];data=[r[i] for i in range(j,j+n)]
 return dict(rate=rate,ms=ms,s=s,w=w,lag=lag,scale=scale,log=log,p=p,index=index,profile=profile,old=old,current=past-old,effective=effective,history_sha=digest(h),data_sha=digest(data),history_peak=max(map(abs,h)),data_peak=max(map(abs,data)),first=data[:3])
if __name__=='__main__':
 cases=[(8000,10,0,4,16,8192,0,0,0,0),(8000,10,1,4,16,15565,2,0,3,1),(12000,20,1,2,216,12288,20,1,15,1),(16000,20,2,1,288,8192,63,2,28,1),(16000,20,3,1,96,12288,11,2,12,1),(16000,20,3,4,288,15565,3,2,31,1)]
 rows=[ref(*c) for c in cases];assert all(rows)
 bad=ref(8000,10,1,4,16,15565,0,0,0,2);assert bad is None
 print(json.dumps({'cases':rows,'bound_refusal':[8000,10,1,4,16,15565,0,0,0,2]},sort_keys=True))
