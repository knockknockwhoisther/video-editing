"""Phase 1b: whole-song analysis: beats, tempo, onset strength, RMS, spectral bands, structural novelty."""
import librosa, numpy as np, json
SRC='source/music/Zindagi Meri Dance Dance (From _Daddy_)_spotdown.org.mp3'
y,sr=librosa.load(SRC,sr=22050,mono=True); dur=len(y)/sr
tempo,beats=librosa.beat.beat_track(y=y,sr=sr,units='time',tightness=200)
hop=512; on=librosa.onset.onset_strength(y=y,sr=sr,hop_length=hop)
rms=librosa.feature.rms(y=y,hop_length=hop)[0]
S=np.abs(librosa.stft(y,n_fft=2048,hop_length=hop)); fr=librosa.fft_frequencies(sr=sr)
band=lambda a,b: S[(fr>=a)&(fr<b)].mean(0)
low,mid,high=band(20,150),band(150,2000),band(2000,10000)
# vocal-ish proxy: harmonic energy 300-3400 Hz
H,P=librosa.decompose.hpss(S)
voc=H[(fr>=300)&(fr<3400)].mean(0); perc=P.mean(0)
t=librosa.frames_to_time(np.arange(len(rms)),sr=sr,hop_length=hop)
# per-second summaries
sec=[]
for s in range(int(dur)):
    m=(t>=s)&(t<s+1)
    sec.append(dict(s=s,rms=float(rms[m].mean()),low=float(low[m].mean()),mid=float(mid[m].mean()),high=float(high[m].mean()),
      voc=float(voc[m].mean()),perc=float(perc[m].mean()),onset=float(on[m].mean())))
# structural novelty via chroma+mfcc self-similarity
chroma=librosa.feature.chroma_cqt(y=y,sr=sr,hop_length=hop); mf=librosa.feature.mfcc(y=y,sr=sr,hop_length=hop,n_mfcc=13)
feat=np.vstack([librosa.util.normalize(chroma),librosa.util.normalize(mf)])
bf=librosa.util.sync(feat,librosa.time_to_frames(beats,sr=sr,hop_length=hop))
bounds=librosa.segment.agglomerative(bf,24); bt=[float(beats[min(b,len(beats)-1)]) for b in bounds]
json.dump(dict(dur=dur,tempo=float(np.atleast_1d(tempo)[0]),beats=[round(float(b),3) for b in beats],seconds=sec,segments=bt),
          open('analysis/music_analysis.json','w'),indent=1)
print('dur',dur,'tempo',tempo,'nbeats',len(beats)); print('segments',[round(b,1) for b in bt])
for r in sec: print(f"{r['s']:3d} rms{r['rms']:.3f} low{r['low']:.2f} mid{r['mid']:.2f} hi{r['high']:.3f} voc{r['voc']:.2f} perc{r['perc']:.2f} on{r['onset']:.2f}")
