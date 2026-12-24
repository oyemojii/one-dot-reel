# The interview

Ask a few questions at a time, in the person's language, and offer an example answer with each so they know the size of
answer that fits. Each question fills one part of `reel.config.js`. Words go on screen for half a second or less: 1 to 3
words per line is the target.

| # | Ask | Fills | Tips |
|---|---|---|---|
| 1 | Whose story is it: yours, or a brand's? | everything | A brand works too: "years in business", the founder's photo or the logo-free product, "1 team" instead of "1 person" |
| 2 | How many years have you been doing this, and since which year? | `hook.num`, `hook.line`, `hook.from`, `hook.to` | The number is huge on screen, 1 or 2 characters. `line`: "years of e-commerce", "years of design". The tag counts `from → to` |
| 3 | Your name, and what you call yourself in 1 to 3 words | `name.first`, `name.last`, `name.role`, `signoff` | Two short lines read best ("Sara" / "Khan"). Role: "Brand designer", "E-commerce expert" |
| 4 | How did you start, and what came next? 4 steps | `origin[4]` | Each step is a small lead-in (`k`: "I started with", "then", "now") and a 1 to 2 word hero (`h`). The last hero becomes the next title, so make it a verb or field ("scaling brands") |
| 5 | 4 brands, clients or projects, with years and one detail each | `work.items[4]`, `work.title` | Ask whether they may name them publicly. Card type by what they did: `cart` (store or product), `orders` (sales), `chart` (ads or growth), `launch` (a launch). Product icon for cart/launch: `tee`, `bottle`, `bag`, `camera`, `star` |
| 6 | One line about what you do best, and 3 parts of it | `craft.title`, `craft.tiles[3]` | Title shows as kicker / hero / meta: ["I design", "brands", "and scale them 0 → 100"]. Tiles are labels under a logo mark, a colour palette and "Aa" type, so design-like words fit (they can be renamed to anything) |
| 7 | One result you're proud of, as a from → to number | `growth` | "$100K → $600K", "2K → 50K followers", "0 → 120 stores". It must be true. The counter ticks 10 steps from `from` to `to`; `prefix`/`suffix` hold "$", "K", "+". `badge` is the multiple ("6×") or empty. `stat` is the line under it: "4 brands · 7 years" |
| 8 | Your process in 3 words | `process.steps[3]` | "Idea / Build / Result", "Plan / Make / Grow". Icons: `bulb`, `gear`, `trend`, `pen`, `code`, `check`, `play`, `chat`, `camera`, `star`, `target`, `poster` |
| 9 | 4 services you offer | `services.items[4]` | Name + a short detail. Card types: `store` (a shop page), `ad` (a sponsored post), `fan` (creatives fanning out), `scale` (budget slider and bars). Match what they really sell |
| 10 | Do you work alone or with a team? | `solo[3]` | The black "it's just me" moment: "1 person", "4 brands", "and growing". A team: "3 people", "40 clients", "one studio" |
| 11 | What do you want the viewer to feel or do at the end? | `message.line`, `message.words` | Up to 5 words, one per 8th note: "The next one is yours", "Let's build yours next". The line above sums up: "7+ years of e-commerce." |
| 12 | Your handle | `signoff.handle` | "@name". The underline draws under it |
| 13 | Your accent colour | `accent` | One bright colour that reads on both light and black: blue `#007FFF`, orange `#FF5A1F`, green `#16C784`, pink `#FF3D8B`, purple `#7B61FF`. Avoid dark or pale colours |
| 14 | A photo | `make_tone.py` | Head and shoulders, face in the upper middle, plain light background, good light. Their own photo, or one they're allowed to use |
| 15 | Sound | `references/sound.md` | Own music, a trending track via "Use audio", or their own licensed track |

Before filling the config, read the whole story back to them as the reel will show it (one line per chapter) and ask if
anything is wrong or missing. Numbers and brand names are the things people most often correct.
