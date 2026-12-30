#!/usr/bin/env python3
"""Independent integer/bit oracle of RFC6716 §4.1, synthetic data only."""
class Ref:
 def __init__(self,data):
  self.data=data;self.at=0;self.rawbits=0;self.rng=128;first=self.next();self.val=127-(first>>1);self.rem=first&1;self.n=9;self.normalize()
 def next(self):
  if self.at==len(self.data):return 0
  b=self.data[self.at];self.at+=1;return b
 def normalize(self):
  while self.rng<=1<<23:
   self.rng<<=8;next=self.next();symbol=self.rem<<7|next>>1;self.rem=next&1;self.val=((self.val<<8)+255-symbol)&0x7fffffff;self.n+=8
  assert 0<=self.val<self.rng<=1<<31
 def symbol(self,pdf):
  total=sum(pdf);unit=self.rng//total;fs=total-min(self.val//unit+1,total);hi=0
  for k,f in enumerate(pdf):
   lo=hi;hi+=f
   if lo<=fs<hi:
    self.val-=unit*(total-hi);self.rng=unit*(hi-lo) if lo else self.rng-unit*(total-hi);self.normalize();return k
  raise ValueError('no symbol')
 def raw(self,n):
  if self.rawbits+n>8*len(self.data):raise ValueError('raw past end')
  x=int.from_bytes(self.data,'big')>>self.rawbits & ((1<<n)-1);self.rawbits+=n;self.n+=n;return x
 def uniform(self,total):
  bits=(total-1).bit_length();shift=max(0,bits-8);scale=1<<shift
  t=self.symbol([1]*(((total-1)>>shift)+1))*scale
  if shift:t+=self.raw(shift)
  if t>=total:raise ValueError('out of range')
  return t
 def snapshot(self):
  lg=self.rng.bit_length();r=self.rng>>(lg-16);tell=self.n-lg
  for _ in range(3):r=r*r>>15;bit=r>>16;lg=2*lg+bit;r>>=bit
  return self.rng,self.val,self.at,self.rawbits,tell,self.n*8-lg
if __name__=='__main__':
 d=Ref(bytes.fromhex('12ab34cd56ef7890')); print('initial',d.snapshot())
 for label,op in [('pdf',lambda:d.symbol([2,0,5,9])),('bit',lambda:d.symbol([7,1])),('icdf',lambda:d.symbol([6,4,6])),('uniform',lambda:d.uniform(241)),('large',lambda:d.uniform(8193)),('raw',lambda:d.raw(7)),('more',lambda:d.symbol([0,1,0,65534]))]:print(label,op(),d.snapshot())
 z=Ref(b'');print('virtual-zero',z.snapshot(),z.uniform(2),z.snapshot())
 o=Ref(bytes.fromhex('ffffffff'));print('overlap',o.snapshot(),o.raw(8),o.snapshot())
 try:o.uniform(257)
 except ValueError as ex:print('corrupt uniform',ex)
