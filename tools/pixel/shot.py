import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from PIL import Image
import anims, petart as A
out = os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))), "assets", "pixel", "xiaojingtong-pet", "preview")
for spec in sys.argv[1:]:
    name, idx = spec.split(":")
    idx = int(idx)
    fn = [f for n,f,_,_ in anims.ANIMS if n == name][0]
    frames, loop = fn()
    im = frames[idx % len(frames)][0]
    Z = 6
    big = im.resize((A.W*Z, A.H*Z), Image.NEAREST)
    bg = Image.new("RGBA", big.size, (222,238,255,255))
    bg.alpha_composite(big)
    bg.save(os.path.join(out, "single_%s_%s.png" % (name, idx)))
    print("saved", name, idx, "bbox", im.getbbox())

