from pathlib import Path
import argparse

SCENE = Path(__file__).resolve().parent
parser = argparse.ArgumentParser()
parser.add_argument('output', type=Path)
output_dir = parser.parse_args().output.resolve()
output_dir.mkdir(parents=True, exist_ok=True)
from PIL import Image, ImageDraw, ImageFilter
import numpy as np
p=Path(SCENE / 'study-reading-01.png')
with Image.open(p) as source:
 im=source.convert('RGB'); icc=source.info.get('icc_profile')
box=(801,65,1664,803); src=im.crop(box); w,h=src.size
mask=Image.new('L',src.size)
outline=[(805,145),(1663,68),(1663,796),(1495,798),(1390,793),(1250,797),(920,801),(835,794),(833,633),(817,613),(815,542),(801,441)]
ImageDraw.Draw(mask).polygon([(x-box[0],y-box[1]) for x,y in outline],fill=255)
mask=mask.filter(ImageFilter.GaussianBlur(4))
# Recover the neighboring wall's low-frequency sunlight and add paper texture sampled above the frame.
y,x=np.ogrid[box[1]:box[3],box[0]:box[2]]
x_norm=(x-box[0])/w
shade=np.broadcast_to(np.array([230,215,201.]),(h,w,3)).copy()
shade += np.minimum(1,(y-65)/750)[...,None]*np.array([1.,2.,1.])
shade += x_norm[...,None]*np.array([-3.,-2.,0.])
light=np.clip((y-(0.62*x-18))/38,0,1)*(1-.32*x_norm)
shade += light[...,None]*np.array([19.,22.,21.])
paper=im.crop((470,0,1333,80)).convert('L'); paper_grain=np.asarray(paper,dtype=np.float32)-np.asarray(paper.filter(ImageFilter.GaussianBlur(3)),dtype=np.float32)
for begin in range(0,h,80):
 strip=paper_grain if begin//80%2==0 else paper_grain[::-1,:]
 shade[begin:begin+80] += np.clip(strip[:min(80,h-begin)],-8,8)[...,None]
patch=Image.fromarray(np.uint8(np.rint(np.clip(shade,0,255))))
out=im.copy(); out.paste(patch,box[:2],mask)
out.save(output_dir / 'study-reading-01-clean-wall.png',icc_profile=icc)
full_mask=Image.new('L',im.size);full_mask.paste(mask,box[:2]);full_mask.save(output_dir / 'study-reading-01-wall-mask.png')
