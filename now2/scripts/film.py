"""NOW IS A SURFACE (V2). One film, five sequences in one world, cut to the song's phrases (bars of 2.26 s):
  0-325      B  the environment loses its present        sparse phrase -> full phrase (the depth front at 190)
  325-695    A  time becomes physical                    full phrase; bass break 587-695: time decelerates to a stop
  695-908    C  the image rebuilds itself                hit at 119.56 s; sparse phrase
  908-1127   D  typography becomes time                  full phrase returns at 128.47 s
  1127-1335  E  the impossible reveal                    full phrase -> silence (144.08 s) -> downbeat 146.31 s
  1335-1440  the causeway in the present; hard stop; title"""
import numpy as np, sys, os, cv2
import core as C, look as L
import seqA, seqB, seqC, seqD, seqE
sys.path.insert(0, '/home/user/video-editing/should_not_exist/common'); import sx
NF = 1480; NSTOP = 1440
@__import__('functools').lru_cache(maxsize=1)
def title():
    m1 = sx.text_mask('NOW IS A SURFACE', '/mnt/skills/examples/canvas-design/canvas-fonts/InstrumentSans-Regular.ttf', 46, tracking=14)
    img = np.zeros((1080, 1920, 3), np.float32); h, w = m1.shape; y0, x0 = 540 - h // 2, 960 - w // 2
    img[y0:y0 + h, x0:x0 + w] = m1[..., None] * np.array([0.92, 0.9, 0.86], np.float32); return img
def frame(n):
    if n < seqA.N0: return seqB.frame(n)
    if n < seqC.N0: return seqA.frame(n)
    if n < seqD.N0: return seqC.frame(n)
    if n < seqE.N0: return seqD.frame(n)
    if n < NSTOP: return seqE.frame(n)
    if n < NSTOP + 8: return np.zeros((1080, 1920, 3), np.float32)
    a = C.smooth(NSTOP + 8, NSTOP + 20, n) * (1 - C.smooth(NF - 10, NF - 1, n))
    return L.grain(title() * a, n, 0.01).clip(0, 1)
if __name__ == '__main__':
    a, b = (int(sys.argv[1]), int(sys.argv[2])) if len(sys.argv) > 2 else (0, NF - 1)
    sx.render('/home/user/video-editing/now2/build/frames', range(a, b + 1), frame, workers=int(os.environ.get('WORKERS', 4)))
