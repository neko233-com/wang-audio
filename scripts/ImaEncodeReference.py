#!/usr/bin/env python3
"""Independent deterministic synthetic IMA WAVE reference, no media input."""
import struct,pathlib
STEP=[7,8,9,10,11,12,13,14,16,17,19,21,23,25,28,31,34,37,41,45,50,55,60,66,73,80,88,97,107,118,130,143,157,173,190,209,230,253,279,307,337,371,408,449,494,544,598,658,724,796,876,963,1060,1166,1282,1411,1552,1707,1878,2066,2272,2499,2749,3024,3327,3660,4026,4428,4871,5358,5894,6484,7132,7845,8630,9493,10442,11487,12635,13899,15289,16818,18500,20350,22385,24623,27086,29794,32767]
ADJ=[-1,-1,-1,-1,2,4,6,8]
def chunk(name,b):return name+struct.pack('<I',len(b))+b+(b'\0' if len(b)&1 else b'')
def update(pred,index,code):
 step=STEP[index];diff=sum(step>>shift for bit,shift in [(1,2),(2,1),(4,0)] if code&bit)+(step>>3)
 pred=max(-32768,min(32767,pred+(-diff if code&8 else diff)));index=max(0,min(88,index+ADJ[code&7]));return pred,index
def choose(pred,target,step):
 sign=8 if target<pred else 0;d=abs(target-pred);n=0
 for bit,limit in [(4,step),(2,step>>1),(1,step>>2)]:
  if d>=limit:n|=bit;d-=limit
 return sign|n
def encode(frames,ch,rate,align):
 assert all(len(f)==ch for f in frames);n=len(frames);spb=1+8*((align-4*ch)//(4*ch));data=bytearray();decoded=[]
 for start in range(0,n,spb):
  logical=frames[start:start+spb];padded=logical+[logical[-1]]*(spb-len(logical));heads=[];all_codes=[];outputs=[]
  for c in range(ch):
   pred=padded[0][c];target=padded[1][c] if len(logical)>1 else pred;desired=(abs(target-pred)*8+7)//15;index=next((j for j,x in enumerate(STEP) if x>=desired),88);heads.append(struct.pack('<hBB',pred,index,0));codes=[];out=[pred]
   for f in padded[1:]:
    code=choose(pred,f[c],STEP[index]);codes.append(code);pred,index=update(pred,index,code);out.append(pred)
   all_codes.append(bytes(codes[i]|codes[i+1]<<4 for i in range(0,len(codes),2)));outputs.append(out)
  data+=b''.join(heads)
  for g in range((spb-1)//8):
   for c in range(ch):data+=all_codes[c][g*4:g*4+4]
  decoded.extend(zip(*outputs[:ch]))
 fmt=struct.pack('<HHIIHHHH',17,ch,rate,rate*align//spb,align,4,2,spb);body=b'WAVE'+chunk(b'fmt ',fmt)+chunk(b'fact',struct.pack('<I',n))+chunk(b'data',data);wav=b'RIFF'+struct.pack('<I',len(body))+body
 q=lambda rows:b''.join(struct.pack('<i',x*65536) for row in rows for x in row)
 pcm=lambda rows:b''.join(struct.pack('<h',x) for row in rows for x in row)
 return q(frames),wav,q(decoded[:n]),pcm(decoded[:n]),pcm(decoded)
if __name__=='__main__':
 root=pathlib.Path(__file__).resolve().parent.parent;mono=[(x,) for x in [0,100,-200,32767,-32768,2,-4,10000,-12000,25,-30]];stereo=[(x,y) for (x,),y in zip(mono,[32767,-32768,1024,-2048,7,-8,0,100,-100,30000,30001])]
 for name,frames,ch,align in [('mono',mono,1,8),('stereo',stereo,2,16)]:
  raw,wav,q,pcm,padded=encode(frames,ch,8000,align)
  for ext,b in [('input.q31',raw),('wav',wav),('decoded.q31',q),('pcm',pcm),('padded.pcm',padded)]: (root/f'{name}.{ext}').write_bytes(b)
  print(name,len(wav),wav.hex(),q.hex())
