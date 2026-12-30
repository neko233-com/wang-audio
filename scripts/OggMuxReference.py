#!/usr/bin/env python3
"""Independent Ogg packet remux byte oracle; encoded synthetic packets only."""
import struct
from OggReference import page

def extract(raw):
    pos=0;pending=b'';packets=[]
    while pos<len(raw):
        assert raw[pos:pos+4]==b'OggS';laces=raw[pos+27:pos+27+raw[pos+26]];at=pos+27+len(laces)
        for n in laces:
            pending+=raw[at:at+n];at+=n
            if n<255:packets.append(pending);pending=b''
        pos=at
    assert not pending;return packets

def mux(packets,granules,serial):
    result=b'';seq=0
    for i,packet in enumerate(packets):
        full,tail=divmod(len(packet),255);laces=[255]*full+[tail];offset=0
        for at in range(0,len(laces),255):
            part=laces[at:at+255];length=sum(part);last=at+len(part)==len(laces)
            flags=(2 if seq==0 else 0)|(1 if at else 0)|(4 if last and i==len(packets)-1 else 0)
            result+=page(flags,granules[i] if last else -1,serial,seq,part,packet[offset:offset+length]);seq+=1;offset+=length
        assert offset==len(packet)
    return result
