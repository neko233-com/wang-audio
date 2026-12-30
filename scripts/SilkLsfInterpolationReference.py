#!/usr/bin/env python3
"""Independent RFC6716 Table26 and signed-floor Q2 interpolation oracles."""
import json,struct
from OpusEntropyReference import Ref
PDF=[13,22,29,11,181]
PREVIOUS=[1000,4000,7000,10000,13000,16000,19000,22000,25000,30000]
CURRENT=[1503,3499,7600,9599,14003,15501,20002,21499,25003,29501]
WIDE_PREVIOUS=[2000*(k+1) for k in range(16)]
WIDE_CURRENT=[2086,2708,4446,7127,10446,12909,15404,16386,17984,19570,21117,22529,24187,26624,28288,30464]
pack=lambda x:struct.pack('<%dh'%len(x),*x).hex()
def vector(w,a=PREVIOUS,b=CURRENT):return [x+((w*(y-x))>>2) for x,y in zip(a,b)]
if __name__=='__main__':
 found={}
 for b in range(256):
  p=bytes([b])*8;d=Ref(p);w=d.symbol(PDF)
  if w not in found:found[w]={'input':p.hex(),'encoded':w,'first':pack(vector(w)),'wideFirst':pack(vector(w,WIDE_PREVIOUS,WIDE_CURRENT)),'state':d.snapshot()}
 assert len(found)==5
 print(json.dumps({'previous':pack(PREVIOUS),'current':pack(CURRENT),'widePrevious':pack(WIDE_PREVIOUS),'wideCurrent':pack(WIDE_CURRENT),'cases':[found[k] for k in range(5)]},sort_keys=True))
