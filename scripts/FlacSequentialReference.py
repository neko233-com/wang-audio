#!/usr/bin/env python3
"""Independent RFC9639 fixed block PCM16 diagnostic vectors; no music or devices."""
import hashlib,json,struct

def crc(data,width):
    state=0;poly=7 if width==8 else 0x8005;mask=(1<<width)-1
    for octet in data:
        state^=octet<<(width-8)
        for _ in range(8):state=((state<<1) ^ (poly if state&(1<<(width-1)) else 0))&mask
    return state

def header(rate,ch,total):
    return b'fLaC\x80\0\0\x22'+struct.pack('>HH',4096,4096)+bytes(6)+struct.pack('>Q',(rate<<44)|((ch-1)<<41)|(15<<36)|total)+bytes(16)

def frame(rate_code,index,rows):
    ch=len(rows);n=len(rows[0]);assert 0<=index<128 and all(len(x)==n for x in rows)
    a=bytes([255,248,112+rate_code,(ch-1)*16+8,index])+struct.pack('>H',n-1);a+=bytes([crc(a,8)])
    for row in rows:
        if all(x==row[0] for x in row):a+=b'\0'+struct.pack('>h',row[0])
        else:a+=b'\2'+struct.pack('>'+str(n)+'h',*row)
    return a+struct.pack('>H',crc(a,16))

def decode_frame(raw,rows):
    assert crc(raw[:7],8)==raw[7] and crc(raw[:-2],16)==int.from_bytes(raw[-2:],'big')
    n=int.from_bytes(raw[5:7],'big')+1;at=8;out=[]
    for _ in rows:
        typ=raw[at];at+=1
        if typ==0:out.append([struct.unpack_from('>h',raw,at)[0]]*n);at+=2
        else:assert typ==2;out.append(list(struct.unpack_from('>'+str(n)+'h',raw,at)));at+=2*n
    assert at==len(raw)-2 and out==rows
    return [v for values in zip(*out) for v in values]
fixtures=[]
for rate,code,ch in ((48000,10,1),(44100,9,2)):
    first=[[-1234]*4096];last=[[0,32767,-32768]]
    if ch==2:first.append([1234]*4096);last.append([7]*3)
    h=header(rate,ch,4099);a=frame(code,0,first);b=frame(code,1,last)
    pcm=decode_frame(a,first)+decode_frame(b,last);raw=struct.pack('<'+str(len(pcm))+'h',*pcm)
    old=bytearray(h);old[12:15]=min(len(a),len(b)).to_bytes(3,'big');old[15:18]=max(len(a),len(b)).to_bytes(3,'big');old[26:42]=hashlib.md5(raw).digest()
    fixtures.append(dict(rate=rate,channels=ch,header=h.hex(),first=a.hex(),last=b.hex(),old_header=old.hex(),pcm16_sha256=hashlib.sha256(raw).hexdigest()))
print(json.dumps(dict(fixtures=fixtures,virtual_header=header(192000,2,68719476735).hex(),single_header=header(8000,1,1).hex()),sort_keys=True,indent=2))
