import re,json,urllib.request as U,numpy as np,os,math
from concurrent.futures import ThreadPoolExecutor as P
import rasterio;from rasterio.vrt import WarpedVRT;from rasterio.enums import Resampling;from rasterio.transform import from_bounds
from PIL import Image,ImageFilter
os.environ['GDAL_DISABLE_READDIR_ON_OPEN']='EMPTY_DIR'
B='https://sentinel-cogs.s3.us-west-2.amazonaws.com/';bb=(-91.95,31.2,-87.4,34.25);W=1900;H=int(W*(bb[3]-bb[1])/(bb[2]-bb[0])/math.cos(math.radians(32.7)))
get=lambda u:U.urlopen(u,timeout=15).read().decode()
T=[f'15/R/{c}{r}' for c in 'XY' for r in 'QRV']+[f'15/S/{c}{r}' for c in 'XY' for r in 'RSTU']+[f'16/R/{c}{r}' for c in 'BCD' for r in 'UV']+[f'16/S/{c}{r}' for c in 'BCD' for r in 'ABCD']
def ls(a):
  try:return re.findall(r'<Prefix>([^<]+_L2A/)</Prefix>',get(f'{B}?list-type=2&delimiter=/&prefix=sentinel-s2-l2a-cogs/{a[0]}/2025/{a[1]}/'))
  except Exception:return []
def meta(p):
  try:
    j=json.loads(get(B+p+p.split('/')[-2]+'.json'))['properties'];return (j.get('eo:cloud_cover',100),j.get('s2:nodata_pixel_percentage',0),p)
  except Exception:return (999,100,p)
def rd(p):
  try:
    with rasterio.open(B+p+'TCI.tif',overview_level=2) as d,WarpedVRT(d,crs='EPSG:4326',transform=from_bounds(*bb,W,H),width=W,height=H,resampling=Resampling.bilinear,nodata=0) as v:return v.read()
  except Exception as e:print('no',p,str(e)[:80]);return None
with P(32) as ex:
  L=[x for l in ex.map(ls,[(t,m) for t in T for m in (9,10)]) for x in l];M=list(ex.map(meta,L))
by={}
for c,n,p in M:
  if c<12:by.setdefault('/'.join(p.split('/')[1:4]),[]).append((c+n*.15,c,n,p))
pick=[]
for k,v in by.items():
  v.sort();pick.append(v[0])
  if v[0][2]>5:pick+=v[1:3]
print(len(L),len(by),len(pick),flush=True)
pick.sort(key=lambda x:x[0])
A=np.zeros((3,H,W),'uint8')
with P(8) as ex:
  for a in ex.map(rd,[x[3] for x in pick]):
    if a is not None:
      m=(A.max(0)==0)&(a.max(0)>0);A[:,m]=a[:,m]
a=np.moveaxis(A,0,-1);valid=a.max(-1)>0;print('cover',valid.mean())
im=Image.fromarray(np.clip(((a/255.)**.88)*255,0,255).astype('uint8'))
y,x=np.mgrid[0:H,0:W];e=np.minimum(np.minimum(x,W-1-x)/W,np.minimum(y,H-1-y)/H);al=np.clip(e/.12,0,1);al=al*al*(3-2*al)
m=Image.fromarray((valid*255).astype('uint8')).filter(ImageFilter.MinFilter(9)).filter(ImageFilter.GaussianBlur(8));al=al*np.asarray(m)/255
im.putalpha(Image.fromarray((al*255).astype('uint8')));im.save('/tmp/art/wide.webp',quality=70,method=2);print(W,H,os.path.getsize('/tmp/art/wide.webp'))
im.convert('RGB').resize((950,H//2)).save('/tmp/t/wide.jpg')
