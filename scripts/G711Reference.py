#!/usr/bin/env python3
"""Independent G.711 signed uniform PCM codebook arithmetic (8 kHz mono)."""
import struct

def decode(symbol,law):
    if law==1:
        n=symbol^0xff;v=((n&15)*8+132)*(1<<((n>>4)&7))-132;return -v if n&128 else v
    n=symbol^0x55;seg=(n>>4)&7;v=(n&15)*16+8
    if seg:v=(v+256)*(1<<(seg-1))
    return v if n&128 else -v

def encode(v,law):
    if law==1:
        n=min(abs(v),32635)+132;e=max(0,n.bit_length()-8);return ((e<<4)|((n>>(e+3))&15))^(0x7f if v<0 else 0xff)
    n=v if v>=0 else -v-1;e=max(0,n.bit_length()-8);return ((e<<4)|((n>>(4 if e<2 else e+3))&15))^(0xd5 if v>=0 else 0x55)

def wire(vals):return struct.pack('<'+'i'*len(vals),*(v*65536 for v in vals))
