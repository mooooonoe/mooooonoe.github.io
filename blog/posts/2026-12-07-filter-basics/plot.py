import math
from pathlib import Path

out = Path(__file__).with_name('moving-average-response.svg')
W, H = 800, 340
left, right, top, bottom = 75, 770, 45, 275
points = []
for i in range(1001):
    f = i * 0.5
    w = 2 * math.pi * f / 1000
    gain = 1 if i == 0 else abs(math.sin(5*w) / (10*math.sin(w/2)))
    x = left + (right-left)*f/500
    y = bottom - (bottom-top)*gain
    points.append(f'{x:.2f},{y:.2f}')
svg = [f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}">', '<rect width="800" height="340" fill="white"/>', '<g font-family="Arial, sans-serif" fill="#243247" font-size="15">', '<text x="400" y="25" text-anchor="middle" font-size="19">10-point moving average: frequency response</text>']
for v in (0, .25, .5, .75, 1):
    y = bottom-(bottom-top)*v
    svg.extend([f'<line x1="{left}" y1="{y}" x2="{right}" y2="{y}" stroke="#e3e8ef"/>', f'<text x="{left-10}" y="{y+5}" text-anchor="end">{v:g}</text>'])
for f in range(0,501,100):
    x = left+(right-left)*f/500
    svg.extend([f'<line x1="{x}" y1="{top}" x2="{x}" y2="{bottom}" stroke="#edf0f4"/>', f'<text x="{x}" y="{bottom+23}" text-anchor="middle">{f}</text>'])
svg.extend([f'<path d="M {left} {top} V {bottom} H {right}" fill="none" stroke="#526277"/>', f'<polyline points="{" ".join(points)}" fill="none" stroke="#2167bd" stroke-width="3"/>', '<text x="425" y="325" text-anchor="middle">Frequency (Hz), Fs = 1000 Hz</text>', '<text x="20" y="160" text-anchor="middle" transform="rotate(-90 20 160)">Magnitude gain</text>', '</g></svg>'])
out.write_text('\n'.join(svg), encoding='utf-8')
