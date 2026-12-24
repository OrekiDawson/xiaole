import sys, os, time, traceback
sys.path.insert(0, os.path.dirname(__file__))
import anims
out = os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))), "assets", "pixel", "xiaojingtong-pet", "preview")
t0=time.time()
for name, fn, title, role in anims.ANIMS:
    try:
        frames, loop = fn()
        print(f"{name:14s} {len(frames):2d} frames  {sum(ms for _,ms in frames):5d}ms  loop={loop}  {title}")
    except Exception as e:
        print("ERROR", name, repr(e)); traceback.print_exc()
print("elapsed", round(time.time()-t0,1))
