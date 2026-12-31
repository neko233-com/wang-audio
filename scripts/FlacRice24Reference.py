#!/usr/bin/env python3
# Independent original nonmusical integer diagnostic, no product codec/runtime dependency.
import hashlib,json,math,struct,pathlib,subprocess,sys,os
assert __debug__
def sha(b):return hashlib.sha256(b).hexdigest()
def crc(data,width):
    v=0;poly={8:7,16:0x8005}[width];mask=(1<<width)-1
    for byte in data:
        v^=byte<<(width-8)
        for _ in range(8):v=((v<<1)^poly if v&(1<<(width-1)) else v<<1)&mask
    return v

def select(x):
    n=len(x);assert 1<=n<=4096 and all(-8388608<=v<=8388607 for v in x)
    if all(v==x[0] for v in x):return (0,0,0,0,32,[])
    best=(1,0,0,0,8+24*n,[])
    # Independent exhaustive search of both methods including redundant Rice5 low k.
    # Strict smaller ties; sorted order then k then method, giving Rice4 first.
    for order in range(min(5,n)):
        err=[sum((-1)**j*math.comb(order,j)*x[i-j] for j in range(order+1)) for i in range(order,n)]
        assert all(abs(r)<=134217728 for r in err)
        folded=[2*r if r>=0 else -2*r-1 for r in err]
        for k in range(31):
            for method,pbits in [(0,4),(1,5)]:
                if k>=((1<<pbits)-1):continue
                cost=14+pbits+24*order+sum((r>>k)+1+k for r in folded)
                if cost<best[4]:best=(2,order,k,method,cost,folded)
    return best

def frame(rows,rate,num):
    ch=len(rows[0]);n=len(rows);assert 0<=num<128 and ch in (1,2)
    prefix=bytes([255,248,112+{48000:10,44100:9,96000:11,192000:3}[rate],(ch-1)*16+12,num])+struct.pack('>H',n-1)
    prefix+=bytes([crc(prefix,8)]);bits=[];choices=[]
    def put(v,w):
        assert 0<=v<(1<<w)
        bits.extend((v>>i)&1 for i in range(w-1,-1,-1))
    for c in range(ch):
        x=[row[c] for row in rows];mode,order,k,method,cost,folded=select(x);begin=len(bits)
        choices.append([mode,order,k,method,cost]);put(0 if mode==0 else 2 if mode==1 else (8+order)*2,8)
        if mode==0:put(x[0]&0xffffff,24)
        elif mode==1:
            for v in x:put(v&0xffffff,24)
        else:
            for v in x[:order]:put(v&0xffffff,24)
            put(method,2);put(0,4);put(k,4+method)
            for r in folded:
                bits.extend([0]*(r>>k));put(1,1);put(r&((1<<k)-1),k)
        assert len(bits)-begin==cost
    bits.extend([0]*((-len(bits))%8));raw=prefix+bytes(sum(bits[i+j]<<(7-j) for j in range(8)) for i in range(0,len(bits),8));return raw+struct.pack('>H',crc(raw,16)),choices

def fixture(name,rows,rate,out,ff):
    ch=len(rows[0]);pcm=b''.join(v.to_bytes(3,'little',signed=True) for row in rows for v in row);q31=b''.join(struct.pack('<i',v*256) for row in rows for v in row)
    frames=[];plans=[]
    for start in range(0,len(rows),4096):
        v,plan=frame(rows[start:start+4096],rate,start//4096);frames.append(v);plans.append(plan)
    lengths=list(map(len,frames));info=struct.pack('>HH',4096,4096)+min(lengths).to_bytes(3,'big')+max(lengths).to_bytes(3,'big')+((rate<<44)|((ch-1)<<41)|(23<<36)|len(rows)).to_bytes(8,'big')+hashlib.md5(pcm).digest()
    wire=b'fLaC\x80\x00\x00\x22'+info+b''.join(frames)
    path=out/(name+'.flac');path.write_bytes(wire)
    # Developer-only pinned real decoder; exact original synthetic PCM24 bytes.
    x=subprocess.run([str(ff),'-nostdin','-hide_banner','-loglevel','error','-threads','1','-i',str(path),'-map','0:a:0','-f','s24le','-acodec','pcm_s24le','-'],capture_output=True,timeout=10)
    (out/(name+'.pcm')).write_bytes(x.stdout);(out/(name+'.err')).write_bytes(x.stderr);assert x.returncode==0 and x.stdout==pcm and not x.stderr
    return dict(name=name,rows=len(rows),channels=ch,rate=rate,wire=wire.hex(),wire_sha256=sha(wire),pcm_sha256=sha(pcm),pcm_bytes=len(pcm),q31_sha256=sha(q31),choices=plans,frame_sizes=lengths)

def main():
    out=pathlib.Path(sys.argv[1]);out.mkdir();ff=pathlib.Path('/usr/bin/ffmpeg');assert sha(ff.read_bytes())=='51ed6e2755d9e0a99607670e0783784be02bde417c933e7fc41ec5693b450983' and os.getloadavg()[0]<5
    v=subprocess.run([str(ff),'-version'],capture_output=True,timeout=10);assert v.returncode==0;(out/'ffmpeg-version.out').write_bytes(v.stdout);(out/'ffmpeg-version.err').write_bytes(v.stderr)
    fixtures=[fixture('ramp',[(i*17-101,) for i in range(32)],96000,out,ff),fixture('rice5',[(5000000+(i%2)*262144,) for i in range(64)],192000,out,ff),fixture('stereo',[(5000000+(i%2)*262144,8388607 if i%2 else -8388608) for i in range(29)],44100,out,ff),fixture('fallback',[(8388607 if i%2 else -8388608,) for i in range(31)],48000,out,ff),fixture('multi',[(i-2048,) for i in range(4099)],48000,out,ff),fixture('constant',[(-8388608,) for i in range(3)],48000,out,ff)]
    assert fixtures[0]['choices'][0][0][0]==2 and fixtures[0]['choices'][0][0][3]==0 and fixtures[1]['choices'][0][0][0]==2 and fixtures[1]['choices'][0][0][3]==1
    assert fixtures[2]['choices'][0][0][0]==2 and fixtures[2]['choices'][0][0][3]==1 and fixtures[2]['choices'][0][1][0]==1 and fixtures[3]['choices'][0][0][0]==1 and fixtures[5]['choices'][0][0][0]==0
    raw={p.name:dict(bytes=p.stat().st_size,sha256=sha(p.read_bytes())) for p in sorted(out.iterdir())}
    result=dict(scope='independent original nonmusical PCM24 bitlist and exact developer-only FFmpeg decoded bytes, no runtime dependency or general quality claim',reference_sha256=sha(pathlib.Path(__file__).read_bytes()),ffmpeg_sha256=sha(ff.read_bytes()),fixtures=fixtures,raw=raw)
    (out/'Reference.json').write_text(json.dumps(result,sort_keys=True,indent=2)+'\n');print('REFERENCE',sha((out/'Reference.json').read_bytes()),[(x['name'],x['choices'],x['pcm_bytes']) for x in fixtures])
if __name__=='__main__':main()
