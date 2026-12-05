from pathlib import Path
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.animation import FuncAnimation, PillowWriter
P=Path(__file__).resolve().parent
plt.rcParams.update({'font.size':11,'axes.spines.top':False,'axes.spines.right':False,'savefig.dpi':150})
blue='#2563a6'; orange='#df7730'
def save(name):
    plt.tight_layout(); plt.savefig(P/name,bbox_inches='tight'); plt.close()
# Instantaneous-frequency picture: 100 Hz/s slope, 0.2 s delay.
t=np.linspace(.2,1,500); k=100; tau=.2
fig,ax=plt.subplots(figsize=(9,3.6)); ax.plot(t,k*t,label='reference: 100t',color=blue); ax.plot(t,k*(t-tau),label='received: 100(t − 0.2)',color=orange); ax.annotate('20 Hz difference',xy=(.75,55),xytext=(.55,20),arrowprops={'arrowstyle':'->'}); ax.set(xlabel='time (s)',ylabel='instantaneous frequency (Hz)',title='Delayed linear chirps have a constant frequency difference'); ax.legend(); ax.grid(alpha=.2); save('chirp-frequency.png')
# phase subtraction and beat
fs=2000; t=np.arange(int(.3*fs))/fs; slope=400; delay=.05; x=np.exp(1j*np.pi*slope*t*t); y=np.exp(1j*np.pi*slope*(t-delay)**2); z=y*np.conj(x)
fig,ax=plt.subplots(3,1,figsize=(9,6),sharex=True); ax[0].plot(t,np.real(x),color=blue); ax[0].set(title='Reference chirp (real part)',ylabel='amplitude'); ax[1].plot(t,np.real(y),color=orange); ax[1].set(title='Delayed chirp (real part)',ylabel='amplitude'); ax[2].plot(t,np.real(z),color='#7048a5'); ax[2].set(title='Dechirped signal (real part): constant 20 Hz magnitude',ylabel='amplitude',xlabel='time (s)'); [a.grid(alpha=.2) for a in ax]; save('waveforms.png')
# distance fft numerical exact integer beat example
c=3e8; B=100e6; T=1e-3; K=B/T; R=150; tau=2*R/c; fs=1e6; t=np.arange(1000)/fs; ref=np.exp(1j*np.pi*K*t*t); echo=np.exp(1j*np.pi*K*(t-tau)**2); beat=echo*np.conj(ref); freq=np.fft.fftshift(np.fft.fftfreq(len(t),1/fs)); mag=np.abs(np.fft.fftshift(np.fft.fft(beat)))/len(t)
fig,ax=plt.subplots(figsize=(9,3.3)); ax.plot(freq/1000,mag,color=blue); ax.set(xlim=(-130,-70),xlabel='beat frequency (kHz)',ylabel='normalized magnitude',title='Range 150 m → delay 1 µs → beat −100 kHz'); ax.axvline(-100,color=orange,ls='--'); ax.grid(alpha=.2); save('beat-spectrum.png')
# ambiguity
R=np.linspace(0,300,200); fd=np.array([-40,0,40])*1e3
fig,ax=plt.subplots(figsize=(8,3.6))
for d in fd: ax.plot(R,(-K*2*R/c+d)/1000,label=f'Doppler {d/1000:+.0f} kHz')
ax.axhline(-100,color='black',ls='--',label='measured beat −100 kHz'); ax.set(xlabel='range (m)',ylabel='beat frequency (kHz)',title='One beat frequency can describe several range–Doppler pairs'); ax.legend(fontsize=9); ax.grid(alpha=.2); save('ambiguity.png')
# animate complex phase cancellation
t=np.linspace(0,1,100); phase_ref=2*np.pi*(2*t+2*t*t); phase_echo=2*np.pi*(2*(t-.12)+2*(t-.12)**2); diff=phase_echo-phase_ref
fig,axs=plt.subplots(1,3,figsize=(9,3)); artists=[]
for ax,title,col in zip(axs,['reference phase','received phase','received × conjugate(reference)'],[blue,orange,'#7048a5']):
 ax.set(xlim=(-1.2,1.2),ylim=(-1.2,1.2),aspect='equal',title=title); ax.axhline(0,color='#ccc'); ax.axvline(0,color='#ccc'); ax.set_xticks([]); ax.set_yticks([]); circle=plt.Circle((0,0),1,fill=False,color='#ddd'); ax.add_patch(circle); line,=ax.plot([],[],color=col,lw=3,marker='o'); artists.append(line)
fig.suptitle('The last arrow tracks phase difference'); fig.tight_layout()
def update(i):
 for line,ph in zip(artists,[phase_ref[i],phase_echo[i],diff[i]]): line.set_data([0,np.cos(ph)],[0,np.sin(ph)])
 return artists
ani=FuncAnimation(fig,update,frames=100,interval=70,blit=True); ani.save(P/'phase-difference.gif',writer=PillowWriter(fps=14),dpi=90); plt.close(fig)
