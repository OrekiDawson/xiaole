from pathlib import Path
import json, math
from PIL import Image, ImageDraw, ImageFilter
import numpy as np

root = Path(__file__).resolve().parent

def load_land_texture(path):
    geometry = json.loads(path.read_text(encoding='utf8'))
    texture_w, texture_h = 2160, 1080
    land = Image.new('L',(texture_w,texture_h))
    texture_draw = ImageDraw.Draw(land)
    for feature in geometry['features']:
        shape = feature['geometry']
        polygons = [shape['coordinates']] if shape['type']=='Polygon' else shape['coordinates']
        for polygon in polygons:
            for ring_index,ring in enumerate(polygon):
                points=[((lo+180)*texture_w/360, (90-la)*texture_h/180) for lo,la,*_ in ring]
                texture_draw.polygon(points,fill=255 if ring_index==0 else 0)
    land = np.asarray(land.filter(ImageFilter.GaussianBlur(0.7))) / 255.0
    return land, texture_w, texture_h


def main():
    land, texture_w, texture_h = load_land_texture(root / "land.geojson")
    width,height=880,1040
    cx,cy,rad=398,383,278
    layer=Image.new('RGBA',(width,height)); d=ImageDraw.Draw(layer)
    phi=math.radians(23.4); co,si=math.cos(phi),math.sin(phi)
    def ring_point(t,r):
        x=r*math.cos(t); y=r*math.sin(t)
        return (cx+co*x-si*y,cy+si*x+co*y)

    # Broad foot, socket and half-meridian ring are part of this independent prop.
    d.rounded_rectangle((303,680,512,876),radius=62,fill=(49,82,84,255))
    d.rounded_rectangle((318,686,486,874),radius=53,fill=(74,109,109,255))
    d.ellipse((168,803,647,982),fill=(42,72,79,255))
    d.ellipse((168,783,647,940),fill=(67,99,103,255))
    d.arc((178,790,636,933),178,338,fill=(119,147,142,220),width=6)
    d.polygon([ring_point(t,337) for t in np.linspace(-np.pi/2,np.pi/2,300)] + [ring_point(t,303) for t in np.linspace(np.pi/2,-np.pi/2,300)], fill=(51,87,86,255))
    d.polygon([ring_point(t,331) for t in np.linspace(-np.pi/2,np.pi/2,300)] + [ring_point(t,324) for t in np.linspace(np.pi/2,-np.pi/2,300)], fill=(116,147,141,255))
    for t in (-np.pi/2,np.pi/2):
        d.line([ring_point(t,275),ring_point(t,319)],fill=(58,91,91,255),width=25)
        x,y=ring_point(t,318); d.ellipse((x-16,y-16,x+16,y+16),fill=(96,128,121,255),outline=(52,84,84,255),width=4)

    y,x=np.mgrid[0:height,0:width].astype(float); xx=(x-cx)/rad; yy=(cy-y)/rad
    q=np.sqrt(xx*xx+yy*yy); zz=np.sqrt(np.maximum(0,1-q*q))
    # Undo the visible tilt, then recover latitude and longitude from the front hemisphere.
    e=co*xx-si*yy; n=si*xx+co*yy
    latitude0=math.radians(18); lon0=math.radians(58)
    lat=np.arcsin(np.clip(n*np.cos(latitude0)+zz*np.sin(latitude0),-1,1))
    lon=lon0+np.arctan2(e,zz*np.cos(latitude0)-n*np.sin(latitude0))
    latd=np.degrees(lat); lond=(np.degrees(lon)+180)%360-180
    u=np.clip(np.rint((lond+180)*texture_w/360).astype(int),0,texture_w-1); v=np.clip(np.rint((90-latd)*texture_h/180).astype(int),0,texture_h-1)
    m=land[v,u]
    latitude_color=np.minimum(abs(latd)/78,1)[...,None]
    sea=np.array([96,155,182])+latitude_color*np.array([14,9,1])
    ground=np.array([162,171,112])+latitude_color*np.array([-2,4,10])
    ground=ground+np.exp(-((latd-25)/16)**2)[...,None]*np.array([21,7,0]); rgb=sea*(1-m[...,None])+ground*m[...,None]
    lat_tick=np.abs((latd+15)%30-15)
    lon_tick=np.abs((lond+15)%30-15)*np.maximum(0.1,np.cos(lat))
    grid=np.maximum(np.exp(-(lat_tick/0.22)**2),np.exp(-(lon_tick/0.22)**2))*0.35
    rgb=rgb*(1-grid[...,None])+np.array([215,222,197])*grid[...,None]
    shade=(0.82+0.21*np.maximum(0,-0.44*xx+0.42*yy+0.79*zz)+0.03*zz-0.05*xx)[...,None]
    rng=np.random.default_rng(418); fine=rng.normal(0,1.8,(height,width)); coarse=np.asarray(Image.fromarray(rng.integers(62,193,(90,77),dtype=np.uint8)).resize((width,height),Image.Resampling.BICUBIC),dtype=float)
    noise=(fine+(coarse-128)*0.085)[...,None]
    sphere=np.dstack((np.clip(rgb*shade+noise,0,255),np.clip((1-q)*rad+0.5,0,1)*255)).astype(np.uint8)
    layer.alpha_composite(Image.fromarray(sphere,'RGBA'))
    stand=np.array(layer); outside=q>1.003; rgb_stand=stand[...,:3].astype(float); rgb_stand[outside]+=noise[outside]*0.8; stand[...,:3]=np.clip(rgb_stand,0,255)
    layer=Image.fromarray(stand,'RGBA'); layer.save(root/'globe-01.png')
    background=Image.new('RGBA',layer.size,(245,238,220,255)); background.alpha_composite(layer); background.convert('RGB').save(root/'globe-reference.png')



if __name__ == "__main__":
    main()
