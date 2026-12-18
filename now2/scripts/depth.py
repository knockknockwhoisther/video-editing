"""Monocular depth (Depth Anything V2 small, ONNX, CPU) for every frame of a shot -> float16 memmap (T,270,480) of
relative inverse depth (larger = nearer), temporally smoothed. Used to place time in depth."""
import numpy as np, cv2, onnxruntime as ort, sys, os, time
sys.path.insert(0, '/home/user/video-editing/now/scripts'); import vol
D = '/home/user/video-editing/now2/build/depth'; os.makedirs(D, exist_ok=True)
so = ort.SessionOptions(); so.intra_op_num_threads = 4
sess = ort.InferenceSession('/home/user/video-editing/now2/models/da2s.onnx', so, providers=['CPUExecutionProvider'])
MEAN = np.array([0.485, 0.456, 0.406], np.float32); STD = np.array([0.229, 0.224, 0.225], np.float32)
def infer(rgb, w=518, h=294):
    x = cv2.resize(rgb, (w, h), interpolation=cv2.INTER_AREA).astype(np.float32) / 255; x = ((x - MEAN) / STD).transpose(2, 0, 1)[None]
    d = sess.run(None, {'pixel_values': x})[0][0]; return cv2.resize(d, (480, 270), interpolation=cv2.INTER_CUBIC)
def shot(name, step=1):
    V = vol.load(name); T = len(V); out = np.lib.format.open_memmap(f'{D}/{name}.npy', 'w+', np.float16, (T, 270, 480))
    t0 = time.time()
    for i in range(T): out[i] = infer(np.asarray(V[i]))
    a = out[:].astype(np.float32)
    a = a / np.percentile(a, 99.5, axis=(1, 2), keepdims=True)                     # per-frame scale normalisation
    k = np.array([1, 2, 3, 2, 1], np.float32); k /= k.sum()                         # temporal smoothing (flicker)
    pad = np.concatenate([a[:1], a[:1], a, a[-1:], a[-1:]]); a = sum(k[j] * pad[j:j + T] for j in range(5))
    out[:] = a.astype(np.float16); out.flush(); print(name, T, f'{time.time() - t0:.0f}s')
if __name__ == '__main__':
    for n in sys.argv[1:]: shot(n)
