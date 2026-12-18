"""Render a prototype range of the film timeline at the current ZSCALE, mux with the song (film clock).
usage: ZSCALE=0.5 python3 10_prototype.py NAME FIRST LAST"""
import sys, os, subprocess, importlib
import zcore as Z
name, a, b = sys.argv[1], int(sys.argv[2]), int(sys.argv[3])
import film
out = Z.render_range(name, range(a, b + 1), film.frame)
wav = f'{Z.ROOT}/build/{name}/song.wav'
t0 = a / Z.FPS; song_start = Z.SONG_OFFSET + t0
# song enters at film 1.00 s (song 178.20 s)
delay = max(0.0, 1.0 - t0); ss = max(song_start, 178.20)
subprocess.run(['ffmpeg', '-v', 'error', '-y', '-ss', f'{ss:.4f}', '-t', f'{(b - a + 1) / Z.FPS - delay:.4f}', '-i', Z.SONG,
                '-af', f'adelay={int(delay * 1000)}|{int(delay * 1000)},afade=t=in:d=0.02', '-ar', '48000', wav], check=True)
os.makedirs(f'{Z.ROOT}/prototypes', exist_ok=True)
mp4 = f'{Z.ROOT}/prototypes/{name}.mp4'
Z.encode(name, a, b - a + 1, mp4, audio=wav, crf=18)
print(mp4)
