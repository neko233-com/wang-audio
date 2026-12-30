#!/usr/bin/env python3
"""Independent synthetic PCM16 whole wire and virtual RIFF/RF64 header reference.
Only tiny numeric vectors; virtual lengths are never allocated or written."""
import struct,json,hashlib,wave,io
sha=lambda x:hashlib.sha256(x).hexdigest()
def header(rate,channels,frames,rf64):
    size=frames*channels*2
    fmt=struct.pack('<4sIHHIIHH',b'fmt ',16,1,channels,rate,rate*channels*2,channels*2,16)
    if rf64:
        return struct.pack('<4sI4s4sIQQQI',b'RF64',0xffffffff,b'WAVE',b'ds64',28,size+72,size,frames,0)+fmt+struct.pack('<4sI',b'data',0xffffffff)
    return struct.pack('<4sI4s',b'RIFF',size+36,b'WAVE')+fmt+struct.pack('<4sI',b'data',size)
def quantize(x):return (-1 if x<0 else 1)*(abs(x)//65536)
def main():
    rows=[]
    for rate,ch,x in ((8000,1,[-2147483648,-65535,-65536,65535,2147483647]),(192000,2,[-2147483648,2147483647,-1,1,-131071,131071,65536,-65536,0,-32768])):
        n=len(x)//ch;raw=struct.pack('<'+'i'*len(x),*x);pcm=struct.pack('<'+'h'*len(x),*(quantize(i) for i in x))
        for rf in (False,True):
            hd=header(rate,ch,n,rf);wire=hd+pcm
            if not rf:
                buffer=io.BytesIO()
                with wave.open(buffer,'wb') as f:f.setnchannels(ch);f.setsampwidth(2);f.setframerate(rate);f.writeframes(pcm)
                assert buffer.getvalue()==wire
            rows.append(dict(rate=rate,channels=ch,frames=n,rf64=rf,input=raw.hex(),header=hd.hex(),payload=pcm.hex(),wire=wire.hex(),sha256=sha(wire)))
    virtual=[]
    for rate,ch,n,rf in ((8000,1,2147483629,False),(8000,1,2147483648,True),(192000,2,274877906944,True),(8000,1,0,False),(8000,1,0,True)):
        hd=header(rate,ch,n,rf);virtual.append(dict(rate=rate,channels=ch,frames=n,rf64=rf,header=hd.hex(),dataBytes=n*ch*2))
    print(json.dumps(dict(rows=rows,virtual=virtual),sort_keys=True,indent=2))
if __name__=='__main__':main()
