import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(__file__)))
from PIL import Image
import petart as A

poses = [
    {"eyes":"open","mouth":"smile","arm_l":"down","arm_r":"down"},
    {"eyes":"wink_r","mouth":"grin","arm_l":"down","arm_r":"wave","hand_r":"point"},
    {"eyes":"blink","mouth":"smile","arm_l":"down","arm_r":"down"},
]
zoom = 6
sheet = Image.new("RGBA", (A.W*zoom*len(poses), A.H*zoom), (226,240,255,255))
for i,p in enumerate(poses):
    fr = A.render(p)
    big = fr.resize((A.W*zoom, A.H*zoom), Image.NEAREST)
    sheet.alpha_composite(big, (i*A.W*zoom, 0))
sheet.save(os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))), "assets", "pixel", "xiaojingtong-pet", "preview", "base.png"))
print("saved")
