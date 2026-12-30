#!/usr/bin/env python3
"""Independent RIFF fixture oracle: synthetic signed Q31 only, no music/assets."""
import io
import struct
import wave

SAMPLES = (-2147483648, 1073741824, -16777216, 0)

def pcm(bits):
    width = bits // 8
    scale = 1 << (32 - bits)
    values = [n // scale for n in SAMPLES]  # exact divisible synthetic values
    if bits == 8:
        data = bytes(n + 128 for n in values)
    else:
        data = b"".join(n.to_bytes(width, "little", signed=True) for n in values)
    out = io.BytesIO()
    with wave.open(out, "wb") as writer:
        writer.setnchannels(2)
        writer.setsampwidth(width)
        writer.setframerate(48000)
        writer.writeframes(data)
    with wave.open(io.BytesIO(out.getvalue()), "rb") as reader:
        assert reader.getparams()[:4] == (2, width, 48000, 2)
        assert reader.readframes(2) == data
    return out.getvalue()

def floating():
    payload = struct.pack("<4f", *(n / 2**31 for n in SAMPLES))
    fmt = struct.pack("<HHIIHHH", 3, 2, 44100, 44100*8, 8, 32, 0)
    body = b"WAVEfmt " + struct.pack("<I", len(fmt)) + fmt + b"fact" + struct.pack("<II", 4, 2) + b"data" + struct.pack("<I", len(payload)) + payload
    return b"RIFF" + struct.pack("<I", len(body)) + body

if __name__ == "__main__":
    for bits in (8,16,24,32):
        print(pcm(bits).hex())
    print(floating().hex())
