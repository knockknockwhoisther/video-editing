"""Zoomed event maps (mel spectrogram + onset + beats) for candidate windows."""
import json,sys, numpy as np, librosa, librosa.display, matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
A=json.load(open('analysis/music_analysis.json')); SRC='source/music/Zindagi Meri Dance Dance (From _Daddy_)_spotdown.org.mp3'
for a,b in [(160,220),(282,335)]:
    y,sr=librosa.load(SRC,sr=22050,offset=a,duration=b-a)
    M=librosa.power_to_db(librosa.feature.melspectrogram(y=y,sr=sr,n_mels=96),ref=np.max)
    on=librosa.onset.onset_strength(y=y,sr=sr); t=librosa.times_like(on,sr=sr)+a
    fig,ax=plt.subplots(2,1,figsize=(26,8),sharex=True)
    librosa.display.specshow(M,sr=sr,x_axis='time',y_axis='mel',ax=ax[0],x_coords=np.linspace(a,b,M.shape[1]))
    ax[1].plot(t,on,lw=.7)
    for bt in A['beats']:
        if a<=bt<=b: ax[1].axvline(bt,color='r',lw=.4)
    for a_ in ax: a_.set_xticks(np.arange(a,b+1,1)); a_.grid(alpha=.3)
    plt.tight_layout(); plt.savefig(f'analysis/music_zoom_{a}_{b}.png',dpi=60)
