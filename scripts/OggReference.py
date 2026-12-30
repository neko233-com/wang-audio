#!/usr/bin/env python3
"""Independent Ogg page CRC/lacing and Opus framing fixtures; no music/assets."""
import struct

def crc(data):
    state=0
    for b in data:
        state ^= b<<24
        for _ in range(8):state=((state<<1)^(0x04c11db7 if state>>31 else 0))&0xffffffff
    return state

def page(flags,granule,serial,sequence,laces,body):
    assert sum(laces)==len(body)
    p=bytearray(b'OggS\0'+bytes([flags])+struct.pack('<qIII',granule,serial,sequence,0)+bytes([len(laces)])+bytes(laces)+body)
    struct.pack_into('<I',p,22,crc(p));return bytes(p)

def generic(serial=123,last_flags=5,last_granule=10,sequence=2):
    payload=bytes(i%251 for i in range(255))
    return page(2,0,serial,0,[3],b'abc')+page(0,-1,serial,1,[255],payload)+page(last_flags,last_granule,serial,sequence,[5,0,3],b'12345xyz'),payload+b'12345'

def opus(final=1800,mapping=0):
    head=b'OpusHead'+struct.pack('<BBHIhB',1,1,312,48000,0,mapping)
    tags=b'OpusTags'+struct.pack('<I',4)+b'Wang'+struct.pack('<I',0)
    # 20 ms CELT framing; standard tiny silence packet, no copyrighted audio.
    packet=bytes.fromhex('f8fffe')
    return page(2,0,778,0,[len(head)],head)+page(0,0,778,1,[len(tags)],tags)+page(0,960,778,2,[len(packet)],packet)+page(4,final,778,3,[len(packet)],packet)

if __name__=='__main__':
    f,p=generic();print(f.hex());print(p.hex());print(opus().hex())
