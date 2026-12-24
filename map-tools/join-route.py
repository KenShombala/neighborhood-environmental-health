import json,math,re
S=json.load(open('segsall.json'));k=math.cos(.57)
by={}
for p,P,_ in S:
  if 115<=p<=187:by.setdefault(p,[]).append(P)
for p in by:
  by[p]=sorted(by[p],key=lambda P:P[0][0]) if p not in(151,) else sorted(by[p],key=lambda P:-P[0][1])
D=lambda a,b:math.hypot((a[0]-b[0])*k,a[1]-b[1])*69.05
R=[]
def proj(q,R,lo):
  b=(9e9,0,None)
  for i in range(max(0,lo),len(R)-1):
    a,c=R[i],R[i+1];dx,dy=(c[0]-a[0])*k,c[1]-a[1];L=dx*dx+dy*dy or 1e-15
    u=max(0,min(1,((q[0]-a[0])*k*dx+(q[1]-a[1])*dy)/L));m=[a[0]+(c[0]-a[0])*u,a[1]+(c[1]-a[1])*u];d=D(q,m)
    if d<b[0]:b=(d,i,m)
  return b
last=0
for p in sorted(by):
  for P in by[p]:
    if R:
      d,i,m=proj(P[0],R,last)
      if d>.05:print('gap',p,round(d,3))
      R=R[:i+1]
    last=len(R);R+=P
print(len(R),sum(D(a,b) for a,b in zip(R,R[1:])),R[0],R[-1])
def rdp(P,e):
  st=[(0,len(P)-1)];K={0,len(P)-1}
  while st:
    a,b=st.pop();m=(0,0)
    for i in range(a+1,b):
      d=proj(P[i],[P[a],P[b]],0)[0]
      if d>m[0]:m=(d,i)
    if m[0]>e:K.add(m[1]);st+=[(a,m[1]),(m[1],b)]
  return [P[i] for i in sorted(K)]
Z=rdp(R,.004);print(len(Z));json.dump(Z,open('full.json','w'),separators=(',',':'))
old=json.load(open('route.json'));print('max dev from checked part, mi',max(proj(q,Z,0)[0] for q in old))
