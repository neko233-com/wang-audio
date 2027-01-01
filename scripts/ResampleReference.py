#!/usr/bin/env python3
"""Independent coefficient and exact fixed-point oracle for explicit profiles."""
import math,struct
Q=1<<30;TAPS=48
PROFILES=[(48000,16000),(48000,24000),(44100,48000),(48000,44100),(24000,16000)]
def coefficients(a,b):
    phases=b//math.gcd(a,b);cutoff=.94*min(1.,b/a);rows=[]
    for phase in range(phases):
        frac=phase/phases;weights=[]
        for j in range(TAPS):
            x=j-(TAPS//2-1)-frac
            window=.42+.5*math.cos(math.pi*x/(TAPS/2))+.08*math.cos(2*math.pi*x/(TAPS/2))
            sinc=1. if x==0 else math.sin(math.pi*cutoff*x)/(math.pi*cutoff*x)
            weights.append(cutoff*sinc*window)
        s=sum(weights);r=[round(v/s*Q) for v in weights];r[max(range(TAPS),key=lambda j:abs(r[j]))]+=Q-sum(r)
        assert sum(r)==Q and sum(map(abs,r))<3*Q;rows.append(r)
    return rows

def resample(samples,channels,a,b):
    rows=coefficients(a,b);g=math.gcd(a,b);n=len(samples)//channels;out=[]
    for i in range(n*b//a):
        pos,rem=divmod(i*a,b);coef=rows[rem//g]
        for ch in range(channels):
            acc=sum(samples[min(n-1,max(0,pos+j-(TAPS//2-1)))*channels+ch]*c for j,c in enumerate(coef))
            v=(abs(acc)+Q//2)//Q*(-1 if acc<0 else 1);out.append(min((1<<31)-1,max(-(1<<31),v)))
    return out

def encode(rows):return struct.pack('<'+'i'*sum(map(len,rows)),*(x for r in rows for x in r))
