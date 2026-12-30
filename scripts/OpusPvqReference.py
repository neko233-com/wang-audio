#!/usr/bin/env python3
"""Independent enumeration and RFC6716 rank formula; no audio input."""
from math import comb
from itertools import product
from struct import pack
# Independent closed-form count: choose nonzero coordinates, positive
# magnitudes summing to K, and independent signs.
def V(n,k):
 if k==0:return 1
 if n==0:return 0
 return sum(comb(n,j)*comb(k-1,j-1)*(1<<j) for j in range(1,min(n,k)+1))
def rank(x):
 n=len(x);i=k=0
 for j in range(n-1,-1,-1):
  m=n-j-1
  if k:i+=(V(m,k-1)+V(m+1,k-1))//2
  k+=abs(x[j])
  if x[j]<0:i+=(V(m,k)+V(m+1,k))//2
 return i
def exhaustive(n,k):
 rows=[x for x in product(range(-k,k+1),repeat=n) if sum(map(abs,x))==k]
 assert len(rows)==V(n,k);rows=sorted(rows,key=rank);assert [rank(x) for x in rows]==list(range(len(rows)))
 return rows
if __name__=='__main__':
 for n in range(1,5):
  for k in range(5):exhaustive(n,k)
 rows=exhaustive(3,2); print('3x2',len(rows),rows);print('wire',b''.join(pack('<iii',*x) for x in rows).hex())
 print('counts',[(n,k,V(n,k)) for n,k in [(1,256),(4,3),(8,8),(16,16),(32,8),(176,2),(256,256)]])
 print('sample',[(i,rows[i],sum(v*v for v in rows[i])) for i in [0,5,9,17]])
