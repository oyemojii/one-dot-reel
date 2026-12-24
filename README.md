# one-dot-reel

A Claude skill that makes a **"one dot" personal-story Reel** with you, for free, on your own computer.

A single bright dot hops from word to word on the beat and tells your story: your years of experience, your name, how you
started, the brands you've worked with, what you do, your best result, your process, your services, a "1 person" moment
where the dots multiply into your halftone portrait, a message and your handle. It starts light, flips to dark mode on
the drop, and loops back to the start. 1080x1920, about 31 seconds.

You talk to Claude; Claude asks for your story, a photo and a colour, fills in the template, checks stills with you and
renders the video. No paid tools, no AI video credits: it is all code (HTML canvas + headless Chrome + ffmpeg).

## Install

Clone into your Claude skills folder:

```bash
git clone https://github.com/oyemojii/one-dot-reel ~/.claude/skills/one-dot-reel
```

Then ask Claude (Claude Code, or the Claude desktop app's Code tab) something like *"make me a one-dot reel about my
journey"*.

### Needs

- [Node.js](https://nodejs.org) 18 or newer
- [ffmpeg](https://ffmpeg.org) on your PATH
- Python 3 with numpy (`pip install numpy`)
- Google Chrome, Chromium or Microsoft Edge (already installed is fine; set `CHROME=/path/to/browser` if it isn't found)
- Windows: run the `.sh` scripts from Git Bash

## Sound

Three options, Claude will ask:

1. **Own music** (default): synthesised from the dot's movements, so every landing is a note. Free to post anywhere.
2. **A trending track** with Instagram's **Use audio**: the picture is locked to that track's beat to the millisecond, and
   the video is exported silent so you add the track in the app (the legal way to use it).
3. **Your own licensed track**: locked to the beat and baked in.

## Use it without Claude

```bash
cp -r template my-reel && cd my-reel && npm install
# edit reel.config.js (your story) and run: python make_tone.py photo.jpg
sh build.sh                       # out/reel.mp4
```

Stills to check: `SUB=1 node shots.js 1 5 9 14 19 23.3 27 && sh sheet.sh`. More in `SKILL.md`.

## Credits

- The "one dot" style is studied from a reel by **Hammad Mahmood ([@hammad.dezign](https://www.instagram.com/hammad.dezign))**,
  broken down with his [reverse-engineer-reel](https://github.com/Hammad4-art/reverse-engineer-reel) skill (MIT). This
  project rebuilds the system (timing, motion, layout ideas) in its own code; it contains none of his content, music or
  artwork. If your reel uses this style, crediting him is a kind thing to do.
- Font: [Poppins](https://fonts.google.com/specimen/Poppins) by Indian Type Foundry, SIL Open Font License 1.1
  (`template/fonts/OFL.txt`).
- Everything else: MIT, see `LICENSE`.

## Your content, your responsibility

Only use photos of yourself or of people who agreed, name brands only with their OK, and keep the numbers true.
