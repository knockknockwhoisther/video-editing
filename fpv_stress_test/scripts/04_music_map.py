"""Waveform + musical event map image for the full song."""
import json, numpy as np, librosa, matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
A=json.load(open('analysis/music_analysis.json'))
y,sr=librosa.load('source/music/Zindagi Meri Dance Dance (From _Daddy_)_spotdown.org.mp3',sr=4000,mono=True)
sec=A['seconds']; s=np.array([r['s'] for r in sec])
fig,ax=plt.subplots(5,1,figsize=(26,13),sharex=True)
t=np.arange(len(y))/sr; ax[0].plot(t,y,lw=0.3,color='k'); ax[0].set_ylabel('wave')
for k,(key,c) in enumerate([('rms','k'),('low','tab:red'),('voc','tab:blue'),('perc','tab:green')]):
    v=np.array([r[key] for r in sec]); ax[k+1].fill_between(s,v,color=c,alpha=.6); ax[k+1].set_ylabel(key)
for a in ax:
    for b in A['segments']: a.axvline(b,color='orange',lw=1)
    a.set_xticks(np.arange(0,390,10)); a.grid(alpha=.3)
plt.tight_layout(); plt.savefig('analysis/music_event_map_full.png',dpi=70)
