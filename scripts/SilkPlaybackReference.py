#!/usr/bin/env python3
"""Original numerical reference: existing independent packet oracle then batch FIR.
No external decoder, music, runtime or standard Opus resampling claim."""
import hashlib,json,struct
from SilkMonoVoicedPacketReference import decode
from ResampleReference import resample
sha=lambda x:hashlib.sha256(x).hexdigest()
def pack(values):return struct.pack('<'+'i'*len(values),*values)
def cohort(rate,packets):
    native=[];state=None;rows=[]
    for packet in packets:
        row,state,raw=decode(bytes.fromhex(packet),state)
        assert row['rate']==rate
        native.extend(struct.unpack('<'+'i'*row['samples'],raw));rows.append(row)
    all_out=resample(native,1,rate,48000);start=total=0;ratio=48000//rate
    for row in rows:
        total+=row['samples'];end=max(0,total-24)*ratio
        row.update(outStart=start,outFrames=end-start,inputFrames=total,outSha=sha(pack(all_out[start:end])))
        start=end
    return dict(rate=rate,rows=rows,tail=dict(start=start,frames=len(all_out)-start,sha=sha(pack(all_out[start:]))),batchSha=sha(pack(all_out)),totalFrames=len(all_out))
def vectors():
    result=[]
    for rate,base,voiced in ((8000,0,153),(12000,4,153),(16000,8,155)):
        packets=[(bytes([base*8,0])+bytes(63)).hex(),(bytes([(base+1)*8,128])+bytes(63)).hex(),(bytes([(base+1)*8,voiced])+bytes(63)).hex()]
        c=cohort(rate,packets);assert [x['signal'] for x in c['rows']]==[0,1,2];result.append(c)
    result.append(cohort(8000,['080be63b23ab60','0885826a529538a9a47d54eba0','08bc3c652c8a9843c98140fc712ce15100426e6a3774','08b99bc068737e7ec839e0dba935e32ca2dc74b240']))
    assert [x['signal'] for x in result[-1]['rows']]==[0,1,2,2]
    return result
if __name__=='__main__':print(json.dumps(vectors(),sort_keys=True,indent=2))
