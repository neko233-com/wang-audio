#!/usr/bin/env python3
"""Original synthetic arithmetic fixtures, RFC6716 §4.2.7.8.6 Table53."""
import struct,json
OFF={(0,0):25,(0,1):60,(1,0):25,(1,1):60,(2,0):8,(2,1):25}
def ref(raw, n, signal, quant, seed):
    output=[]
    for x in raw[:n]:
        seed=(196314165*seed+907633515)&0xffffffff
        y=(x<<8)-20*((x>0)-(x<0))+OFF[signal,quant]
        if seed&0x80000000:y=-y
        if not -(1<<22)<=y<(1<<22):return None
        output.append(y)
        seed=(seed+x)&0xffffffff
    return (struct.pack('<%di'%n,*output).hex(),seed)
def fixture(n=120,padded=128):
    r=[0]*padded
    # Each block has two signed shell pulses and 2 extra bits; signed
    # magnitude 5/4 consume one each; remaining examples are lower bits.
    for at in range(0,padded,16):
        r[at:at+4]=[5,-4,3,-2]
    # Nonzero already parsed padding: allowed and ignored by Q23 stage.
    r[120:124]=[1,-1,2,-3]
    return r
if __name__=='__main__':
    r=fixture();cases=[]
    for signal,quant,seed in [(0,0,0),(0,1,1),(1,0,2),(1,1,3),(2,0,2),(2,1,3)]:
        v=ref(r,120,signal,quant,seed);assert v
        cases.append(dict(signal=signal,quant=quant,seed=seed,hex=v[0],final=v[1]))
    q=[16384]+[0]*79
    assert ref(q,80,0,1,0) is None
    assert ref(q,80,2,0,0) is not None
    print(json.dumps({'cases':cases,'boundaryAccepted':ref(q,80,2,0,0)},sort_keys=True))
