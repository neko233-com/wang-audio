#!/usr/bin/env python3
"""Developer-only actual libopus context for original periodic diagnostic pulses.
No user recording/music, no product runtime dependency or bitexact comparison.
Only exact contiguous prefix of admitted mono code0 packets retained.
"""
import hashlib,json,pathlib,struct,subprocess,sys,traceback
from SilkMonoVoicedPacketReference import decode
W=pathlib.Path('/Library/Frameworks/Python.framework/Versions/3.14/lib/python3.14/site-packages/imageio_ffmpeg/binaries/ffmpeg-macos-aarch64-v9.0')
H=lambda b:hashlib.sha256(b).hexdigest()
assert H(W.read_bytes())=='591260c945d0eef150e3bf82b0ef988bd36a9cecc18ff05d6679617159f0a95e'
def run(args,data):
 p=subprocess.run([str(W),'-nostdin','-hide_banner','-loglevel','error',*args],input=data,capture_output=True,timeout=10)
 assert p.returncode==0,p.stderr;return p.stdout
def packets(raw):
 at=0;rows=[];pending=b''
 while at<len(raw):
  assert raw[at:at+4]==b'OggS' and at+27<=len(raw);n=raw[at+26];seg=raw[at+27:at+27+n];assert len(seg)==n;pos=at+27+n
  for count in seg:
   assert pos+count<=len(raw);pending+=raw[pos:pos+count];pos+=count
   if count<255:rows.append(pending);pending=b''
  at=pos
 assert at==len(raw) and not pending and rows[0].startswith(b'OpusHead') and rows[1].startswith(b'OpusTags')
 return rows[2:]
def impulse(i,kind):
 # Periodic measurement excitation, not a melody or score. Leading zeros
 # and amplitude changes exercise onset; values are exact integer scalar.
 if kind==0:
  phase=i%80
  return (10000-1000*phase if phase<8 else (-2000 if phase<28 else 0))
 if kind==1:
  phase=i%64
  return (9000-562*phase if phase<16 else (-4500+281*(phase-16) if phase<32 else 0))
 # Repeated bipolar triangle is an artificial periodic waveform.
 phase=i%72
 return 450*(phase-18) if phase<36 else 450*(54-phase)
for bitrate in (6000,9000):
 for kind in (0,1,2):
  samples=[impulse(i,kind) if i>=160 else 0 for i in range(1600)]
  pcm=struct.pack('<1600h',*samples)
  args=['-f','s16le','-ar','8000','-ac','1','-i','pipe:0','-c:a','libopus','-application','voip','-b:a',str(bitrate),'-vbr','on','-frame_duration','20','-cutoff','4000','-f','opus','pipe:1']
  raw=run(args,pcm);ps=packets(raw)
  actual=run(['-f','ogg','-i','pipe:0','-f','s16le','-ac','1','-ar','8000','pipe:1'],raw)
  assert len(actual)==len(pcm)
  rows=[];state=None;error=''
  for b in ps[:8]:
   try:
    row,next_state,_=decode(b,state);assert row['rate']==8000 and row['ms']==20
    state=next_state;rows.append(row)
   except (AssertionError,ValueError,IndexError) as exc:
    error=traceback.extract_tb(exc.__traceback__)[-1].line;break
   if sum(x['signal']==2 for x in rows)>=2:break
  if sum(x['signal']==2 for x in rows)<2:
   print(json.dumps({'kind':kind,'bitrate':bitrate,'toc':[b[0] if b else -1 for b in ps],'lengths':[len(b) for b in ps],'contiguous_prefix':len(rows),'voiced_in_prefix':sum(x['signal']==2 for x in rows),'reason':error},sort_keys=True),file=sys.stderr);continue
  print(json.dumps({'kind':kind,'bitrate':bitrate,'input_sha256':H(pcm),'ogg_sha256':H(raw),'ffmpeg_decoded_sha256':H(actual),'ffmpeg_decoded_frames':len(actual)//2,'packet_count':len(ps),'contiguous_admitted_prefix':rows,'qualification':'actual libopus accepts original periodic diagnostic input; independent Q24 reference output is not bitexact comparison'},sort_keys=True));sys.exit(0)
raise AssertionError('no genuine contiguous NB20 code0 prefix with two voiced packets admitted')
