# The fixed setup of the four channels

Chosen once, kept for good. Everything on this page stays the same from video to video; only the story changes. davinci decode is locked and made every day by the engine. The other three were made again on 2026-12-29 (bright handmade clay, real stop-motion, the first voices back) and are waiting for the owner's yes; after that they are locked the same way.

| | davinci decode | diogenes decode | dionysus decode | daedalus decode |
|---|---|---|---|---|
| What it is for | one painting, and the story inside it | **thought experiments** | **historical figures**, and famous stories from history | how things around us work: **complex, underrated, overlooked mechanisms** |
| Look | One long look | Bright handmade clay in daylight: big round eyes under heavy lids, plain strong colours | the same clay, in the year of the story | White model in a dark studio, one red thread; people of white plaster who stand still like statues |
| How it moves | the camera glides | real stop-motion: 12 poses a second, one quick new pose, then it holds; the camera stands still | the same | only the machine and the camera move, smoothly |
| First second | something startling about the painting on the screen | a hand does something strange to one thing | a famous person does something that makes no sense | the mechanism does something impossible, from very near |
| Last words | back to the painting, which now means something else | an order, six words or less, about the thing | an order, six words or less, about the thing | what the person who thought of it did with it |
| Voice | davinci B | diogenes A (`pilots/refs/`) | dionysus A | daedalus C |
| Captions | white serif | yellow, fat round serif, dark brown edge | the same | cream, plain sans |
| Music | piano, always the same piece | an old modal tune: harp, low flute, strings, frame drum | a small orchestra with one real tune, B minor to D major; a hall that goes deaf | a clockwork waltz: plucked strings, celesta, clarinet |
| Length | 65-88 s | 65-80 s | 65-80 s | 65-80 s |
| Model to copy | `catalog/locked/fall-of-icarus.json` | the ring (`looks/bright.py`, `looks/moves.py`) | Beethoven, 1824 (same files) | the knot (`clay/stitch2.py`, `looks/plaster.py`) |

## For all of them
- 1080 x 1920; davinci and daedalus **30 pictures a second**, the clay films **24, with 12 poses a second** (every pose stays for two pictures, that is what stop-motion looks like). Sound at -15 LUFS with peaks below -1.5 dB.
- One story, one narrator, one thread from the first line to the last.
- Nothing is written on the screen except the captions, the channel's name (small near the top) and, for the last two seconds, the name with one line under it.
- Captions: two to five words, on the word as it is spoken, never two at once. Always in the same place.
- The picture shows what the voice says, at the moment it says it. When a word names a thing, that thing is on the screen.
- True stays true. Every fact has a page that says so; a doubtful one is told as a story ("they say").

## How the three stories are told
**What the owner said on 2026-12-26 about the films before these:** "it feels like it's made for children"; "maybe it's because of the music and the storytelling". They were right, and it had four causes: the voice was slowed down to 135 words a minute with long pauses, as if for a child; the music was toy instruments; the figures were round smiling toys; and the stories explained and joked. So now, measured on the most watched clay stories there are (five of them, up to 44 million views):

1. **Length and pace.** 210 to 255 words in 70 to 82 seconds. The narrator talks 94 % of the time, 180 to 200 words a minute, with 4 to 9 pauses, almost none longer than .6 s.
2. **The first second** is a macro picture of something being touched, and one strange action in the present tense. No name, no year, no context, no question, no greeting. ("A shepherd pulls a gold ring off a dead man's finger.")
3. **One object carries the story and its meaning** (a ring; a sleeve; a thread). It is in the first line, at the turn, and in the last line.
4. **Every sentence is one action that can be filmed.** Short, parallel, present tense. Who it is and when it was come in one short line, after the strange thing. The rule or the problem is clear after 10 to 13 seconds.
5. **People speak in two to four short lines**, two to seven words each, spoken by the narrator without acting them out.
6. **The turn** comes at about 60 % and is one calm sentence or one picture. It is not announced and not explained.
7. **Then it is about you.** At 45 to 58 seconds one sentence names a grown-up weakness. Two or three small scenes from grown-up life follow, exact and a little embarrassing (the phone that wasn't yours, the change you kept, the mother whose hair you comb).
8. **The end:** back to the object in one or two short sentences. The last words are an order or a picture, six words or less.
9. **Never:** jokes by the narrator, riddles, "imagine", "did you know", "fun fact", "but here's the thing", exclamation marks, a moral, a summary, a word that explains a feeling the picture already shows.

**The narrator** is the voice the owner picked, the same in every film of a channel: warm, close to the microphone, dry, never theatrical. Several readings, the best part of each joined. **The music** has a real tune and follows the story: it starts with the first word, gets thinner when it is about you, and comes back for the end. No drones: the owner heard them in the films of 27 December and called the music worse. It lies about 16 dB under the words and comes forward in every pause. Every touch in the picture has its small real sound.

## The clay films (diogenes, dionysus)
- **Everything is bright handmade clay.** Big smooth oval heads on small bodies, very big round cream eyeballs with one small matte black pupil, thick heavy lids, rolled eyebrows, a long soft nose, a tiny thin mouth, hair of combed clay strands, plump hands. Deadpan: nobody smiles, nobody acts. That dry face is what keeps it grown-up.
- **Light:** soft daylight, turquoise sky, plain strong colours (coral red, mustard, turquoise, lilac, green). Night is a plain royal blue with warm light from one side. Never dark, never realistic: the owner turned that down on 2026-12-29.
- **Shots:** 41 to 48 in a film, 1 to 2 seconds each, a hard cut on the word. The same set-ups come back. Always one clear thing in the middle, little around it.
- **The same person stays the same person:** every character has one portrait that all pictures follow (`looks/puppet_<name>.jpg`), and one more for hands. "You" is always the same tired man.
- **Movement** is a new pose, not a video: the eyes go to the side, a hand closes, a head turns, a blink. It snaps in one or two twelfths of a second and then holds completely still. What does not move is the very same picture, so nothing can tremble or melt. The camera does not move.

## The white model (daedalus)
- **A dark studio.** White porcelain, one deep red thread, steel and brass only where they matter, one hard warm lamp from the side, a cold light from behind. So near that threads have fibres and cloth has yarns.
- **One mechanism, taken apart step by step.** Big simple shapes, cut open where nobody can look; no labels, no arrows, no numbers. The second thread becomes gold when it matters.
- **The idea must be brave:** something within arm's reach that nobody at the table can explain. The first line shows the impossible thing, every sentence answers one question and asks the next, and the whole mechanism is understood after 40 seconds.
- **Then the person who thought of it:** figures of white plaster like in a museum, blank eyes, black behind them, one fixed face for each person. They stand completely still; the camera glides past them through the depth of the picture. The red thread runs through every picture. What this person gained or gave up is the end of the story.
- **Camera:** 20 shots of the machine, 1 to 3 seconds each, 17 of the people. It always glides a little and never shakes.

## How a film of the three is made
Everything is free and runs on GitHub's machines. (The films before 2026-12-26 were built in Blender figure by figure: `pilots/five.json`, `clay/`; that way is not used for people any more.)
1. **Story:** script in `pilots/six.json` (lines; sections = what is read in one breath; how years are spoken). Research first; sources go with it. Captions by hand in `pilots/captions_seven.json` (`|` = next caption, `/` = second line).
2. **Voice:** `pilots/readers.json` reads it several times in the channel's voice (Qwen3-TTS; the references in `pilots/refs/` are the picked voices without their long pauses) and lets a listening program mark every part. `pilots/join_six.py` takes the best part of each, sets the pace and writes the time of every word to `pilots/work/<channel>_seven.json`.
3. **Shots:** `looks/bright.py`, one line for every action: on which word it starts, what the picture shows, who is in it. `looks/plaster.py` the same for the plaster people.
4. **Portraits**, one for every person, then the **pictures:** `python looks/bright.py looks/<set>.json <ring|beethoven> <seeds> [shots]`, then `echo "<set> klein <machines>" > looks/draw.txt` and push (FLUX.2 klein, 20 to 45 minutes a picture, at most 40 machines at once in all workflows together). Look at every single one. What is wrong in one place is repaired there (`looks/mend.json`: a box and one sentence); what is wrong altogether is drawn again with other words. Wide pictures without named people use the short `FAR` text, otherwise houses and hills get faces. Hands follow the hand portrait.
5. **Poses:** `looks/moves.py` says for every shot which one to three things are different ("the small black pupils have moved all the way to the left edge") and how many twelfths of a second each pose stays. `python looks/order.py <set> <machines> <shots>` orders them: the picture model gets the finished picture and the words "exactly the same picture again, only one thing is different". `looks/poses.py` lays only the part that moved over the first picture. `looks/boxes.json`: only this part of the picture is drawn again, which takes a third of the time. **Eyes, lids and small leans of the head are made by code** (`looks/eyes.py`, no model, no waiting): the pupils slide to any place, skin-coloured lids close to any degree, the head leans two to five degrees around the neck. The model paints black patches or white blobs instead of closed eyes, so every first picture is drawn with open eyes. `python looks/eyes.py find <out.jpg> <pictures>` finds the eyeballs and writes them into `looks/eyes.json` (look at the sheet, enter the missing ones by hand), `show` tries one pose. Blank eyeballs get pupils and grey lower lids get skin with `looks/pupils.py`. A puppet with thick clay pads as upper lids (the woman with the bun, the shepherd in some pictures) needs a fifth number per eye in `looks/eyes.json`: where the lower edge of the pad lies (-1 top of the ball, 0 its middle, 1 the bottom); the first four numbers are then the whole ball with the part under the pad; a sixth number only for a very thin pad (its height, normally .55). This works for faces seen from the front; for a face half from the side let the picture model draw the blink in a small box around the eyes. Look at every pose with `python looks/faces.py <out.jpg> <channel> <shots>`: patched lids and ghost rings cannot be seen on small sheets. **A shot longer than about 1.8 seconds is cut in two:** the second part is the same set, closer (`AGAIN` in `looks/bright.py`: `"=shot@second+closer^x,y"`, its poses in `AGAIN` in `looks/moves.py`); it is enlarged from the drawing at that size, so it stays sharp. For the plaster people a depth map instead of poses: `looks/depth.txt`, `looks/glide.py`.
6. **The machine** (daedalus): `clay/stitch2.py` in Blender, a line in `clay/film.txt`: `stitch2 35 1080 14`. `pilots/frames.sh <folder> looks/in/frames_stitch2_*.mp4` takes the finished pictures apart again. Then the camera blur, so that the fast needle does not flicker: `python pilots/shutter.py <folder> <new folder> <cuts in seconds> 30` (the cuts are `CUT` in `clay/stitch2.py`). Look at the pictures around every place that `clay/check.py film` calls sudden: a thing that leaves the picture can take its light with it in a single picture.
   **Where finished work arrives:** every machine saves what it made as a small commit into `looks/in/` on the working branch (`looks/keep.sh`). The release `pilot-assets` is full (1000 files), nothing new fits in there. Empty `looks/in/` before a pull request to main.
7. **Together:** `python pilots/film_seven.py <channel> frames <folder>`, then `... join <folder> <silent.mp4>` (captions, the channel's name, the last card). What is different for a single shot is in `pilots/seven_cut.json` (`pic` = which drawing, `plan` = other timing, `zoom` and `at`, `cam` for the plaster people).
8. **Sound:** `SET=seven python pilots/mix4.py <channel> <silent.mp4> <film.mp4>`; music and sounds are in `pilots/tunes_seven.py`.

## Before a film goes out
- [ ] Watch it from start to end, then every shot as a row of ten stills (`SET=seven python pilots/rows.py <channel> <pictures> <out>`), because faults hide in the middle and at the end of a shot: no sixth finger, no second ring, no face that melts, no nose or ear that changes, no sleeve that is cut off, no real skin, no house with a face. A hand has the same skin as the face it belongs to.
- [ ] The first second alone: would a grown-up stop for it?
- [ ] Nobody trembles, nothing jumps (`clay/check.py film <pictures> <cuts>`).
- [ ] Every caption can be read on its background and stands at the right moment.
- [ ] The voice says every word of the script at 180 to 200 words a minute; music never covers it: `SET=seven python pilots/clear.py <channel> <film>` gives every line .90 or more, .95 on average.
- [ ] A sound program hears no "music for children" in it (YAMNet).
- [ ] Loudness -15 LUFS, peak below -1.5 dB, 1080 x 1920, 24 pictures a second for clay, 30 for daedalus.
