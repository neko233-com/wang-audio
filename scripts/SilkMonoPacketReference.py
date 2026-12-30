#!/usr/bin/env python3
"""Independent composed single SILK mono inactive/unvoiced Q24 reference.
Reuse the existing independent RFC range/table and coefficient oracles.
No protected music, real input device, or external runtime. Structural reject
is explicit; fixed Q24 recurrence is not bitexact with libopus synthesis."""
import hashlib,json,struct
from OpusEntropyReference import Ref
from SilkGainReference import MSB,DELTA,gain
from SilkLsfIndexReference import FIRST,SECOND,NB,WB
from SilkLsfResidualReference import residual
from SilkLsfLpcReference import reconstruct,convert
from SilkShellReference import decode_counts,split
from SilkSignReference import SIGN
from SilkQ23Reference import ref as q23
H=lambda b:hashlib.sha256(b).hexdigest()
def decode(packet,old=None):
 assert 2<=len(packet)<=1276
 toc=packet[0];config=toc//8
 assert toc%8==0 and config<12 and config%4<2
 rate=8000+(config//4)*4000;ms=10+(config%4)*10;n=16 if rate==16000 else 10
 prevlog,prevlsf,history=old or (-1,None,[0]*n)
 d=Ref(packet[1:]);vad=d.symbol([1,1]);lbrr=d.symbol([1,1]);assert not lbrr
 typ=d.symbol([0,0,24,74,148,10] if vad else [26,230,0,0,0,0]);sig,off=divmod(typ,2);assert sig<2
 logs=[]
 for i in range(ms//5):
  if not i:
   raw=8*d.symbol(MSB[sig])+d.symbol([32]*8);value=max(raw,prevlog-16) if prevlog>=0 else raw
  else:
   delta=d.symbol(DELTA);value=max(0,min(63,max(2*delta-16,logs[-1]+delta-4)))
  logs.append(value)
 stage=d.symbol(FIRST[2*(n==16)]);indices=[]
 for char in (WB if n==16 else NB)[stage].split():
  x=d.symbol(SECOND[ord(char)-97])-4
  if abs(x)==4:x+=(-1 if x<0 else 1)*d.symbol([156,60,24,9,4,2,1])
  indices.append(x)
 r=struct.unpack('<%di'%n,residual(stage,indices));lsf,_=reconstruct(stage,r)
 weight=d.symbol([13,22,29,11,181]) if ms==20 else 4
 if prevlsf is None:weight=4
 first=lsf if weight==4 else [(a*(4-weight)+b*weight)//4 for a,b in zip(prevlsf,lsf)]
 aa,ac=convert(first)[0],convert(lsf)[0]
 seed=d.symbol([64,64,64,64]);level,samples,blocks=decode_counts(d,sig,rate,ms)
 magn=[]
 for count,extra in blocks:
  for val in split(d,16,count):magn.append((val,extra))
 # All locations were decoded before extra bits.
 values=[]
 for val,extra in magn:
  for _ in range(extra):val=val*2+d.symbol([136,120])
  values.append(val)
 signed=[]
 for i,(count,extra) in enumerate(blocks):
  p=SIGN[sig*2+off][min(count,6)]
  for v in values[i*16:(i+1)*16]:signed.append(-v if v and d.symbol([p,256-p])==0 else v)
 assert d.snapshot()[4]<=8*(len(packet)-1)
 result=q23(signed,samples,sig,off,seed);assert result is not None
 qhex,finalseed=result;exc=struct.unpack('<%di'%samples,bytes.fromhex(qhex))
 out=[];clipped=0;hist=list(history)
 for i,v in enumerate(exc):
  sf=i//(rate//200);coef=aa if ms==20 and sf<2 else ac
  sample=(v*gain(logs[sf])+8*sum(a*b for a,b in zip(coef,hist)))//32768
  assert abs(sample)<2**40
  hist=[sample]+hist[:-1];clipped+=abs(sample)>2**24
  out.append(max(-2**31,min(2**31-1,sample*128)))
 raw=struct.pack('<%di'%samples,*out);state=(logs[-1],lsf,hist)
 row=dict(rate=rate,ms=ms,samples=samples,typ=typ,signal=sig,offset=off,finalLog=logs[-1],finalSeed=finalseed,tell=d.snapshot()[4],range=d.rng,clipped=clipped,sha=H(raw),packet=packet.hex(),peak=max(abs(x) for x in out))
 return row,state,raw
if __name__=='__main__':
 # Deterministic synthetic compressed bytes with explicit code0 TOC and
 # adequate payload entropy budget. Not derived from copyrighted material.
 rows=[]
 for rate,config in ((8000,0),(12000,4),(16000,8)):
  state=None
  for ms,seed in ((10,0),(20,0),(10,0)):
   packet=bytes([(config+(ms==20))*8])+bytes([seed])*64
   row,state,_=decode(packet,state);rows.append(row)
 print(json.dumps(rows,sort_keys=True))
