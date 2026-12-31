#!/usr/bin/env python3
# Independent synthetic nonmusical PCM diagnostic vectors. No production codec.
import struct,hashlib,json,math
assert __debug__

def crc(data,width):
    v=0; poly={8:7,16:0x8005}[width]; mask=(1<<width)-1
    for b in data:
        v ^= b<<(width-8)
        for _ in range(8):v=((v<<1)^poly if v&(1<<(width-1)) else v<<1)&mask
    return v

def rice_plan(x):
    n=len(x)
    if all(v==x[0] for v in x):return (0,0,0,24,[])
    best=(1,0,0,8+16*n,[])
    for order in range(min(5,n)):
        errors=[sum((-1)**j*math.comb(order,j)*x[i-j] for j in range(order+1)) for i in range(order,n)]
        folded=[2*r if r>=0 else -2*r-1 for r in errors]
        assert all(abs(r)<=524288 for r in errors)
        for k in range(15):
            cost=18+16*order+sum((r>>k)+1+k for r in folded)
            if cost<best[3]:best=(2,order,k,cost,folded)
    return best

def frame(rows,rate,number):
    ch=len(rows[0]); n=len(rows);assert number<128 and 1<=n<=4096
    prefix=bytes([255,248,112+{48000:10,44100:9}[rate],(ch-1)*16+8,number])+struct.pack(">H",n-1)
    prefix+=bytes([crc(prefix,8)]); bits=[];choices=[]
    def put(v,w):
        assert 0<=v<1<<w
        bits.extend((v>>i)&1 for i in range(w-1,-1,-1))
    for c in range(ch):
        x=[r[c] for r in rows];mode,order,k,cost,folded=rice_plan(x);begin=len(bits);choices.append([mode,order,k,cost])
        if mode==0:put(0,8);put(x[0]&65535,16)
        elif mode==1:
            put(2,8)
            for v in x:put(v&65535,16)
        else:
            put((8+order)*2,8)
            for v in x[:order]:put(v&65535,16)
            put(0,2);put(0,4);put(k,4)
            for r in folded:bits.extend([0]*(r>>k));put(1,1);put(r&((1<<k)-1),k)
        assert len(bits)-begin==cost
    bits.extend([0]*((-len(bits))%8));body=bytes(sum(bits[i+j]<<(7-j) for j in range(8)) for i in range(0,len(bits),8));raw=prefix+body
    return raw+struct.pack(">H",crc(raw,16)),choices

def fixture(name,rows,rate):
    ch=len(rows[0]);pcm=b"".join(struct.pack("<h",v) for row in rows for v in row);q31=b"".join(struct.pack("<i",v*65536) for row in rows for v in row)
    frames=[];choices=[]
    for start in range(0,len(rows),4096):
        data,plan=frame(rows[start:start+4096],rate,start//4096);frames.append(data);choices.append(plan)
    lengths=[len(f) for f in frames];info=struct.pack(">HH",4096,4096)+min(lengths).to_bytes(3,"big")+max(lengths).to_bytes(3,"big")+((rate<<44)|((ch-1)<<41)|(15<<36)|len(rows)).to_bytes(8,"big")+hashlib.md5(pcm).digest()
    wire=b"fLaC\x80\x00\x00\x22"+info+b"".join(frames)
    return dict(name=name,rows=len(rows),channels=ch,rate=rate,wire=wire.hex(),sha256=hashlib.sha256(wire).hexdigest(),q31_sha256=hashlib.sha256(q31).hexdigest(),choices=choices,frame_sizes=lengths)

fixtures=[fixture("ramp",[(i*17-101,) for i in range(32)],48000),fixture("stereo",[(i*i-100,32767 if i%2 else -32768) for i in range(29)],44100),fixture("fallback",[(32767 if i%2 else -32768,) for i in range(31)],48000),fixture("multi",[(i-2048,) for i in range(4099)],48000),fixture("constant",[(7,) for i in range(3)],48000)]
assert fixtures[0]["choices"][0][0][0]==2 and fixtures[1]["choices"][0][0][0]==2 and fixtures[1]["choices"][0][1][0]==1 and fixtures[2]["choices"][0][0][0]==1 and fixtures[4]["choices"][0][0][0]==0
print(json.dumps(dict(scope="independent synthetic fixed predictor/Rice4 parameter selection and exact MSB wire, no music or runtime codec",fixtures=fixtures),sort_keys=True))
