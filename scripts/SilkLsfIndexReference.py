#!/usr/bin/env python3
"""Independent RFC6716 Tables14–19 normalized LSF entropy-index oracle."""
from OpusEntropyReference import Ref
import json
FIRST=[[44, 34, 30, 19, 21, 12, 11, 3, 3, 2, 16, 2, 2, 1, 5, 2, 1, 3, 3, 1, 1, 2, 2, 2, 3, 1, 9, 9, 2, 7, 2, 1], [1, 10, 1, 8, 3, 8, 8, 14, 13, 14, 1, 14, 12, 13, 11, 11, 12, 11, 10, 10, 11, 8, 9, 8, 7, 8, 1, 1, 6, 1, 6, 5], [31, 21, 3, 17, 1, 8, 17, 4, 1, 18, 16, 4, 2, 3, 1, 10, 1, 3, 16, 11, 16, 2, 2, 3, 2, 11, 1, 4, 9, 8, 7, 3], [1, 4, 16, 5, 18, 11, 5, 14, 15, 1, 3, 12, 13, 14, 14, 6, 14, 12, 2, 6, 1, 12, 12, 11, 10, 3, 10, 5, 1, 1, 1, 3]]
SECOND=[[1, 1, 1, 15, 224, 11, 1, 1, 1], [1, 1, 2, 34, 183, 32, 1, 1, 1], [1, 1, 4, 42, 149, 55, 2, 1, 1], [1, 1, 8, 52, 123, 61, 8, 1, 1], [1, 3, 16, 53, 101, 74, 6, 1, 1], [1, 3, 17, 55, 90, 73, 15, 1, 1], [1, 7, 24, 53, 74, 67, 26, 3, 1], [1, 1, 18, 63, 78, 58, 30, 6, 1], [1, 1, 1, 9, 232, 9, 1, 1, 1], [1, 1, 2, 28, 186, 35, 1, 1, 1], [1, 1, 3, 42, 152, 53, 2, 1, 1], [1, 1, 10, 49, 126, 65, 2, 1, 1], [1, 4, 19, 48, 100, 77, 5, 1, 1], [1, 1, 14, 54, 100, 72, 12, 1, 1], [1, 1, 15, 61, 87, 61, 25, 4, 1], [1, 7, 21, 50, 77, 81, 17, 1, 1]]
NB=['a a a a a a a a a a', 'b d b c c b c b b b', 'c b b b b b b b b b', 'b c c c c b c b b b', 'c d d d d c c c c c', 'a f d d c c c c b b', 'a c c c c c c c c b', 'c d g e e e f e f f', 'c e f f e f e g e e', 'c e e h e f e f f e', 'e d d d c d c c c c', 'b f f g e f e f f f', 'c h e g f f f f f f', 'c h f f f f f g f e', 'd d f e e f e f e e', 'c d d f f e e e e e', 'c e e g e f e f f f', 'c f e g f f f e f e', 'c h e f e f e f f f', 'c f e g h g f g f e', 'd g h e g f f g e f', 'c h g e e e f e f f', 'e f f e g g f g f e', 'c f f g f g e g e e', 'e f f f d h e f f e', 'c d e f f g e f f e', 'c d c d d e c d d d', 'b b c c c c c d c c', 'e f f g g g f g e f', 'd f f e e e e d d c', 'c f d h f f e e f e', 'e e f e f g f g f e']
WB=['i i i i i i i i i i i i i i i i', 'k l l l l l k k k k k j j j i l', 'k n n l p m m n k n m n n m l l', 'i k j k k j j j j j i i i i i j', 'i o n m o m p n m m m n n m m l', 'i l n n m l l n l l l l l l k m', 'i i i i i i i i i i i i i i i i', 'i k o l p k n l m n n m l l k l', 'i o k o o m n m o n m m n l l l', 'k j i i i i i i i i i i i i i i', 'i j i i i i i i i i i i i i i j', 'k k l m n l l l l l l l k k j l', 'k k l l m l l l l l l l l k j l', 'l m m m o m m n l n m m n m l m', 'i o m n m p n k o n p m m l n l', 'i j i j j j j j j j i i i i j i', 'j o n p n m n l m n m m m l l m', 'j l l m m l l n k l l n n n l m', 'k l l k k k l k j k j k j j j m', 'i k l n l l k k k j j i i i i i', 'l m l n l l k k j j j j j k k m', 'k o l p p m n m n l n l l k l l', 'k l n o o l n l m m l l l l k m', 'j l l m m m m l n n n l j j j j', 'k n l o o m p m m n l m m l l l', 'i o j j i i i i i i i i i i i i', 'i o o l n k n n l m m p p m m m', 'l l p l n m l l l k k l l l k l', 'i i j i i i k j k j j k k k j j', 'i l k n l l k l k j i i j i i j', 'l n n m p n l l k l k k j i j i', 'k l n l m l l l k j k o m i i i']

def ref(data,sig,rate):
 d=Ref(data);wide=rate==16000;idx=d.symbol(FIRST[2*wide+(sig==2)])
 row=(WB if wide else NB)[idx].split();v=[]
 for char in row:
  x=d.symbol(SECOND[ord(char)-97])-4
  if abs(x)==4:x+=(-1 if x<0 else 1)*d.symbol([156,60,24,9,4,2,1])
  v.append(x)
 return dict(stage1=idx,residual=bytes(x%256 for x in v).hex(),state=d.snapshot(),minimum=min(v),maximum=max(v))
if __name__=='__main__':
 cases=[(bytes(32),0,8000),(bytes([255])*32,2,16000),(bytes.fromhex('12ab34cd56ef7890'*4),2,12000),(bytes([255])*32,1,8000),(bytes(32),2,16000),(bytes.fromhex('ae45ff83c92a7710'*4),1,16000),(bytes([128])*32,2,8000),(bytes([240])*32,0,16000)]
 print(json.dumps([ref(*c) for c in cases],sort_keys=True))
