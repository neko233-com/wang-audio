#!/usr/bin/env python3
"""Original nonmusical MS ADPCM tiny wire vectors, RIFF1994 pp22–25.
Independent scalar Q8 arithmetic and struct packing, developer-only FFmpeg
observation; no source/runtime codec dependency or captured audio.
"""
import hashlib,json,pathlib,struct,subprocess,sys,os
D=pathlib.Path(__file__).resolve().parents[1]
h=lambda b:hashlib.sha256(b).hexdigest()
coeff=((256,0),(512,-256),(0,0),(192,64),(240,0),(460,-208),(392,-232))
# Numerical multipliers documented in FFmpeg's interoperability table:
# https://ffmpeg.org/doxygen/trunk/adpcm__data_8c.html
mult=(230,230,230,230,307,409,512,614,768,614,512,409,307,230,230,230)
# Exact integer truncate-toward-zero, independent from Wang division.
def trunc(n,d):return (-1 if n<0 else 1)*(abs(n)//d)
def chunk(k,p):return k+struct.pack('<I',len(p))+p+bytes(len(p)%2)
def block(states,wire):
    c=len(states);return bytes(s[0] for s in states)+struct.pack('<'+'H'*c,*(s[1] for s in states))+struct.pack('<'+'h'*(2*c),*(s[2] for s in states),*(s[3] for s in states))+bytes(wire)
def independent(states,wire):
    c=len(states); a=[list(x) for x in states];flat=[x[3] for x in a]+[x[2] for x in a]
    nibbles=[n for octet in wire for n in (octet>>4,octet&15)]
    for k,n in enumerate(nibbles):
        st=a[k%c];p,d,x,y=st;u,v=coeff[p];signed=n if n<8 else n-16
        value=max(-32768,min(32767,trunc(u*x+v*y,256)+d*signed));delta=max(16,d*mult[n]//256)
        assert delta<=2147483647;st[:]=p,delta,value,x;flat.append(value)
    return flat

def fixture(name,channels,rate,items,trim=0,ancillary=False):
    blocks=[block(states,wire) for states,wire in items];align=len(blocks[0]);assert all(len(b)==align for b in blocks)
    samples=2+(align-7*channels)*2//channels
    pcm=[x for states,wire in items for x in independent(states,wire)];assert len(pcm)==len(blocks)*samples*channels
    frames=len(blocks)*samples-trim; assert frames>(len(blocks)-1)*samples
    fmt=struct.pack('<HHIIHHHHH',2,channels,rate,rate*align//samples,align,4,32,samples,7)+b''.join(struct.pack('<hh',*x) for x in coeff)
    assert len(fmt)==50
    body=b'WAVE'+chunk(b'fmt ',fmt)+(chunk(b'JUNK',b'abc') if ancillary else b'')+chunk(b'fact',struct.pack('<I',frames))+chunk(b'data',b''.join(blocks))
    wav=b'RIFF'+struct.pack('<I',len(body))+body
    q31=b''.join(struct.pack('<i',v*65536) for v in pcm[:frames*channels]);full_pcm=b''.join(struct.pack('<h',v) for v in pcm)
    return dict(name=name,channels=channels,rate=rate,frames=frames,align=align,samplesPerBlock=samples,wavHex=wav.hex(),q31Hex=q31.hex(),fullPcm16Hex=full_pcm.hex(),trim=trim)

def vectors():
    # Fixed arithmetic witnesses: distinct predictor on every full block;
    # high/low ordering, negative fractional predictions and high residuals.
    mono=[([(i,32+i*3,-3-i,5+i)],[0x10,0xF2,0x87]) for i in range(7)]
    stereo=[([(5,4096,30000,-31000),(6,1024,-30001,31000)],[0x78,0x8F,0x32,0xE1,0x40,0x05]), ([(1,64,-23,-9),(3,31,11,-15)],[0xF0,0x16,0x8E,0x45,0x09,0x31])]
    return [fixture('MonoAllSeven',1,22050,mono,ancillary=True),fixture('StereoPredictClip',2,48000,stereo),fixture('StereoShortFact',2,48000,stereo,trim=3,ancillary=True)]

def main():
    assert os.getloadavg()[0]<5
    out=pathlib.Path(sys.argv[1]);out.mkdir();ff=pathlib.Path(sys.argv[2]);assert h(ff.read_bytes())=='591260c945d0eef150e3bf82b0ef988bd36a9cecc18ff05d6679617159f0a95e'
    vv=vectors();obs=[]
    for x in vv:
        b=bytes.fromhex(x['wavHex']);p=out/(x['name']+'.wav');p.write_bytes(b)
        proc=subprocess.run([str(ff),'-v','error','-threads','1','-i',str(p),'-map','0:a:0','-c:a','pcm_s16le','-f','s16le','-'],capture_output=True,timeout=8)
        (out/(x['name']+'.pcm')).write_bytes(proc.stdout);(out/(x['name']+'.err')).write_bytes(proc.stderr)
        expected=bytes.fromhex(x['fullPcm16Hex']);logical=x['frames']*x['channels']*2;assert proc.returncode==0
        # Decoder may expose complete stored frames, regardless of fact;
        # preserve exact observed extent and verify complete corresponding bytes.
        assert len(proc.stdout) in (logical,len(expected)) and proc.stdout==expected[:len(proc.stdout)],(x['name'],proc.stdout.hex(),expected.hex())
        obs.append(dict(name=x['name'],inputSha256=h(b),expectedFullSha256=h(expected),externalSha256=h(proc.stdout),externalBytes=len(proc.stdout),logicalBytes=logical,storedBytes=len(expected),externalExit=proc.returncode,stderrSha256=h(proc.stderr)))
    receipt=dict(vectors=vv,external=obs,ffmpegSha256=h(ff.read_bytes()),scope='three tiny original nonmusical hand-written ADPCM wires; developer decoder only, exact corresponding stored PCM, fact logical trim separate')
    (out/'Reference.json').write_text(json.dumps(receipt,indent=2,sort_keys=True)+'\n');print(h((out/'Reference.json').read_bytes()),[(x['name'],x['externalBytes'],x['logicalBytes'],x['storedBytes']) for x in obs])
if __name__=='__main__':main()
