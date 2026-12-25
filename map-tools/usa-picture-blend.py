import numpy as np,os
from PIL import Image,ImageFilter
Image.MAX_IMAGE_PIXELS=None
G=ImageFilter.GaussianBlur
a=np.load('/tmp/art/usa.npy');a=a if a.shape[-1]==3 else a.transpose(1,2,0)
H,W=a.shape[:2];e=Image.open('/tmp/art/earth.jpg').convert('RGB');ew,eh=e.size;print(ew,eh,W,H)
S=lambda lon:(lon+180)/360*ew;Y=lambda lat:(90-lat)/180*eh
base=e.transform((W,H),Image.EXTENT,(S(-126),Y(50.5),S(-65.5),Y(23.5)),Image.BICUBIC)
q=(W//4,H//4)
im=Image.fromarray(a);v=(a.max(2)>6)
vq=np.asarray(Image.fromarray((v*255).astype('uint8')).resize(q,Image.BOX).filter(G(3.5)),'f4')/255
lo=np.asarray(im.resize(q,Image.BOX).filter(G(3.5)),'f4')/np.maximum(vq,.2)[...,None]
bq=np.asarray(base.resize(q,Image.BOX).filter(G(2)),'f4')
gain=np.clip((bq+6)/(lo+6),.25,3)
water=((bq[...,2]>bq[...,0]*1.25)&(bq.sum(2)<230)).astype('uint8')*255
land=1-np.asarray(Image.fromarray(water).filter(G(1.5)),'f4')/255
out=np.empty((H,W,3),'uint8');up=lambda x:np.asarray(Image.fromarray(x.astype('f4')).resize((W,H),Image.BILINEAR))
vv=np.asarray(Image.fromarray((v*255).astype('uint8')).filter(ImageFilter.MinFilter(5)).filter(G(2)),'f4')/255
k=vv*up(land);B=np.asarray(base)
for i in range(3):
    h=a[...,i].astype('f4');d=(h+6)*up(gain[...,i])-6
    out[...,i]=np.clip(d*k+B[...,i]*(1-k),0,255)
o=Image.fromarray(out)
# feathered border so it melts into the globe picture
m=np.zeros((H,W),'uint8');m[60:-60,60:-60]=255;m=Image.fromarray(m).resize(q).filter(G(6)).resize((W,H))
o=o.convert('RGBA');o.putalpha(m);o.save('/tmp/art/usa.webp',quality=66,method=4);print(os.path.getsize('/tmp/art/usa.webp'))
j=o.convert('RGB');c=Image.new('RGB',(1500,1250));c.paste(j.resize((1500,850)));c.paste(j.crop((3300,1500,4050,1900)),(0,850));c.paste(j.crop((900,1100,1650,1500)),(750,850));c.save('usa.jpg')
