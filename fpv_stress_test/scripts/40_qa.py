"""Technical QA on the final 4K PNG frames and the encoded deliveries.
Checks: frame count/fps/duration of each delivery, black frames, near-duplicate consecutive frames
(with the intentional holds listed), cut positions vs. beat grid, clipping (pixel and audio), audio loudness
and true peak, A/V duration match, drop sync (picture cut at the drop vs. the song's sub-bass onset)."""
import cv2, numpy as np, json, subprocess, soundfile as sf
import zcore as Z, film, film_a as A
R = Z.ROOT; NF = film.LAST + 1; rep = {}
def probe(p):
    o = json.loads(subprocess.run(['ffprobe', '-v', 'error', '-show_streams', '-show_format', '-of', 'json', p], capture_output=True, text=True).stdout)
    v = [s for s in o['streams'] if s['codec_type'] == 'video'][0]; a = [s for s in o['streams'] if s['codec_type'] == 'audio'][0]
    nb = subprocess.run(['ffprobe', '-v', 'error', '-count_frames', '-select_streams', 'v:0', '-show_entries', 'stream=nb_read_frames', '-of', 'csv=p=0', p], capture_output=True, text=True).stdout.strip()
    return dict(codec=v['codec_name'], w=v['width'], h=v['height'], fps=v['r_frame_rate'], frames=int(nb), v_dur=float(v.get('duration', 0)),
                a_codec=a['codec_name'], a_dur=float(a.get('duration', 0)), a_sr=a['sample_rate'], size_MB=round(int(o['format']['size']) / 1e6, 1),
                bitrate_Mbps=round(int(o['format']['bit_rate']) / 1e6, 2))
for name in ('renders/master/ZINDAGI_master_3840x2160_prores422hq.mov', 'renders/ZINDAGI_4K_delivery.mp4', 'renders/ZINDAGI_1080p_delivery.mp4'):
    rep[name] = probe(f'{R}/{name}')
# per-frame stats from the 4K PNG masters (downsampled for speed)
luma, diff, clip_hi, clip_lo = [], [], [], []; prev = None
for n in range(NF):
    im = cv2.imread(f'{R}/build/FINAL_4K/frames/{n:05d}.png'); s = cv2.resize(im, (960, 540), interpolation=cv2.INTER_AREA).astype(np.float32) / 255
    luma.append(float(s.mean())); clip_hi.append(float((im >= 254).mean())); clip_lo.append(float((im <= 1).mean()))
    diff.append(0.0 if prev is None else float(np.abs(s - prev).mean())); prev = s
luma, diff = np.array(luma), np.array(diff)
holds = []   # intentional: none are exact holds (freezes carry a 2.5D push and grain), so any near-zero diff is a defect
dups = [int(n) for n in np.where(diff[1:] < 0.0015)[0] + 1]
black = [int(n) for n in np.where(luma < 0.04)[0]]
cuts = [int(n) for n in np.where(diff > 0.12)[0]]
beats = [Z.fr(Z.beat(k)) for k in range(-12, 57)] + A.F_STAB + A.F_CNT
off = {c: int(min(abs(c - b) for b in beats)) for c in cuts}
rep['frames'] = dict(count=NF, black_frames=black, near_duplicate_frames=dups, max_white_clip_fraction=round(max(clip_hi), 5),
                     frames_with_gt_1pct_white_clip=[int(n) for n, c in enumerate(clip_hi) if c > 0.01],
                     max_black_clip_fraction=round(max(clip_lo), 5), detected_hard_cuts=cuts, cut_offset_from_beat_frames=off)
# audio
x, sr = sf.read(f'{R}/build/audio/mix_master.wav'); rep['audio'] = dict(sample_peak_dBFS=round(20 * np.log10(np.abs(x).max()), 2),
    clipped_samples=int((np.abs(x) >= 0.9999).sum()), duration_s=round(len(x) / sr, 3), film_duration_s=round(NF / Z.FPS, 3))
o = subprocess.run(['ffmpeg', '-hide_banner', '-nostats', '-i', f'{R}/build/audio/mix_master.wav', '-af', 'ebur128=peak=true', '-f', 'null', '-'], capture_output=True, text=True).stderr
summ = o[o.rfind('Summary'):]; rep['audio']['ebur128_summary'] = ' '.join(summ.split())
# drop sync: sub-bass onset in the mastered audio near 9.6 s vs. picture drop frame
seg = x[int(9.2 * sr):int(10.0 * sr)].mean(1); from scipy import signal
lo = signal.sosfilt(signal.butter(4, 120, 'low', fs=sr, output='sos'), seg); e = np.abs(lo); k = int(np.argmax(e > 0.5 * e.max()))
rep['sync'] = dict(audio_drop_onset_s=round(9.2 + k / sr, 4), picture_drop_frame=A.F_DROP, picture_drop_s=round(A.F_DROP / Z.FPS, 4),
                   offset_ms=round((A.F_DROP / Z.FPS - (9.2 + k / sr)) * 1000, 1), frame_ms=round(1000 / Z.FPS, 1))
json.dump(rep, open(f'{R}/docs/qa_report.json', 'w'), indent=1); print(json.dumps(rep, indent=1)[:6000])
np.save(f'{R}/build/qa_luma_diff.npy', np.vstack([luma, diff]))
