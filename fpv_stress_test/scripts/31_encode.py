"""Encode deliverables from the 4K PNG frames + mastered audio.
 - renders/master/ZINDAGI_master_3840x2160_prores422hq.mov  (ProRes 422 HQ + 24-bit PCM; local, too large for git)
 - renders/ZINDAGI_4K_delivery.mp4   (H.264 High, 3840x2160, capped bitrate, AAC 320k)
 - renders/ZINDAGI_1080p_delivery.mp4 (H.264 High, 1920x1080, AAC 320k)"""
import subprocess, os, time, json
import zcore as Z, film
R = Z.ROOT; fr_dir = f'{R}/build/FINAL_4K/frames'; NF = film.LAST + 1; aud = f'{R}/build/audio/mix_master.wav'
os.makedirs(f'{R}/renders/master', exist_ok=True)
inp = ['-framerate', '24000/1001', '-start_number', '0', '-i', f'{fr_dir}/%05d.png', '-i', aud]
col = ['-color_primaries', 'bt709', '-color_trc', 'bt709', '-colorspace', 'bt709']
dur = f'{NF / Z.FPS:.4f}'
jobs = {
 'master': ['ffmpeg', '-v', 'error', '-y', *inp, '-frames:v', str(NF), '-c:v', 'prores_ks', '-profile:v', '3', '-vendor', 'apl0', '-pix_fmt', 'yuv422p10le', *col,
            '-c:a', 'pcm_s24le', '-t', dur, f'{R}/renders/master/ZINDAGI_master_3840x2160_prores422hq.mov'],
 '4k': ['ffmpeg', '-v', 'error', '-y', *inp, '-frames:v', str(NF), '-c:v', 'libx264', '-preset', 'slow', '-crf', '16', '-maxrate', '15M', '-bufsize', '30M',
        '-pix_fmt', 'yuv420p', '-profile:v', 'high', *col, '-c:a', 'aac', '-b:a', '320k', '-t', dur, '-movflags', '+faststart', f'{R}/renders/ZINDAGI_4K_delivery.mp4'],
 '1080': ['ffmpeg', '-v', 'error', '-y', *inp, '-frames:v', str(NF), '-vf', 'scale=1920:1080:flags=lanczos', '-c:v', 'libx264', '-preset', 'slow', '-crf', '17',
          '-maxrate', '9M', '-bufsize', '18M', '-pix_fmt', 'yuv420p', '-profile:v', 'high', *col, '-c:a', 'aac', '-b:a', '320k', '-t', dur, '-movflags', '+faststart',
          f'{R}/renders/ZINDAGI_1080p_delivery.mp4'],
}
log = {}
for k, cmd in jobs.items():
    t = time.time(); subprocess.run(cmd, check=True); log[k] = round(time.time() - t, 1); print(k, log[k], 's')
json.dump(log, open(f'{R}/build/encode_times.json', 'w'))
