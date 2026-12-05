"""Reproducible pulsed-LFM matched-filter / Doppler examples. Synthetic data only."""
from pathlib import Path
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from scipy.signal import correlate, correlation_lags

out=Path(__file__).resolve().parent
plt.rcParams.update({'font.size':10,'font.family':'DejaVu Sans','axes.spines.top':False,'axes.spines.right':False,'savefig.dpi':180})
fs=16384.; M=256; pri=512; P=32; delay=72; fd=7.; bw=3500.; rng=np.random.default_rng(17)
t=np.arange(M)/fs; duration=M/fs; slope=bw/duration
ref=np.exp(1j*np.pi*slope*(t-duration/2)**2)
# A pulse train is synthesized on one continuous clock; avoid any phase resets.
y=np.zeros((P,pri),complex)
for p in range(P):
 n=p*pri+delay+np.arange(M)
 y[p,delay:delay+M]=ref*np.exp(2j*np.pi*fd*n/fs)
y+=.28*(rng.normal(size=y.shape)+1j*rng.normal(size=y.shape))/np.sqrt(2)
lags=correlation_lags(pri,M,'full'); valid=(lags>=0)&(lags<=pri-M)
lags=lags[valid]
compressed=np.array([correlate(row,ref,mode='full',method='fft')[valid] for row in y])
# Doppler FFT along pulse index with one PRI per sample.
rd=np.fft.fftshift(np.fft.fft(compressed,axis=0),axes=0)
freq=np.fft.fftshift(np.fft.fftfreq(P,pri/fs)); peak=np.unravel_index(np.abs(rd).argmax(),rd.shape)
def save(fig,name):fig.savefig(out/name,bbox_inches='tight',facecolor='white');plt.close(fig)
fig,ax=plt.subplots(2,1,figsize=(9,4.5),layout='constrained')
ax[0].plot(np.arange(M)/fs*1000,ref.real,color='#286391',lw=.8);ax[0].set(title='Known transmit pulse · real component',ylabel='Amplitude',xlabel='Time (ms)')
ax[1].plot(np.arange(pri)/fs*1000,y[0].real,color='#526b7b',lw=.8);ax[1].axvspan(delay/fs*1000,(delay+M)/fs*1000,color='#dc8a51',alpha=.15,label='Echo interval');ax[1].legend(frameon=False);ax[1].set(title='Received IQ · first PRI, real component',ylabel='Amplitude',xlabel='Time within PRI (ms)')
for a in ax:a.grid(alpha=.2)
save(fig,'01-input.png')
fig,ax=plt.subplots(1,2,figsize=(9,3.5),layout='constrained')
ax[0].plot(lags/fs*1000,abs(compressed[0])/M,color='#286391');ax[0].axvline(delay/fs*1000,color='#c45d3c',ls='--',label='True delay');ax[0].set(xlabel='Candidate delay (ms)',ylabel='Correlation magnitude / pulse length',title='Matched-filter output · one PRI');ax[0].legend(frameon=False)
ax[1].plot(np.arange(P),np.unwrap(np.angle(compressed[:,delay])),'o-',ms=3,color='#286391');ax[1].set(xlabel='Pulse index',ylabel='Unwrapped phase (rad)',title='Complex output at target delay')
for a in ax:a.grid(alpha=.2)
save(fig,'02-compression-phase.png')
fig,ax=plt.subplots(figsize=(8,4),layout='constrained'); power=20*np.log10(np.maximum(abs(rd)/abs(rd).max(),1e-4))
im=ax.imshow(power,origin='lower',aspect='auto',extent=[lags[0]/fs*1000,lags[-1]/fs*1000,freq[0]-(freq[1]-freq[0])/2,freq[-1]+(freq[1]-freq[0])/2],cmap='viridis',vmin=-50,vmax=0)
ax.scatter([delay/fs*1000],[fd],marker='x',s=70,color='white',label='True target');ax.set(xlabel='Delay (ms)',ylabel='Doppler (Hz)',title='Pulse compression + slow-time FFT');ax.legend(frameon=False,labelcolor='white');fig.colorbar(im,ax=ax,label='Relative magnitude (dB)');save(fig,'03-range-doppler.png')
# Single-pulse LFM ambiguity: show how a zero-Doppler filter peak changes with Doppler.
fd_test=np.arange(-240,241,10); offsets=[]
for f in fd_test:
 z=np.zeros(pri,complex);nn=delay+np.arange(M);z[nn]=ref*np.exp(2j*np.pi*f*nn/fs)
 c=correlate(z,ref,'full',method='fft')[valid]; offsets.append((lags[np.argmax(abs(c))]-delay)/fs*1e3)
fig,ax=plt.subplots(figsize=(8,3.5),layout='constrained');ax.plot(fd_test,offsets,'o',ms=3,color='#286391',label='Simulation: zero-Doppler filter');ax.plot(fd_test,(-fd_test/slope)*1000,'--',color='#c45d3c',label='Approximation: −fD / slope');ax.axhline(0,color='#aab2ba',lw=.8);ax.set(xlabel='True Doppler (Hz)',ylabel='Peak delay error (ms)',title='LFM range–Doppler coupling');ax.grid(alpha=.2);ax.legend(frameon=False);save(fig,'04-coupling.png')
print(f'True delay={delay/fs*1000:.4f} ms, Doppler={fd:.3f} Hz; estimated delay={lags[peak[1]]/fs*1000:.4f} ms, Doppler={freq[peak[0]]:.3f} Hz; PRF={fs/pri:.1f} Hz')
