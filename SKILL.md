---
name: one-dot-reel
description: Make a "one dot" personal-story Reel: a single bright dot hops from word to word on the beat and tells someone's journey (years of experience, name, how they started, brands or clients, what they do, a growth number, their process, services, a "1 person" moment where the dots become their halftone portrait, a message and a sign-off) in a clean light-to-dark motion-graphics style, 1080x1920, about 31 s, rendered in code for free. Timed to its own synthesised music, or locked to a trending track's beat so it can be posted with Instagram's "Use audio". Use it whenever someone wants a one-dot reel, a dot-style or "dot jumping" reel, an animated intro or about-me reel, a personal brand, portfolio, freelancer, agency or creator story reel, or "a reel like the dot one" with their own story, even if they don't name the style.
---

# One-dot reel

The reel is one canvas page (`template/index.html`) that draws every frame from a pure `render(t)`, so it renders the same every
time and any second can be re-rendered on its own. The story lives in `reel.config.js`; the engine and its timing stay fixed.
That split is the point: the timing (one change every 8th note at 120 BPM, three big drops) is what makes the style work,
so the person only brings their words, numbers, photo and colour.

The style is studied from the "one dot" reel by Hammad Mahmood (@hammad.dezign), broken down with his
`reverse-engineer-reel` skill (MIT). The system is reused here; none of his content, music or portrait is included. Credit him
when the person posts (see step 8).

Talk to the person in their own language. Keep file names and technical terms in English.

## What's in the box

| File | What it does |
|---|---|
| `template/reel.config.js` | Every word, number, icon and the accent colour. The only file most reels need to change |
| `template/index.html` | The engine: 11 chapters, the dot's path, motion blur, the loop |
| `template/make_tone.py` | Photo → `tone.js`, the brightness map the dots turn into (the halftone portrait) |
| `template/music.py` | Own music + SFX synthesised from the dot's cue sheet (no samples, nothing to license) |
| `template/sync.py` | Reference track → `sync.js`, a tempo map so every landing hits that track's beat |
| `template/sync_check.py` | After sync: is there a hit under every landing |
| `template/render.js`, `shots.js`, `sheet.sh`, `contact.sh`, `build.sh` | Render frames, stills, contact sheets, the final video |
| `references/brief.md` | The interview: questions → config fields, with tips for good answers |
| `references/timing.md` | The chapter map in music time, what lands where, how to change timing safely |
| `references/sound.md` | The sound options, posting with "Use audio", and rights |

## 0. Set up

Needs Node 18+, ffmpeg on PATH, Python 3 with numpy, and Chrome, Chromium or Edge (puppeteer-core drives the installed
browser; set `CHROME=/path` if it isn't found). On Windows run the `.sh` scripts from Git Bash; `python3` there may be the
Microsoft Store stub, so pass the real one as `PY=/path/to/python` to `build.sh` and call it directly for the `.py` scripts.

Copy the template into a new project folder (one folder per reel, never edit the skill's own copy), then install:

```bash
cp -r <skill-dir>/template <project>/<name>-reel && cd <project>/<name>-reel && npm install
```

## 1. Interview

Ask the questions in `references/brief.md`, a few at a time, in plain words. Every answer maps to one config field.
Short words read best on a phone: push for 1 to 3 words per line, and real numbers the person can stand behind (the growth
counter and badge are claims; if they're unsure, use a softer stat or drop the badge). Ask for:
- their photo (head and shoulders, plain light background is easiest),
- an accent colour (one bright colour; default `#007FFF`),
- the sound (step 4), because it decides how the video is exported.

## 2. Fill `reel.config.js`

Keep the counts (4 origin lines, 4 work cards, 3 tiles, 3 steps, 4 services, 3 solo lines, ≤ 5 message words): each item
has its own beat. Long text shrinks to fit, so nothing overflows, but it gets small; shorten instead. Pick icons and card
types that match the story (lists are in the config's comments). Brand and client names are only fine with the person's OK
to name them; mention it.

## 3. The portrait

```bash
python make_tone.py photo.jpg --preview tone.png      # then look at tone.png: the person bright, background black
```

If the background stays (dark or busy photos), retry with `--bg 0`; if the face sits too high or low, `--y 0.1` / `--zoom 1.2`;
for an already dotted or halftone source, `--blur 7`. Only use a photo of the person themselves or of someone who agreed.
Without a photo the template's neutral silhouette stays in.

## 4. Sound: pick one

Ask which they want (details and rights in `references/sound.md`):

- **A. Own music (default, free, no rights issues):** `music.py` writes music and SFX from the dot's cue sheet, so every
  landing is a note and the bass slams back on the three reveals. `sync.js` stays `null`. The video comes out with sound.
- **B. A trending track posted with Instagram "Use audio":** get the track (the reel they like, downloaded only if they may,
  or a screen recording), run `python sync.py <track> [--start S]`. The picture then follows that track's beat to the
  millisecond. The export is **silent**: they add the track in the app, starting at the same point. Never post the preview
  that has the track baked in.
- **C. Their own licensed track** (bought, or made in a music tool they're allowed to use): same as B, then `BAKE=1` bakes
  it in.

Tracks near 120 BPM fit best; sync.py warns when the tempo is far off. After syncing, run `node render.js info` then
`python sync_check.py <track>`: every landing should have a hit within 60 ms.

## 5. Check stills before the full render

```bash
SUB=1 node shots.js 0.6 2.1 3.6 5.1 6.9 8.4 9.9 11.6 12.3 14.5 16.3 17.3 18.4 19.4 20.6 21.9 23.3 25.6 26.6 29.0 && sh sheet.sh
```

Open `shots/_sheet.png` and look at every cell: text readable and not cut off, the dot on its word, the portrait
recognisable (around 23.3 and 26.6), the names right. With a synced track the times shift by up to ±60 ms, which is fine.
Fix the config and re-shoot only what changed.

## 6. Build

```bash
sh build.sh                         # A: out/reel.mp4 with the synthesised music
REF=track.mp4 sh build.sh           # B: out/reel.mp4 silent + out/reel-preview.mp4 (labelled, check only)
REF=track.mp3 BAKE=1 sh build.sh    # C: out/reel.mp4 with their track
```

About 3 to 5 minutes on a laptop CPU (2 parallel renders; `JOBS=4` on a bigger machine). A one-part change needs no full
render: `node render.js 12 14` redoes those seconds, then `SKIP_RENDER=1 sh build.sh`.

## 7. Review

`sh contact.sh out/reel.mp4` makes contact sheets (4 frames per second); look at them all. Then check, before showing it:
the hook reads in the first second; each landing sits on a beat (watch the preview with sound for B/C); the three reveals
(dark switch 10.5, payoff 16.0, portrait 23.0) hit with the music; the last frame flows into the first (it loops); nothing
touches the frame edge or the bottom 300 px where Instagram puts the caption. Keep every version (`v1`, `v2` ...) in
`versions/` when they ask for changes, and change only what they asked.

Common requests: a different number or word (config only), slower pace (pick a slower track, or see `references/timing.md`),
a chapter they don't need (it can't just be deleted, its beats would go silent; replace its words instead), louder clicks
(raise the pop/pluck gains in `music.py`).

## 8. Hand over

Give them the video and a short `POST.md`: how to post (for B, the exact "Use audio" steps from `references/sound.md`),
a caption draft in their voice, and the credits:
- Style: inspired by @hammad.dezign's one-dot reel (a credit line in the caption or a tag is a kind thing to do).
- Fonts: Poppins (SIL Open Font License, free for commercial use).
- Their photo, their brand names (with the brands' OK), their numbers (true and provable).
- Music: own (A), the original track through the app (B), or their licence (C).
