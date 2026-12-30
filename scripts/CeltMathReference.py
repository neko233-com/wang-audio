#!/usr/bin/env python3
"""Independent high-precision decimal trigonometric reference; no audio/media."""
from decimal import Decimal as D,localcontext,ROUND_HALF_UP
PI=D("3.141592653589793238462643383279502884197169399375105820974944592307816406286")
Q=D(2)**30
def sin(x):
 x=x%(2*PI)
 if x>PI:x-=2*PI
 term=x;total=x
 for j in range(1,55):
  term*=-(x*x)/D((2*j)*(2*j+1));total+=term
 return total
def cos(x):return sin(x+PI/2)
def q(x):return int((x*Q).to_integral_value(rounding=ROUND_HALF_UP))
with localcontext() as ctx:
 ctx.prec=65
 print("shape",[q(D(x)/D(14).sqrt()) for x in [1,-2,3]])
 print("window",[(i,q(sin(PI/2*sin(PI*(D(i)+D("0.5"))/240)**2))) for i in [0,1,59,60,118,119]])
 print("imdct",[(t,q(D(2)/120*sum((D(v)/Q)*cos(PI/120*(D(t)+D("0.5")+60)*(D(k)+D("0.5"))) for k,v in [(0,1073741824),(7,-536870912),(119,268435456)]))) for t in [0,1,59,60,119,120,179,180,238,239]])
