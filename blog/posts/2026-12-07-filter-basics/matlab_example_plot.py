from pathlib import Path
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt

fs = 1000
samples = np.arange(fs)
t = samples / fs
low = np.cos(2*np.pi*20*t)
high = 0.5*np.cos(2*np.pi*200*t)
x = low + high
M = 10
y = np.convolve(x, np.ones(M)/M, mode='full')[:len(x)]
fig, axes = plt.subplots(3, 1, figsize=(9, 7), sharex=True, constrained_layout=True)
for ax, series, title, color in zip(axes, (low, x, y), ('20 Hz component', 'Input: 20 Hz + 200 Hz', 'Output: 10-point moving average'), ('#667988', '#e0782d', '#1265ad')):
    ax.plot(t, series, color=color, linewidth=1.7)
    ax.set_title(title); ax.set_ylabel('Amplitude'); ax.grid(alpha=.25); ax.set_xlim(0,.15); ax.set_ylim(-1.65,1.65)
axes[2].axvspan(0, 9/fs, color='#f0b167', alpha=.3, label='Initial 9 samples')
axes[2].legend(loc='upper right')
axes[2].set_xlabel('Time (s)')
fig.savefig(Path(__file__).with_name('moving-average-example.png'), dpi=150, bbox_inches='tight')
