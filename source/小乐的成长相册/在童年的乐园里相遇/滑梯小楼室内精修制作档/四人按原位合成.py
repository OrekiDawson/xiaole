from pathlib import Path
from PIL import Image, ImageChops, ImageDraw, ImageFilter
from hashlib import sha256
import json, struct

original_path = Path('室内背景请求复审版/已审长卷原件.png')
original = Image.open(original_path).convert('RGB')
scene = Image.open('场馆背景合成.png').convert('RGB')
result = scene.copy()
union = Image.new('L',original.size)
patch_records = []
batch_box = (888,117,1961,766)
batch = Path('四阶段和座舱正式回图/局部回图.png')

def paste(path,scope,polys,blur):
    patch = Image.open(path).convert('RGB')
    size = (scope[2]-scope[0],scope[3]-scope[1])
    patch = patch.resize(size,Image.Resampling.LANCZOS)
    mask = Image.new('L',size)
    draw = ImageDraw.Draw(mask)
    for polygon in polys:
        draw.polygon([(x-scope[0],y-scope[1]) for x,y in polygon],fill=255)
    mask=mask.filter(ImageFilter.GaussianBlur(blur))
    new_mask=Image.new('L',original.size)
    new_mask.paste(mask,scope[:2])
    union.paste(ImageChops.lighter(union,new_mask))
    result.paste(patch,scope[:2],mask)
    patch_records.append({'raw_sha256':sha256(path.read_bytes()).hexdigest(),'scope':scope,'mask_bbox':new_mask.getbbox()})

paste(batch,batch_box,[
    [(1040,215),(1057,208),(1074,208),(1092,217),(1098,234),(1098,249),(1094,259),(1108,271),(1110,291),(1102,304),(1083,305),(1061,293),(1042,283),(1034,259),(1032,240)],
    [(1005,325),(1021,313),(1047,315),(1098,324),(1121,339),(1138,356),(1123,402),(1095,424),(1062,433),(1034,431),(1026,416),(1041,393),(1047,377),(1028,357),(1005,345)],
    [(1748,287),(1764,269),(1785,267),(1810,279),(1825,298),(1828,315),(1820,334),(1841,350),(1864,365),(1879,412),(1876,448),(1872,495),(1855,524),(1845,549),(1830,577),(1832,606),(1824,627),(1768,636),(1723,624),(1716,599),(1725,560),(1723,530),(1716,502),(1696,494),(1680,476),(1680,448),(1698,430),(1713,414),(1722,380),(1733,353),(1742,338),(1742,318)],
],5)

paste(Path('大学双座正式回图/局部回图.png'),(1278,152,1710,500),[
    [(1462,187),(1476,176),(1492,174),(1510,178),(1520,195),(1518,219),(1531,233),(1549,246),(1559,272),(1554,299),(1557,307),(1573,306),(1584,290),(1605,288),(1621,297),(1634,313),(1641,329),(1664,335),(1682,340),(1690,352),(1675,368),(1650,368),(1681,392),(1685,408),(1672,419),(1634,425),(1554,426),(1517,419),(1474,424),(1416,421),(1380,415),(1350,409),(1335,394),(1330,371),(1336,347),(1353,326),(1372,308),(1400,302),(1428,298),(1435,286),(1450,267),(1454,247),(1463,225),(1453,211)],
],5)
paste(Path('高中鲸座正式回图/局部回图.png'),(1056,267,1462,732),[
    [(1240,301),(1262,291),(1280,297),(1295,309),(1302,329),(1298,349),(1304,363),(1324,376),(1336,397),(1342,426),(1347,457),(1361,479),(1359,502),(1347,518),(1331,539),(1304,568),(1281,587),(1258,603),(1227,604),(1214,590),(1214,562),(1211,532),(1208,493),(1203,464),(1188,454),(1180,438),(1187,425),(1200,416),(1211,399),(1218,377),(1230,361),(1224,344),(1227,320)],
],5)

background_raw=Image.open('室内背景正式回图/局部回图.png').convert('RGB')
background_raw=background_raw.crop((0,130,2171,595)).resize((1961,420),Image.Resampling.LANCZOS)
shadow_mask=Image.new('L',(1961,420))
ImageDraw.Draw(shadow_mask).polygon([(1355,275),(1419,275),(1424,287),(1421,296),(1407,296),(1384,302),(1367,310),(1356,308)],fill=255)
shadow_mask=shadow_mask.filter(ImageFilter.GaussianBlur(2))
result.paste(background_raw,(0,0),shadow_mask)
expanded=Image.new('L',original.size)
expanded.paste(shadow_mask,(0,0))
union.paste(ImageChops.lighter(union,expanded))

def chunks(data):
    assert data[:8]==bytes((137,80,78,71,13,10,26,10))
    at=8
    while at<len(data):
        length, kind=struct.unpack_from('>I4s',data,at)
        stop=at+12+length
        assert stop<=len(data)
        yield kind,data[at:stop]
        at=stop

diff=ImageChops.difference(result,scene)
assert ImageChops.multiply(diff,union.point(lambda v:0 if v else 255).convert('RGB')).getbbox() is None
background_mask=Image.new('L',original.size)
background_mask.paste(Image.open('场馆背景合成遮罩.png'),(0,0))
overall_mask=ImageChops.lighter(background_mask,union)
assert ImageChops.multiply(ImageChops.difference(result,original),overall_mask.point(lambda v:0 if v else 255).convert('RGB')).getbbox() is None
assert ImageChops.difference(result.crop((820,335,865,377)),original.crop((820,335,865,377))).getbbox() is None
path = Path('在童年的乐园里相遇.png')
result.save(path)
raw=original_path.read_bytes()
old=list(chunks(raw)); new=list(chunks(path.read_bytes()))
assert old[0]==new[0]
data_chunks=[segment for kind,segment in new if kind==b'IDAT']
units=[]
for kind,segment in old:
    if kind==b'IDAT':
        units.extend(data_chunks)
        data_chunks.clear()
    else:
        units.append(segment)
path.write_bytes(raw[:8]+b''.join(units))
assert ImageChops.difference(result,Image.open(path).convert('RGB')).getbbox() is None
assert [unit for unit in old if unit[0]!=b'IDAT']==[unit for unit in chunks(path.read_bytes()) if unit[0]!=b'IDAT']
union.save('四阶段合成遮罩.png')
bundle={'original_sha256':sha256(raw).hexdigest(),'background_sha256':sha256(Path('场馆背景合成.png').read_bytes()).hexdigest(),'output_sha256':sha256(path.read_bytes()).hexdigest(),'dimensions':result.size,'regions':patch_records,'unchanged_outside_person_masks_from_background':True,'kept_non_idat_chunks':True}
Path('四阶段合成记录.json').write_text(json.dumps(bundle,ensure_ascii=False,indent=2)+chr(10))
result.thumbnail((1510,800))
result.save('整幅修订预览.jpg',quality=94)
print(bundle)
