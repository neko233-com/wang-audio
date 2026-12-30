#!/usr/bin/env python3
"""Small independent RFC-based fixture; synthetic PCM only."""
import hashlib
import struct
import sys
from pathlib import Path

VALUES = [(i * 1973 - 15000, -1234) for i in range(17)]

def crc(data, bits, poly):
    state = 0
    for value in data:
        state ^= value << (bits - 8)
        for _ in range(8):
            state = ((state << 1) ^ (poly if state >> (bits - 1) else 0)) & ((1 << bits) - 1)
    return state

def reference():
    pcm = b''.join(struct.pack('<hh', *pair) for pair in VALUES)
    header = bytes.fromhex('fff87a18000010')
    frame = header + bytes([crc(header,8,7)])
    frame += b'\x02'+b''.join(struct.pack('>h', p[0]) for p in VALUES) + b'\x00'+struct.pack('>h', -1234)
    frame += struct.pack('>H', crc(frame,16,0x8005))
    streaminfo = struct.pack('>HH',4096,4096) + len(frame).to_bytes(3,'big')*2
    streaminfo += ((48000<<44)|(1<<41)|(15<<36)|len(VALUES)).to_bytes(8,'big')+hashlib.md5(pcm).digest()
    return b'fLaC\x80\x00\x00\x22'+streaminfo+frame,pcm

if __name__ == '__main__':
    f,pcm=reference()
    print(f.hex())
    print(hashlib.md5(pcm).hexdigest())
    if len(sys.argv)==2: Path(sys.argv[1]).write_bytes(f)
