from pathlib import Path
from PIL import Image, ImageOps

materials = Path(__file__).resolve().parent
scene = materials.parents[2] / '小乐的小书桌'
versions = (
    '剪出一片绿叶',
    '把绿叶轻轻展开',
    '让纸树站起来',
    '看，我的小树',
)
for name in versions:
    with Image.open(scene / f'{name}.png') as im:
        im.resize((1184, 888), Image.Resampling.LANCZOS).save(scene / f'{name}.webp', quality=88, method=6)

# 姿势校样取自同版原画，保留原本的手部、工具与成品接触关系。
boxes=((760,950,1580,1530),(740,995,1500,1735),(855,580,1715,1480),(1000,705,1655,1485))
proof=Image.new('RGB',(1596,1416),'#f3ecdd')
for i, (name,box) in enumerate(zip(versions,boxes)):
    with Image.open(scene/f'{name}.png') as source:
        crop=ImageOps.contain(source.crop(box),(766,680),Image.Resampling.LANCZOS)
    proof.paste(crop,((i%2)*798 + (798-crop.width)//2, (i//2)*708 + (708-crop.height)//2))
proof.save(materials/'窗边手工课-关键姿势校样-01.webp',quality=92,method=6)

# 共享校样保留成品像素，供家庭手工取用色泽、折痕和同一底盒。
with Image.open(scene/'看，我的小树.png') as source:
    tree = source.crop((1065,738,1628,1475))
    leaf = source.crop((824,1464,1310,1656))
reference = Image.new('RGB',(587,965),'#f3ecdd')
reference.paste(tree,((587-tree.width)//2,12))
reference.paste(leaf,((587-leaf.width)//2,761))
reference.save(materials/'窗边手工课-纸叶与纸树成品参考-01.webp',quality=94,method=6)