from pathlib import Path
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt

out = Path(__file__).parent
plt.rcParams.update({'font.size': 11, 'axes.spines.top': False, 'axes.spines.right': False})
n = np.arange(-12, 31)
x1 = np.exp(-((n-2)/4)**2)
x2 = .7*np.exp(-((n-11)/3)**2)
def filt(x):
    return (x + np.r_[0, x[:-1]])/2

def save(fig, name):
    fig.tight_layout()
    fig.savefig(out/name, dpi=150, bbox_inches='tight')
    plt.close(fig)

fig, axes=plt.subplots(2,1,figsize=(9,5.4),sharex=True)
axes[0].plot(n,x1+x2,color='#65798c',label='Input x[n]'); axes[0].plot(n,filt(x1+x2),color='#1465aa',lw=2,label='Output y[n]')
axes[0].set_title('Two-sample moving average'); axes[0].legend(); axes[0].grid(alpha=.25)
axes[1].stem([0,1],[.5,.5],linefmt='#1465aa',markerfmt='o',basefmt=' ')
axes[1].set(xlabel='Sample n',ylabel='h[n]',title='Impulse response: half at n=0 and half at n=1',ylim=(0,.65)); axes[1].grid(alpha=.25)
save(fig,'moving-average.png')

fig, axes=plt.subplots(2,1,figsize=(9,5.6),sharex=True)
axes[0].plot(n,x1,label='Input 1',color='#1465aa'); axes[0].plot(n,x2,label='Input 2',color='#e67925'); axes[0].plot(n,x1+x2,':',color='#36404a',label='Input 1 + input 2'); axes[0].set_title('Two inputs and their sum'); axes[0].legend(); axes[0].grid(alpha=.25)
axes[1].plot(n,filt(x1+x2),color='#1465aa',lw=3,label='Filter the sum'); axes[1].plot(n,filt(x1)+filt(x2),'--',color='#e67925',lw=2,label='Sum of filtered inputs'); axes[1].set_title('Linearity: both outputs overlap'); axes[1].set_xlabel('Sample n'); axes[1].legend(); axes[1].grid(alpha=.25)
save(fig,'filter-linearity.png')

d=8
xd=np.exp(-((n-d-2)/4)**2)
y_delayed=np.exp(-((n-d-2)/4)**2)/2 + np.exp(-((n-1-d-2)/4)**2)/2
fig, axes=plt.subplots(2,1,figsize=(9,5.6),sharex=True)
axes[0].plot(n,x1,label='Original input',color='#1465aa'); axes[0].plot(n,xd,'--',label='Input delayed 8 samples',color='#e67925'); axes[0].set_title('Same input at two times'); axes[0].legend(); axes[0].grid(alpha=.25)
axes[1].plot(n,filt(xd),color='#1465aa',lw=3,label='Filter the delayed input'); axes[1].plot(n,y_delayed,'--',color='#e67925',lw=2,label='Delay the original output'); axes[1].set_title('Time invariance: both outputs overlap'); axes[1].set_xlabel('Sample n'); axes[1].legend(); axes[1].grid(alpha=.25)
save(fig,'filter-time-invariance.png')
