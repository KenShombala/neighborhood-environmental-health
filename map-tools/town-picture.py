import sys,re,json,urllib.request as U,numpy as np,os
from concurrent.futures import ThreadPoolExecutor as P
import rasterio;from rasterio.vrt import WarpedVRT;from rasterio.enums import Resampling;from rasterio.transform import from_bounds
from PIL import Image,ImageFilter
name,tile,lat,lon=sys.argv[1],sys.argv[2],float(sys.argv[3]),float(sys.argv[4])
B='https://sentinel-cogs.s3.us-west-2.amazonaws.com/';z,b,s=tile.split('/')
get=lambda u:U.urlopen(u,timeout=20).read().decode()
def ls(m):return re.findall(r'<Prefix>([^<]+_L2A/)</Prefix>',get(f'{B}?list-type=2&delimiter=/&prefix=sentinel-s2-l2a-cogs/{tile}/2025/{m}/'))
with P(8) as ex:
    sc=[x for l in ex.map(ls,[6,7,8,9]) for x in l]
    def meta(p):
        try:
            j=json.loads(get(B+p+p.split('/')[-2]+'.json'))['properties'];return (j.get('eo:cloud_cover',100)+j.get('s2:nodata_pixel_percentage',0),p)
        except Exception as e:return (999,p)
    cand=[c for c in sorted(ex.map(meta,sc)) if c[0]<8][:16]
    def cover(c):
        dx,dy=.36,.27
        with rasterio.open(B+c[1]+'TCI.tif') as d,WarpedVRT(d,crs='EPSG:4326',transform=from_bounds(lon-dx,lat-dy,lon+dx,lat+dy,90,70),width=90,height=70,nodata=0) as v:return float((v.read(1)>0).mean())
    cv=list(ex.map(cover,cand));top=max(cv);best=[c for c,f in zip(cand,cv) if f>top-.02][:1]
print(name,len(sc),best,flush=True)
dx,dy=.36,.27;W,H=2700,int(2700*dy/dx/np.cos(np.radians(lat))) if 0 else 2700*1
H=int(2700*(dy/dx)/np.cos(np.radians(lat)))
bb=(lon-dx,lat-dy,lon+dx,lat+dy)
os.environ['GDAL_DISABLE_READDIR_ON_OPEN']='EMPTY_DIR'
with rasterio.open(B+best[0][1]+'TCI.tif') as d,WarpedVRT(d,crs='EPSG:4326',transform=from_bounds(*bb,W,H),width=W,height=H,resampling=Resampling.bilinear,nodata=0) as v:a=v.read()
a=np.moveaxis(a,0,-1);valid=(a.max(-1)>0)
im=Image.fromarray(np.clip(((a/255.)**.88)*255,0,255).astype('uint8'))
y,x=np.mgrid[0:H,0:W];e=np.minimum(np.minimum(x,W-1-x)/W,np.minimum(y,H-1-y)/H)
al=np.clip(e/.09,0,1);al=al*al*(3-2*al)
m=Image.fromarray((valid*255).astype('uint8')).resize((W//8,H//8)).filter(ImageFilter.MinFilter(5)).filter(ImageFilter.GaussianBlur(5)).resize((W,H),Image.BILINEAR)
al=al*np.asarray(m)/255.
im.putalpha(Image.fromarray((al*255).astype('uint8')));im.save(f'/tmp/art/{name}.webp',quality=74,method=2)
print(name,bb,W,H,valid.mean().round(3),os.path.getsize(f'/tmp/art/{name}.webp'))
