# Original nonmusical integer vectors; independent canonical WAV extensible writer.
from pathlib import Path
import hashlib,json,struct,uuid,sys
assert __debug__
prior=Path(sys.argv[1])
assert hashlib.sha256(prior.read_bytes()).hexdigest()=='b67d610d4380a5e55c963a2ec692d3d0bb40e0cc494e0ff86db57615184dc6c9'
vectors=[]
for row in json.loads(prior.read_text())['vectors']:
    ch,rate,bits,valid,mask,frames=[row[k] for k in ('channels','rate','bits','valid','mask','frames')]
    q31=bytes.fromhex(row['q31']);width=bits//8;assert len(q31)==frames*ch*4
    # Take the most significant bytes of *already exact* signed Q31 words;
    # XOR the sign bit only for unsigned 8-bit PCM. Independent of signed
    # division/truncation in production.
    samples=[]
    for i in range(0,len(q31),4):
        word=q31[i:i+4];v=int.from_bytes(word,'little',signed=True);assert v%(1<<(32-valid))==0
        samples.append(bytes([word[3]^128]) if width==1 else word[-width:])
    payload=b''.join(samples)
    fmt=struct.pack('<HHIIHHHHI',0xfffe,ch,rate,rate*ch*width,ch*width,bits,22,valid,mask)+uuid.UUID('00000001-0000-0010-8000-00aa00389b71').bytes_le
    assert len(fmt)==40
    body=b'WAVEfmt '+struct.pack('<I',40)+fmt+b'data'+struct.pack('<I',len(payload))+payload+b'\0'*(len(payload)%2)
    wire=b'RIFF'+struct.pack('<I',len(body))+body
    assert len(wire)==68+len(payload)+len(payload)%2
    if row['offset']==68:assert wire.hex()==row['wire']
    vectors.append(dict(name=row['name'],channels=ch,rate=rate,bits=bits,valid=valid,mask=mask,frames=frames,speakers=row['speakers'],q31=row['q31'],wire=wire.hex()))
r=dict(scope='Independent canonical 68-byte RIFF extensible integer PCM wire from exact prior own synthetic Q31 vectors; no codec/device/audio quality claim',prior_sha256=hashlib.sha256(prior.read_bytes()).hexdigest(),vectors=vectors)
print(json.dumps(r,sort_keys=True,indent=2))
