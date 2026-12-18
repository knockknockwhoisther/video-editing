# Render-time and performance report

Machine: 4 vCPU, 16 GB RAM, no GPU. Python 3.13 + NumPy/OpenCV (float32 pipeline), Pillow/raqm for type, FFmpeg 6.1. Rendering is parallelised with 4 forked workers on interleaved frames. It is resumable: existing PNGs are skipped and each frame is written atomically.

| Job | Frames | Resolution | Wall time | Per frame (wall) |
|---|---|---|---|---|
| Source decode → JPEG frame cache (4K + 1080) | 1,297 ×2 | 3840×2160 / 1920×1080 | ~2 min | — |
| Analysis proxy (all-intra 960×540) | 1,297 | 960×540 | 20 s | — |
| Frame metrics + optical flow + cut detection | 1,297 | 240×135 | 12 s | — |
| P1 prototype | 339 | 1920×1080 | 112 s | 0.33 s |
| Full 1080p proof (v1) | 1,041 | 1920×1080 | 272 s | 0.26 s |
| **Final 4K** | 1,041 | 3840×2160 | **901 s** | **0.87 s** |
| ProRes 422 HQ master encode | 1,041 | 4K | 234 s | |
| H.264 4K delivery (slow preset) | 1,041 | 4K | 307 s | |
| H.264 1080p delivery | 1,041 | 1080 | 141 s | |
| Sound design + mix + loudness master | 44 s audio | 48 kHz | 7 s | |

Memory: at 4K each worker held about 2.0–2.3 GB (a float32 4K frame is 100 MB). The source-frame and graded-frame LRU caches are reduced automatically at 4K (12 and 6 entries). Peak system use was about 9 GB of 16 GB; there was no swap.

The heaviest frames are those with optical-flow interpolation (slow motion via DIS flow at ¼ resolution, plus two full-resolution remaps), the stab page (up to 7 live windows), and the ring wipe (polar masks at 4K).

Disk: `build/` (4K and 1080 PNG frames) is about 12 GB and `cache/` is 0.5 GB. Both are regenerable and git-ignored.
