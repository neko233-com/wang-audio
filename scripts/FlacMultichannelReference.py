#!/usr/bin/env python3
"""Original tiny nonmusical FLAC 3/6/8-channel frame wire and PCM oracle.
RFC 9639, independent bit-list/predictor arithmetic; pinned external tool
only for developer verification of original synthetic PCM bytes.
"""
import hashlib,json,math,os,pathlib,struct,subprocess,sys
sha=lambda b:hashlib.sha256(b).hexdigest()
class Bits:
    def __init__(self):self.a=[]
    def put(self,x,w):
        assert 0<=w<=31 and 0<=x<1<<w
        self.a.extend((x>>i)&1 for i in reversed(range(w)))
    def signed(self,x,w):
        assert -(1<<(w-1))<=x<(1<<(w-1));self.put(x%(1<<w),w)
    def unary(self,q):
        assert 0<=q<=100000;self.a.extend([0]*q);self.a.append(1)
    def bytes(self):
        a=self.a+[0]*(-len(self.a)%8)
        return bytes(sum(x<<(7-i) for i,x in enumerate(a[k:k+8])) for k in range(0,len(a),8))
def crc(data,w,poly):
    value=0;limit=(1<<w)-1
    for octet in data:
        value^=octet<<(w-8)
        for _ in range(8):value=((value<<1)^poly if value&(1<<(w-1)) else value<<1)&limit
    return value

def prediction(words,i,order):
    return sum((-1)**(j+1)*math.comb(order,j)*words[i-j] for j in range(1,order+1))
def rice(p,residual,k,method):
    assert method in (0,1) and 0<=k<(15 if method==0 else 31)
    p.put(method,2);p.put(0,4);p.put(k,4+method)
    for v in residual:
        folded=2*v if v>=0 else -1-2*v;q,r=divmod(folded,1<<k);p.unary(q);p.put(r,k)

def channel(ch,bits,n,block):
    # Distinct synthetic channels, sign endpoints, mixed true compressed
    # subframes and independently specified coded integers. No musical signal.
    limit=1<<(bits-1)
    if ch==0:return [-limit+block]*n,('constant',0,0,0,0)
    if ch==1:return [limit-1 if i==0 else (-limit if i==n-1 else (i*317-1000+block)) for i in range(n)],('verbatim',0,0,0,0)
    if ch==2:return [(-73+block)+i*3+(i%3) for i in range(n)],('fixed',1,2,0,0)
    if ch==3:
        unit=250000 if bits==24 else 257
        return [(-1 if i%2 else 1)*unit+i*13 for i in range(n)],('fixed',2,18 if bits==24 else 10,1,0)
    if ch==4:return [(i*17-70+block)*4 for i in range(n)],('verbatim',0,0,0,2)
    if ch==5:
        vals=[-17-block]
        for _ in range(n-1):vals.append(vals[-1]//2)
        return vals,('lpc',1,0,0,0)
    if ch==6:return [i%5-3+block for i in range(n)],('fixed',0,2,0,0)
    if ch==7:return [i**3-5*i+19+block for i in range(n)],('fixed',4,0,0,0)
    raise AssertionError(ch)

def sub(p,words,bits,mode):
    kind,order,k,method,wasted=mode
    vals=[v//(1<<wasted) for v in words];assert all(v*(1<<wasted)==w for v,w in zip(vals,words));width=bits-wasted
    t={'constant':0,'verbatim':1,'fixed':8+order,'lpc':31+order}[kind]
    p.put(t*2+bool(wasted),8)
    if wasted:p.unary(wasted-1)
    if kind=='constant':assert len(set(vals))==1;p.signed(vals[0],width)
    elif kind=='verbatim':
        for v in vals:p.signed(v,width)
    else:
        for v in vals[:order]:p.signed(v,width)
        if kind=='lpc':
            # One signed 2-bit coefficient +1, right shift1; floor for negatives.
            assert order==1;p.put(1,4);p.signed(1,5);p.signed(1,2)
            residual=[vals[i]-vals[i-1]//2 for i in range(1,len(vals))]
        else:residual=[vals[i]-prediction(vals,i,order) for i in range(order,len(vals))]
        rice(p,residual,k,method)

def frame(ch,bits,n,number,variable=False,assignment=None,corrupt_last=False):
    q=Bits();channels=[];modes=[]
    for c in range(ch):
        vals,mode=channel(c,bits,n,number);channels.append(vals);modes.append(mode[0]+('Rice'+str(4+mode[3]) if mode[0] in ('fixed','lpc') else '')+('Wasted' if mode[4] else ''))
        if corrupt_last and c==ch-1:q.put(4,8) # reserved subframe type2, valid frame CRC
        else:sub(q,vals,bits,mode)
    a=ch-1 if assignment is None else assignment
    header=bytes((255,249 if variable else 248,0x6a,a*16+(8 if bits==16 else 12)))+chr(number).encode('utf-8')+bytes((n-1,));head=header+bytes((crc(header,8,7),));body=head+q.bytes();wire=body+crc(body,16,0x8005).to_bytes(2,'big')
    rows=[tuple(v) for v in zip(*channels)];return wire,rows,modes

def fixture(name,ch,bits,sizes,unknown=False,variable=False,bad=None):
    wires=[];rows=[];modes=[]
    for i,n in enumerate(sizes):
        number=len(rows) if variable else i
        f,r,m=frame(ch,bits,n,number,variable,assignment=8 if bad=='assignment' and i==len(sizes)-1 else None,corrupt_last=bad=='subframe' and i==len(sizes)-1);wires.append(f);rows.extend(r);modes.append(m)
    pcm=b''.join(v.to_bytes(bits//8,'little',signed=True) for row in rows for v in row);q31=b''.join((v<<(32-bits)).to_bytes(4,'little',signed=True) for row in rows for v in row)
    lens=[len(f) for f in wires];lo=min(sizes) if variable else max(sizes);hi=max(sizes);assert lo>=16
    info=struct.pack('>HH',lo,hi)+min(lens).to_bytes(3,'big')+max(lens).to_bytes(3,'big')+((48000<<44)|((ch-1)<<41)|((bits-1)<<36)|len(rows)).to_bytes(8,'big')+(bytes(16) if unknown else hashlib.md5(pcm).digest())
    wire=b'fLaC\x80\0\0\x22'+info+b''.join(wires);return dict(name=name,channels=ch,bits=bits,frames=len(rows),knownMd5=not unknown,blocks=sizes,modes=modes,frameBytes=lens,wireHex=wire.hex(),pcmHex=pcm.hex(),q31Hex=q31.hex())

def vectors():
    return [fixture('Three16',3,16,[16,5]),fixture('Six24',6,24,[32,16],variable=True),fixture('Eight16',8,16,[16,5],unknown=True),fixture('Eight24',8,24,[16,5])]
def invalid():
    return [fixture('LateAssignment',6,24,[16,5],bad='assignment'),fixture('LateSubframe',8,16,[16,5],bad='subframe')]

def main():
    assert os.getloadavg()[0]<5
    out=pathlib.Path(sys.argv[1]);out.mkdir();ff=pathlib.Path(sys.argv[2]);assert sha(ff.read_bytes())=='591260c945d0eef150e3bf82b0ef988bd36a9cecc18ff05d6679617159f0a95e'
    v=vectors();obs=[]
    for x in v:
        wire=bytes.fromhex(x['wireHex']);p=out/(x['name']+'.flac');p.write_bytes(wire);fmt='s'+str(x['bits'])+'le'
        q=subprocess.run([str(ff),'-v','error','-threads','1','-i',str(p),'-map','0:a:0','-c:a','pcm_'+fmt,'-f',fmt,'-'],capture_output=True,timeout=8)
        (out/(x['name']+'.pcm')).write_bytes(q.stdout);(out/(x['name']+'.err')).write_bytes(q.stderr)
        assert q.returncode==0 and q.stdout==bytes.fromhex(x['pcmHex']),(x['name'],q.returncode,q.stderr.decode(),len(q.stdout))
        obs.append(dict(name=x['name'],inputSha256=sha(wire),pcmSha256=sha(q.stdout),pcmBytes=len(q.stdout),exit=q.returncode,stderrSha256=sha(q.stderr)))
    record=dict(vectors=v,invalid=invalid(),external=obs,ffmpegSha256=sha(ff.read_bytes()),scope='tiny original nonmusical exact stored-channel PCM, no speaker/layout/playback claim; developer-only external decoder')
    (out/'Reference.json').write_text(json.dumps(record,sort_keys=True,indent=2)+'\n');print(sha((out/'Reference.json').read_bytes()),[(x['name'],x['pcmBytes']) for x in obs])
if __name__=='__main__':main()
