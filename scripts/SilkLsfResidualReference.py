#!/usr/bin/env python3
"""Independent RFC6716 Table20–22 backward residual Q10 arithmetic."""
import struct,hashlib,json
WEIGHTS=[[179, 138, 140, 148, 151, 149, 153, 151, 163], [116, 67, 82, 59, 92, 72, 100, 89, 92], [175, 148, 160, 176, 178, 173, 174, 164, 177, 174, 196, 182, 198, 192, 182], [68, 62, 66, 60, 72, 117, 85, 90, 118, 136, 151, 142, 160, 142, 155]]
NB=['ABAAAAAAA', 'BAAAAAAAA', 'AAAAAAAAA', 'BBBAAAABA', 'ABAAAAAAA', 'ABAAAAAAA', 'BABBAAABA', 'ABBAABBAA', 'AABBABABB', 'AABBAABBB', 'AAAAAAAAA', 'ABABBBBBA', 'ABABBBBBA', 'ABBBBBBBA', 'BABBABBBB', 'ABBBBBABA', 'AABBABABA', 'AABBBABBB', 'ABBAABBBA', 'AAABBBABA', 'ABBAABABA', 'ABBAAABBA', 'AAAAABBBB', 'AABBAAABB', 'AAABABBBB', 'ABBBBBBBA', 'AAAAAAAAA', 'AAAAAAAAA', 'AABABBABA', 'BAABAAAAA', 'AAABBABAB', 'BABBABBBB']
WB=['CCCCCCCCCCCCCCD', 'CCCCCCCCCCCCCCC', 'CCDCCDDDCDDDDCC', 'CCCCCCCCCCCCDCC', 'CDDCDCDDCDDDDDC', 'CCDCCCCCCCCCCCC', 'DCCCCCCCCCCDCDC', 'CDDCCCDCDDDCDCD', 'CDCDDCDCDCDDDDD', 'CCCCCCCCCCCCCCD', 'CDCCCCCCCCCCCCC', 'CCDCDDDDDDDCDCC', 'CCDCCDCDCDCCDCC', 'CCCCDDCDCDDDDCC', 'CDCCCDDCDDDCDDD', 'CCDDCCCCCCCCDDC', 'CDDCDCDDDDDCDCC', 'CCDCCCCDCCDDDCC', 'CCCCCCCCCCCCCCD', 'CCCCCCCCCCCCDCC', 'CCCCCCCCCCCCCCC', 'CDCDCDDCDCDCDDC', 'CCDDDDCDDCCDDCC', 'CDDCDCDCDCCCCDC', 'CCCDDCDCDDDDDDD', 'CCCCCCCCCCCCCCD', 'CDDCCCDDCCDDDDD', 'CCCCCDCDDDDCDDD', 'CCCCCCCCCCCCCCD', 'CCCCCCCCCCCCCCD', 'DCCCCCCCCCCDCCC', 'CCDCCDDDCCDCCDC']

def residual(i,x):
 n=len(x);wide=n==16;row=(WB if wide else NB)[i];qstep=9830 if wide else 11796;r=[0]*n
 for k in reversed(range(n)):
  pred=0 if k==n-1 else (r[k+1]*WEIGHTS[ord(row[k])-ord('A')][k])>>8
  q=((x[k]<<10)-((x[k]>0)-(x[k]<0))*102)*qstep>>16
  r[k]=pred+q
 return struct.pack('<%di'%n,*r)
if __name__=='__main__':
 out=b''.join(residual(i,[((i*3+k*7)%21)-10 for k in range(n)]) for n in (10,16) for i in range(32))
 print(json.dumps({'bytes':len(out),'sha256':hashlib.sha256(out).hexdigest(),'allZero':residual(0,[0]*10).hex(),'extremeNB':residual(31,[-10]*10).hex(),'extremeWB':residual(31,[10]*16).hex()},sort_keys=True))
