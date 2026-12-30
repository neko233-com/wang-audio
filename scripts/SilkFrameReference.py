#!/usr/bin/env python3
"""Independent exact Fraction-based explicit frame numerical oracle.
No audio file, external runtime, encoded packet or Opus bitexact claim.
Timeline dict and full integers deliberately differ from circular owner/split arithmetic.
"""
import hashlib,json,struct
from fractions import Fraction as F
from math import floor
from SilkLsfLpcReference import convert,stabilize
from SilkGainReference import gain
from SilkLtpReference import TAPS
from SilkUnvoicedReference import vector,OLD,CUR,source
ONE=2**24;BOUND=2**40-1
def clamp(v):return max(-ONE,min(ONE,v))
def exc(i,profile,count):
 if profile<=2:return source(i,profile,count)
 if profile==3:return 4194303
 if profile==4:return 4194303 if i%2==0 else -4194304
 raise ValueError(profile)
def sample(res,g,s):return floor(F(res*g,65536)+F(s,4096))
def call(rate,frame,clamped,unclamped,clip_internal=False):
 ms,profile,logs,weight,voiced,lags,p,indices,scale=frame
 order=16 if rate==16000 else 10;n=rate//200;samples=rate*ms//1000
 old=vector(OLD[order],order);cur=vector(CUR[order],order)
 first=[(a*(4-weight)+b*weight)//4 for a,b in zip(old,cur)]
 assert stabilize(first)[0]==first
 filters=[convert(first)[0],convert(cur)[0]]
 hist={i-order:v for i,v in enumerate(unclamped[-order:])}
 # Previous clamped output holds exact oldest-to-newest samples.
 physical={i-len(clamped):v for i,v in enumerate(clamped)}
 out=[];clipped=0
 for sf in range(ms//5):
  j=sf*n;coef=filters[0 if ms==20 and sf<2 else 1];g=gain(logs[sf])
  if voiced:
   lag=lags[sf];past=lag+2;tap=TAPS[p][indices[sf]]
   cutoff=2*n if ms==20 and sf>=2 and weight<4 else 0
   eff=16384 if cutoff else scale
   residual={}
   for i in range(j-past,j):
    if i<cutoff:
     v=clamp(floor(F(physical[i])-sum(F(physical[i-k-1]*coef[k],4096) for k in range(order))))
     v=floor(F(v*4*eff,g))
    else:
     v=floor(F(hist[i])-sum(F(hist[i-k-1]*coef[k],4096) for k in range(order)))
     v=floor(F(v*65536,g))
    if abs(v)>BOUND:return None,('ResidualBound',sf,i)
    residual[i]=v
   for t in range(n):
    i=j+t;v=floor(F(2*exc(i,profile,samples))+sum(F(residual[i-lag+2-k]*tap[k],128) for k in range(5)))
    if abs(v)>BOUND:return None,('ResidualBound',sf,i)
    residual[i]=v
  for t in range(n):
   i=j+t;res=residual[i] if voiced else 2*exc(i,profile,samples)
   v=sample(res,g,sum(hist[i-k-1]*coef[k] for k in range(order)))
   if abs(v)>BOUND:return None,('SampleBound',sf,i)
   clipped+=abs(v)>ONE;physical[i]=clamp(v);hist[i]=clamp(v) if clip_internal else v
   out.append(max(-2**31,min(2**31-1,v*128)))
 wire=struct.pack('<%di'%samples,*out)
 cap=rate//500*9+order+2
 return (dict(sha=hashlib.sha256(wire).hexdigest(),clipped=clipped,samples=samples),[physical[i] for i in range(samples-cap,samples)],[hist[i] for i in range(samples-order,samples)]),None
def sequence(rate):
 lo=rate//500;hi=lo*9
 return [(20,0,[63,63,45,63],1,False,[],0,[],0),
         (20,1,[20,22,18,23],1,True,[lo,hi,lo*3,hi],1,[0,1,2,3],8192),
         (10,2,[20,20],4,False,[],0,[],0),
         (10,1,[10,13],4,True,[hi,lo],2,[28,31],15565)]
def run(rate,clip_internal=False):
 order=16 if rate==16000 else 10;cap=rate//500*9+order+2;c=[0]*cap;u=[0]*order;rows=[]
 for frame in sequence(rate):
  result,error=call(rate,frame,c,u,clip_internal);assert result,error
  row,c,u=result;rows.append(row)
 # Find a deterministic, explicitly admitted parameter set which refuses after
 # at least one generated sample, with no change in prior history.
 # This search is fixed and bounded developer-only; exact witness is recorded.
 refusal=None
 for prof in (3,4):
  for gain_log in (63,62,61):
   f=(20,prof,[gain_log]*4,4,False,[],0,[],0)
   r,e=call(rate,f,c,u,clip_internal)
   if r is None and e[2]>0:refusal={'profile':prof,'log':gain_log,'error':e};break
  if refusal:break
 recovery,error=call(rate,(10,1,[20,31],4,False,[],0,[],0),c,u,clip_internal);assert recovery,error
 return rows,refusal,recovery[0]
if __name__=='__main__':
 out={}
 for rate in (8000,12000,16000):
  rows,refusal,recovery=run(rate);counter,_,_=run(rate,True)
  assert rows[0]['clipped']>0 and rows!=counter
  out[str(rate)]={'frames':rows,'counterexampleClippedHistory':counter,'lateRefusal':refusal,'recovery':recovery}
 cases=[(4194303*2,1686110208,576460752303423488),(-4194304*2,81920,-576460752303423488),(1099511627775,1686110208,-576460752303423488),(-1099511627775,1686110208,576460752303423488),(1,81920,-1),(-1,81920,1),(123456789,81920,-987654321)]
 out['split']=[{'residual':r,'gain':g,'sum':s,'value':max(-BOUND-1,min(BOUND+1,sample(r,g,s))) if abs(sample(r,g,s))<=BOUND else BOUND+1} for r,g,s in cases]
 print(json.dumps(out,sort_keys=True))
