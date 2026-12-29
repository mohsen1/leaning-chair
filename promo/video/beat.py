"""Finds tempo, first beat and loudness of a track. usage: python beat.py track.mp3"""
import sys, subprocess, numpy as np
R = 22050; H = 256
def load(p): return np.frombuffer(subprocess.run(['ffmpeg', '-v', 'error', '-i', p, '-ac', '1', '-ar', str(R), '-f', 'f32le', '-'], capture_output=True, check=True).stdout, 'f4')
def onsets(a, lo=0, hi=1e9):
    n = 1024; w = np.hanning(n); F = np.array([np.abs(np.fft.rfft(a[i:i+n]*w)) for i in range(0, len(a)-n, H)]); f = np.fft.rfftfreq(n, 1/R); F = np.log1p(20*F[:, (f >= lo) & (f <= hi)]); return np.r_[0, np.maximum(0, np.diff(F, axis=0)).sum(1)]
def grid(o, bpm):
    t = np.arange(len(o))*H/R+512/R; p = 60/bpm; z = (o*np.exp(-2j*np.pi*t/p)).sum()/o.sum(); return abs(z), (-np.angle(z)/(2*np.pi)*p) % p
if __name__ == '__main__':
    for p in sys.argv[1:]:
        a = load(p); o = onsets(a); o = np.maximum(0, o-np.convolve(o, np.ones(43)/43, 'same')); B = np.arange(90, 160, .05); s = [grid(o, b)[0]+grid(o, 2*b)[0] for b in B]; b = B[int(np.argmax(s))]; k = onsets(a, 30, 150); k = np.maximum(0, k-np.convolve(k, np.ones(43)/43, 'same'))
        print(p.split('/')[-1], f'{len(a)/R:.2f} s, {b:.2f} BPM, strength {grid(o,b)[0]:.2f}, beat at {grid(o,b)[1]*1000:.0f} ms, bass beat at {grid(k,b)[1]*1000:.0f} ms (strength {grid(k,b)[0]:.2f}); at 120: {grid(o,120)[0]:.2f}, {grid(o,120)[1]*1000:.0f} ms')
        r = [20*np.log10(np.sqrt((a[i:i+R]**2).mean())+1e-6) for i in range(0, len(a), R)]; print('  level per second', ' '.join(f'{x:.0f}' for x in r))
