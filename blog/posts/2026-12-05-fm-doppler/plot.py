"""Reproduce the figures for the FM radar Doppler article."""
from pathlib import Path
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.animation import FuncAnimation, PillowWriter

out = Path(__file__).resolve().parent
plt.rcParams.update({'font.size': 10, 'font.family': 'DejaVu Sans', 'axes.spines.top': False, 'axes.spines.right': False, 'savefig.dpi': 180})
blue, orange, gray = '#286391', '#bd5b3b', '#747d87'

def save(fig, filename):
    fig.savefig(out / filename, bbox_inches='tight', facecolor='white')
    plt.close(fig)

# An FM waveform has its own frequency variation, independent of Doppler.
t=np.linspace(0, 1, 1000); delay=.12; doppler=-.25
fm=lambda z: .42*np.sin(2*np.pi*1.25*z)+.13*np.sin(2*np.pi*2.5*z)
fig, ax = plt.subplots(figsize=(8, 3.5), layout='constrained')
ax.plot(t, fm(t), color=blue, lw=2, label='Transmitted')
ax.plot(t, fm(t-delay)+doppler, color=orange, lw=2, label='Echo: delayed and shifted')
ax.set(xlabel='Time (arbitrary units)', ylabel='Frequency relative to carrier', title='FM waveform and its echo')
ax.grid(alpha=.2); ax.legend(frameon=False, loc='upper right'); save(fig, 'fm-delay.png')

# Matched and mismatched Doppler hypotheses: accumulated complex products.
fig, axes=plt.subplots(1,2,figsize=(8,3.4),layout='constrained')
n_frames=61
for ax, title in zip(axes, ['Correct Doppler', 'Wrong Doppler']):
    ax.set(xlim=(-1.15,1.15),ylim=(-1.15,1.15),aspect='equal',title=title,xlabel='Real',ylabel='Imaginary')
    ax.axhline(0,color='#d9dfe5',lw=.8); ax.axvline(0,color='#d9dfe5',lw=.8)
    ax.add_patch(plt.Circle((0,0),1,fill=False,color='#d9dfe5',lw=.8))
lines=[ax.plot([],[],color=c,lw=2.5)[0] for ax,c in zip(axes,[blue,orange])]
labels=[ax.text(.03,.96,'',transform=ax.transAxes,va='top') for ax in axes]
def update(k):
    n=np.arange(k+1)
    for line,label,delta in zip(lines,labels,[0, .025]):
        z=np.exp(2j*np.pi*delta*n).sum()/n_frames
        line.set_data([0,z.real],[0,z.imag]); label.set_text(f'Samples accumulated: {k+1:02d}')
    return *lines,*labels
anim=FuncAnimation(fig, update, frames=n_frames, interval=90, blit=True)
anim.save(out/'coherent-sum.gif', writer=PillowWriter(fps=11)); plt.close(fig)

# Delay-Doppler search on one second of synthetic complex FM data.
fs=4096; n=np.arange(4096); t=n/fs
phase=2*np.pi*(80*t + 350/(2*np.pi*3)*(1-np.cos(2*np.pi*3*t)) + 270/(2*np.pi*7)*(1-np.cos(2*np.pi*7*t)))
x=np.exp(1j*phase); d0=24; fd=12
y=np.zeros_like(x); y[d0:]=x[:-d0]*np.exp(2j*np.pi*fd*t[d0:])
delays=np.arange(49); freq=np.fft.fftshift(np.fft.fftfreq(n.size,1/fs)); keep=np.abs(freq)<=35
caf=[]
for d in delays:
    ref=np.zeros_like(x)
    if d: ref[d:]=x[:-d]
    else: ref[:]=x
    caf.append(np.abs(np.fft.fftshift(np.fft.fft(y*np.conj(ref))))[keep])
caf=np.array(caf); caf/=caf.max(); peak=np.unravel_index(caf.argmax(),caf.shape)
fig,ax=plt.subplots(figsize=(8,4.1),layout='constrained')
im=ax.imshow(caf.T,origin='lower',aspect='auto',extent=[-0.5/fs*1000,(delays[-1]+.5)/fs*1000,freq[keep][0]-.5,freq[keep][-1]+.5],cmap='viridis',vmin=0,vmax=1)
ax.plot(d0/fs*1000,fd,'x',color='white',ms=8,mew=2,label='Simulated target')
ax.set(xlabel='Delay (ms)',ylabel='Doppler (Hz)',title='Delay–Doppler correlation · simulated target'); ax.legend(frameon=False,loc='upper right',labelcolor='white')
fig.colorbar(im,ax=ax,label='Normalized magnitude'); save(fig,'delay-doppler.png')
print(f'Peak delay: {delays[peak[0]]/fs*1000:.3f} ms; peak Doppler: {freq[keep][peak[1]]:.1f} Hz')
