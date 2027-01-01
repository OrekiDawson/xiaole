from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw, ImageFilter

from paint_globe import load_land_texture

root = Path(__file__).resolve().parent
# Reuse the same coastline mask as the independent globe's redraw.
land, texture_w, texture_h = load_land_texture(root / 'land.geojson')

original=Image.open(root/'study-globe-01.png').convert('RGB')
box=(1230,590,1750,1145)
patch=original.crop(box)
w,h=patch.size
y,x=np.mgrid[0:h,0:w].astype(float)
xx=(x-273.75)/218.8; yy=(284-y)/224.7
q=np.sqrt(xx*xx+yy*yy); zz=np.sqrt(np.maximum(0,1-q*q))
tilt=np.deg2rad(19); lon0=np.deg2rad(11); lat0=np.deg2rad(13)
e=np.cos(tilt)*xx-np.sin(tilt)*yy; n=np.sin(tilt)*xx+np.cos(tilt)*yy
lat=np.arcsin(np.clip(n*np.cos(lat0)+zz*np.sin(lat0),-1,1)); lon=lon0+np.arctan2(e,zz*np.cos(lat0)-n*np.sin(lat0))
latd=np.degrees(lat); lond=(np.degrees(lon)+180)%360-180
u=np.clip(np.rint((lond+180)*texture_w/360).astype(int),0,texture_w-1); v=np.clip(np.rint((90-latd)*texture_h/180).astype(int),0,texture_h-1)
m=land[v,u]
sea=np.array([86,143,174]); ground=np.array([157,164,108])+np.exp(-((latd-25)/17)**2)[...,None]*np.array([22,8,-1])
color=sea*(1-m[...,None])+ground*m[...,None]
lat_tick=np.abs((latd+15)%30-15); lon_tick=np.abs((lond+15)%30-15)*np.maximum(0.1,np.cos(lat))
grid=np.maximum(np.exp(-(lat_tick/0.24)**2),np.exp(-(lon_tick/0.23)**2))*0.31
color=color*(1-grid[...,None])+np.array([208,219,189])*grid[...,None]
light=np.clip(0.62*xx-0.10*yy+0.42*zz,-1,1)
intensity=1/(1+np.exp(-5.3*(light-0.34)))
color=color*(0.83+0.21*intensity)[...,None]+intensity[...,None]*np.array([40,35,25])
source_gray=np.asarray(patch.convert('L'),dtype=float)
texture=source_gray-np.asarray(patch.convert('L').filter(ImageFilter.GaussianBlur(1.1)),dtype=float)
color+=np.clip(texture,-7,7)[...,None]*0.65

# Preserve the full hand, including the colored contour of the touching fingertip.
keep=Image.new('L',(w,h)); d=ImageDraw.Draw(keep)
d.polygon([(0,283),(39,274),(71,264),(95,260),(111,259),(119,262),(124,268),(125,276),(122,285),(117,292),(105,298),(76,310),(52,322),(24,338),(0,347)],fill=255)
keep=np.asarray(keep.filter(ImageFilter.GaussianBlur(0.55)),dtype=float)/255
alpha=np.clip((1.0005-q)*180,0,1)*(1-keep)
layer=Image.fromarray(np.uint8(np.dstack((np.clip(color,0,255),alpha*255))),'RGBA')
original.paste(layer,box[:2],layer.getchannel('A')); original.save(root/'study-globe-composite-01.png')
original.crop((1215,575,1780,1150)).save(root/'globe-composite-detail.png')
