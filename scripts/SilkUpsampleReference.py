#!/usr/bin/env python3
"""Synthetic numerical vectors for the three additive FIR ratios (not audio)."""
import hashlib,json,struct
from ResampleReference import coefficients,resample,encode
sha=lambda x:hashlib.sha256(x).hexdigest()
def pack(a):return struct.pack('<'+'i'*len(a),*a)
def vectors():
    cases={'impulse':[2147483647 if i==32 else 0 for i in range(67)],
           'edges':[-2147483648 if i%3==0 else 2147483647 if i%3==1 else 0 for i in range(67)],
           'short':[((i*17)%23-11)*123456789 for i in range(27)],
           'dc':[-2147483648],'empty':[]}
    result={}
    for rate in (8000,12000,16000):
        rows=coefficients(rate,48000)
        result[rate]={'table':sha(encode(rows)),'phases':len(rows),'dc':sum(rows[0]),'absmax':max(sum(map(abs,r)) for r in rows),'vectors':{k:{'frames':len(v)*48000//rate,'sha256':sha(pack(resample(v,1,rate,48000)))} for k,v in cases.items()}}
    return result
if __name__=='__main__':print(json.dumps(vectors(),sort_keys=True,indent=2))
