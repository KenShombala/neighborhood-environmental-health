import sys,re,json,urllib.request as U,numpy as np,os
from concurrent.futures import ThreadPoolExecutor as P
import rasterio;from rasterio.vrt import WarpedVRT;from rasterio.enums import Resampling;from rasterio.transform import from_bounds
from PIL import Image,ImageFilter
name,tile,lat,lon=sys.argv[1],sys.argv[2],float(sys.argv[3]),float(sys.argv[4])
B='https://sentinel-cogs.s3.us-west-2.amazonaws.com/';z,b,s=tile.split('/')
get=lambda u:U.urlopen(u,timeout=20).read().decode()
def ls(m):return re.findall(r'<Prefix>([^<]+_L2A/)</Prefix>',get(f'{B}?list-type=2&delimiter=/&prefix=sentinel-s2-l2a-cogs/{tile}/2025/{m}/'))
dx,dy=.15,.12;W=2850
H=int(2850*(dy/dx)/np.cos(np.radians(lat)))
bb=(lon-dx,lat-dy,lon+dx,lat+dy)
os.environ['GDAL_DISABLE_READDIR_ON_OPEN']='EMPTY_DIR'
sc2=['sentinel-s2-l2a-cogs/16/S/CA/2025/9/S2B_16SCA_20250918_1_L2A/','sentinel-s2-l2a-cogs/16/S/CB/2025/9/S2B_16SCB_20250918_0_L2A/','sentinel-s2-l2a-cogs/16/S/CB/2025/9/S2A_16SCB_20250918_1_L2A/','sentinel-s2-l2a-cogs/16/S/CA/2025/9/S2B_16SCA_20250918_0_L2A/']
a=None
for q in sc2:
  try:
   with rasterio.open(B+q+'TCI.tif') as d,WarpedVRT(d,crs='EPSG:4326',transform=from_bounds(*bb,W,H),width=W,height=H,resampling=Resampling.bilinear,nodata=0) as v:w=v.read();print(q,(w.max(0)>0).mean());a=w if a is None else np.where(a.max(0)>0,a,w)
  except Exception as e:print('no',q,e)
a=np.moveaxis(a,0,-1);valid=(a.max(-1)>0)
im=Image.fromarray(np.clip(((a/255.)**.88)*255,0,255).astype('uint8'))
y,x=np.mgrid[0:H,0:W];e=np.minimum(np.minimum(x,W-1-x)/W,np.minimum(y,H-1-y)/H)
al=np.clip(e/.09,0,1);al=al*al*(3-2*al)
m=Image.fromarray((valid*255).astype('uint8')).resize((W//8,H//8)).filter(ImageFilter.MinFilter(5)).filter(ImageFilter.GaussianBlur(5)).resize((W,H),Image.BILINEAR)
al=al*np.asarray(m)/255.
im.putalpha(Image.fromarray((al*255).astype('uint8')));im.save(f'/tmp/art/{name}.webp',quality=72,method=2)
print(name,bb,W,H,valid.mean().round(3),os.path.getsize(f'/tmp/art/{name}.webp'))
