"""Photo -> tone.js, the brightness map the dots turn into at the end of the reel (a halftone portrait).

Best input: a head-and-shoulders photo on a plain light background, face in the upper middle, square or portrait.
The light background is removed (flood fill from the edges), so only the person becomes dots. Bright = big dots.
Usage:
  python make_tone.py photo.jpg                     -> tone.js
  python make_tone.py photo.jpg --blur 7            source is itself a halftone / dotted image (blur the pattern away)
  python make_tone.py photo.jpg --bg 0              keep the background (dark or busy backgrounds)
  python make_tone.py photo.jpg --y 0.1 --zoom 1.2  move the crop down 10 % and zoom in 20 %
  python make_tone.py --placeholder                 neutral silhouette (what the template ships with)
  python make_tone.py photo.jpg --preview tone.png  also save the map as an image to look at
Needs ffmpeg on PATH and numpy. Only use a photo of yourself or of someone who agreed to be in the reel."""
import argparse, base64, subprocess, sys, numpy as np
from pathlib import Path

ap = argparse.ArgumentParser()
ap.add_argument('photo', nargs='?'); ap.add_argument('--placeholder', action='store_true')
ap.add_argument('--blur', type=float, default=0.0, help='gaussian blur sigma in source pixels, before scaling (about 7 for a dotted/halftone source)')
ap.add_argument('--bg', type=int, default=226, help='flood-fill light background above this grey level from the edges (0 = off)')
ap.add_argument('--y', type=float, default=0.0, help='shift the square crop down (+) or up (-), fraction of its size')
ap.add_argument('--zoom', type=float, default=1.0, help='zoom into the crop (1.2 = 20 %% closer)')
ap.add_argument('--out', default=str(Path(__file__).resolve().parent / 'tone.js')); ap.add_argument('--preview')
a = ap.parse_args()
WORK, N = 480, 240

def smooth(m, r):
    k = np.ones(2 * r + 1) / (2 * r + 1)
    m = np.apply_along_axis(lambda v: np.convolve(np.pad(v, r, mode='edge'), k, 'valid'), 0, m)
    return np.apply_along_axis(lambda v: np.convolve(np.pad(v, r, mode='edge'), k, 'valid'), 1, m)

if a.placeholder:
    v, u = np.mgrid[0:WORK, 0:WORK] / WORK
    head = ((u - 0.5) / 0.17) ** 2 + ((v - 0.36) / 0.215) ** 2 < 1
    neck = (np.abs(u - 0.5) < 0.07) & (v > 0.5) & (v < 0.66)
    body = ((u - 0.5) / 0.44) ** 2 + ((v - 1.02) / 0.36) ** 2 < 1
    mask = smooth((head | neck | body).astype(float), 3)
    light = 0.55 + 0.35 * np.clip(1 - np.hypot(u - 0.42, v - 0.3) * 1.6, 0, 1)
    tone = mask * light * np.where(body & ~head & ~neck, 0.75, 1.0)
else:
    if not a.photo: sys.exit('give a photo, or --placeholder')
    side = f'min(iw\\,ih)/{a.zoom}'
    vf = (f"crop={side}:{side}:(iw-{side})/2:max(0\\,min(ih-{side}\\,(ih-{side})/2+{a.y}*{side}))," +
          (f"gblur=sigma={a.blur}," if a.blur > 0 else '') + f"scale={WORK}:{WORK}:flags=area,format=gray")
    raw = subprocess.run(['ffmpeg', '-v', 'error', '-i', a.photo, '-vf', vf, '-frames:v', '1', '-f', 'rawvideo', '-'], capture_output=True)
    if len(raw.stdout) != WORK * WORK: sys.exit('ffmpeg could not read the photo:\n' + raw.stderr.decode(errors='ignore'))
    g = np.frombuffer(raw.stdout, np.uint8).reshape(WORK, WORK).astype(float)
    bg = np.zeros_like(g, bool)
    if a.bg > 0:  # flood fill the light background from the borders
        light = g > a.bg
        bg[0, :] = light[0, :]; bg[-1, :] = light[-1, :]; bg[:, 0] = light[:, 0]; bg[:, -1] = light[:, -1]
        while True:
            grow = bg.copy()
            grow[1:] |= bg[:-1]; grow[:-1] |= bg[1:]; grow[:, 1:] |= bg[:, :-1]; grow[:, :-1] |= bg[:, 1:]
            grow &= light
            if (grow == bg).all(): break
            bg = grow
    mask = smooth(1 - bg.astype(float), 3)
    tone = (0.13 + 0.87 * np.clip((g - 40) / 185, 0, 1) ** 1.15) * mask
    print(f'person covers {100 * (1 - bg.mean()):.0f}% of the square' + (' (background kept)' if a.bg <= 0 else ''))
    if a.bg > 0 and bg.mean() < 0.05: print('NOTE: almost no light background found; if it is dark or busy, try --bg 0')

t = tone.reshape(N, WORK // N, N, WORK // N).mean((1, 3))
b = (np.clip(t, 0, 1) * 255).astype(np.uint8)
Path(a.out).write_text(f'window.TONE_N={N};window.TONE_B64="{base64.b64encode(b.tobytes()).decode()}";\n')
if a.preview:
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'gray', '-s', f'{N}x{N}', '-i', '-', a.preview], input=b.tobytes())
print('wrote', a.out)
