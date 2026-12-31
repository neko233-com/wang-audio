#!/usr/bin/env python3
# Original synthetic integer diagnostics, no music or external media.
# Apple AIFF 1.3 FORM/COMM/SSND; Python struct independent writer.
import struct,json
assert __debug__
def ext80(rate):
    p=rate.bit_length()-1
    return struct.pack(">H",16383+p)+(rate<<(63-p)).to_bytes(8,"big")
def chunk(tag,body):
    return tag+struct.pack(">I",len(body))+body+(b"\0" if len(body)&1 else b"")
def form(chunks):
    body=b"AIFF"+b"".join(chunks)
    return b"FORM"+struct.pack(">I",len(body))+body
def make(name,ch,rate,bits,values,reverse=False,ancillary=False):
    assert len(values)%ch==0
    frames=len(values)//ch;width=bits//8
    raw=b"".join(v.to_bytes(width,"big",signed=True) for v in values)
    comm=chunk(b"COMM",struct.pack(">HIH",ch,frames,bits)+ext80(rate));ssnd=chunk(b"SSND",bytes(8)+raw)
    extra=chunk(b"ANNO",b"odd") if ancillary else b""
    wire=form([ssnd,extra,comm] if reverse else [comm,extra,ssnd])
    off=wire.index(b"SSND")+16
    q=b"".join(struct.pack("<i",v*(1<<(32-bits))) for v in values)
    first=1 if frames>1 else 0;count=1 if frames>1 else frames
    return dict(name=name,ch=ch,rate=rate,bits=bits,frames=frames,offset=off,raw=raw.hex(),wire=wire.hex(),q31=q.hex(),first=first,count=count,window=q[first*ch*4:(first+count)*ch*4].hex(),rate80=ext80(rate).hex())
rows=[make("pcm8",1,8000,8,[-128,-1,0,1,127],ancillary=True),make("pcm16",2,44100,16,[-32768,-1,0,32767]),make("pcm24",1,48000,24,[-8388608,-1,0,8388607],reverse=True),make("pcm32",2,192000,32,[-2147483648,-1,0,2147483647]),make("empty",1,96000,16,[])]
# Independently form duplicate required chunks with otherwise valid exact size.
r=rows[1];w=bytes.fromhex(r["wire"]);comm=w[12:38];ssnd=w[38:]
bad=[dict(name="duplicate_comm",wire=form([comm,comm,ssnd]).hex()),dict(name="duplicate_ssnd",wire=form([comm,ssnd,ssnd]).hex()),dict(name="missing_ssnd",wire=form([comm,chunk(b"ANNO",b"long ancillary")]).hex()),dict(name="missing_comm",wire=form([ssnd,chunk(b"ANNO",b"long ancillary")]).hex())]
print(json.dumps(dict(scope="AIFF synthetic integer endpoints, explicit rate80 and window; no music or external source",fixtures=rows,malformed=bad),sort_keys=True))
