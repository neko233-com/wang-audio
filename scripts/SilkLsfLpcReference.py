#!/usr/bin/env python3
"""Independent RFC6716 §§4.2.7.5.3–8 numerical oracle (Python shifts/full-precision ints).
Coarse table values are public numerical Tables23/24; this oracle evaluates
half polynomials from the previous row rather than the Wang descending full form.
No external codec, audio material, or synthesis.
"""
import json,struct,hashlib,pathlib
T=json.loads(pathlib.Path(__file__).with_name('CoarseReferenceData.json').read_text())
M={10:[250,3,6,3,3,3,4,3,3,3,461],16:[100,3,40,3,3,3,5,14,14,10,11,3,8,9,7,3,347]}
O={10:[0,9,6,3,4,5,8,1,2,7],16:[0,15,8,7,4,11,12,3,2,13,10,5,6,9,14,1]}
C=[4096,4095,4091,4085,4076,4065,4052,4036,4017,3997,3973,3948,3920,3889,3857,3822,3784,3745,3703,3659,3613,3564,3513,3461,3406,3349,3290,3229,3166,3102,3035,2967,2896,2824,2751,2676,2599,2520,2440,2359,2276,2191,2106,2019,1931,1842,1751,1660,1568,1474,1380,1285,1189,1093,995,897,799,700,601,501,401,301,201,101,0,-101,-201,-301,-401,-501,-601,-700,-799,-897,-995,-1093,-1189,-1285,-1380,-1474,-1568,-1660,-1751,-1842,-1931,-2019,-2106,-2191,-2276,-2359,-2440,-2520,-2599,-2676,-2751,-2824,-2896,-2967,-3035,-3102,-3166,-3229,-3290,-3349,-3406,-3461,-3513,-3564,-3613,-3659,-3703,-3745,-3784,-3822,-3857,-3889,-3920,-3948,-3973,-3997,-4017,-4036,-4052,-4065,-4076,-4085,-4091,-4095,-4096]
def clamp(v,l,h):return max(l,min(v,h))
def truncate(a,b):return abs(a)//b * (-1 if a<0 else 1)
def stabilize(v):
 x=list(v); n=len(x);m=M[n];t=0
 while t<20:
  z=[0]+x+[32768];errors=[z[i+1]-z[i]-m[i] for i in range(n+1)];i=min(range(n+1),key=errors.__getitem__)
  if errors[i]>=0:break
  t+=1
  if i==0:x[0]=m[0]
  elif i==n:x[-1]=32768-m[n]
  else:
   half=m[i]>>1;center=clamp((x[i-1]+x[i]+1)>>1,half+sum(m[:i]),32768-half-sum(m[i+1:]));x[i-1]=center-half;x[i]=x[i-1]+m[i]
 if t==20:
  x.sort()
  for i in range(n):x[i]=max(x[i],min(32767,(x[i-1] if i else 0)+m[i]))
  for i in reversed(range(n)):x[i]=min(x[i],(x[i+1] if i<n-1 else 32768)-m[i+1])
 z=[0]+x+[32768];assert all(z[i+1]-z[i]>=m[i] for i in range(n+1));return x,t

def reconstruct(stage,r):
 n=len(r);cb=T['nb' if n==10 else 'wb'][stage];edge=[0]+cb+[256];w=[]
 for k in range(n):
  q=(1024//(edge[k+1]-edge[k])+1024//(edge[k+2]-edge[k+1]))<<16;i=q.bit_length();f=(q>>(i-8))&127;y=(32768 if i&1 else 46214)>>((32-i)>>1);w.append(y+((213*f*y)>>16))
 assert min(w)>=1819 and max(w)<=5227
 return stabilize([clamp((cb[k]<<7)+truncate(r[k]<<14,w[k]),0,32767) for k in range(n)])

def halfpoly(c,lane):
 prev=[1<<16,-c[lane]]
 for v in c[2+lane::2]:
  k=len(prev)-1
  def old(j):return 0 if j<0 else prev[2*k-j if j>k else j]
  prev=[old(j)+old(j-2)-((v*old(j-1)+32768)>>16) for j in range(k+2)]
 return prev

def expand(a,sc):
 out=[];s=sc
 for v in a:out.append(v*s>>16);s=(sc*s+32768)>>16
 return out

def stable(a):
 row=[(v+16)>>5 for v in a]
 if not all(-32768<=v<=32767 for v in row) or sum(row)>4096:return False
 row=[v<<12 for v in row];g=1<<30
 while row:
  k=len(row)-1
  if abs(row[k])>16773022:return False
  rc=-row[k]<<7;div=(1<<30)-(rc*rc>>32);g=(g*div>>32)<<2
  if g<107374:return False
  if not k:return True
  b1=div.bit_length();b2=b1-16;iv=((1<<29)-1)//(div>>(b2+1));err=(1<<29)-(((div<<(15-b2))*iv)>>16);mul=(iv<<16)+(err*iv>>13)
  u=[clamp(row[j]-((row[k-1-j]*rc+(1<<30))>>31),-2**31,2**31-1) for j in range(k)]
  row=[(v*mul+(1<<(b1-1)))>>b1 for v in u]
  if not all(-2**31<=v<2**31 for v in row):return False
 return True

def convert(x):
 n=len(x);c=[0]*n
 for k,v in enumerate(x):i,f=divmod(v,256);c[O[n][k]]=(C[i]*256+(C[i+1]-C[i])*f+4)>>3
 p,q=halfpoly(c,0),halfpoly(c,1);a=[0]*n
 for k in range(n//2):d=q[k+1]-q[k];s=p[k+1]+p[k];a[k],a[n-k-1]=-d-s,d-s
 assert all(-2**31<=v<2**31 for v in a)
 rr=0
 for _ in range(10):
  k=max(range(n),key=lambda k:abs(a[k]));m=min((abs(a[k])+16)>>5,163838)
  if m<=32767:break
  a=expand(a,65470-((m-32767)<<14)//((m*(k+1))>>2));rr+=1
 if rr==10:a=[clamp((v+16)>>5,-32768,32767)<<5 for v in a]
 gr=0
 for i in range(16):
  if stable(a):break
  a=expand(a,65536-(2<<i));gr+=1
 assert stable(a);return [(v+16)>>5 for v in a],rr,gr

def record(n,stage,profile):
 if profile==0:r=[0]*n
 elif profile==1:r=[((stage*71+k*1129)%16385)-8192 for k in range(n)]
 elif profile==2:r=[8192 if k%2 else -8192 for k in range(n)]
 else:raise ValueError
 l,t=reconstruct(stage,r);a,rr,gr=convert(l);return struct.pack('<%dh'%n,*l)+struct.pack('<%dh'%n,*a)+bytes([t,rr,gr])
if __name__=='__main__':
 rows=[record(n,stage,p) for n in (10,16) for stage in range(32) for p in range(3)];stats=[b[-3:] for b in rows]
 special=[]
 for n in (10,16):
  for x in ([32767 if i%2 else 0 for i in range(n)], [16384]*n, [32767]*n, [i*3 for i in range(n)]):
   l,t=stabilize(x);a,rr,gr=convert(l);special.append({'n':n,'input':struct.pack('<%dh'%n,*x).hex(),'lsf':struct.pack('<%dh'%n,*l).hex(),'lpc':struct.pack('<%dh'%n,*a).hex(),'rounds':[t,rr,gr]})
 v=b''.join(rows);print(json.dumps({'bytes':len(v),'sha256':hashlib.sha256(v).hexdigest(),'rows':len(rows),'roundsMax':[max(x[i] for x in stats) for i in range(3)],'special':special},sort_keys=True))
