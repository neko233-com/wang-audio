#!/usr/bin/env python3
"""Independent struct/wave known-final canonical PCM16 RIFF/RF64 vectors."""
import io,json,struct,wave
from fractions import Fraction

def header(rate,ch,frames,rf):
 n=frames*ch*2;fmt=struct.pack('<4sIHHIIHH',b'fmt ',16,1,ch,rate,rate*ch*2,ch*2,16)
 if rf:return struct.pack('<4sI4s4sIQQQI',b'RF64',0xffffffff,b'WAVE',b'ds64',28,72+n,n,frames,0)+fmt+struct.pack('<4sI',b'data',0xffffffff)
 return struct.pack('<4sI4s',b'RIFF',36+n,b'WAVE')+fmt+struct.pack('<4sI',b'data',n)
raw=[-2147483648,-65537,-1,0,65535,65536,2147483647,123456789];pcm=[int(Fraction(x,65536)) for x in raw];decoded=[x*65536 for x in pcm]
wire=struct.pack('<8h',*pcm);b=io.BytesIO()
with wave.open(b,'wb') as w:w.setnchannels(2);w.setsampwidth(2);w.setframerate(48000);w.writeframes(wire)
assert b.getvalue()==header(48000,2,4,False)+wire
cases=[dict(name=name,rate=rate,channels=ch,frames=frames,data_bytes=frames*ch*2,header=header(rate,ch,frames,rf).hex()) for name,rate,ch,frames,rf in [('riff',48000,2,4,False),('rf64',48000,2,4,True),('zero',8000,1,0,True),('largest_riff',8000,1,2147483629,False),('four_gib',48000,2,1073741824,True),('one_tib',192000,2,274877906944,True)]]
print(json.dumps(dict(raw_q31=struct.pack('<8i',*raw).hex(),pcm16=wire.hex(),decoded_q31=struct.pack('<8i',*decoded).hex(),headers=cases),sort_keys=True,indent=2))
