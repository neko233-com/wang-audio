#!/usr/bin/env python3
"""Independent integer RFC6716 subframe gain oracle, signed shift in Python."""
from OpusEntropyReference import Ref
import json,struct
MSB=[[32, 112, 68, 29, 12, 1, 1, 1], [2, 17, 45, 60, 62, 47, 19, 4], [1, 3, 26, 71, 94, 50, 9, 2]]
DELTA=[6, 5, 11, 31, 132, 21, 8, 4, 3, 2, 2, 2, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1]

def gain(log):
 x=(0x1D1C71*log>>16)+2090
 i,f=divmod(x,128)
 return (1<<i)+(((-174*f*(128-f))>>16)+f)*((1<<i)>>7)
def ref(data,signal,ms,first,prev):
 d=Ref(data);logs=[]
 for i in range(ms//5):
  if i==0 and first:
   raw=d.symbol(MSB[signal])*8+d.symbol([32]*8)
   log=max(raw,prev-16) if prev>=0 else raw
  else:
   delta=d.symbol(DELTA);log=max(0,min(63,max(2*delta-16,prev+delta-4)))
  logs.append(log);prev=log
 return dict(logs=bytes(logs).hex(),gains=struct.pack('<%di'%len(logs),*(gain(x) for x in logs)).hex(),final=prev,state=d.snapshot())
if __name__=='__main__':
 cases=[(bytes(8),0,10,True,-1),(bytes(8),0,20,True,63),(bytes([255])*8,2,20,True,-1),(bytes.fromhex('12ab34cd56ef7890'),1,20,False,8),(bytes([255])*8,1,20,False,0),(bytes(8),2,20,False,0)]
 print(json.dumps({'gain64':struct.pack('<64i',*(gain(i) for i in range(64))).hex(),'cases':[ref(*c) for c in cases]},sort_keys=True))
