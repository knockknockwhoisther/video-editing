"""Subject mattes (BiRefNet-lite, ONNX, CPU): soft alpha for every frame of a shot -> uint8 (T,540,960).
Optionally restricted to a region of interest around the subject (crop -> 1024 -> alpha) for small subjects."""
import numpy as np, cv2, onnxruntime as ort, sys, os, time
sys.path.insert(0, '/home/user/video-editing/now/scripts'); import vol
D = '/home/user/video-editing/now2/build/matte'; os.makedirs(D, exist_ok=True)
so = ort.SessionOptions(); so.intra_op_num_threads = 4
sess = ort.InferenceSession('/home/user/video-editing/now2/models/birefnet.onnx', so, providers=['CPUExecutionProvider'])
MEAN = np.array([0.485, 0.456, 0.406], np.float32); STD = np.array([0.229, 0.224, 0.225], np.float32)
def alpha(rgb):
    x = cv2.resize(rgb, (1024, 1024), interpolation=cv2.INTER_AREA).astype(np.float32) / 255; x = ((x - MEAN) / STD).transpose(2, 0, 1)[None]
    a = sess.run(None, {'input_image': x})[0][0, 0]; a = 1 / (1 + np.exp(-a)); return a
def shot(name):
    V = vol.load(name); T = len(V); out = np.lib.format.open_memmap(f'{D}/{name}.npy', 'w+', np.uint8, (T, 540, 960)); t0 = time.time()
    for i in range(T):
        a = alpha(np.asarray(V[i])); out[i] = (cv2.resize(a, (960, 540), interpolation=cv2.INTER_LINEAR) * 255).astype(np.uint8)
    out.flush(); print(name, T, f'{time.time() - t0:.0f}s')
if __name__ == '__main__':
    for n in sys.argv[1:]: shot(n)
def shot_roi(name, cpos):
    """small subjects: matte a crop around the tracked position (crop side scales with the previous matte's size)."""
    V = vol.load(name); T = len(V); out = np.lib.format.open_memmap(f'{D}/{name}.npy', 'w+', np.uint8, (T, 540, 960)); t0 = time.time(); side = 420
    for i in range(T):
        rgb = np.asarray(V[i]); cx, cy = cpos[i]
        s = int(np.clip(side, 360, 1080)); w, h = min(1920, 2 * s), min(1080, int(s * 1.125))
        x0 = int(np.clip(cx - w / 2, 0, 1920 - w)); y0 = int(np.clip(cy - h / 2, 0, 1080 - h)); a = alpha(rgb[y0:y0 + h, x0:x0 + w])
        full = np.zeros((1080, 1920), np.float32); full[y0:y0 + h, x0:x0 + w] = cv2.resize(a, (w, h))
        out[i] = (cv2.resize(full, (960, 540), interpolation=cv2.INTER_AREA) * 255).astype(np.uint8)
        m = full > 0.5
        if m.sum() > 50:
            ys, xs = np.nonzero(m); side = max(np.ptp(xs), np.ptp(ys) * 1.7) * 2.2 + 200
            cpos[i + 1:] += (np.array([xs.mean(), ys.mean()]) - cpos[i])   # re-centre the track on the matte
    out.flush(); print(name, T, f'{time.time() - t0:.0f}s')
def shot_track(name, cpos, sizes):
    """matte inside a tight crop around a trusted track; keep the component nearest the track."""
    V = vol.load(name); T = len(V); out = np.lib.format.open_memmap(f'{D}/{name}.npy', 'w+', np.uint8, (T, 540, 960)); t0 = time.time()
    for i in range(T):
        rgb = np.asarray(V[i]); cx, cy = cpos[i]; s = int(np.clip(sizes[i] * 3.2, 260, 1080)); w, h = min(1920, int(s * 1.5)), min(1080, s)
        x0 = int(np.clip(cx - w / 2, 0, 1920 - w)); y0 = int(np.clip(cy - h / 2, 0, 1080 - h)); a = cv2.resize(alpha(rgb[y0:y0 + h, x0:x0 + w]), (w, h))
        n, lab, st, cen = cv2.connectedComponentsWithStats((a > 0.5).astype(np.uint8))
        if n > 1:
            d = [np.hypot(cen[j][0] + x0 - cx, cen[j][1] + y0 - cy) - 0.02 * st[j, 4] ** 0.5 for j in range(1, n)]; j = 1 + int(np.argmin(d))
            keep = cv2.dilate((lab == j).astype(np.uint8), np.ones((9, 9), np.uint8)).astype(np.float32); a = a * keep
        full = np.zeros((1080, 1920), np.float32); full[y0:y0 + h, x0:x0 + w] = a
        out[i] = (cv2.resize(full, (960, 540), interpolation=cv2.INTER_AREA) * 255).astype(np.uint8)
    out.flush(); print(name, T, f'{time.time() - t0:.0f}s', flush=True)
