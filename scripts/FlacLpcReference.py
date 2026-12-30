#!/usr/bin/env python3
"""Independent tiny FLAC LPC/side/wasted arithmetic edge fixtures."""
import hashlib,struct
from FlacReference import crc
from FlacRiceReference import Bits

def frame(payload,pcm,channels=1,assignment=0,block=16,unknown=False):
    header=bytes([255,248,0x6a,assignment*16+8,0,block-1]);f=header+bytes([crc(header,8,7)])+payload.bytes();f+=struct.pack('>H',crc(f,16,0x8005))
    info=struct.pack('>HH',4096,4096)+len(f).to_bytes(3,'big')*2+((48000<<44)|((channels-1)<<41)|(15<<36)|block).to_bytes(8,'big')+(bytes(16) if unknown else hashlib.md5(pcm).digest())
    return b'fLaC\x80\x00\x00\x22'+info+f

def lpc_floor():
    # LPC order1 coef=1, shift1, all residuals zero. Negative floor is observable.
    words=[-3]
    for _ in range(15):words.append(words[-1]//2)
    p=Bits();p.put(64,8);p.put(words[0]&0xffff,16);p.put(1,4);p.put(1,5);p.put(1,2)
    p.put(0,2);p.put(0,4);p.put(0,4)
    for _ in range(15):p.put(1,1)
    pcm=struct.pack('<16h',*words);return frame(p,pcm),pcm

def mid_odd():
    p=Bits();p.put(0,8);p.put((-1)&0xffff,16);p.put(0,8);p.put((-5)&0x1ffff,17)
    pcm=struct.pack('<32h',*([-3,2]*16));return frame(p,pcm,2,10),pcm

def invalid():
    # Reserved precision, negative shift, excessive wasted bits, impossible side reconstruction.
    p=Bits();p.put(64,8);p.put(0,16);p.put(15,4);p.put(0,5);yield frame(p,bytes(32),unknown=True)
    p=Bits();p.put(64,8);p.put(0,16);p.put(0,4);p.put(31,5);yield frame(p,bytes(32),unknown=True)
    p=Bits();p.put(1,8);p.put(0,16);p.put(1,1);yield frame(p,bytes(32),unknown=True)
    p=Bits();p.put(0,8);p.put(32767,16);p.put(0,8);p.put((-65536)&0x1ffff,17);yield frame(p,bytes(64),2,8,unknown=True)
