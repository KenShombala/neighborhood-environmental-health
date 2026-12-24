import sys,json,numpy as np,soundfile as sf
from kokoro_onnx import Kokoro
v,sp=sys.argv[1],float(sys.argv[2])
L=[("air",["This is the air around Meridian right now.","The number on your screen is the latest reading. Fifty or below is good.","But something new is coming."],.8),
("line",["This is the Mississippi Crossing pipeline.","It will carry natural gas about two hundred miles, from near Greenville, Mississippi, to Choctaw County, Alabama.","And nineteen of those miles run right through Lauderdale County.","Let's follow it."],.9),
("west",["It comes in here, from Newton County, west of Meridian.","It turns south past Graham, and crosses Interstate 20 and Highway 80."],.8),
("station",["Here, just off Interstate 59, is the new compressor station.","It's about three miles from the Meridian city limits."],.8),
("south",["Then the line runs past Savoy, across Okatibbee Creek, and on into Clarke County."],.7),
("homes",["Along the way, it crosses more than seventy streams in this county.","And three homes sit within fifty feet of the work zone."],1.0),
("report",["So, what is the impact? Let's look at the government's own environmental report.","It's more than fifty-five hundred pages long. Here are the parts people might overlook."],.8),
("money",["First, the good news.","By twenty thirty-two, the pipeline is expected to pay about twenty-six million dollars a year in property taxes, shared by all the counties on its route."],.8),
("nox",["Now, the air.","The new station could release up to sixty-eight tons of nitrogen oxides a year.","The E.P.A. says nitrogen dioxide can make asthma worse, and children are at greater risk."],.7),
("dust",["It could also release up to twelve tons of fine particles a year.","The E.P.A. links those to aggravated asthma and heart attacks."],.7),
("smog",["Then, up to forty-seven tons a year of vapors that help form smog.","Meridian's ozone was already at eighty-one percent of the federal limit."],.7),
("formaldehyde",["And in the company's own filing, more than a ton of formaldehyde a year.","The E.P.A. says high exposure may cause some cancers."],.9),
("close",["Federal staff call these effects minor, and within federal limits.","But this is your air, and these are your children.","So read the report, and ask questions."],.6)]
k=Kokoro('k.onnx','voices.bin');out=[];t=0;T=[];S=[];sr=24000
def add(a):
  global t;out.append(a.astype('float32'));t+=len(a)/sr
add(np.zeros(int(.3*sr)))
for n,ss,gap in L:
  T.append([n,round(t,2)])
  for i,x in enumerate(ss):
    S.append([n,round(t,2),x]);x=x.replace('Okatibbee','Oka-tibbee')
    a,sr=k.create(x,voice=v,speed=sp,lang='en-us');add(a);add(np.zeros(int((gap if i==len(ss)-1 else .22)*sr)))
a=np.concatenate(out);sf.write('v2.wav',a,sr);json.dump({'say':S,'len':round(t,2),'at':T},open('v2.json','w'));print(v,round(t,1),T)
open('script2.txt','w').write('\n'.join(' '.join(s) for _,s,_ in L))
