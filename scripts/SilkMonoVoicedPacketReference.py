#!/usr/bin/env python3
"""Independent explicit mono code0 10/20ms SILK numerical packet oracle.
Original entropy/table and Fraction timeline algorithms; synthetic numbers only.
No libopus bitexact/full decoder claim, no runtime program.
"""
import hashlib,json,struct
from fractions import Fraction as F
from math import floor
from OpusEntropyReference import Ref
from SilkGainReference import MSB,DELTA,gain
from SilkLsfIndexReference import FIRST,SECOND,NB,WB
from SilkLsfResidualReference import residual
from SilkLsfLpcReference import reconstruct,convert
from SilkPitchReference import HIGH,LOW,PDF as PITCH_PDF,CONTOUR
from SilkLtpReference import PDF as LTP_PDF,TAPS
from SilkShellReference import decode_counts,split
from SilkSignReference import SIGN
from SilkQ23Reference import ref as q23
from SilkFrameReference import sample,clamp,ONE,BOUND
H=lambda b:hashlib.sha256(b).hexdigest()
def decode(packet,old=None,allow_voiced=True):
 assert 2<=len(packet)<=1276
 toc=packet[0];config=toc//8;assert toc%8==0 and config<12 and config%4<2
 rate=8000+(config//4)*4000;ms=10+(config%4)*10;order=16 if rate==16000 else 10;n=rate//200;cap=rate//500*9+order+2
 prevlog,prevlsf,priorc,prioru=old or (-1,None,[0]*cap,[0]*order)
 d=Ref(packet[1:]);vad=d.symbol([1,1]);lbrr=d.symbol([1,1]);assert not lbrr
 typ=d.symbol([0,0,24,74,148,10] if vad else [26,230,0,0,0,0]);sig,off=divmod(typ,2);assert sig<2 or allow_voiced
 logs=[]
 for i in range(ms//5):
  if not i:
   raw=8*d.symbol(MSB[sig])+d.symbol([32]*8);value=max(raw,prevlog-16) if prevlog>=0 else raw
  else:
   delta=d.symbol(DELTA);value=max(0,min(63,max(2*delta-16,logs[-1]+delta-4)))
  logs.append(value)
 stage=d.symbol(FIRST[2*(order==16)+(sig==2)]);indices=[]
 for char in (WB if order==16 else NB)[stage].split():
  x=d.symbol(SECOND[ord(char)-97])-4
  if abs(x)==4:x+=(-1 if x<0 else 1)*d.symbol([156,60,24,9,4,2,1])
  indices.append(x)
 r=struct.unpack('<%di'%order,residual(stage,indices));lsf,_=reconstruct(stage,r)
 weight=d.symbol([13,22,29,11,181]) if ms==20 else 4
 if prevlsf is None:weight=4
 first=lsf if weight==4 else [(a*(4-weight)+b*weight)//4 for a,b in zip(prevlsf,lsf)]
 filters=[convert(first)[0],convert(lsf)[0]]
 lags=[];idx=[];periodicity=-1;primary=0;scale=0
 if sig==2:
  lo=rate//500;hi=lo*9;primary=d.symbol(HIGH)*(rate//2000)+d.symbol(LOW[rate])+lo
  band=(rate!=8000)*2+(ms==20);contour=d.symbol(PITCH_PDF[band]);lags=[max(lo,min(hi,primary+x)) for x in CONTOUR[band][contour]]
  periodicity=d.symbol([77,80,99]);idx=[d.symbol(LTP_PDF[periodicity]) for _ in range(ms//5)]
  scale=(15565,12288,8192)[d.symbol([128,64,64])]
 seed=d.symbol([64,64,64,64]);level,samples,blocks=decode_counts(d,sig,rate,ms)
 magn=[]
 for count,extra in blocks:
  for val in split(d,16,count):magn.append((val,extra))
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
 internal={i-order:v for i,v in enumerate(prioru)}
 physical={i-cap:v for i,v in enumerate(priorc)}
 out=[];clipped=0
 for sf in range(ms//5):
  j=sf*n;coef=filters[0 if ms==20 and sf<2 else 1];g=gain(logs[sf])
  if sig==2:
   lag=lags[sf];taps=TAPS[periodicity][idx[sf]];cutoff=2*n if ms==20 and sf>=2 and weight<4 else 0;effective=16384 if cutoff else scale;rr={}
   for i in range(j-lag-2,j):
    if i<cutoff:
     diff=clamp(floor(F(physical[i])-sum(F(physical[i-k-1]*coef[k],4096) for k in range(order))))
     v=floor(F(diff*4*effective,g))
    else:
     diff=floor(F(internal[i])-sum(F(internal[i-k-1]*coef[k],4096) for k in range(order)))
     v=floor(F(diff*65536,g))
    assert abs(v)<=BOUND;rr[i]=v
   for t in range(n):
    i=j+t;v=floor(F(2*exc[i])+sum(F(rr[i-lag+2-k]*taps[k],128) for k in range(5)))
    assert abs(v)<=BOUND;rr[i]=v
  for t in range(n):
   i=j+t;res=rr[i] if sig==2 else 2*exc[i]
   v=sample(res,g,sum(internal[i-k-1]*coef[k] for k in range(order)));assert abs(v)<=BOUND
   internal[i]=v;physical[i]=clamp(v);clipped+=abs(v)>ONE
   out.append(max(-2**31,min(2**31-1,v*128)))
 raw=struct.pack('<%di'%samples,*out);state=(logs[-1],lsf,[physical[i] for i in range(samples-cap,samples)],[internal[i] for i in range(samples-order,samples)])
 row=dict(rate=rate,ms=ms,samples=samples,typ=typ,signal=sig,offset=off,finalLog=logs[-1],finalSeed=finalseed,tell=d.snapshot()[4],range=d.rng,clipped=clipped,sha=H(raw),packet=packet.hex(),peak=max(abs(x) for x in out),primary=primary,lags=lags,periodicity=periodicity,filterIndices=idx,scale=scale)
 return row,state,raw
if __name__=='__main__':
 from SilkMonoPacketReference import decode as olddecode
 rows=[]
 for rate,config in ((8000,0),(12000,4),(16000,8)):
  state=None;legacy=None
  # Original two unvoiced/inactive profiles match independent previous oracle.
  for ms,marker in ((10,0),(20,128)):
   packet=bytes([(config+(ms==20))*8,marker])+bytes(63)
   row,state,_=decode(packet,state);other,legacy,_=olddecode(packet,legacy)
   assert row['signal']==int(marker>0) and all(row[k]==v for k,v in other.items());rows.append(row)
  # Deterministic bounded marker search among active code0 payloads. No
  # encoder fallback or protected material; exact accepted bytes frozen.
  for ms in (20,10):
   for marker in range(128,192):
    packet=bytes([(config+(ms==20))*8,marker])+bytes(63)
    try:row,next_state,_=decode(packet,state)
    except (AssertionError,ValueError,IndexError):continue
    if row['signal']==2:
     state=next_state;rows.append(row);break
   else:raise AssertionError(('no exact synthetic voiced candidate',rate,ms))
  packet=bytes([config*8])+bytes(64);row,state,_=decode(packet,state);assert row['signal']==0;rows.append(row)
 print(json.dumps(rows,sort_keys=True))
