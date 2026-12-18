"""Shared helpers for the five 'should not exist' prototypes (1920x1080, 23.976 fps).
Source frames come from the Miami FPV 1080p frame cache; music is the user's song."""
import numpy as np, cv2, os, time, subprocess, functools, soundfile as sf
from PIL import Image, ImageDraw, ImageFont
W, H, FPS = 1920, 1080, 24000 / 1001
SRC = '/home/user/video-editing/fpv_stress_test/cache/src1k'
SONG = '/home/user/video-editing/fpv_stress_test/source/music/Zindagi Meri Dance Dance (From _Daddy_)_spotdown.org.mp3'
SONG48 = '/home/user/video-editing/fpv_stress_test/build/audio/song_full_48k.wav'
SRC_AUDIO = '/home/user/video-editing/fpv_stress_test/cache/src_audio.wav'
FONTS = '/mnt/skills/examples/canvas-design/canvas-fonts'
SR = 48000
def ease(x): x = min(max(x, 0.0), 1.0); return x * x * (3 - 2 * x)
def ease5(x): x = min(max(x, 0.0), 1.0); return x * x * x * (x * (x * 6 - 15) + 10)
def fr(t): return int(round(t * FPS))
@functools.lru_cache(maxsize=96)
def _src(i): return cv2.imread(f'{SRC}/f{int(min(max(i, 0), 1279)):05d}.jpg')[:, :, ::-1].astype(np.float32) / 255
def src(i): return _src(int(round(i))).copy()
@functools.lru_cache(maxsize=1)
def song48():
    x, _ = sf.read(SONG48); return x
def song(t0, dur):
    x = song48(); return x[int(t0 * SR):int((t0 + dur) * SR)].copy()
@functools.lru_cache(maxsize=1)
def src_audio():
    x, sr = sf.read(SRC_AUDIO); return x
@functools.lru_cache(maxsize=64)
def font(name, size): return ImageFont.truetype(name if name.startswith('/') else f'{FONTS}/{name}', size)
def text_mask(txt, fname, size, tracking=0):
    f = font(fname, size); w = int(f.getlength(txt) + tracking * len(txt)) + size; h = int(size * 1.6)
    im = Image.new('L', (w, h), 0); d = ImageDraw.Draw(im); x = size // 2
    if tracking:
        for ch in txt: d.text((x, size * 0.2), ch, font=f, fill=255); x += f.getlength(ch) + tracking
    else: d.text((x, size * 0.2), txt, font=f, fill=255)
    a = np.asarray(im, np.float32) / 255; ys, xs = np.nonzero(a > 0.01)
    return a[max(0, ys.min() - 2):ys.max() + 3, max(0, xs.min() - 2):xs.max() + 3] if len(ys) else a
def stamp(img, mask, x, y, col, alpha=1.0, anchor='mm'):
    h, w = mask.shape; x0 = int(x - (w / 2 if anchor[0] == 'm' else (w if anchor[0] == 'r' else 0))); y0 = int(y - (h / 2 if anchor[1] == 'm' else (h if anchor[1] == 'b' else 0)))
    xa, ya, xb, yb = max(0, x0), max(0, y0), min(img.shape[1], x0 + w), min(img.shape[0], y0 + h)
    if xa >= xb or ya >= yb: return img
    a = mask[ya - y0:yb - y0, xa - x0:xb - x0, None] * alpha
    img[ya:yb, xa:xb] = img[ya:yb, xa:xb] * (1 - a) + np.asarray(col, np.float32) * a; return img
def grain(img, n, amt=0.02, size=1):
    r = np.random.default_rng(n * 31 + 7).standard_normal((H // size, W // size)).astype(np.float32)
    if size > 1: r = cv2.resize(r, (W, H), interpolation=cv2.INTER_LINEAR)
    return img + r[..., None] * amt
def render(outdir, frames, fn, workers=4):
    os.makedirs(outdir, exist_ok=True); todo = [n for n in frames if not os.path.exists(f'{outdir}/{n:05d}.png')]; t0 = time.time(); pids = []
    for k in range(workers):
        ch = todo[k::workers]
        if not ch: continue
        pid = os.fork()
        if pid == 0:
            try:
                for n in ch:
                    im = (np.clip(fn(n), 0, 1) * 255 + 0.5).astype(np.uint8)
                    cv2.imwrite(f'{outdir}/{n:05d}.tmp.png', im[:, :, ::-1], [cv2.IMWRITE_PNG_COMPRESSION, 1]); os.replace(f'{outdir}/{n:05d}.tmp.png', f'{outdir}/{n:05d}.png')
            finally: os._exit(0)
        pids.append(pid)
    for p in pids: os.waitpid(p, 0)
    dt = time.time() - t0; print(f'rendered {len(todo)} frames in {dt:.0f}s'); return dt
def encode(outdir, wav, mp4, nframes, lufs=-14):
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-framerate', '24000/1001', '-i', f'{outdir}/%05d.png', '-i', wav, '-frames:v', str(nframes),
        '-c:v', 'libx264', '-profile:v', 'main', '-level:v', '4.0', '-preset', 'slow', '-crf', '18', '-maxrate', '10M', '-bufsize', '20M', '-pix_fmt', 'yuv420p',
        '-c:a', 'aac', '-b:a', '256k', '-af', f'loudnorm=I={lufs}:TP=-1.0', '-ar', '48000', '-t', f'{nframes / FPS:.3f}', '-movflags', '+faststart', mp4], check=True)
def write_wav(path, x): sf.write(path, (x / max(1e-9, np.abs(x).max()) * 0.89).astype(np.float32), SR, subtype='FLOAT')
