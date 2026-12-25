# The fixed setup of the four channels

Chosen once, kept for good. Everything on this page stays the same from video to video; only the story changes. davinci decode is locked and made every day by the engine. The other three are waiting for the owner's yes; after that they are locked the same way.

| | davinci decode | diogenes decode | dionysus decode | daedalus decode |
|---|---|---|---|---|
| What it is for | one painting, and the story inside it | **thought experiments** | **introduces historical figures**, tells famous stories from history | how things around us work: **complex, underrated, overlooked mechanisms** |
| Look | One long look | Smooth clay, a small town | Smooth clay, wherever history happened | White model |
| First words | something startling about the painting on the screen | "You ..." (you are inside it) | "This is <Name>." | "Every time you <everyday action>, ..." |
| Last words | back to the painting, which now means something else | what it means for you, and a warm or uneasy last picture | one dry line that turns the story over | "Tonight, look at ..." |
| Voice | davinci B | diogenes A | dionysus A | daedalus C |
| Captions | white serif | yellow, fat round serif | yellow, fat round serif | dark blue, round sans |
| Music | piano, always the same piece | guitar, music box, soft strings | a small army band | marimba, plucked bass, small clicks |
| Length | 65-88 s | 60-75 s | 60-75 s | 60-75 s |
| Model to copy | `catalog/locked/fall-of-icarus.json` | `clay/box_clay.py` | `clay/nap_clay.py` | `clay/stitch.py` |

## For all of them
- 1080 x 1920, **30 pictures a second**, sound at -15 LUFS with peaks below -1.5 dB.
- One story, one narrator, one thread from the first line to the last (how to write it: `PLAYBOOK.md`, "Writing the script"). 135-175 words for the three model films.
- Nothing is written on the screen except the captions and the channel's name: small near the top (it is part of the look), large in the caption's place after the last word.
- Captions: two to five words, on the word as it is spoken, never two at once. Always in the same place.
- The picture shows what the voice says, at the moment it says it. When a word names a thing, that thing is on the screen.
- True stays true. Every fact has a page that says so; a doubtful one is told as a story ("the story goes", "they say").

## The clay films (diogenes, dionysus)
**What the owner asked for on 2026-12-25:** "the figures are vibrating and the animation is choppy"; "a little ruggedness on the clay is good but its too rugged right now. it needs to be smoother."

- **Movement flows.** 30 different pictures a second. Every movement starts softly and arrives softly, eyes first, hands and ears a little later. Nobody ever trembles: there is no noise in any position, the same grain in every picture, and a figure that has nothing to do breathes slowly and blinks. Fast moments get the blur a real camera would give them.
- **The clay is smooth:** wide, soft, shallow thumb marks, a trace of finger prints here and there, a waxy shine; no cracks, no lumps. How rugged it is, is one number, `RUG` in `clay/kit.py`: **.50**. (The pilots that were too rugged had 1.)
- **Near things are smoother still.** What fills the picture (the inside of a box, a button, a wall right behind somebody) gets `size=2.6` or more, `wear=.16`, `prints=0`: seen from very near, ordinary thumb marks look like rough ground.
- **People:** egg-shaped heads, long noses, big ivory eyes with small pupils and thick lids, thick fingers, simple clothes in one or two colours. Hands really touch what they hold: a stalk or a stick runs through the fist, a box lies between two palms. A forearm that points straight at the camera looks like a ball with a hand on it: let the elbow stand out to the side (`hlout`, `hrout`). A famous person gets the pose everybody knows (Napoleon's hand in his waistcoat: `tuck`). Mouths open on the spoken words; a big shout goes up behind the nose, with one clean row of teeth. The lead keeps the same face, the same clothes and one strong colour through the whole film.
- **Places:** small handmade sets with depth behind the people. Warm ground, turquoise or pale yellow sky, soft sun from one side, the background out of focus. One strong pair of colours per film (red and teal; blue and cream).
- **The first picture** is a cover: one strong thing or one whole face, never cut off at the eyes, nothing behind the channel's name.
- **Camera:** a new picture every 1 to 4 s, 30 to 36 in a film. Close on a thing or a hand, a face, everybody together, a face. The camera always moves a little, slowly, and never shakes.
- **diogenes** happens to "you": the same young person with brown curls and a yellow hoodie, in the same small town with red roofs. Every idea becomes one thing that can be held, opened, dropped or handed over. Jokes are quiet, the ending is warm.
- **dionysus** is told straight-faced while the picture is funny, or the other way round. Clothes, hair, weather and objects belong to the year of the story; check them before building.

## The white model (daedalus)
- **Everything is white** on a pale ground: the thing itself, cut open or with its front taken away, big in the middle. **A part gets its colour only when the voice speaks about it:** red for the part that matters most, blue for the second, yellow for the one that catches, green for "right". When the story moves on, the colour goes.
- **One mechanism, taken apart step by step**, always seen from the same side, so that nobody has to find their way again. Big simple shapes; no labels, no arrows, no numbers.
- **The idea must be brave** (the owner, 2026-12-25: the lock was "too simple"): something within arm's reach that nobody at the table can explain. It starts with a riddle that sounds impossible, and every step answers one question and asks the next. After the answer, the person who thought of it, then back to the viewer's own hands.
- People are small white figures without faces, like in an architect's model; the one we talk about has colour.
- **Camera:** one slow move at a time, a cut only when the place changes.

## How a film is made
Everything is free and runs on GitHub's machines; the filming takes about an hour on 36 of them.
1. **Story:** script in `pilots/five.json` (lines, sections, silences, names spelled the way they are spoken). Research first; sources go with it.
2. **Voice:** a line in `pilots/read.txt` reads it several times in the channel's own voice; `pilots/join_voice.py` picks the best reading of every section and writes the time of every word to `pilots/work/`.
3. **People and places** are built in code: `clay/puppet.py` (a person), `clay/kit.py` and `clay/sets.py` (clay, ground, houses, trees), then a file per story with its cast, its places and `SHOTS`: who does what on which word, and where the camera is. The white model is `clay/stitch.py`.
4. **Look before filming:** stills of every shot, then a small film of the whole story (360 pixels wide, 8 samples).
5. **Film:** a line in `clay/film.txt`: `<story> 36 1080 14`. A few shots again: `<story> 10 1080 14 2,4,20`.
6. **Check:** `python clay/check.py film <folder> <story>` finds what trembles, what jumps and what is too fast; `pilots/shutter.py` gives the fast shots camera blur.
7. **Captions and sound:** `pilots/captions_five.json` and `pilots/join4.py`; `pilots/tunes_five.py` and `pilots/mix4.py`.

## Before a film goes out
- [ ] Watch it from start to end, then every shot as three stills at full size.
- [ ] Nobody trembles, nothing jumps (`clay/check.py`), no hand floats beside the thing it holds, no teeth outside a mouth, nothing passes through anything else and nothing ends in the air (a sash runs all the way round, a hat has a real brim; look for hands that come out of somebody's chest and shoes that come through a skirt: somebody in a long dress runs with `stride=.46, lift=.20`).
- [ ] Every caption can be read on its background and stands at the right moment.
- [ ] The voice says every word of the script; music never covers it: `SET=five python pilots/clear.py <channel> <film>` gives every line .90 or more, .95 on average.
- [ ] Loudness -15 LUFS, peak below -1.5 dB, 1080 x 1920, 30 pictures a second.
