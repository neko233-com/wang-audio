#!/usr/bin/env python3
"""Independent PCM24 constant/verbatim canonical wire, tiny original integer signal."""
import hashlib,struct
from FlacReference import crc

def make():
    rows=[(-8388608,8388607),(-8388608,-8388608),(-8388608,0),(-8388608,-1),(-8388608,1)]
    pcm=b''.join(x.to_bytes(3,'little',signed=True) for row in rows for x in row)
    q31=b''.join((x*256).to_bytes(4,'little',signed=True) for row in rows for x in row)
    header=bytes([0xff,0xf8,0x7a,0x1c,0])+struct.pack('>H',len(rows)-1)
    sub=b'\x00'+rows[0][0].to_bytes(3,'big',signed=True)+b'\x02'+b''.join(r[1].to_bytes(3,'big',signed=True) for r in rows)
    frame=header+bytes([crc(header,8,7)])+sub;frame+=struct.pack('>H',crc(frame,16,0x8005))
    meta=struct.pack('>HH',4096,4096)+len(frame).to_bytes(3,'big')*2+((48000<<44)|(1<<41)|(23<<36)|len(rows)).to_bytes(8,'big')+hashlib.md5(pcm).digest()
    return b'fLaC\x80\x00\x00\x22'+meta+frame,pcm,q31
