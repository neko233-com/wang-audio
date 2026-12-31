import struct,uuid,json,hashlib
assert __debug__
GUID=uuid.UUID('00000001-0000-0010-8000-00aa00389b71').bytes_le
def chunk(name,payload):
    return name+struct.pack('<I',len(payload))+payload+b'\0'*(len(payload)%2)
def riff(parts):
    body=b'WAVE'+b''.join(parts);return b'RIFF'+struct.pack('<I',len(body))+body
def vector(name,ch,rate,bits,valid,mask,frames,first,count,ancillary=False,fact=False):
    pad=bits-valid;width=bits//8
    assert all(len(f)==ch for f in frames)
    vals=[i for f in frames for i in f]
    assert all(-(1<<(valid-1))<=i<(1<<(valid-1)) for i in vals)
    raw=b''.join(((i*(1<<pad)+128).to_bytes(1,'little') if bits==8 else (i*(1<<pad)).to_bytes(width,'little',signed=True)) for i in vals)
    fmt=struct.pack('<HHIIHHHHI',65534,ch,rate,rate*ch*width,ch*width,bits,22,valid,mask)+GUID
    assert len(fmt)==40
    parts=([chunk(b'JUNK',b'odd')] if ancillary else [])+[chunk(b'fmt ',fmt)]
    if fact:parts.append(chunk(b'fact',struct.pack('<I',len(frames))))
    offset=12+sum(map(len,parts))+8;parts.append(chunk(b'data',raw));wire=riff(parts)
    q=lambda rows:b''.join(struct.pack('<i',i*(1<<(32-valid))) for f in rows for i in f).hex()
    return dict(name=name,channels=ch,rate=rate,bits=bits,valid=valid,mask=mask,speakers=[1<<i for i in range(18) if mask&(1<<i)],frames=len(frames),offset=offset,wire=wire.hex(),q31=q(frames),first=first,count=count,window=q(frames[first:first+count]))
rows=[
vector('Unsigned8OddChunks',1,8000,8,8,4,[[-128],[-1],[127]],1,1,True),
vector('Unsigned8FourValidBits',1,48000,8,4,4,[[-8],[0],[7]],2,1),
vector('Stereo16',2,44100,16,16,3,[[-32768,-1],[0,32767]],1,1,False,True),
vector('Surround20In24',6,48000,24,20,0x60f,[[-524288,-1,0,1,12345,524287],[2,3,4,5,6,7]],1,1),
vector('Surround24In32',6,96000,32,24,0x3f,[[-8388608,-1,0,1,123456,8388607],[9,8,7,6,5,4]],0,1),
vector('Wide7Point1Full32',8,192000,32,32,0x63f,[[-2147483648,-1,0,1,7,123456,2147483646,2147483647]],0,1),
vector('Empty',2,48000,16,16,3,[],0,0),
]
# Independent negative vectors: exact structural changes to known bytes.
b=bytes.fromhex(rows[3]['wire']);fmt=b[20:60];data=b[68:]
assert len(fmt)==40 and len(data)==36 and rows[3]['offset']==68
bad={}
def mut(name,offset,word):
    v=bytearray(b);v[offset:offset+len(word)]=word;bad[name]=bytes(v).hex()
for name,offset,width,value in [('RiffExtent',4,4,len(b)-9),('Tag',20,2,1),('Channels',22,2,9),('Rate',24,4,7999),('ByteRate',28,4,1),('Align',32,2,17),('Bits',34,2,20),('Cb',36,2,21),('ValidZero',38,2,0),('ValidHigh',38,2,25),('MaskZero',40,4,0),('MaskFew',40,4,3),('ReservedMask',40,4,0x40000|0x60f),('GuidFloat',44,4,3),('GuidTail',59,1,0),('DataExtent',64,4,35)]:mut(name,offset,value.to_bytes(width,'little'))
bad['DuplicateFmt']=riff([chunk(b'fmt ',fmt),chunk(b'fmt ',fmt),chunk(b'data',data)]).hex()
bad['DuplicateData']=riff([chunk(b'fmt ',fmt),chunk(b'data',data),chunk(b'data',data)]).hex()
bad['DataBeforeFmt']=riff([chunk(b'data',data),chunk(b'fmt ',fmt)]).hex()
bad['MissingData']=riff([chunk(b'fmt ',fmt)]).hex()
bad['WrongFact']=riff([chunk(b'fmt ',fmt),chunk(b'fact',struct.pack('<I',3)),chunk(b'data',data)]).hex()
bad['DuplicateFact']=riff([chunk(b'fmt ',fmt),chunk(b'fact',struct.pack('<I',2)),chunk(b'fact',struct.pack('<I',2)),chunk(b'data',data)]).hex()
odd=bytearray.fromhex(rows[0]['wire']);odd[23]=1;bad['OddAncillaryPad']=bytes(odd).hex()
odd=bytearray.fromhex(rows[0]['wire']);odd[-1]=1;bad['OddDataPad']=bytes(odd).hex()
report={'vectors':rows,'invalid':bad,'scope':'Original nonmusical integer endpoints, independent Python struct/UUID little-endian extensible PCM construction and Q31 exact valid-bit scaling; no actual audio/music/device'}
print(json.dumps(report,sort_keys=True,indent=2))
