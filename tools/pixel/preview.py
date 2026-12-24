import sys, os
sys.path.insert(0, os.path.dirname(__file__))
from PIL import Image
import anims, petart as A
out = os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))), "assets", "pixel", "xiaojingtong-pet", "preview")
which = sys.argv[1:] or [n for n,_,_,_ in anims.ANIMS]
Z = 3
for name, fn, title, role in anims.ANIMS:
    if name not in which: continue
    frames, loop = fn()
    imgs = [im for im,_ in frames]
    cols = min(len(imgs), 8) if len(imgs) <= 8 else min(len(imgs), 8)
    rows = (len(imgs)+cols-1)//cols
    cw, ch = A.W*Z, A.H*Z
    sheet = Image.new("RGBA", (cols*cw, rows*ch), (222,238,255,255))
    for k,im in enumerate(imgs):
        big = im.resize((cw,ch), Image.NEAREST)
        sheet.alpha_composite(big, ((k%cols)*cw, (k//cols)*ch))
    p = os.path.join(out, "anim_%s.png" % name)
    sheet.save(p)
    print("saved", name, len(imgs))
