#!/usr/bin/env python3
"""Independent range reader with full Table9 symbol domain, all byte prefixes."""
from OpusEntropyReference import Ref
import json
def vector(b):
 d=Ref(bytes([b])*8)
 vad=d.symbol([1,1]);lbrr=d.symbol([1,1]);header=d.snapshot()
 symbol=d.symbol([0,0,24,74,148,10] if (vad or lbrr) else [26,230,0,0,0,0])
 return dict(b=b,vad=vad,lbrr=lbrr,header=header,symbol=symbol,signal=symbol//2,offset=symbol%2,final=d.snapshot())
if __name__=='__main__':
 rows=[vector(b) for b in range(256)]
 assert {r['symbol'] for r in rows}==set(range(6))
 assert {(r['vad'],r['lbrr']) for r in rows}=={(0,0),(0,1),(1,0),(1,1)}
 # LBRR precedes regular: the first LBRR frame is always active.
 # Select all six regular types and four LBRR types, plus both VAD states.
 witnesses={}
 for r in rows:witnesses.setdefault((r['lbrr'],r['vad'],r['symbol']),r)
 assert len(witnesses)==14 and {r['symbol'] for r in rows if r['lbrr']}=={2,3,4,5}
 print(json.dumps(list(witnesses.values()),sort_keys=True))
