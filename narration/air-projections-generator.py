# Records Meridian's air quality projections video. Run beside kokoro's k.onnx and voices.bin: python3 air-projections-generator.py am_michael 1.05
# Each line is what the caption shows; a second text is given where the voice needs the numbers spelled out.
import sys,json,numpy as np,soundfile as sf
from kokoro_onnx import Kokoro
v,sp=sys.argv[1],float(sys.argv[2])
L=[("now",["This is the center of Meridian, in Lauderdale County.",("Here, about 13 in every 100 adults have asthma. The national average is about 10.","Here, about thirteen in every one hundred adults have asthma. The national average is about ten.")],.8),
("why",["Some of the reasons could be smoking, extra weight, and air pollution.",("In this county, 19% of adults smoke. Across the country, it’s 11%.","In this county, nineteen percent of adults smoke. Across the country, it's eleven percent.")],.8),
("adds",["Now, a new gas pipeline is coming, the Mississippi Crossing.","Its compressor station would sit about three miles from the city.",
 ("Each year, it could release up to 68 tons of nitrogen oxides, and up to 12 tons of fine particles.","Each year, it could release up to sixty-eight tons of nitrogen oxides, and up to twelve tons of fine particles.")],.8),
("ten",[("Over ten years, that could add up to 680 tons of nitrogen oxides, and 120 tons of fine particles.","Over ten years, that could add up to six hundred eighty tons of nitrogen oxides, and one hundred twenty tons of fine particles.")],.8),
("health",[("The EPA says nitrogen dioxide can make asthma worse, and long exposure to high levels may help cause it.","The E.P.A. says nitrogen dioxide can make asthma worse, and long exposure to high levels may help cause it."),"Fine particles are linked to asthma flare-ups and heart attacks.","Children, older adults, and people who already have asthma are at greater risk."],.9),
("close",["Federal staff expect minor effects, within federal limits.","No one has published how many more people could get sick.","With this much asthma here already, that’s a fair question to ask."],.6)]
k=Kokoro('k.onnx','voices.bin');out=[];t=0;T=[];S=[];sr=24000
def add(a):
  global t;out.append(a.astype('float32'));t+=len(a)/sr
add(np.zeros(int(.3*sr)))
for n,ss,gap in L:
  T.append([n,round(t,2)])
  for i,x in enumerate(ss):
    show,said=x if isinstance(x,tuple) else (x,x.replace('’',"'"))
    S.append([n,round(t,2),show]);a,sr=k.create(said,voice=v,speed=sp,lang='en-us');add(a);add(np.zeros(int((gap if i==len(ss)-1 else .22)*sr)))
a=np.concatenate(out);sf.write('ap.wav',a,sr);json.dump({'say':S,'len':round(t,2),'at':T},open('ap.json','w'),ensure_ascii=False);print(v,round(t,1),T)
open('air-projections-script.txt','w').write('\n'.join(' '.join(x[0] if isinstance(x,tuple) else x for x in s) for _,s,_ in L)+'\n')
