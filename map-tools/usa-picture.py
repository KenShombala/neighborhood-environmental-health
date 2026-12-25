import re,json,urllib.request as U,numpy as np,os,math,time,threading
from concurrent.futures import ThreadPoolExecutor as P
import rasterio,mgrs;from rasterio.vrt import WarpedVRT;from rasterio.enums import Resampling;from rasterio.transform import from_bounds
from PIL import Image,ImageFilter
os.environ.update(GDAL_DISABLE_READDIR_ON_OPEN='EMPTY_DIR',GDAL_CACHEMAX='128')
B='https://sentinel-cogs.s3.us-west-2.amazonaws.com/';bb=(-126,23.5,-65.5,50.5);W=6050;H=int(W*(bb[3]-bb[1])/(bb[2]-bb[0])/math.cos(math.radians(38)))
get=lambda u:U.urlopen(u,timeout=15).read().decode()
M=mgrs.MGRS();T=set()
R=json.load(open('/tmp/t/land.json')) if os.path.exists('/tmp/t/land.json') else None
la=bb[1]
while la<bb[3]:
  lo=bb[0]
  while lo<bb[2]:
    s=M.toMGRS(la,lo,MGRSPrecision=0);s=s if isinstance(s,str) else s.decode();T.add((str(int(s[:-3])),s[-3],s[-2:]));lo+=.45
  la+=.4
T=sorted(T);print(len(T),'tiles',flush=True)
A=np.zeros((3,H,W),'uint8');Q=np.full((H,W),255,'uint8');L=threading.Lock();done=[0,0]
def one(t):
  z,b,s=t;c=[]
  try:
    for m in (9,7,8,6):
      ps=re.findall(r'<Prefix>([^<]+_L2A/)</Prefix>',get(f'{B}?list-type=2&delimiter=/&prefix=sentinel-s2-l2a-cogs/{z}/{b}/{s}/2025/{m}/'))
      for p in ps:
        try:j=json.loads(get(B+p+p.split('/')[-2]+'.json'))['properties']
        except Exception:continue
        c.append((j.get('eo:cloud_cover',100)+.4*j.get('s2:nodata_pixel_percentage',0),j.get('s2:nodata_pixel_percentage',0),p))
      if not ps and m==7:break
      if c and min(c)[0]<1.5:break
    c.sort()
    for sc,n,p in c[:1 if c and c[0][1]<3 else 3]:
      if sc>70:continue
      with rasterio.open(B+p+'TCI.tif',overview_level=3) as d:
        l,bo,r,to=rasterio.warp.transform_bounds(d.crs,'EPSG:4326',*d.bounds)
        x0=max(0,int((l-bb[0])/(bb[2]-bb[0])*W));x1=min(W,int((r-bb[0])/(bb[2]-bb[0])*W)+2);y0=max(0,int((bb[3]-to)/(bb[3]-bb[1])*H));y1=min(H,int((bb[3]-bo)/(bb[3]-bb[1])*H)+2)
        if x1-x0<2 or y1-y0<2:return
        fx=lambda x:bb[0]+x/W*(bb[2]-bb[0]);fy=lambda y:bb[3]-y/H*(bb[3]-bb[1])
        with WarpedVRT(d,crs='EPSG:4326',transform=from_bounds(fx(x0),fy(y1),fx(x1),fy(y0),x1-x0,y1-y0),width=x1-x0,height=y1-y0,resampling=Resampling.average,nodata=0) as v:a=v.read()
      q=min(254,int(sc))
      with L:
        o=Q[y0:y1,x0:x1];k=(a.max(0)>0)&(o>q);A[:,y0:y1,x0:x1][:,k]=a[:,k];o[k]=q;done[1]+=1
  except Exception as e:
    pass
  finally:
    done[0]+=1
    if done[0]%150==0:print(done,time.strftime('%X'),flush=True)
import rasterio.warp
with P(48) as ex:list(ex.map(one,T))
np.save('/tmp/art/usa.npy',A);print('cover',(A.max(0)>0).mean(),W,H,flush=True)
