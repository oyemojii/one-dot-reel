"""Checks the sync after sync.py: is there a hit in the reference track at every dot landing, and which strong hits have no
landing near them. Run `node render.js info` first (writes cues.json).
Usage:  python sync_check.py <reference video or audio> [--start S]"""
import sys, json, re, argparse, subprocess, numpy as np
from pathlib import Path

HERE = Path(__file__).resolve().parent
ap = argparse.ArgumentParser(); ap.add_argument('ref'); ap.add_argument('--start', type=float, default=0.0); a = ap.parse_args()
cues = json.loads((HERE / 'cues.json').read_text())
m = re.search(r'T:(\[.*?\])', (HERE / 'sync.js').read_text())
if not m: sys.exit('sync.js has no tempo map: run sync.py first')
T = np.array(json.loads(m.group(1)))
SR, HOP, NFFT = 22050, 64, 1024
x = np.frombuffer(subprocess.run(['ffmpeg', '-v', 'error', '-ss', str(a.start), '-i', a.ref, '-vn', '-ac', '1', '-ar', str(SR), '-f', 's16le', '-'],
                                 capture_output=True).stdout, '<i2') / 32768
idx = np.arange(NFFT)[None, :] + HOP * np.arange((len(x) - NFFT) // HOP)[:, None]
S = np.log1p(np.abs(np.fft.rfft(x[idx] * np.hanning(NFFT), axis=1)) * 20); f = np.fft.rfftfreq(NFFT, 1 / SR)
env = np.maximum(S[1:] - S[:-1], 0)[:, (f >= 300) & (f < 11000)].sum(1); env /= env.max()
tf = (np.arange(1, len(env) + 1) * HOP + NFFT / 2) / SR
pk = np.array([tf[i] for i in range(12, len(env) - 12) if env[i] > 0.15 and env[i] == env[i - 12:i + 13].max()])

def real(mt):
    k = mt / 0.25 - 1; i = int(np.clip(np.floor(k), 0, len(T) - 2)); return T[i] + (k - i) * (T[i + 1] - T[i])
L = np.array([real(l['t']) for l in cues['landings']])
d = np.array([pk[np.argmin(abs(pk - t))] - t for t in L])
good = np.abs(d) <= 0.06
print(f'{len(L)} dot landings: {good.sum()} have a hit within 60 ms (mean offset {1000 * d[good].mean():+.0f} ms)')
bad = [(l['t'], round(1000 * e)) for l, e in zip(cues['landings'], d) if abs(e) > 0.06]
if bad: print('landings with no hit near them (music time, ms to the nearest hit):', bad)
cut = float(re.search(r'cut:([\d.]+)', (HERE / 'sync.js').read_text()).group(1))
miss = [round(float(p), 2) for p in pk if p < cut and np.min(abs(L - p)) > 0.06]
print(f'{len(miss)} hits in the track with no landing near them (fine when something else moves there):', miss)
