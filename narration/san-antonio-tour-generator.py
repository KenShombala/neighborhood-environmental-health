# Records the San Antonio Explore tour. Run beside kokoro's k.onnx and voices.bin: python3 san-antonio-tour-generator.py am_michael 1.05
# Each line is what the caption shows; a second text is given where the voice needs the numbers spelled out.
import sys,json,numpy as np,soundfile as sf
from kokoro_onnx import Kokoro
v,sp=sys.argv[1],float(sys.argv[2])
L=[("what",["These are two data center campuses on San Antonio’s west side, from a company called Vantage.",
 ("They get their power from gas plants built right on site, run by a company called VoltaGrid.","They get their power from gas plants built right on site, run by a company called Volta Grid."),"From above, you can see the rows of engines.","Part of this is already running."],.8),
("help",["First, the good news.",("Three of the four buildings alone are listed at $706 million in construction.","Three of the four buildings alone are listed at seven hundred and six million dollars in construction.")],.8),
("people",["Now, look at who lives close by.","There are homes right across the road.",("About 150,000 people live within three miles, in about 55,000 homes.","About one hundred fifty thousand people live within three miles, in about fifty-five thousand homes.")],.8),
("air",["And here is the air.",("The companies registered 89 tons of nitrogen oxides a year, and 54 tons of formaldehyde.","The companies registered eighty-nine tons of nitrogen oxides a year, and fifty-four tons of formaldehyde."),
 ("The EPA says nitrogen dioxide can make asthma worse, and children are at greater risk.","The E.P.A. says nitrogen dioxide can make asthma worse, and children are at greater risk."),"It says high exposure to formaldehyde may cause some cancers."],.9),
("sides",["The Sierra Club and Public Citizen say these plants need stricter permits, with public review.","The companies hold state permits, and have asked the judge to dismiss the case.","So read both sides, and ask questions."],.6)]
k=Kokoro('k.onnx','voices.bin');out=[];t=0;T=[];S=[];sr=24000
def add(a):
  global t;out.append(a.astype('float32'));t+=len(a)/sr
add(np.zeros(int(.3*sr)))
for n,ss,gap in L:
  T.append([n,round(t,2)])
  for i,x in enumerate(ss):
    show,said=x if isinstance(x,tuple) else (x,x.replace('’',"'"))
    S.append([n,round(t,2),show]);a,sr=k.create(said,voice=v,speed=sp,lang='en-us');add(a);add(np.zeros(int((gap if i==len(ss)-1 else .22)*sr)))
a=np.concatenate(out);sf.write('sa.wav',a,sr);json.dump({'say':S,'len':round(t,2),'at':T},open('sa.json','w'),ensure_ascii=False);print(v,round(t,1),T)
open('san-antonio-tour-script.txt','w').write('\n'.join(' '.join(x[0] if isinstance(x,tuple) else x for x in s) for _,s,_ in L)+'\n')
