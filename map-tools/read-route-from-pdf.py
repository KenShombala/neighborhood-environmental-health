import pymupdf,re,json,math
d=pymupdf.open('/tmp/eis/p2.pdf');segs=[]
M=lambda la:math.log(math.tan(math.pi/4+math.radians(la)/2));I=lambda y:math.degrees(2*math.atan(math.exp(y))-math.pi/2)
for p in range(115,190):
  g=d[p-1];v=d.xref_get_key(g.xref,'VP')[1]
  bb=[float(x) for x in re.search(r'BBox\[([^\]]+)',v).group(1).split()]
  G=[float(x) for x in re.search(r'GPTS\[([^\]]+)',v).group(1).split()];L=[float(x) for x in re.search(r'LPTS\[([^\]]+)',v).group(1).split()]
  if p==174:print(bb,G,L)
  la=[G[i] for i in range(0,8,2)];lo=[G[i] for i in range(1,8,2)]
  s,n,w,e=min(la),max(la),min(lo),max(lo);H=g.rect.height
  def ll(q):
    u=(q.x-bb[0])/(bb[2]-bb[0]);t=((H-q.y)-bb[1])/(bb[3]-bb[1]);return [round(w+(e-w)*u,5),round(I(M(s)+(M(n)-M(s))*t),5)]
  for x in g.get_drawings():
    c=x.get('color')
    if c and [round(a,1) for a in c]==[1,0,0] and x['width'] and x['width']>1.5:
      P=[]
      for it in x['items']:
        if it[0]=='l':
          for q in it[1:3]:
            if not P or P[-1]!=ll(q):P.append(ll(q))
      if x['rect'].width>25 or x['rect'].height>25: segs.append((p,P,[round(z) for z in x['rect']])); print(p,len(P),P[0],P[-1],x['rect'],x.get('scissor'))
  if p==174:
    for t in g.search_for('Station 610'):print('lbl',ll(t.tl))
    for x in g.get_drawings():
      r=x['rect']
      if 15<r.width<60 and 15<r.height<60 and r.y0>300 and r.y1<440:print(r,x.get('color'),x.get('fill'),ll(r.tl),ll(r.br))
json.dump(segs,open('segsall.json','w'))
