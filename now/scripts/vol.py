"""Time volumes: each shot as a solid block V[t, y, x, rgb] (uint8, 1920x1080), memory-mapped on disk so the four
render workers share one page cache. Built from the 1080p frame cache of the Miami FPV source."""
import numpy as np, cv2, os, sys
SRC = '/home/user/video-editing/fpv_stress_test/cache/src1k'; D = '/home/user/video-editing/now/build/vol'
SHOTS = {  # name: (first, last) source frames, all inside single camera takes
    'causeway': (1150, 1279), 'rider': (640, 700), 'rider2': (524, 573), 'dust': (773, 829), 'chase': (1020, 1112),
    'chicane': (90, 136), 'orbit': (50, 89), 'donut': (176, 210), 'stadium': (860, 945), 'spiral': (311, 374),
}
def path(n): return f'{D}/{n}.u8'
def build(n):
    a, b = SHOTS[n]; T = b - a + 1
    if os.path.exists(path(n)) and os.path.getsize(path(n)) == T * 1080 * 1920 * 3: return
    V = np.memmap(path(n), np.uint8, 'w+', shape=(T, 1080, 1920, 3))
    for i in range(T): V[i] = cv2.imread(f'{SRC}/f{a + i:05d}.jpg')[:, :, ::-1]
    V.flush(); print(n, T)
def load(n):
    a, b = SHOTS[n]; return np.memmap(path(n), np.uint8, 'r', shape=(b - a + 1, 1080, 1920, 3))
if __name__ == '__main__':
    for n in SHOTS: build(n)
