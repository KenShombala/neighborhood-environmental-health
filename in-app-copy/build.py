# Builds the copy of the globe that runs beside the Claude chat, where outside maps and data are blocked.
# First: npm install cesium@1.135.0 --prefix in-app-copy   Then: python3 in-app-copy/build.py   Result: in-app-copy/dist
import json,shutil,os,re
D=os.path.dirname(os.path.abspath(__file__));A=D+'/dist';os.makedirs(A+'/cesium/Assets',exist_ok=True);Z=os.environ.get('CESIUM',D+'/node_modules/cesium/Build/Cesium')+'/'
for f in['approximateTerrainHeights.json']:shutil.copy(Z+'Assets/'+f,A+'/cesium/Assets/'+f)
os.makedirs(A+'/cesium/Assets/IAU2006_XYS',exist_ok=True)
for i in (18,19,20,21):shutil.copy(Z+f'Assets/IAU2006_XYS/IAU2006_XYS_{i}.json',A+'/cesium/Assets/IAU2006_XYS/')
os.makedirs(A+'/cesium/Assets/Images',exist_ok=True);shutil.copy(Z+'Assets/Images/ion-credit.png',A+'/cesium/Assets/Images/')
for f in['earth.jpg','usa.webp','meridian.webp','boulder.webp','flint.webp','longbeach.webp','sanantonio.webp','route.webp','wide.webp']:shutil.copy(D+'/assets/'+f,A+'/'+f)
s=json.load(open(D+'/assets/snap.json'))
c={'meridian':(32.385,-88.69),'boulder':(40.03,-105.25),'flint':(43.02,-83.69),'longbeach':(33.80,-118.16),'sanantonio':(29.45,-98.58)}
s['maps']=[{'file':'usa.webp','box':[-126,23.5,-65.5,50.5]}]+[{'file':'wide.webp','box':[-91.95,31.2,-87.4,34.25]}]+[{'file':k+'.webp','box':[round(o-.36,3),round(a-.27,3),round(o+.36,3),round(a+.27,3)]}for k,(a,o)in c.items()]+[{'file':'route.webp','box':[-88.965,32.19,-88.665,32.43]}] # 10 m picture along the pipeline near Meridian
t=open(D+'/../index.html').read()
assert t.count('<!--PREVIEW-->')==1
t=t.replace('<!--PREVIEW-->','<script src="preview-data.js"></script>')
import base64
for pat,name in ((r"const NARRATION='data:audio/mpeg;base64,([^']+)'",'narration.mp3'),(r"voice:'data:audio/mpeg;base64,([^']+)'",'sierra.mp3'),(r"audio:'data:audio/mpeg;base64,([^']+)'",'san-antonio.mp3'),(r"const PROJECTION='data:audio/mpeg;base64,([^']+)'",'projections.mp3')): # each voice becomes its own file
    m=re.search(pat,t);open(A+'/'+name,'wb').write(base64.b64decode(m[1]));t=t.replace(m[0],m[0].split("'")[0]+"'"+name+"'")
open(A+'/preview-data.js','w').write('window.PREVIEW='+json.dumps(s,separators=(',',':')).replace('<','\\u003c')+';')
open(A+'/index.html','w').write(t)
n=sum(len(f)for _,_,f in os.walk(A));print(n,'files')
