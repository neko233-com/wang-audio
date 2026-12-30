#!/usr/bin/env python3
"""Additional mixed inactive/unvoiced deterministic compressed vectors.
First byte 0x80 explicitly active without LBRR; independent range checks."""
import json
from SilkMonoPacketReference import decode
rows=[]
for rate,config in ((8000,0),(12000,4),(16000,8)):
 state=None
 for ms,active in ((10,False),(20,True),(10,False)):
  packet=bytes([(config+(ms==20))*8,128 if active else 0])+bytes(63)
  row,state,_=decode(packet,state);assert row['signal']==int(active),row
  rows.append(row)
print(json.dumps(rows,sort_keys=True))
