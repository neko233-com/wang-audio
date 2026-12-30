#!/usr/bin/env python3
"""Independent RFC6716 Table44–46 pulse metadata using integer range oracle."""
from OpusEntropyReference import Ref
RATE=[[15, 51, 12, 46, 45, 13, 33, 27, 14], [33, 30, 36, 17, 34, 49, 18, 21, 18]]
COUNT=[[131, 74, 25, 8, 3, 3, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1], [58, 93, 60, 23, 7, 3, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1], [43, 51, 46, 33, 24, 16, 11, 8, 6, 3, 3, 3, 2, 1, 1, 2, 1, 2], [17, 52, 71, 57, 31, 12, 5, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1], [6, 21, 41, 53, 49, 35, 21, 11, 6, 3, 2, 2, 1, 1, 1, 1, 1, 1], [7, 14, 22, 28, 29, 28, 25, 20, 17, 13, 11, 9, 7, 5, 4, 4, 3, 10], [2, 5, 14, 29, 42, 46, 41, 31, 19, 11, 6, 3, 2, 1, 1, 1, 1, 1], [1, 2, 4, 10, 19, 29, 35, 37, 34, 28, 20, 14, 8, 5, 4, 2, 2, 2], [1, 2, 2, 5, 9, 14, 20, 24, 27, 28, 26, 23, 20, 15, 11, 8, 6, 15], [1, 1, 1, 6, 27, 58, 56, 39, 25, 14, 10, 6, 3, 3, 2, 1, 1, 2], [2, 1, 6, 27, 58, 56, 39, 25, 14, 10, 6, 3, 3, 2, 1, 1, 2, 0]]
def read(data,signal,rate,ms):
 d=Ref(data);level=d.symbol(RATE[signal==2]);n=rate*ms//1000;blocks=(n+15)//16;wire=[]
 for _ in range(blocks):
  c=d.symbol(COUNT[level]);extra=0
  while c==17:
   extra+=1;assert extra<=10;c=d.symbol(COUNT[10 if extra==10 else 9]);
  wire.extend((c,extra))
 return level,n,blocks,bytes(wire),sum(wire[::2]),16*sum(wire[1::2]),d.snapshot()
if __name__=='__main__':
 for data,signal,rate,ms in [(bytes(16),0,8000,10),(bytes.fromhex('12ab34cd56ef7890'*8),2,12000,10),(bytes([255])*256,2,16000,20)]:
  level,n,b,w,p,l,state=read(data,signal,rate,ms);print(level,n,b,w.hex(),p,l,state)
