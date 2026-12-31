# Independent original nonmusical signed integer CAF samples and Q31 endpoints.
import json,struct,hashlib
assert __debug__
def chunk(name,payload):return struct.pack('>4sq',name,len(payload))+payload
def caf(parts):return struct.pack('>4sHH',b'caff',1,0)+b''.join(parts)
def desc(rate,ch,bits,little):
    return struct.pack('>d4sIIIII',rate,b'lpcm',2 if little else 0,ch*(bits//8),1,ch,bits)
def make(name,rate,ch,bits,little,frames,first,count,edit=0,free=False):
    assert all(len(f)==ch for f in frames);width=bits//8
    vals=[v for f in frames for v in f]
    payload=b''.join(v.to_bytes(width,'little' if little else 'big',signed=True) for v in vals)
    parts=[chunk(b'desc',desc(rate,ch,bits,little))]
    if free:parts.append(chunk(b'free',b'odd'))
    offset=8+sum(map(len,parts))+16
    parts.append(chunk(b'data',struct.pack('>I',edit)+payload))
    if free:parts.append(chunk(b'free',b'x'))
    wire=caf(parts)
    def q(rows):return b''.join(struct.pack('<i',v*(1<<(32-bits))) for f in rows for v in f).hex()
    return dict(name=name,rate=rate,channels=ch,bits=bits,little=little,frames=len(frames),first=first,count=count,edit=edit,offset=offset,wire=wire.hex(),q31=q(frames),window=q(frames[first:first+count]))
rows=[
make('Signed8OddUnpadded',8000,1,8,False,[[-128],[-1],[127]],1,1,17,True),
make('Big16Stereo',44100,2,16,False,[[-32768,-1],[0,32767]],1,1,4294967295),
make('Little16Mono',48000,1,16,True,[[-32768],[-2],[32767]],1,1),
make('Big24Mono',96000,1,24,False,[[-8388608],[-1],[0],[8388607]],2,1),
make('Little24Stereo',48000,2,24,True,[[-8388608,-1],[1,8388607]],1,1),
make('Big32Stereo',192000,2,32,False,[[-2147483648,-1],[1,2147483647]],1,1),
make('Little32Mono',8000,1,32,True,[[-2147483648],[0],[2147483647]],2,1,1,True),
make('Empty',48000,2,16,True,[],0,0),
]
b=bytes.fromhex(rows[1]['wire']);base_desc=b[20:52];base_data=b[64:];assert len(base_desc)==32 and rows[1]['offset']==68 and len(base_data)==12
bad={}
def mut(name,offset,word):
    v=bytearray(b);v[offset:offset+len(word)]=word;bad[name]=bytes(v).hex()
for name,offset,width,value in [
('Signature',0,4,0),('Version',4,2,2),('HeaderFlags',6,2,1),('DescId',8,4,0),('DescHigh',12,4,1),('DescSize',16,4,31),
('Format',28,4,0x61616320),('FloatFlag',32,4,1),('FloatLeFlag',32,4,3),('ReservedFlag',32,4,4),
('PacketBytes',36,4,5),('PacketFrames',40,4,2),('ChannelsZero',44,4,0),('ChannelsMany',44,4,3),('Bits',48,4,20),
('DataHigh',56,4,1),('UnknownDataSize',56,8,(1<<64)-1),('DataShort',60,4,3),('DataRemainder',60,4,11),('DataOver',60,4,13)]:
    mut(name,offset,value.to_bytes(width,'big'))
for name,rate in [('RateTooLow',7999),('RateTooHigh',192001),('RateNegative',-44100),('RateFraction',44100.5),('RateInfinity',float('inf')),('RateNan',float('nan'))]:mut(name,20,struct.pack('>d',rate))
bad['DuplicateDescription']=caf([chunk(b'desc',base_desc),chunk(b'desc',base_desc),chunk(b'data',base_data)]).hex()
bad['DataBeforeDescription']=caf([chunk(b'data',base_data),chunk(b'desc',base_desc)]).hex()
bad['DuplicateData']=caf([chunk(b'desc',base_desc),chunk(b'data',base_data),chunk(b'data',base_data)]).hex()
bad['MissingData']=caf([chunk(b'desc',base_desc),chunk(b'free',b'x'*20)]).hex()
bad['PacketTable']=caf([chunk(b'desc',base_desc),chunk(b'data',base_data),chunk(b'pakt',struct.pack('>qqii',0,2,0,0))]).hex()
bad['TruncatedChunk']=b[:-1].hex()
bad['Unpacked24']=caf([chunk(b'desc',struct.pack('>d4sIIIII',48000,b'lpcm',2,4,1,1,24)),chunk(b'data',struct.pack('>I',0)+b'\0'*4)]).hex()
r=dict(scope='Finalized CAF1 packed signed BE/LE integer PCM; independent struct binary64 rate, signed64 chunk lengths and exact synthetic Q31 windows; no actual music/device',vectors=rows,invalid=bad)
print(json.dumps(r,sort_keys=True,indent=2))
