#!/usr/bin/env python3
"""Independent full-precision integer implementation of the explicit Q24 recurrence.
Synthetic scalar impulse, mixed deterministic integer and zero sequences; no audio file.
The qualified independent RFC coefficient and gain oracles are reused."""
import hashlib, json, struct
from SilkLsfLpcReference import convert, stabilize
from SilkGainReference import gain
OLD={10:"e803a00f581b1027c832803e384af055a8613075",16:"d007a00f7017401f1027e02eb036803e5046204ef055c05d9065606d3075007d"}
CUR={10:"df05ab0db01d7f25b3368d3c224efb53ab613d73",16:"2608940a5e11d71bce286d322c3c02404046724c7d5201587b5e0068806e0077"}
def vector(h,n): return struct.unpack("<%dh"%n,bytes.fromhex(h))
def source(i,profile,count):
 if profile==0: return 4194303 if i==0 or i==count-1 else -4194304 if i==7 else 0
 if profile==1:return ((i*7919+13)%8193)-4096
 return 0
def run(rate,ms,profile,logs,weight,hist,clip_history=False):
 n=16 if rate==16000 else 10
 old=vector(OLD[n],n);cur=vector(CUR[n],n)
 first=[(a*(4-weight)+b*weight)//4 for a,b in zip(old,cur)]
 assert stabilize(first)[0]==first
 filt=[convert(first)[0],convert(cur)[0]]
 out=[];clipped=0;h=list(hist)
 for i in range(rate*ms//1000):
  sf=i//(rate//200);coef=filt[0 if ms==20 and sf<2 else 1]
  v=(source(i,profile,rate*ms//1000)*gain(logs[sf])+8*sum(a*b for a,b in zip(coef,h)))//32768
  assert abs(v)<2**40
  q=max(-2**31,min(2**31-1,v*128));clipped+=abs(v)>2**24
  h=[max(-2**24,min(2**24,v)) if clip_history else v]+h[:-1];out.append(q)
 raw=struct.pack('<%di'%len(out),*out)
 return dict(sha=hashlib.sha256(raw).hexdigest(),clipped=clipped,head=out[:4]),h
if __name__=='__main__':
 rows={}
 for rate in (8000,12000,16000):
  hist=[0]*(16 if rate==16000 else 10)
  # Late impulse ensures saturated private tail survives into next frame.
  a,h=run(rate,20,0,[63,63,45,63],1,hist)
  b,_=run(rate,10,2,[20,20],4,h)
  c,_=run(rate,10,1,[20,31],4,hist)
  ap,hp=run(rate,20,0,[63,63,45,63],1,hist,True)
  bp,_=run(rate,10,2,[20,20],4,hp,True)
  rows[str(rate)]={'first':a,'after':b,'fresh':c,'clipped_history_counterexample':bp,'last':h[:4]}
 print(json.dumps(rows,sort_keys=True))
