from pathlib import Path
from PIL import Image, ImageDraw, ImageFilter, ImageChops, PngImagePlugin
from hashlib import sha256
import json

base_path = Path('室内背景请求复审版/已审长卷原件.png')
original_data = base_path.read_bytes()
tagged = Image.open(base_path)
base = tagged.convert('RGB')
raw_path = Path('室内背景正式回图/局部回图.png')
raw = Image.open(raw_path).convert('RGB')
box = (0, 130, 2171, 595)
scope = (0, 0, 1961, 420)
trimmed = raw.crop(box)
assert abs(trimmed.width / trimmed.height / (1961 / 420) - 1) < 0.002
replacement = trimmed.resize((1961, 420), Image.Resampling.LANCZOS)
protected = Image.new('L',(1961,420))
pen = ImageDraw.Draw(protected)
silhouettes = [
    [(153,420),(161,403),(177,401),(210,406),(236,421)],
    [(286,419),(284,400),(304,374),(361,375),(369,349),(365,321),(375,302),(397,289),(418,286),(436,306),(438,327),(436,346),(450,357),(462,390),(468,420)],
    [(504,420),(502,356),(511,312),(516,257),(540,235),(570,225),(618,216),(692,216),(714,228),(729,250),(735,292),(739,346),(740,385),(727,420)],
    [(703,420),(720,404),(741,402),(765,405),(781,420)],
    [(783,420),(785,398),(802,388),(795,371),(793,343),(800,321),(817,308),(840,297),(863,306),(883,322),(888,340),(883,359),(893,381),(904,405),(908,420)],
    [(905,420),(901,352),(917,342),(933,325),(961,321),(992,310),(1014,298),(1023,282),(1032,263),(1026,233),(1035,214),(1050,202),(1070,202),(1091,212),(1101,229),(1098,249),(1105,272),(1117,295),(1125,287),(1145,284),(1156,290),(1160,319),(1183,344),(1198,353),(1198,369),(1213,381),(1226,420)],
    [(1197,420),(1209,391),(1230,377),(1226,362),(1216,351),(1218,324),(1229,305),(1255,291),(1277,298),(1299,313),(1305,337),(1302,350),(1322,366),(1337,390),(1351,420)],
    [(1315,420),(1315,330),(1332,324),(1343,309),(1367,299),(1398,296),(1418,277),(1438,267),(1457,250),(1456,236),(1447,221),(1449,200),(1461,182),(1480,178),(1500,177),(1511,190),(1516,209),(1511,222),(1521,238),(1538,245),(1554,267),(1559,289),(1574,287),(1584,278),(1602,277),(1621,289),(1627,315),(1656,327),(1687,333),(1700,349),(1699,376),(1697,420)],
    [(1671,420),(1686,394),(1713,369),(1738,355),(1740,339),(1734,329),(1732,309),(1740,286),(1756,272),(1774,268),(1800,278),(1809,292),(1816,322),(1811,337),(1823,350),(1844,362),(1860,382),(1867,413),(1880,420)],
]
for points in silhouettes:
    pen.polygon(points,fill=255)
protected = protected.filter(ImageFilter.MaxFilter(9)).filter(ImageFilter.GaussianBlur(4))
mask = ImageChops.invert(protected)
for y in range(382,420):
    row = mask.crop((0,y,1961,y+1)).point(lambda v: round(v * (419-y) / 37))
    mask.paste(row,(0,y))
# Restore the returned background between foreground silhouettes, including
# the old shoppers formerly standing by the cabinets and beside the pillar.
clean = Image.new('L',mask.size)
d = ImageDraw.Draw(clean)
d.polygon([(1165,234),(1446,235),(1453,259),(1430,270),(1422,282),(1398,288),(1374,292),(1346,298),(1326,309),(1308,320),(1298,318),(1288,300),(1263,289),(1230,293),(1215,309),(1185,317),(1166,298)],fill=255)
d.polygon([(1310,239),(1450,239),(1450,268),(1425,279),(1416,295),(1408,302),(1392,302),(1381,307),(1367,309),(1358,316),(1347,325),(1335,326),(1324,320),(1310,310)],fill=255)
clean = clean.filter(ImageFilter.GaussianBlur(3))
mask = ImageChops.lighter(mask,clean)
out = base.copy()
out.paste(replacement,(0,0),mask)
assert out.size==(1961,802)
assert ImageChops.difference(out.crop((0,420,1961,802)),base.crop((0,420,1961,802))).getbbox() is None
diff=ImageChops.difference(out.crop(scope),base.crop(scope))
assert ImageChops.multiply(diff,mask.point(lambda v: 0 if v else 255).convert('RGB')).getbbox() is None
pnginfo=PngImagePlugin.PngInfo()
for name,value in tagged.text.items():
    pnginfo.add_itxt(name,value)
options={k:tagged.info[k] for k in ('icc_profile','dpi','exif') if k in tagged.info}
target=Path('场馆背景合成.png')
out.save(target,pnginfo=pnginfo,**options)
mask.save('场馆背景合成遮罩.png')
record={'base_sha256':sha256(original_data).hexdigest(),'returned_sha256':sha256(raw_path.read_bytes()).hexdigest(),'returned_crop':box,'scope':scope,'output_sha256':sha256(target.read_bytes()).hexdigest(),'changed_bbox':diff.getbbox(),'preserved_outside':True}
Path('场馆背景合成记录.json').write_text(json.dumps(record,ensure_ascii=False,indent=2)+chr(10))
out.thumbnail((1510,800))
out.save('场馆背景合成预览.jpg',quality=94)
print(record)
