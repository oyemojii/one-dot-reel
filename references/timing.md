# Timing map

Everything is written in **music time** m: 120 BPM, a beat every 0.5 s, an 8th note every 0.25 s. With own music
real time = m. With a reference track, `sync.js` maps real time → m (`M()` in `index.html`), so the same m-times land on that
track's notes. The main piece runs m 0 to 30.5, then cuts back to the hook: a seamless loop.

The dot ("key" in `buildKeys()`) lands on an 8th note almost every time; each landing draws a ripple and, with own music,
plays a pluck. Text and cards appear on the landing itself, never between. Three moments carry the energy: the bass drops out
before them and slams back on them.

| m (s) | Chapter | What happens | Config |
|---|---|---|---|
| 0 to 2.47 | A hook | Big number + "+": the dot lands 7 times (0.25, 0.5, 1.0, 1.25, 1.5, 2.0, 2.25), the "+" spins on 0.25 / 1.0 / 1.5, the selection box widens and its tag counts the years; zoom into the hole of the "+" from 2.25 | `hook` |
| 2.5 to 4.45 | B name | "Hi," + "I'm" (2.95), first name 3.0, last name 3.25, role slides in 3.5, box 4.0 | `name` |
| 4.5 to 6.45 | C origin | One line per beat (4.5, 5.0, 5.5, 6.0), icon turns accent on the next 8th; the last hero flies up into the next title | `origin` |
| 6.5 to 9.42 | D work | One light card every 0.75 s; the dot taps it on the next 8th (Added, order toasts, bars go Live, Launch → Live); name, years, detail | `work` |
| 9.5 to 10.5 | switch | The dot becomes a toggle knob, flips at 10.0 to 10.2, a black iris closes 10.25 to 10.5 | |
| **10.5** | **drop 1** | Dark mode, the bass returns | |
| 10.5 to 13.0 | E craft | Three tiles (11.0, 11.25, 11.5), a bar counts 0 → `count` (11.75 to 12.5), checks 12.5, zoom out 12.75 | `craft` |
| 13.0 to 16.8 | F growth | Title punches in, the counter ticks every 8th from 13.5 along a glowing chart | `growth` |
| **16.0** | **drop 2** | The payoff number in green with a burst; badge pops 16.25 | |
| 16.75 to 17.95 | G process | Three steps, one per 8th (17.0, 17.25, 17.5) on a timeline | `process` |
| 18.0 to 20.0 | H services | One dark card per beat, tapped on the next 8th | `services` |
| 20.0 to 23.0 | I solo | Black, only the dot: "1 person" 20.0, 4 dots 20.5, "4 brands", the grid multiplies every 8th 21.0 to 22.75, "and growing" 21.75; dots resolve into the portrait 22.7 to 23.35 | `solo`, `tone.js` |
| **23.0** | **drop 3** | The portrait lands; slow push-in until the end | |
| 24.0 to 27.75 | J message | Summary line 24.0, one word per 8th 25.0 to 26.0, the dot bounces on the last word | `message` |
| 28.0 to 30.45 | K sign-off | Name 28.0, role 28.5, handle 29.25, underline 29.55, everything fades 30.15 to 30.45 | `signoff` |
| 30.5 | loop | The dot flies back to the start; hard cut to the hook | |

Video length: own music 916 frames (30.53 s). Synced: the track's own length when its tail after the loop point is under 1 s
(that tail shows the hook again, like the original reel), otherwise it ends at the loop point.

## Changing timing

- **Words, numbers, icons, card types:** config only. Nothing else moves.
- **A slower or faster feel:** pick a track with a different tempo and sync to it; everything stretches with the music. Near
  120 BPM looks best; below ~105 the moves feel sluggish, above ~135 text is hard to read.
- **Moving one landing:** change its `key(t, x, y, {h})` in `buildKeys()` and the matching appear time in that chapter's
  `scene` function (they are written next to each other with the same numbers). Keep it on a multiple of 0.25.
- **Dropping a chapter:** don't. Every chapter's landings are beats the music expects; an empty stretch feels broken.
  Give it different words instead (e.g. services → "What's next").
- **Text that should switch on the beat** uses `tf` (the frame's centre time), motion uses `t` (each motion-blur sample).
  Mixing them up makes text flicker or double during the blur.
