"""Generate illustrations for the FFT introduction from synthetic signals."""
from pathlib import Path
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.animation import FuncAnimation, PillowWriter

OUT = Path(__file__).resolve().parent
plt.rcParams.update({'font.size': 11, 'figure.facecolor': 'white', 'axes.spines.top': False, 'axes.spines.right': False, 'savefig.dpi': 150})
blue, orange = '#2563a6', '#e47d35'
def save(name):
    plt.tight_layout(); plt.savefig(OUT / name, bbox_inches='tight'); plt.close()

# Continuous wave and samples.
t = np.linspace(0, 1, 1600); ts = np.arange(16)/16
fig, ax = plt.subplots(figsize=(9, 3))
ax.plot(t, np.cos(2*np.pi*3*t), color=blue, label='continuous signal: 3 Hz')
ax.stem(ts, np.cos(2*np.pi*3*ts), linefmt=orange, markerfmt='o', basefmt=' ', label='samples: Fs = 16 Hz')
ax.set(xlabel='time (s)', ylabel='amplitude', title='Sampling: one value every 1/Fs seconds'); ax.legend(loc='lower right'); ax.grid(alpha=.2)
save('sampling.png')

# Time-domain wave and its spectrum.
fs=1000; L=1000; n=np.arange(L); x=2*np.cos(2*np.pi*50*n/fs)+.5*np.cos(2*np.pi*120*n/fs)
f=np.fft.rfftfreq(L,1/fs); a=np.abs(np.fft.rfft(x))/L; a[1:-1]*=2
fig, ax=plt.subplots(2,1,figsize=(9,5)); ax[0].plot(n[:100]/fs,x[:100],color=blue); ax[0].set(xlabel='time (s)',ylabel='amplitude',title='One signal, two views'); ax[1].stem(f,a,linefmt=orange,markerfmt=' ',basefmt=' '); ax[1].set(xlim=(0,160),xlabel='frequency (Hz)',ylabel='amplitude'); [a_.grid(alpha=.2) for a_ in ax]; save('time-frequency.png')

# bins and shifted order, even N.
fig, ax=plt.subplots(2,1,figsize=(9,3.8),sharex=True)
k=np.arange(8); ax[0].bar(k,np.ones(8),color=[blue]*4+['#8764a8']+[orange]*3); ax[0].set_xticks(k); ax[0].set_yticks([]); ax[0].set_title('FFT output order: N = 8, Fs = 8 Hz');
for i,v in enumerate(['0','1','2','3','−4 / +4','−3','−2','−1']): ax[0].text(i,.5,v,ha='center',color='white',fontsize=10)
ax[1].bar(k,np.ones(8),color=['#8764a8']+[orange]*3+[blue]*4); ax[1].set_yticks([]); ax[1].set_title('After fftshift'); ax[1].set_xlabel('array position (zero-based k)')
for i,v in enumerate(['−4','−3','−2','−1','0','1','2','3']): ax[1].text(i,.5,v,ha='center',color='white')
fig.text(.98,.5,'labels in Hz',ha='right',fontsize=9); save('bin-order.png')

# Aliasing.
t=np.linspace(0,.04,2000); ts=np.arange(41)/1000
fig,ax=plt.subplots(figsize=(9,3)); ax.plot(t,np.cos(2*np.pi*300*t),label='300 Hz',color=blue); ax.plot(t,np.cos(2*np.pi*700*t),label='700 Hz',color=orange,alpha=.8); ax.scatter(ts,np.cos(2*np.pi*300*ts),color='black',s=16,zorder=4,label='same samples at Fs = 1000 Hz'); ax.set(xlabel='time (s)',ylabel='amplitude',title='Aliasing: two different waves, identical samples'); ax.legend(ncol=3,fontsize=9); ax.grid(alpha=.2); save('aliasing.png')

# Leakage/window and zero padding.
L=128; n=np.arange(L); fs=128; sig=np.cos(2*np.pi*20.4*n/fs); w=.5-.5*np.cos(2*np.pi*n/L); nf=4096; ff=np.fft.rfftfreq(nf,1/fs)
fig,axs=plt.subplots(1,2,figsize=(10,3.4)); axs[0].plot(n,np.ones(L),label='Rectangular',color=orange); axs[0].plot(n,w,label='Hann',color=blue); axs[0].set(xlabel='sample n',ylabel='weight',title='Window in time');
for win,label,col in [(np.ones(L),'Rectangular',orange),(w,'Hann',blue)]:
    v=np.abs(np.fft.rfft(sig*win,nf))/sum(win)*2; axs[1].plot(ff,20*np.log10(np.maximum(v,1e-6)),label=label,color=col)
axs[1].set(xlim=(15,30),ylim=(-85,5),xlabel='frequency (Hz)',ylabel='relative amplitude (dB)',title='Leakage: tone at 20.4 Hz');
for ax in axs: ax.grid(alpha=.2); ax.legend(fontsize=9)
save('window-leakage.png')

# Zero padding: same finite record, denser samples of same spectrum.
fig, ax=plt.subplots(figsize=(9,3.4)); ax.plot(ff,2*np.abs(np.fft.rfft(sig,nf))/L,color='#999999',label='same finite-record spectrum (dense evaluation)');
for N,marker,col in [(128,'o',orange),(512,'.',blue)]:
    freq=np.fft.rfftfreq(N,1/fs); mag=2*np.abs(np.fft.rfft(sig,N))/L; ax.plot(freq,mag,marker,markersize=5,color=col,label=f'N = {N}')
ax.set(xlim=(16,25),xlabel='frequency (Hz)',ylabel='amplitude',title='Zero padding samples the same spectrum more densely'); ax.grid(alpha=.2); ax.legend(fontsize=9); save('zero-padding.png')

# Cumulative complex correlation: matching and mismatched frequency.
fs=64; L=128; t=np.arange(L)/fs; signal=np.exp(2j*np.pi*8*t)
fig,axs=plt.subplots(1,2,figsize=(9,4)); lines=[]; points=[]
for ax,candidate in zip(axs,[8,9]):
    z=np.cumsum(signal*np.exp(-2j*np.pi*candidate*t))/L
    ax.axhline(0,color='#aaa',lw=.7); ax.axvline(0,color='#aaa',lw=.7); ax.set(xlim=(-.15,1.1),ylim=(-.6,.6),aspect='equal',xlabel='real',ylabel='imaginary',title=f'candidate {candidate} Hz'); ax.grid(alpha=.2)
    line,=ax.plot([],[],color=blue,lw=2); point,=ax.plot([],[],'o',color=orange); lines.append((line,z)); points.append(point)
fig.suptitle('Accumulate x[n] × exp(−j 2π f n / Fs): signal = 8 Hz'); fig.tight_layout()
def update(frame):
    m=min(frame*2+1,L)
    for (line,z),p in zip(lines,points):
        line.set_data(np.r_[0,z[:m].real],np.r_[0,z[:m].imag]); p.set_data([z[m-1].real],[z[m-1].imag])
    return [v for pair in zip([x[0] for x in lines],points) for v in pair]
anim=FuncAnimation(fig,update,frames=64,interval=80,blit=True); anim.save(OUT/'correlation.gif',writer=PillowWriter(fps=12),dpi=90); plt.close(fig)
