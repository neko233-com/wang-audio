#!/usr/bin/env python3
# Independent stream header/work construction around already-qualified exact
# synthetic frame wires; no codec, runtime fallback, or musical material.
from pathlib import Path
import hashlib,json,struct
assert __debug__
p=Path(__file__).with_name("FlacRiceEncodeVectors.json");raw=p.read_bytes();assert hashlib.sha256(raw).hexdigest()=="b2ec90c75bd548ba4606397a334292423defadf23df0651572c1d936851d54bf"
v=json.loads(raw);rows={r["name"]:r for r in v["fixtures"]}
def head(rate,ch,n):
    packed=(rate<<44)|((ch-1)<<41)|(15<<36)|n
    return b"fLaC\x80\x00\x00\x22"+struct.pack(">HH",4096,4096)+bytes(6)+packed.to_bytes(8,"big")+bytes(16)
def plan(n,ch):
    return ((n+4095)//4096)*300000+192*n*ch
out=[]
for key in ("multi","stereo","fallback","constant"):
    r=rows[key];wire=bytes.fromhex(r["wire"]);n=r["rows"];ch=r["channels"];at=42;frames=[];charges=[]
    for size,start in zip(r["frame_sizes"],range(0,n,4096),strict=True):
        frames.append(wire[at:at+size].hex());at+=size;charges.append(300000+192*min(4096,n-start)*ch)
    assert at==len(wire) and sum(charges)==plan(n,ch)
    h=head(r["rate"],ch,n);assert len(h)==42
    out.append(dict(name=key,head=h.hex(),frames=frames,charges=charges,planned=plan(n,ch),max_frame_work=max(charges),rows=n,channels=ch,rate=r["rate"]))
n=(1<<36)-1;assert plan(n,2)==31421443866240 and 300000+192*4096*2==1872864
print(json.dumps(dict(scope="prior independent synthetic Rice exact frames, canonical unknown header and abstract planned work only",fixtures=out,virtual_header=head(192000,2,n).hex(),virtual_planned=plan(n,2),virtual_frame_work=1872864),sort_keys=True))
