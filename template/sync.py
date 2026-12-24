"""Tempo map from a reference track, so the reel's picture follows its beat to the millisecond.

The reel is written in "music time" m (120 BPM: an 8th note every 0.25 s; the hook's first landing is m = 0.25 and the main
piece loops at m = 30.5). Real tracks run a little off 120 BPM and drift (plucks sit up to ~30 ms off a straight grid), so a
fixed offset is not enough. This fits the track's 8th-note grid, finds the onset nearest every grid point, smooths out
single-note jitter and writes sync.js:
    window.SYNC = {step, T, cut, end, start}
    T[k]  real time of 8th note k, which is music time m = 0.25 * (k + 1)
    cut   real time of the loop point (frame-aligned); end = video length (the track's tail after the cut, if under 1 s,
          shows the hook again, which is how the original one-dot reel ends)
Usage:  python sync.py <reference video or audio> [--start S] [--fps 30]
  --start S   the reel starts S seconds into the track (pick the same start in Instagram's audio editor)
Needs ffmpeg on PATH and numpy."""
import sys, json, argparse, subprocess, math, numpy as np
from pathlib import Path

ap = argparse.ArgumentParser()
ap.add_argument('ref'); ap.add_argument('--start', type=float, default=0.0); ap.add_argument('--fps', type=int, default=30)
ap.add_argument('--out', default=str(Path(__file__).resolve().parent / 'sync.js'))
a = ap.parse_args()

SR, HOP, NFFT = 22050, 64, 1024
raw = subprocess.run(['ffmpeg', '-v', 'error', '-ss', str(a.start), '-i', a.ref, '-vn', '-ac', '1', '-ar', str(SR), '-f', 's16le', '-'],
                     capture_output=True).stdout
x = np.frombuffer(raw, '<i2').astype(np.float64) / 32768
if len(x) < SR * 5: sys.exit('could not read enough audio from ' + a.ref)
DUR = len(x) / SR
nfr = (len(x) - NFFT) // HOP
idx = np.arange(NFFT)[None, :] + HOP * np.arange(nfr)[:, None]
S = np.abs(np.fft.rfft(x[idx] * np.hanning(NFFT), axis=1))
f = np.fft.rfftfreq(NFFT, 1 / SR)
L = np.log1p(S * 20)
flux = np.maximum(L[1:] - L[:-1], 0)[:, (f >= 30) & (f < 11000)].sum(1)
env = flux / flux.max()
tfr = (np.arange(1, nfr) * HOP + NFFT / 2) / SR
envmax = np.max(np.stack([np.roll(env, s) for s in range(-2, 3)]), 0)  # max over +-2 hops (~6 ms)

def score(g0, step):
    tk = g0 + np.arange(0, int((tfr[-1] - g0) / step)) * step
    ii = np.searchsorted(tfr, tk); ii = ii[(ii > 2) & (ii < len(env) - 3)]
    return envmax[ii].mean()
# 8th notes between 100 and 140 BPM, coarse then fine
best = max((score(g, s), g, s) for s in np.arange(60 / 140 / 2, 60 / 100 / 2, 0.0005) for g in np.arange(0.0, s, 0.004))
for s2 in np.arange(best[2] - 0.0006, best[2] + 0.0006, 0.00001):
    for g2 in np.arange(best[1] - 0.006, best[1] + 0.006, 0.0005):
        sc = score(g2, s2)
        if sc > best[0]: best = (sc, g2, s2)
_, g0, step = best
bpm = 60 / step / 2

N = int((DUR + 0.6 - g0) / step) + 2
raw_off = np.full(N, np.nan)
for k in range(N):
    p = g0 + k * step; m = (tfr > p - 0.06) & (tfr < p + 0.06)
    if not m.any(): continue
    j = np.where(m)[0]; i = j[np.argmax(env[j])]
    if env[i] > 0.12 and env[i] >= env[max(0, i - 12):i + 13].max(): raw_off[k] = tfr[i] - p
med = np.full(N, np.nan)
for k in range(N):
    w = raw_off[max(0, k - 3):k + 4]; w = w[~np.isnan(w)]
    if len(w): med[k] = np.median(w)
ok = ~np.isnan(med)
if ok.sum() < 8: sys.exit('found too few beats: is this a track with a clear beat?')
med = np.interp(np.arange(N), np.where(ok)[0], med[ok])
off = np.where(~np.isnan(raw_off) & (np.abs(raw_off - med) < 0.02), raw_off, med)
T = g0 + np.arange(N) * step + off
assert np.all(np.diff(T) > 0.15), 'tempo map is not monotonic'

kcut = int(round(30.5 / 0.25)) - 1            # m = 30.5, the loop point
if kcut >= N - 1: sys.exit(f'the track is too short: the reel needs about {T[0] + kcut * step:.1f} s of it')
cut = round(T[kcut] * a.fps) / a.fps
end = math.floor(DUR * a.fps) / a.fps
end = end if 0 < end - cut < 1.0 else cut
Path(a.out).write_text('/* written by sync.py: T[k] = real time of 8th note k (music time 0.25*(k+1)); cut = loop point; end = video length */\n'
                       f'window.SYNC={{step:{step:.6f},start:{a.start},cut:{cut:.6f},end:{end:.6f},T:{json.dumps([round(float(v), 4) for v in T])}}};\n')
found = int(np.sum(~np.isnan(raw_off)))
print(f'{bpm:.2f} BPM (8th note {step * 1000:.1f} ms), first beat {g0:.3f} s, {found}/{N} 8ths found in the track')
print(f'video: {end:.3f} s ({round(end * a.fps)} frames), loop cut at {cut:.3f} s' + ('' if end > cut else ' (ends at the cut)'))
if abs(bpm - 120) > 6:
    print(f'NOTE: {bpm:.0f} BPM is far from 120, so the reel plays {120 / bpm:.2f}x as long ({T[kcut]:.1f} s) and its moves feel '
          f'{"slower" if bpm < 120 else "faster"}. Check that the drops still land on the reveals (10.5, 16, 23 in music time).')
for s_ in range(0, min(N, 124), 24):
    print(f'  m {0.25 * (s_ + 1):5.2f}  real {T[s_]:6.3f} s  ({1000 * (T[s_] - 0.25 * (s_ + 1)):+5.0f} ms)')
