import sys,json,numpy as np,soundfile as sf
from kokoro_onnx import Kokoro
v,sp=sys.argv[1],float(sys.argv[2])
L=[("who",["This is the Sierra Club.","Its mission is to explore, enjoy, and protect the wild places of the earth.","It began in California in 1892, and it has been running for one hundred thirty-four years."],.7),
("offices",["The main office is in Oakland, California, with a second in Washington, D.C.","It reported nine hundred forty employees in 2024, and it has chapters in all fifty states."],.7),
("goals",["Its main objectives are to protect public lands and wildlife, hold polluters accountable, build grassroots power, and get people outside."],.7),
("data",["Now, the work. These are data center fights.","In Louisiana, it is challenging seven gas plants for a data center built by Meta.","In San Antonio, it is in court to make sure new gas plants have the right permits.","In Nevada, its appeal put one project on hold."],.7),
("pipes",["These are pipelines and power plants.","In Mississippi, it is challenging the Mississippi Crossing line in court.","In Michigan, it is fighting an oil tunnel under the Great Lakes, and it won a court ruling over an aging coal plant."],.7),
("lands",["And these are wild places.","In Utah, it is in court to restore two national monuments.","In Alaska, it is working to keep drilling out of the Arctic Refuge."],.7),
("close",["This is only part of the work, so take time to look into it.","Open the list, and explore each project for yourself."],.6)]
k=Kokoro('k.onnx','voices.bin');out=[];t=0;T=[];S=[];sr=24000
def add(a):
  global t;out.append(a.astype('float32'));t+=len(a)/sr
add(np.zeros(int(.3*sr)))
for n,ss,gap in L:
  T.append([n,round(t,2)])
  for i,x in enumerate(ss):
    S.append([n,round(t,2),x]);x=x.replace('Okatibbee','Oka-tibbee')
    a,sr=k.create(x,voice=v,speed=sp,lang='en-us');add(a);add(np.zeros(int((gap if i==len(ss)-1 else .22)*sr)))
a=np.concatenate(out);sf.write('sc.wav',a,sr);json.dump({'say':S,'len':round(t,2),'at':T},open('sc.json','w'));print(v,round(t,1),T)
open('script-sc.txt','w').write('\n'.join(' '.join(s) for _,s,_ in L))
