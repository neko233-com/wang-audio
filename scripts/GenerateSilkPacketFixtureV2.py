#!/usr/bin/env python3
"""Maintainer-only actual libopus acceptance context for original synthetic data.
No runtime dependency, no user recording, no music, no bitexact comparison."""
import hashlib,json,pathlib,struct,subprocess,sys,traceback
from SilkMonoPacketReference import decode
W=pathlib.Path('/Library/Frameworks/Python.framework/Versions/3.14/lib/python3.14/site-packages/imageio_ffmpeg/binaries/ffmpeg-macos-aarch64-v9.0')
H=lambda b:hashlib.sha256(b).hexdigest()
assert H(W.read_bytes())=='591260c945d0eef150e3bf82b0ef988bd36a9cecc18ff05d6679617159f0a95e'
def run(args,data):
 p=subprocess.run([str(W),'-nostdin','-hide_banner','-loglevel','error',*args],input=data,capture_output=True,timeout=10)
 assert p.returncode==0,p.stderr;return p.stdout
def ogg_packets(raw):
 at=0;packets=[];pending=b''
 while at<len(raw):
  assert raw[at:at+4]==b'OggS' and at+27<=len(raw);n=raw[at+26];seg=raw[at+27:at+27+n];assert len(seg)==n;pos=at+27+n
  for count in seg:
   assert pos+count<=len(raw);pending+=raw[pos:pos+count];pos+=count
   if count<255:packets.append(pending);pending=b''
  at=pos
 assert at==len(raw) and not pending and packets[0].startswith(b'OpusHead') and packets[1].startswith(b'OpusTags')
 return packets[2:]
# Deterministic bounded synthetic scalar noise, never microphone/audio file.
rng=17;x=[]
for _ in range(800):
 rng=(rng*1664525+1013904223)&0xffffffff
 x.append(((rng>>16)-32768)//16)
for mode,kind,pcm in [(mode,kind,pcm) for mode in ('off','on') for kind,pcm in [('zeros',bytes(1600)),('noise',struct.pack('<800h',*x))]]:
 encode=['-f','s16le','-ar','8000','-ac','1','-i','pipe:0','-c:a','libopus','-application','voip','-b:a','6000','-vbr',mode,'-frame_duration','20','-cutoff','4000','-f','opus','pipe:1']
 raw=run(encode,pcm);packets=ogg_packets(raw)
 audio=run(['-f','ogg','-i','pipe:0','-f','s16le','-ac','1','-ar','8000','pipe:1'],raw)
 assert len(audio)==len(pcm)
 state=None;rows=[]
 try:
  for b in packets[:2]:
   row,state,_=decode(b,state);assert row['rate']==8000 and row['ms']==20;rows.append(row)
 except (AssertionError,ValueError,IndexError) as exc:
  print(json.dumps({'mode':mode,'kind':kind,'toc':[b[0] if b else -1 for b in packets],'lengths':[len(b) for b in packets],'selected_before_failure':len(rows),'reason':str(exc),'location':traceback.extract_tb(exc.__traceback__)[-1].line},sort_keys=True),file=sys.stderr);continue
 assert len(rows)==2
 print(json.dumps({'mode':mode,'kind':kind,'input_sha256':H(pcm),'ogg_sha256':H(raw),'ffmpeg_decoded_sha256':H(audio),'ffmpeg_decoded_frames':len(audio)//2,'packet_count':len(packets),'selected_first_two':rows,'qualification':'actual libopus encoder/decoder accepted original synthetic stream; independent Q24 output is not bitexact comparison'},sort_keys=True));break
else:raise AssertionError('no admitted actual synthetic SILK-only inactive/unvoiced first two packets')
