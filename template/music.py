"""Own music + sound effects for the reel, synthesised from scratch with numpy (no samples, nothing to license).
Use it when there is no reference track to sync to (sync.js = null). 120 BPM, A minor (Am F C G, one chord per 2 s bar).
Every dot landing in cues.json gets a pitched pluck, so the dot plays the melody. Mixed by taking things away: the bass
drops out under the builds and slams back on the three reveals (10.5 dark switch, 16.0 payoff, 23.0 portrait).

Usage: node render.js info && python music.py      (reads cues.json, writes audio/mix_raw.wav; build.sh sets loudness)
Change the feel: KEY (transpose in semitones), SECT (what plays where), the gains in the SFX block."""
import json, wave, numpy as np
from pathlib import Path

HERE = Path(__file__).resolve().parent
SR = 44100
CUES = json.loads((HERE / 'cues.json').read_text())
DUR = float(CUES['dur'])
N = int(DUR * SR) + SR  # 1 s tail, trimmed at the end
KEY = 0                  # transpose everything by this many semitones (e.g. -2, +3)
rng = np.random.default_rng(7)
TR = 2 ** (KEY / 12)

def tt(sec): return np.arange(int(sec * SR)) / SR
def place(buf, t0, sig, gain=1.0, pan=0.0):
    i = int(round(t0 * SR))
    if i >= len(buf) or i < 0: return
    s = sig[:max(0, len(buf) - i)] * gain
    if buf.ndim == 1: buf[i:i + len(s)] += s; return
    a = (pan + 1) * np.pi / 4
    buf[i:i + len(s), 0] += s * np.cos(a); buf[i:i + len(s), 1] += s * np.sin(a)
def ffilt(x, fn):
    X = np.fft.rfft(x); f = np.fft.rfftfreq(len(x), 1 / SR); return np.fft.irfft(X * fn(f), len(x))
lp = lambda fc, o=4: (lambda f: 1 / (1 + (f / fc) ** o))
hp = lambda fc, o=4: (lambda f: 1 / (1 + (fc / np.maximum(f, 1)) ** o))
bp = lambda lo, hi: (lambda f: hp(lo)(f) * lp(hi)(f))
def sweep_noise(n, f0, f1, width=0.5, curve=1.0):
    """noise through a band that glides from f0 to f1 (log), short-time FFT, overlap-add"""
    x = rng.standard_normal(n + 2048); out = np.zeros_like(x); win = np.hanning(2048); hop = 512
    fr = np.fft.rfftfreq(2048, 1 / SR); lf = np.log2(np.maximum(fr, 20))
    for s in range(0, n, hop):
        u = (s / max(1, n)) ** curve; fc = np.log2(f0) + (np.log2(f1) - np.log2(f0)) * u
        seg = x[s:s + 2048] * win
        out[s:s + 2048] += np.fft.irfft(np.fft.rfft(seg) * np.exp(-((lf - fc) / width) ** 2), 2048) * win
    return out[:n] / 4

# ---------- instruments ----------
def kick():
    t = tt(0.45); f = 47 + 105 * np.exp(-t / 0.045); ph = 2 * np.pi * np.cumsum(f) / SR
    body = np.sin(ph) * np.exp(-t / 0.27) * (1 - np.exp(-t / 0.002))
    click = ffilt(rng.standard_normal(len(t)), hp(2500)) * np.exp(-t / 0.004) * 0.35
    return body + click
def clap():
    t = tt(0.4); nz = ffilt(rng.standard_normal(len(t)), bp(900, 5000)); env = np.zeros_like(t)
    for k in range(3): d = t - k * 0.011; env = np.maximum(env, np.where(d >= 0, np.exp(-np.maximum(d, 0) / 0.007), 0))
    d = t - 0.022; env = np.maximum(env, np.where(d >= 0, 0.85 * np.exp(-np.maximum(d, 0) / 0.13), 0))
    s = nz * env; return s / np.abs(s).max()
def hat(open_=False):
    t = tt(0.3 if open_ else 0.08); s = ffilt(rng.standard_normal(len(t)), hp(7500)) * np.exp(-t / (0.11 if open_ else 0.02))
    return s / np.abs(s).max()
def saw(f, t): return 2 * ((f * t) % 1.0) - 1
def bass_note(f, dur=0.23):
    t = tt(dur); env = (1 - np.exp(-t / 0.004)) * np.exp(-t / 0.16)
    return (0.55 * saw(f, t) + 0.9 * np.sin(2 * np.pi * f * t)) * env
def pluck(f0, glide=0.45, dec=0.17):
    t = tt(0.9); f = f0 * (1 + glide * np.exp(-t / 0.024)); ph = 2 * np.pi * np.cumsum(f) / SR
    env = (1 - np.exp(-t / 0.0015)) * (np.exp(-t / dec) + 0.12 * np.exp(-t / 0.6))
    return (np.sin(ph) + 0.28 * np.sin(2 * ph) + 0.08 * np.sin(3 * ph)) * env
def pop():
    t = tt(0.1); f = 520 + 1500 * (1 - np.exp(-t / 0.014)); ph = 2 * np.pi * np.cumsum(f) / SR
    return np.sin(ph) * np.exp(-t / 0.028) * (1 - np.exp(-t / 0.001))
def click():
    t = tt(0.04); return ffilt(rng.standard_normal(len(t)), bp(2500, 7000)) * np.exp(-t / 0.003) * 1.6 + np.sin(2 * np.pi * 1900 * t) * np.exp(-t / 0.006) * 0.5
def whoosh(d):
    n = int((d + 0.3) * SR); t = np.arange(n) / SR; u = np.clip(t / (d + 0.3), 0, 1)
    s = sweep_noise(n, 350, 5200, width=0.7, curve=0.8) * np.sin(np.pi * u) ** 1.6
    return s / np.abs(s).max()
def impact():
    t = tt(1.8); f = 36 + 60 * np.exp(-t / 0.07); ph = 2 * np.pi * np.cumsum(f) / SR
    boom = np.sin(ph) * np.exp(-t / 0.75) * (1 - np.exp(-t / 0.002))
    body = ffilt(rng.standard_normal(len(t)), lp(1400)) * np.exp(-t / 0.16) * 0.6
    crack = ffilt(rng.standard_normal(len(t)), hp(3000)) * np.exp(-t / 0.025) * 0.35
    return boom * 1.1 + body + crack
def sparkle():
    t = tt(1.6); out = np.zeros_like(t)
    for i, f in enumerate([1760, 2093, 2349, 2637, 3136, 3520, 4186, 4699, 5274, 6272]):
        d = t - i * 0.045; m = d >= 0; out[m] += np.sin(2 * np.pi * f * TR * d[m]) * np.exp(-d[m] / 0.28) * (0.9 - i * 0.05)
    return out / np.abs(out).max()
def riser(d):
    n = int(d * SR); t = np.arange(n) / SR; u = t / d
    s = sweep_noise(n, 300, 7500, width=0.9, curve=1.4) * u ** 2.4
    tone = np.sin(2 * np.pi * np.cumsum(180 * 2 ** (2.3 * u)) / SR) * u ** 2 * 0.25
    s = s / (np.abs(s).max() + 1e-9) + tone; return s

# ---------- arrangement (music time = real time here) ----------
CH = [('Am', [220.0, 261.63, 329.63], 55.0, [440.0, 523.25, 659.26, 880.0]),
      ('F', [174.61, 220.0, 261.63], 43.65, [349.23, 440.0, 523.25, 698.46]),
      ('C', [261.63, 329.63, 392.0], 65.41, [523.25, 659.26, 783.99, 1046.5]),
      ('G', [196.0, 246.94, 293.66], 49.0, [392.0, 493.88, 587.33, 783.99])]
CH = [(n, [f * TR for f in p], b * TR, [f * TR for f in m]) for n, p, b, m in CH]
chord_at = lambda t: CH[int(t // 2) % 4]
FULL = dict(kick=1, bass=1, hat=1, clap=1, pad=1)
SECT = [(0.0, 2.5, dict(hat=0.45, pad=0.5)),                       # A hook: light, the plucks carry it
        (2.5, 3.5, dict(hat=1, clap=0.9, pad=0.7)), (3.5, 4.5, FULL),  # B name
        (4.5, 6.5, dict(hat=1, clap=1, pad=0.75)),                  # C origin: bass out
        (6.5, 9.5, FULL),                                           # D work
        (9.5, 10.25, dict(hat=0.6, pad=0.5)), (10.25, 10.5, {}),    # build, a beat of silence, then the dark switch
        (10.5, 12.75, FULL), (12.75, 13.0, dict(hat=0.5)),          # E craft
        (13.0, 15.75, dict(hat=1, clap=0.8, pad=0.75)), (15.75, 16.0, {}),  # F growth builds to the payoff
        (16.0, 20.0, FULL),                                         # payoff, G process, H services
        (20.0, 21.0, dict(hat=0.35, pad=0.6)), (21.0, 22.95, dict(hat=0.7, pad=0.6)), (22.95, 23.0, {}),  # I solo
        (23.0, 27.75, FULL),                                        # portrait, J message
        (27.75, 28.0, {}), (28.0, 30.2, dict(hat=0.3, pad=0.7))]    # K sign-off, fades into the loop
def g(inst, t):
    for a, b, d in SECT:
        if a <= t + 1e-6 < b: return d.get(inst, 0.0)
    return 0.0

music = np.zeros((N, 2)); bassb = np.zeros(N); padb = np.zeros((N, 2)); sfx = np.zeros((N, 2)); verb_send = np.zeros((N, 2))
K, CP, HC, HO = kick(), clap(), hat(), hat(True)
kicks = []
for i in range(int(DUR / 0.25) + 1):
    t = i * 0.25; beat = (i % 2 == 0); pos = t % 2.0
    if beat and g('kick', t): place(music, t, K, 0.95 * g('kick', t)); kicks.append(t)
    if beat and (abs(pos - 0.5) < 1e-6 or abs(pos - 1.5) < 1e-6) and g('clap', t):
        place(music, t, CP, 0.42 * g('clap', t), 0.05); place(verb_send, t, CP, 0.25 * g('clap', t))
    if g('hat', t):
        place(music, t, HO if (not beat) and i % 4 == 3 else HC, (0.2 if beat else 0.3) * g('hat', t), 0.35)
    if g('bass', t):
        place(bassb, t, bass_note(chord_at(t)[2] * (2 if i % 4 == 3 else 1)), (1.0 if not beat else 0.55) * g('bass', t))
# snare rolls into the work cards and into the dark switch
for a, b in [(6.0, 6.5), (9.75, 10.25)]:
    n = int((b - a) / 0.0625)
    for k in range(n): place(music, a + k * 0.0625, CP, 0.12 + 0.3 * k / n, 0.05)
# pad: one chord per bar, detuned saws, low-passed, pumped by the kick
for bar in range(int(DUR / 2) + 1):
    t0 = bar * 2.0; _, notes, _, _ = chord_at(t0); t = tt(2.35)
    env = (1 - np.exp(-t / 0.12)) * np.clip((2.35 - t) / 0.35, 0, 1)
    for f in notes:
        place(padb, t0, saw(f * 2 ** (6 / 1200), t) * env, 0.13, -0.6)
        place(padb, t0, saw(f * 2 ** (-6 / 1200), t) * env, 0.13, 0.6)
for c in (0, 1): padb[:, c] = ffilt(padb[:, c], lp(1500, 3))
bassb = ffilt(bassb, lp(650, 4))
tN = np.arange(N) / SR
padg = np.array([g('pad', x) for x in tN[::441]]); padg = np.repeat(padg, 441)[:N]
padg = np.convolve(padg, np.ones(2646) / 2646, mode='same')  # 60 ms smoothing
pump = np.ones(N)
for k in kicks:
    i = int(k * SR); d = np.arange(min(N - i, int(0.4 * SR))) / SR; pump[i:i + len(d)] = np.minimum(pump[i:i + len(d)], 1 - 0.65 * np.exp(-d / 0.11))
music += padb * (padg * pump)[:, None]
music[:, 0] += bassb * pump * 0.55; music[:, 1] += bassb * pump * 0.55

# ---------- SFX from the cue sheet ----------
HOOK = [659.26, 440.0, 783.99, 523.25, 880.0, 587.33]          # "+" and number landings alternate
COUNT = [329.63, 392.0, 440.0, 523.25, 587.33, 659.26, 783.99, 880.0, 1046.5, 1174.66]
WORDS = [440.0, 523.25, 587.33, 659.26, 880.0]
lands = sorted(CUES['landings'], key=lambda d: d['t']); ih = ic = iw = 0; per_bar = {}
duck = np.ones(N)
def add_duck(t, depth_db, dur):
    i = int(t * SR); d = np.arange(min(N - i, int(dur * 3 * SR))) / SR; amt = 1 - (1 - 10 ** (-depth_db / 20)) * np.exp(-d / dur)
    duck[i:i + len(d)] = np.minimum(duck[i:i + len(d)], amt)
for L in lands:
    t, x = L['t'], L['x']; pan = float(np.clip((x - 540) / 540 * 0.6, -0.6, 0.6)); glide, dec, gain = 0.45, 0.17, 0.42
    if t < 2.2: f = HOOK[min(ih, 5)] * TR; ih += 1
    elif abs(t - 2.25) < 0.01: f, glide, dec = 1318.5 * TR, 1.2, 0.3       # the dive into the "+"
    elif 13.6 < t < 16.1: f = COUNT[min(ic, 9)] * TR; ic += 1; gain = 0.4 + 0.02 * ic  # counter climbs
    elif 24.9 < t < 26.1: f = WORDS[min(iw, 4)] * TR; iw += 1; gain = 0.5   # one note per message word
    else:
        b = int(t // 2); k = per_bar.get(b, 0); per_bar[b] = k + 1
        f = chord_at(t)[3][[0, 1, 2, 3, 2, 1][k % 6]]
        if 20.0 <= t < 23.0 or t >= 26.1: gain = 0.34
    s = pluck(f, glide, dec); place(sfx, t, s, gain, pan); place(verb_send, t, s, gain * 0.5, -pan)
    place(sfx, t + 0.375, s, gain * 0.22, -pan)  # dotted-8th echo, opposite side
    add_duck(t, 2.5, 0.09)
P, CL_ = pop(), click()
for e in CUES['events']:
    t, ty = e['t'], e['type']
    if ty == 'pop': place(sfx, t, P, 0.32, 0.1); add_duck(t, 3, 0.1)
    elif ty == 'click': place(sfx, t, CL_, 0.5)
    elif ty == 'whoosh': w = whoosh(e.get('d', 0.2)); place(sfx, t - 0.6 * e.get('d', 0.2), w, 0.35, 0.0); place(verb_send, t - 0.1, w, 0.15)
    elif ty == 'impact': place(sfx, t, impact(), 0.95); place(verb_send, t, impact(), 0.3); add_duck(t, 7, 0.25)
    elif ty == 'sparkle': s = sparkle(); place(sfx, t + 0.02, s, 0.22, 0.25); place(verb_send, t, s, 0.25)
for a, b in [(9.5, 10.25), (15.0, 15.75), (22.0, 22.95)]:
    r = riser(b - a); place(sfx, a, r, 0.33, 0.0); place(verb_send, a, r, 0.15)

# reverb: FFT convolution with decaying stereo noise
irn = int(1.1 * SR); it = np.arange(irn) / SR
ir = rng.standard_normal((irn, 2)) * np.exp(-it / 0.32)[:, None]; ir[:int(0.012 * SR)] = 0
L2 = 1 << int(np.ceil(np.log2(N + irn)))
verb = np.stack([np.fft.irfft(np.fft.rfft(verb_send[:, c], L2) * np.fft.rfft(ffilt(ir[:, c], bp(300, 7000)), L2), L2)[:N] for c in (0, 1)], 1)
verb *= 0.18 / (np.abs(verb).max() + 1e-9) * np.abs(verb_send).max()

mix = music * duck[:, None] + sfx + verb
mix = mix[:int(DUR * SR)]
fo = int(0.35 * SR); mix[-fo:] *= np.linspace(1, 0, fo)[:, None] ** 1.5   # fades with the picture, so the loop starts clean
mix = mix / (np.abs(mix).max() + 1e-9) * 0.89
mix = np.tanh(mix * 1.15) / np.tanh(1.15)
(HERE / 'audio').mkdir(exist_ok=True)
with wave.open(str(HERE / 'audio' / 'mix_raw.wav'), 'wb') as w:
    w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes((np.clip(mix, -1, 1) * 32767).astype('<i2').tobytes())
print(f"audio/mix_raw.wav  {len(mix) / SR:.2f} s  {len(lands)} plucks  {len(CUES['events'])} events")
