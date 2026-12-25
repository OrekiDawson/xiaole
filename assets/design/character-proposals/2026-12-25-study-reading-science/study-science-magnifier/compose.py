from pathlib import Path
import argparse

SCENE = Path(__file__).resolve().parent
parser = argparse.ArgumentParser()
parser.add_argument('output', type=Path)
output_dir = parser.parse_args().output.resolve()
output_dir.mkdir(parents=True, exist_ok=True)
from PIL import Image, ImageDraw, ImageFilter
import numpy as np
with Image.open(SCENE / 'study-science-magnifier-01.png') as source:
 base=source.convert('RGB'); icc=source.info.get('icc_profile')
with Image.open(SCENE / 'study-science-optics-edit-01.png') as source:
 edit=source.convert('RGB').resize(base.size,Image.Resampling.LANCZOS)
mask=Image.new('L',base.size)
outline=((327,903),(367,878),(395,849),(460,822),(525,812),(580,805),(624,802),(661,812),(721,843),(746,867),(768,899),(824,926),(869,955),(864,998),(814,1021),(757,1008),(710,1024),(694,1057),(672,1077),(626,1080),(571,1070),(532,1051),(483,1042),(440,1040),(396,1030),(362,1018),(326,994))
ImageDraw.Draw(mask).polygon(outline,fill=255)
mask=mask.filter(ImageFilter.GaussianBlur(7))
result=Image.composite(edit,base,mask)
result.save(output_dir / 'study-science-magnifier-01-optics.png',icc_profile=icc)
mask.save(output_dir / 'study-science-magnifier-01-optics-mask.png')
