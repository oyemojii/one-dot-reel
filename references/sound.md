# Sound

The beat carries half of this style: every landing is a note, and the three drops (10.5, 16.0, 23.0) only hit if the
music drops with them. Pick one of three routes and say clearly what it means for posting.

## A. Own music (default)

`music.py` writes 120 BPM house-pop in A minor from scratch (numpy, no samples): kick, clap, hats, bass, pad, a pluck on
every dot landing (the counter climbs in pitch, the message words play a phrase), pops, clicks, whooshes, risers and an impact
on each drop. It reads `cues.json` (from `node render.js info`), so it always matches the picture. Free to post anywhere,
monetised or not. Tweak `KEY` to transpose, `SECT` for what plays where, gains for loudness of each part.
`build.sh` normalises to -14 LUFS (the level Instagram and TikTok play at).

## B. A trending track, posted with Instagram "Use audio"

People love a track they already know. Its rights stay with the platform's licence, so the video must go up **silent** and
the track is added in the app:

1. Get the track only in a way the person may (their own download of a reel they can access, or a screen recording of it).
   Don't get around a platform login. It's used only to measure the beat; it never goes into the file they post.
2. `python sync.py track.mp4` (add `--start S` to begin S seconds into the track). Then `node render.js info` and
   `python sync_check.py track.mp4`: every landing should have a hit within 60 ms.
3. `REF=track.mp4 sh build.sh` gives `out/reel.mp4` (silent, to post) and `out/reel-preview.mp4` (with the track and a
   PREVIEW label, to check the sync; never post it).
4. Posting: open the reel with the track in Instagram → tap the audio name → **Use audio**, then pick `reel.mp4` from the
   gallery. In the audio editor keep the start at **0:00** (or at the same S as `--start`). Play it once in the editor before
   posting: the first ripple should land on the first pluck. If the "Use audio" button is missing, the creator has turned it
   off; then use route A or C.

Business and creator accounts may not get every commercial track in "Use audio"; that is the platform's rule, not a bug.

## C. Their own licensed track

A track they bought, a library they pay for, or music made in a tool whose terms let them use it. Sync it like B, then
`REF=track.mp3 BAKE=1 sh build.sh` bakes it into `out/reel.mp4`. Keep the licence or receipt.

## Sound for the SFX only

Route A makes its own SFX. For B and C the track's own hits do the work; adding pops on top usually muddies it. If they
want extra clicks, use free CC0 sounds (Freesound with the CC0 filter, Pixabay sounds) and duck the music 2 to 3 dB for
~120 ms under each one so they cut through.
