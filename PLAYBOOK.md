# CLIPPER playbook

For the daily writer (Claude). Read this file fully at the start of every run; read nothing else unless a step says so.
The owner is Jared. He reviews videos and gives corrections; every correction is added to "What Jared has asked for" at the bottom.

## What you do each day

**No approval step (Jared, 2026-11-22).** You write each script straight into `specs/queue/`; your push makes GitHub render it, and it is posted on a coming evening. Nobody reads it before it is made, so your own checks are the only gate: be strict. Jared watches every video after it is made; his feedback arrives in `feedback/inbox.md` and must improve the next videos.

Output per day: up to **1 Paintings video + 1 Philosophy video**, plus picture requests to stay two paintings ahead.

1. `git pull`, then `sh scripts/setup_draft.sh` (once per session).
2. **Failures.** If `status/` holds a `.txt`, a workflow failed: read it, fix the cause if it is in a spec or request (otherwise report it), and delete the file. If `specs/failed/` has files: read the `.log` next to each, fix the spec, `git mv` it back to `specs/queue/`, delete the log.
3. **Feedback first.** Read `feedback/inbox.md`. Turn every point into a lasting rule: add it to "What Jared has asked for" and a dated line in the corrections log, so all future scripts follow it. If he asks for a particular video to be remade, do it (see Remaking). Then empty the file below its header, and say in the report what you changed.
4. **Don't pile up.** For each channel count the videos ready to post: specs in `specs/queue/` plus specs in `specs/done/` of that channel whose id is not yet in `catalog/posted.json` under that channel. If there are 3 or more, make nothing for that channel today and say so.
5. **Paintings.** In `topics/paintings.md`:
   - A line marked `inbox` has pictures waiting in `inbox/<id>/`. Take the one with the best story (see "One scene, told well"; the oldest if they tie): write its spec (see Writing the script, then Paintings), save it as `specs/queue/<id>.json`, mark the line `made` (older lines marked `drafted` count as made).
   - Count lines marked `inbox` or `requested`. If fewer than 2, write `requests/<id>.json` for the next `todo` lines and mark them `requested`. (A `requested` line whose `inbox/<id>/meta.json` now exists becomes `inbox`.)
6. **Philosophy.** Philosophy videos show real pictures too (see "Show what you say"), so they also request pictures a day ahead: in `topics/philosophy.md` keep the next two `todo` lines `requested` (a request with only `look_for`, no `painting`; a `requested` line whose `inbox/<id>/meta.json` exists becomes `inbox`). Take the `inbox` line with the best story (the oldest if they tie) (or, if none has arrived yet, request it, wait for it as described under Remaking, then go on), write its spec as `specs/queue/<id>.json`, mark it `made`.
7. **Check before you push.** For each new spec: `python engine/build.py specs/queue/<id>.json --draft`. Fix every `WARNING`. Look at `out/<id>_sheet.jpg` **once**; fix what is wrong; redraw and look once more only if you changed staging. Re-read the script once against the self-check below. Then add the script to the top of `catalog/approved-scripts.md` (same format, with its story shape after the date; keep the newest 12).
8. Write the report to `notes/<date>.md` (Malaysia date, `TZ=Asia/Kuala_Lumpur date +%F`), at most five short lines: what was made (with its story shape; with the Philosophy style and why, in five words), what feedback you applied, what was requested, and anything Jared should know (first use of a music piece, a new prop, a problem you could not fix).
9. `git add -A && git commit -m "<date>: <ids>" && git push`. The push starts the render. End the run with the same report.

**When Jared gives feedback in a chat** instead of on GitHub: apply it as in step 3 (rules for future videos), and remake a video only if he asks.

**Remaking a video** (when Jared asks): edit `specs/done/<id>.json` and `git mv` it to `specs/queue/`. If it needs pictures it doesn't have yet, first push `requests/<id>.json` (Paintings: include the `painting` again, plus every `look_for`), then wait for the pictures in the same run: `git pull` every 2 minutes until `inbox/<id>/meta.json` appears (usually 3-8 minutes; give up after 25 and report it). The new inbox replaces the old picture list, so pick every picture again from the new previews. If the id is marked `skipped` in `catalog/posted.json`, delete that entry so the remade video gets posted. A Paintings remake reuses the picture list kept in `specs/meta/<id>.json` (the previews are gone; to choose a different photo, pick another candidate by its title there, or push a new request).

**Where to spend tokens.** Spend them on research and writing; that is what Jared judges. Save them everywhere else (Jared asked for token use to be kept as low as possible):
- **Stop early.** After steps 2-4, if there is no failure, no feedback and both channels already have 3 videos ready, write a one-line report and end the run. Do not research or draw anything.
- **Research lean.** Search in standard mode. Read pages with a focused question ("list the surprising, checkable facts about X with numbers and dates") instead of whole pages. About 6-10 page reads per video; stop once the one scene is solid: who, where, what was said, what it cost, each with a source.
- **Write once.** Write each spec in one go, then change it with small edits; never print a spec, a sheet or this file back. Do not open engine code or the examples unless a WARNING forces you to.
- **Look once.** View each draft sheet once (twice only if you changed staging).
- **Run independent steps together** (several searches or page reads in one turn) and keep the report to five lines.

## Writing the script (the part that matters most)

Jared's verdicts so far: the first videos were *not informative, interesting or complex enough*; the next ones were *educational but jumpy, cutting abruptly from point to point*; then (2026-12-08, and again 2026-12-22) *the storytelling is still lacking*. "One scene, told well" comes first and **wins wherever another rule in this file pulls the other way**.

**Length: 65-88 seconds for both channels** (75-88 until 2026-12-22; a finished story is never stretched to reach a number). Reach on TikTok and Instagram grows past 60 s when people keep watching, and Facebook's posting API refuses Reels over 90 s, so 88 s is the ceiling. Longer is only worth it if every extra sentence is a new surprise; never pad.

**Surprise is the product.** Jared wants surprising, little-known facts. Build each script on facts that make a smart friend say *"wait, really?"*: a hidden detail, a number nobody expects, a myth the evidence overturns, a cause that is not the obvious one, a strange afterlife of the work or idea. Facts everyone already knows (Van Gogh cut off his ear, the Mona Lisa is small) may appear only as the setup for something they don't know.

### One scene, told well (Jared, 2026-12-22: "the storytelling in both is still lacking")
What went wrong: the six scripts written under the story engine still behaved like lists. *Judith* crossed 1612, "years later", 1996 and the 1800s in 14 sentences; *The Hedonic Treadmill* went through four groups of people in three countries; 35-57% of their sentences opened with But, So or Because, and almost none was short enough to land as a punch. The research was good. There was too much of it, so nobody stayed on screen long enough to care about.

**1. Fill in the story card before writing** (`"story"` in the spec; the draft check asks for it):
`{"who": "one named person, or you", "wants": "what they want right now", "moment": "one place, one day", "obstacle": "who or what stands in the way", "change": "what is different at the end", "shape": "trial"}`
If you can't fill in *wants* or *obstacle* with something a camera could film, it is a topic, not a story: find another angle, or another line in the topics file.

**2. Stay in the scene.** At least two thirds of the video happens in that one moment. One jump in time at most. Two named people besides the lead at most. At most one study, told as something that happens to a person in a room.

**3. Three or four facts, not seven.** Keep the ones the story cannot work without, and give the best one to the turn. Everything else goes to the topics file as spares. Surprise is still the product: one fact the viewer feels beats six they forget.

**4. Pick the shape that fits**, and never the one your channel used in its last two videos (`catalog/approved-scripts.md` shows them). Different shapes also keep us clear of YouTube's rule against videos that repeat one storyline template.

| `shape` | The story | Example |
|---|---|---|
| `choice` | Someone must decide now, and both options cost something | Petrov and the phone |
| `reversal` | The weak one turns out to be the strong one, or the other way round | Diogenes at the slave market |
| `obsession` | Someone wants one thing too much, and we watch the price rise | A painter ruined by one blue |
| `secret` | Something is hidden; someone finds it; it changes what we saw | An X-ray finds a second face |
| `trial` | Someone is tested in front of others and does not break | Artemisia in court |
| `machine` | A person needs something impossible, and the trick that solves it is the twist | The rice cooker's cup of water |

**5. Write it in this order:** the last line, the turn, the first line, then the middle. Then tell the middle aloud as you would to a friend across a table, and write down *that*.

**6. The tag is not the word.** `"link"` still says how a sentence follows, but under a third of the sentences may open with But, So, Because, Then or And. Usually the event is the link: "They wrap cords around her fingers. Then they pull. She says to him: ..." needs no glue.

**7. Rhythm.** A long sentence sets up; a short one lands. At least three sentences of five words or fewer ("Then they pull." · "Nothing falls." · "Click."). After the turn, slow down.

**8. Trust the viewer.** Never explain the feeling, the moral or the irony. The payoff may be 1-4 sentences and has to happen, not conclude: end on an action, an image or a line of speech that returns to the opening. "So the rush fades; what lasts is a life you rate higher" is a conclusion. "'Nothing,' says Petrov. 'I did nothing.'" is an ending.

**9. True stays true.** No invented thoughts, gestures or dialogue. When the record is thin or only legend, say so in passing ("The story goes", "Nobody can prove what she was thinking"): said well, it adds mystery.

Read your channel's script in `catalog/model-scripts.md` first; it shows all of this at work. Philosophy ideas that are only a study or an argument need a person to happen to: the philosopher on the day it cost them something, a real court case, or *you* inside one scene from first line to last.

### The story engine (Jared, 2026-12-08: "the storytelling is still lacking")
The best short-form storytellers (Clayrified: 500K followers, 200M views with 75-88 s clay parables; Zack D. Films; Kallaway) don't explain a subject: they tell **one story about one person in one moment**, and the facts ride inside it. Our research, surprise and spine stay; every video must now also work as a story.
1. **A story, not a topic.** Before researching, name the **protagonist** (a real person who wants something: the painter, the model, the thief, the buyer, the philosopher, the test subject, or YOU dropped into the dilemma), **the moment** (one day, decision or crisis you can picture) and **the stakes**. Score the angle 1-5 on: protagonist with a want · a scene you can see · stakes · a twist or irony · a lesson that lands today. Write it only at 18/25 or more; otherwise find another angle on the same subject.
2. **Open inside the moment.** Sentence 1 drops us into the most intriguing instant, in the present tense, with a concrete image the screen can show ("A hand slips into the pot of rice." · "A handyman walks out of the Louvre with the Mona Lisa under his coat."). Never open with a date, a definition, or a name followed by "is a...". The channel's signature opener (below) shapes the first words.
3. **Tell it like a storyteller.** Present tense for the story, past tense only for background. Mostly 6-12 words per sentence, with a 2-5 word punch every few lines ("He snaps."). One picture per sentence: concrete nouns, strong verbs, one sensory detail per scene. No textbook phrasing ("it is considered", "renowned", "widely regarded").
4. **Let people speak.** At least one real quotation per video (a letter, diary, court record, interview, the philosopher's own words) said as a line of speech. Quotes carry the emotion; never invent one.
5. **One motif.** Choose one word or image that carries the meaning (the pearl, the blue, the lantern, the empty wall) and bring it back two or three times; the last line returns to it.
6. **Promise, then pay.** Besides the question by 12 s, plant one specific promise mid-video ("Three weeks later, a letter explains everything.") and keep it.
7. **The turn is one line.** State the twist in one short sentence, ideally a quote or a reversal. The generator pauses before it; never bury it in a paragraph.
8. **The mirror** (optional beat `mirror`, 0-3 sentences, between the turn and the payoff): turn the story toward the viewer's life today, concretely ("You see, ..." · "Next time you ..."), with one to three everyday examples (a triplet works: "A sharp remark at dinner. A cold look. A text that ends with a full stop."). One sentence of lesson at most; never preach. Philosophy: most videos. Paintings: when the story carries a human lesson (envy, obsession, love, loss); otherwise skip it.
9. **Land it.** The payoff answers the question, and the very last line is the strongest of the video: a callback to the opening image or motif, a reversal, or a harder question. It should make sense if the video loops back to sentence 1.
10. **Read it aloud** in your head at a storyteller's pace (about 140 words a minute). Wherever it sounds like a lecture, rewrite it as something you would tell a friend.

How the beats map onto a story: hook = the moment · question = what's at stake / what we're about to find out · reveal1-3 = events that escalate (each happens *to* someone; never a free-standing fact) · turn = the twist line · mirror = the viewer's life · payoff = the answer + the callback.

**Signature openers** (Jared, 2026-12-08: every video must be recognisable as its channel). Each channel opens its own way, every time; vary everything after the first words, and the hook rules still apply:
- davinci decode: sentence 1 points at the detail on screen with "This" or "That" and makes it a story ("This pearl has no hook." · "That tiny boat is about to be crushed.").
- diogenes decode: sentence 1 puts the viewer inside the scene, second person, present tense ("You're standing next to a lever." · "You wake up wired to a stranger's kidneys.").
- Planned channels (not live yet): dionysus decode opens "This is <Name>." plus the snap; daedalus decode opens "Every time you <everyday action>, ...".

### 1. Research first (about 4-6 searches or page reads per video)
- Read at least **three real sources** and open the pages (search snippets are not enough):
  - **Paintings:** the museum's own page for the work (and its collection-API text where there is one: Art Institute of Chicago, Cleveland Museum of Art, the Met, Rijksmuseum, National Gallery); a curator's or scholar's essay (Smarthistory, museum essays and blogs, Google Arts & Culture stories, conservation and technical studies); Wikipedia only to find leads, never as the only source for a claim.
  - **Philosophy:** the Stanford Encyclopedia of Philosophy (or Internet Encyclopedia of Philosophy) entry; the original paper or book (who, when, and what problem the idea was invented to test); at least one empirical study or survey with numbers if one exists; one real-world case where the question matters today.
- Build a fact bank in your scratch work (not in the spec): 10-15 specific, checkable facts, each tied to a source, most of them about the one moment you chose: who was in the room, what was said, what it looked like, what it cost. Prefer facts with a number, a name, a material, a place, a date or a cause.
- **Rate every fact for surprise** (1 = on the Wikipedia first paragraph, 3 = a curious adult might know, 5 = almost nobody knows and it changes the picture). Dig where the 5s live: conservation and X-ray studies, letters and diaries, sales and inventory records, the museum's own blog, the original paper's footnotes, follow-up experiments, court cases. Build the script around the 4s and 5s.
- Read your channel's script in `catalog/model-scripts.md`: that is the standard. Skim the newest two of your channel in `catalog/approved-scripts.md` only to avoid repeating their facts, hooks and shapes; do not imitate them.

### 2. One thread: the question, the answer, the logline
Jared's verdict on the first longer videos (2026-11-23): *more educational, but the story jumps all over the place and cuts abruptly.* Twelve facts in twelve sentences is a list, not a story. A viral explainer follows **one thread from a question to its answer**, and every sentence is pulled out of the one before it.
- `"angle"`: the one question the video answers ("How did a print that cost two bowls of noodles become worth $2.76 million?"). A topic is not an angle.
- Decide the **answer** before writing a word. The payoff says it.
- `"logline"`: the whole story in one line, built on *but* and *so/therefore* (the South Park rule: beats joined by "and then" are a list; beats joined by "but" or "therefore" are a story). Example: *"It was printed as a cheap souvenir, but a new foreign blue made it a hit, so it was printed until the blocks wore out, therefore the crisp early copies became treasures, but Hokusai thought it was beginner's work."*
- **Fact budget: 3-4 facts, each lived through** (it happens, to someone, and causes the next thing), chosen because the story breaks without them, rated 4-5 for surprise. A brilliant fact that does not serve the question goes in the topics file as a spare for another video, never in this one.

### 3. The spine (every video, no exceptions)
Every sentence in the spec carries `"beat"` and (from the second sentence on) `"link"`. The beats run in this order; the timings are for an 80-second video:

| Beat | Sentences | When | What it does |
|---|---|---|---|
| `hook` | 1-2 | 0-5 s | Stops the scroll. Sentence 1 is at most 12 words: a specific, surprising, true claim with a number, name or object (formula: context in a few words, then the snap that breaks the expectation). Use your **second-best** fact here; keep the best for later. Never "Did you know", "Have you ever", "In this video", a greeting or a vague superlative. |
| `question` | 1-2 | by 12 s | Says out loud the question the video will answer (the open loop), in plain words, with the stakes if there are any. The viewer must now know what they are waiting for. |
| `reveal1` | 2-6 | ~10-28 s | First part of the answer: one surprising fact, then why or how, then the consequence that hands over to the next beat. |
| `reveal2` | 2-6 | 25-55 % | The mid-video re-hook. Opens with a line that cuts against what we just learned ("But a popular print had a problem: it wore out its own woodblocks."), specific, never a stock phrase like "but that's not all". |
| `reveal3` | 2-6 | ~45-65 s | The strongest fact of the video, the one that matters most to the answer. |
| `turn` | 1-2 | ~65-75 s | The fact that changes how you see everything before it: one short line, ideally a quote or a reversal. |
| `mirror` | 0-3 | after the turn | Optional (story engine, rule 8): the story turned toward the viewer's life today, with concrete everyday examples. |
| `payoff` | 1-4 | last 30% | Answers the question from the hook in so many words. The last line lands on a picture, or calls back to the hook so a replay feels natural (a loop), or (Philosophy) asks a sharper question than the first one. Never a summary, never "and that's why it's a masterpiece". |

**Links (the flow test).** `"link"` says how a sentence follows the one before it, and the checker refuses anything else:
- `but`: it breaks what we expected. At least two per video.
- `so`: it is caused by the sentence before.
- `because`: it explains the sentence before.
- `detail`: it zooms into something the sentence before just named (same subject, closer look). Only inside a beat.
- `answer`: it answers, or starts to answer, a question just asked (the usual way into `reveal1` and `payoff`).

There is no link for "and also" or "now, a different thing": if a sentence can only be joined with "and", cut it or move it. A new beat always starts with `but`, `so`, `because` or `answer`. In the words themselves, pick up something from the sentence before (its object, number or person) so the ear follows the thread. Write the connecting word only when the link would be lost without it ("One scene, told well", rule 6).

**On-screen hook.** `"hook_text"`: 3-7 words shown big at the top while the hook is spoken (about 2.5-6 s). It sharpens the spoken line; it does not repeat it. For "This print cost about two bowls of noodles" the text is "SOLD FOR $2.76 MILLION"; for a thought experiment, the dilemma in a phrase.

**Pacing is automatic.** With beats set, the generator breathes for you: one take per one or two sentences, a short pause inside a beat, a longer one between beats, the longest before the turn and the payoff, and 1.6 s held after the last word. Do not write `passages`; write a `"gap"` only to override one pause.

### 3b. Show what you say (every sentence, both channels)
Jared (2026-11-23): *add as many reference pictures as needed, source them all, and always make sure the video shows what the script is saying.*
- **Name it, show it.** Whenever a sentence names a real person, place, object, document, event or another artwork, the screen shows a real picture of it while it is said: a portrait, a photograph, the letter, the other painting, the building, the map. Find them on Wikimedia Commons, with the Met, the Art Institute of Chicago and the Cleveland Museum of Art filling any gaps (public-domain and CC files only; credits are added automatically). An illustration, map or stage prop is the fallback only when no real picture exists.
- **Request as many as the script needs**, usually 5-8 per video. Plan them from the beat sheet: one `look_for` entry per thing the script names. If a search returns nothing usable, try a second wording before you give up on the picture.
- **Paintings:** every sentence of the reveals and the turn shows something specific: a ring on the exact detail it talks about (starting as the sentence starts, not on its last word) or an insert picture of what it names. At least 4 inserts.
- **Philosophy:** every sentence starts something new on screen (a prop action, an overlay, a photo or a new angle), and every real person, place, study or event named gets a `photo` overlay.
- The draft check enforces this: `sentence N shows only the plain painting`, `nothing on screen changes`, `no real pictures`. Fix every one.

### 4. Write it in this order
1. Story pick: the story card and its shape, scored (story engine, rule 1). Then the fact bank with surprise ratings (step 1).
2. Angle, answer, logline (step 2), plus the motif and the one real quote you will use.
3. Beat sheet in your scratch work: one line per beat saying which fact goes there and how it links to the next ("reveal1: the new Prussian blue, so publishers advertised it" → "but: popular prints wore out their blocks").
4. Write the sentences beat by beat, tagging `beat` and `link`. Spoken English, 6-16 words each, varied length; one idea per sentence; the story in the present tense.
5. Write the hook **last**, with the channel's signature opener, then `hook_text` and two alternative hooks in `"hooks"`.
6. Read the whole script once as one paragraph, aloud in your head, as a viewer. Mark the exact sentence where you would swipe away; fix it. Check: does each sentence come out of the one before? Does the payoff answer the question asked at the start?
7. Run the draft check. It prints the beat map (`beats: hook 0-4s | question 4-9s | ...`) and a WARNING for anything that breaks the spine; fix every one.

### 5. Depth (the "complex enough" test)
- Depth comes from going further into one thing, not from adding things: 3-4 facts a curious adult would not already know (surprise 4-5), and at least **one real explanation of why or how** (a cause and its effect) that the story depends on.
- **Myth-check:** if the topic has a popular story, find out whether it is true. A popular belief the evidence overturns makes an excellent `but`.
- **Paintings:** choose the thread from: the human story (the artist's situation and what they risked); how it was made (material or technique, and why that choice mattered); a detail the eye misses; the context that changes its meaning (history, politics, science, money); what happened to it afterwards. Show what you say: every reveal gets a highlight or an insert.
- **Philosophy:** choose the one or two that belong in the scene: who proposed it and what it cost them; the strongest case for the other side; a real case where it happened; the move most people miss. Never all of them. End on a question harder than the one you started with.
- No filler. Cut "very", "really", "iconic", "masterpiece", "little did he know", "in this video", "but that's not all".

### Self-score
Score 1-5: hook, question clarity, flow (every link real?), surprise (count the 4-5 facts), depth (the why/how), escalation (is reveal3 the strongest?), payoff (does it answer the question?), accuracy, **story** (a protagonist in a scene, a one-line turn, a callback ending), **told, not read** (would a storyteller say it this way?). Rewrite anything under 4.

### 6. Mechanics
- Spoken English. Sentences under about 20 words, one idea each, written to be heard: read it at speaking pace in your head.
- Write numbers and names the voice may misread with `"say"`: `{"text": "In 1889, ...", "say": "In eighteen eighty-nine, ..."}`. Spell foreign names phonetically in `say`.
- Pauses come from the beats (above). Only for a spec without beats (old videos): `passages` groups sentences spoken in one breath and `"gap"` sets the pause after one.
- Every claim true and checkable. Put the pages you actually used in `"sources"`. If a popular story is doubtful, say "the story goes" or leave it out.
- On-screen captions are automatic. The **post** is drafted by you, ready to paste (Jared posts by hand every night, so it must need no editing). No emoji.
  - `post.caption`: line 1 = one or two sentences that tease the most surprising fact (a question or a tease, never a summary); line 2 = one short question that invites a comment ("Ship 1 or ship 2?").
  - `post.tags`: 4-6 hashtags: one broad (#arthistory / #philosophy), two specific to the topic, one or two in between.
  - `post.youtube_title`: at most 60 characters, a curiosity line that is true (no clickbait the video doesn't pay off); " #Shorts" is added automatically.
  - Credits are added to the posted text automatically; don't write them.

## Cues (how things are timed)

Any `at / to / from / until / ring / zoom / labelAt / out / bars` value may be a number of seconds or a cue string:
`"3"` = start of sentence 3 (first is 0) · `"3:word"` = when that word is spoken in sentence 3 · `"3:word#2"` = its 2nd occurrence · `"3:word+0.4"` / `"3-0.3"` = offset in seconds · `"end"`.
The word must appear in that sentence's `text` exactly (punctuation and case ignored).

---

## Paintings channel (davinci decode)

Look approved by Jared: the framed painting on a blurred backdrop, slow continuous camera, white serif captions, a classical piano piece under a calm British female voice. **65-88 s, 150-180 words, 16-22 sentences.**

Staging the structure: the hook over the opening pull-back from a detail → context with a photo of the place, person or object (**photo first**, map or illustration only when no usable photo exists) → each reveal found by the camera (ring, then zoom) or shown as an insert → the turn → the payoff on the whole painting.

**Never show only the painting.** Every video needs at least 2 inserts, ideally 3, (things that are not the painting): the place, the artist, the model, a sketch, the object depicted, the room it hangs in.

**Never cut into a detail.** A highlight always goes: whole painting → ring drawn around the detail → camera glides in. The engine does this; you only give the region and the cue words.

### Step 1: request pictures (a day ahead)

`requests/<id>.json`:
```json
{"items": [{"id": "girl-pearl-earring",
  "painting": "File:1665 Girl with a Pearl Earring.jpg",
  "look_for": {"delft": "View of Delft Vermeer painting", "museum": "Mauritshuis The Hague exterior", "artist": "Johannes Vermeer The Procuress self-portrait detail"}}]}
```
`painting` is an exact Wikimedia Commons file title if you are sure of it, otherwise search words ("Girl with a Pearl Earring Vermeer Mauritshuis"). `look_for` holds 3-5 searches; each returns up to 3 candidates. Ask for real photos and period images; prefer the artist's own works and museum photographs. Only public-domain and CC-licensed files are returned, and credits are added automatically. When Wikimedia Commons returns fewer than 3 (or is too busy), CC0 works from the Met, the Art Institute of Chicago and the Cleveland Museum of Art fill the gap; their titles end with the museum's name. They hold art and old objects, not photos of places or modern things. To ask only the museums, start the search with `museum:` ("museum: Julius Caesar bust"). As always, look at the previews: a museum's match can be a different work or a different person with the same name.

**When Wikimedia's search is busy** (a request takes over 5 minutes, or `status/fetch.txt` says cancelled: the job stops at 20 minutes and saves nothing): find exact file names with a web search limited to commons.wikimedia.org and request those, several joined by `|` (`"lemon": "File:Lemon juice.jpg|File:Limonu.jpg"`). That skips the search and takes under a minute. Files under 1000 px wide are dropped. Never put more than two ids in one push.

### Step 2: write the spec (when the inbox has arrived)

Look once at `inbox/<id>/painting_preview.jpg` (to place highlights) and once at `inbox/<id>/inserts_preview.jpg` (tiles labelled `key #n`). `meta.json` lists titles and descriptions if you need to tell candidates apart. If the painting preview is the wrong picture, re-request with a better title and take the next inbox instead.

```json
{"id": "girl-pearl-earring", "channel": "paintings",
 "angle": "Why is a painting of a nameless girl one of the most famous faces in art?",
 "story": {"who": "...", "wants": "...", "moment": "...", "obstacle": "...", "change": "...", "shape": "secret"},
 "hooks": ["<other opening line>", "<other opening line>"],
 "painting": {"title": "Girl with a Pearl Earring", "artist": "Johannes Vermeer", "year": "c. 1665", "museum": "Mauritshuis, The Hague"},
 "script": [{"text": "...", "gap": 0.7}, {"text": "..."}],
 "passages": [[0], [1, 2], [3], [4, 5], [6]],
 "music": {"piece": "bach-goldberg-aria"},
 "timeline": [
  {"type": "reveal", "from": [0.5, 0.4, 2.6], "until": 3.2},
  {"type": "insert", "kind": "image", "pick": ["delft", 0], "caption": "Delft, painted by Vermeer himself", "at": "1", "to": "2-0.3"},
  {"type": "insert", "kind": "map", "place": "Delft", "sub": "Dutch Republic, 1665", "lat": 52.01, "lon": 4.36, "at": "2", "to": "3-0.3"},
  {"type": "highlight", "region": [0.56, 0.62, 0.05, 0.05], "ring": "3:pearl", "zoom": "3:pearl+0.5", "label": "NO HOOK, NO LOOP", "labelAt": "3:hook", "out": "4-0.4"},
  {"type": "highlight", "region": [0.5, 0.25, 0.2, 0.12], "ring": "4:turban", "zoom": "4:turban+0.4", "out": "5-0.4",
   "then": {"region": [0.47, 0.45, 0.04, 0.03], "ring": "4:eyes", "zoom": "4:eyes+0.4", "label": "...", "labelAt": "4:light"}},
  {"type": "highlight", "region": [0.5, 0.5, 0.1, 0.4], "ring": "5:dark", "zoom": "5:dark+0.3", "out": "6-0.4",
   "tilt": {"start": [0.5, 0.8], "to": [0.5, 0.2], "from": "5:rises", "until": "5:top+0.5"}}
 ],
 "sources": ["https://..."],
 "post": {"caption": "...", "tags": ["#vermeer", "#arthistory"]}}
```
- `region` = `[centre x, centre y, half-width, half-height]` as fractions of the painting (0,0 = top-left). Measure on the preview. Keep the ring a little larger than the detail.
- `reveal.from` = `[x, y, zoom]`: the video opens close on that point and pulls back to the whole painting by `until` (3-3.5 s). Open on the most striking detail.
- `highlight`: `ring` (ring starts drawing; the whole painting must be on screen), `zoom` (camera starts moving in, 0.3-0.6 s after `ring`), `out` (camera has left; must be before the next event). Optional `label` (2-4 words, CAPITALS) at `labelAt`; `labelSide` 1/-1 to move it right/left; `then` = a second, smaller detail inside the first; `tilt` = a slow pan from `start` to `to` while zoomed (for tall things). `scale` is automatic; set it only to override.
- `insert` kinds: `image` (`pick`: `[key, n]` from the inbox, plus a short `caption`), `map` (`place`, `sub`, `lat`, `lon`; the last resort for "where"), `window` (barred asylum window; Van Gogh only). An insert covers the screen from `at` to `to`; leave 0.3 s before the next highlight's `ring`.
- Events must not overlap, and are listed in time order. Between events the whole painting is shown.
- **Music**: choose from `catalog/music.json` by matching the painting's mood and era to `mood` and `fits`. Pick the piece that is *right for this painting*, not the nearest familiar one; do not use the same piece on consecutive days. Pieces with `"approved": false` have not been heard by Jared yet: fine to use, but say so in your report the first time.

---

## Philosophy channel (diogenes decode)

Look approved by Jared: a small 3D stage with toy people, shown in one of two styles; plain white serif captions with a soft shadow; sound effects on actions; a calm male voice. **65-88 s, 175-210 words, 18-26 short sentences.** The last sentence is a question to the viewer, harder than the first.

**Choose the style per idea** (`"style"`), and say why in your report in five words:
- `clay`: glossy pastel toys, soft daylight. For warm, human, everyday or moral ideas: dilemmas about people, fairness, kindness, choices.
- `ps2`: early-2000s console graphics at sunset, fog, scanlines. For eerie, uncanny or nostalgic ideas: identity, simulations, machines, memory, death, paranoia.
- If either fits, use the one not used yesterday.

Staging the structure: the hook on a striking image of the dilemma → the set-up acted out → each reveal changes something on stage (a new person, a number, a choice made) → the turn as a new scene or a ghost of the other outcome → the payoff on a tight shot of `you`, ending on the closing question pill.

### Spec

```json
{"id": "experience-machine", "channel": "philosophy", "style": "ps2", "title": "THE EXPERIENCE MACHINE",
 "angle": "If a machine could make you feel happy forever, why do most people refuse it?",
 "story": {"who": "you", "wants": "...", "moment": "...", "obstacle": "...", "change": "...", "shape": "choice"},
 "hooks": ["<other opening line>", "<other opening line>"],
 "world": {"scenery": "room"},
 "script": [{"text": "Imagine a machine that gives you any life you want."}, {"text": "..."}],
 "passages": [[0, 1], [2, 3, 4], [5], [6, 7], [8, 9]],
 "objects": [
  {"id": "pod", "kind": "pod", "at": [0, 0, 0], "face": 20},
  {"id": "you", "kind": "person", "look": "you", "at": [2.6, 0, 1.0], "face": "pod"},
  {"id": "door", "kind": "door", "at": [7.5, 0, 4.2], "face": "pod"}],
 "groups": {"crowd": ["a", "b", "c"]},
 "shots": [
  {"at": 0, "cam": {"preset": "mid", "on": ["pod", "you"]}, "focus": ["pod", "you"]},
  {"at": "1", "cam": {"preset": "close", "on": "you"}, "focus": ["you"]},
  {"at": "8", "cam": {"preset": "wide", "on": ["pod", "door"]}}],
 "actions": [
  {"id": "you", "at": "0:machine", "dur": 0.4, "pose": "point"},
  {"id": "you", "at": "8+0.3", "until": "9+0.6", "pos": [6.2, 0, 3.5], "walk": true, "ease": "linear"},
  {"id": "door", "at": "9", "dur": 0.6, "part": "leaf", "rot": [0, -100, 0]}],
 "overlays": [
  {"type": "icon", "icon": "heart", "pos": [540, 430], "from": "1:Love", "to": "2"},
  {"type": "cross", "from": "6:no-0.1", "to": "7"},
  {"type": "pill", "text": "Would you plug in?", "from": "9:real+0.4"}],
 "sfx": [{"at": "3:plug", "s": "switch", "gain": 0.35}],
 "music": {"mood": "wonder"},
 "sources": ["https://..."],
 "post": {"caption": "...", "tags": ["#philosophy"]}}
```
Full working examples: `specs/examples/trolley-problem.json` (hand-set cameras, the video Jared approved) and `specs/examples/experience-machine.json` (presets). Open one only if you are unsure of something.

**The stage.** Units are metres; a person is 2.2 tall. `at` = `[x, y, z]`: x right, y up, z towards the default viewer. Keep the action within about 8 m of the origin. `face` = degrees (0 faces +z) or the id of something to look at (never an `[x, y, z]` list: that silently hides the person).
- `world.scenery`: `default` (clay: park with hills and lollipop trees; ps2: city at sunset) · `room` (an office: peach and mint in clay, sunset windows in ps2; walls 13 m left/right and 11 m front/back of the origin) · `open` (bare ground and sky; set `world.ground` to a colour for sea, sand, snow) · `none`.
- **People**: `kind: "person"`, `look`: `you` (yellow; always the viewer's stand-in), `stranger`, `one`, `elder`, or `a`-`e` for a varied crowd. `"ghost": true` = see-through (imagined or possible outcomes). `"behave": "panic"` = waving for help.
  Poses: `stand pull push think pushed point reach cheer shrug wave sad shock sit carry`. `"tip": -90` lays someone on their back.
- **Props** (`"kind": "<name>"`, optional `"tint": "#hex"`, `"scale"`): `crate table chair button pedestal screen pod bed door wall veil box glassbox coin cash book rock scale brainjar ship plank fire cat robot mirror sign house tree ball block pillar`. Moving parts: `door.leaf`, `box.lid`, `scale.beam`, `lever.arm`.
  Also `trolley`, `lever`, `bridge` (`height`, `length`), `track` and `arrows` (`path`: `[[x, z], ...]`, `"smooth": true` for curves), `arc` (dotted arc `from`/`via`/`to`, revealed with `progress`).
  Need something else? Build it once from parts and add it to `engine/stage/props.json` (copy an entry; parts are `box / ball / cyl / cone / capsule` with `size`, `at`, `color`, optional `rot`, `mat`: `plastic clay matte glow glass`; `"$"` as a colour means "tintable"). One colour serves both styles. Mention new props in your report.
- **Shots**: a new shot every 2-5 s; never hold one longer than 6 s. `cam.preset` with `on` (ids or a group):
  `close` (one subject, low three-quarter view: the default hero shot) · `tight` (face, for a reaction or a question) · `mid` (two or three subjects at eye level) · `wide` (high overview; use it to show the whole layout, counts and routes) · `side` (far side view, for falls and distances).
  The engine picks an unobstructed angle. Nudge with `"dist": 0.8`, `"side": 1`, `"azimuth": <degrees>`, `"lift"`, or give an exact camera: `{"pos": [x, y, z], "look": [x, y, z], "fov": 46, "to": {"pos": [...]}}` (optional `"rel": "<id>"` to follow an object).
  `focus` lists what stays sharp; in clay everything else is softly blurred (use it on every close shot; omit it for wide shots).
- **Actions** (`id` may be a list): `pos` (+ `"walk": true` for people) · `y` · `face` · `scale` · `pose` · `tip` / `roll` · `show` true/false · `part` + `rot` `[x, y, z]` degrees · `part` + `osc` `[a, b]` with `period` and `to` (swing back and forth) · `panic` 0-1 · `progress` 0-1 (arc) · `wobble`. Each has `at`, and `dur` or `until` (default 0.4 s); `ease`: `inout` (default), `out`, `linear`.
- **Photos** (real pictures over the stage, a white card with a caption): `{"type": "photo", "pick": ["hobbes", 0], "caption": "Thomas Hobbes, 1669", "from": "7", "to": "8-0.2"}`. `pick` is `[key, n]` from the inbox previews (`requests/<id>.json` with `look_for` only), exactly as for Paintings inserts; the credit is added automatically. Default place is the middle of the screen (`"pos": [540, 820]` to move it); it covers the stage, so keep the stage action for the sentences around it. Show one for every real person, place, study or event the script names, held for most of its sentence.
- **Overlays**: `label` (`text`, `"color": "yellow"` for YOU) · `number` · `check` · `cross` · `xmark` (cross something out) · `stop` · `question` · `pill` (the closing question; put it on the last sentence) · `icon` (`heart star bolt coin clock eye lock crown skull mountain brain zzz`). Pin to an object with `"on": "<id>"` (`"up"` = height) or to a point `"on": [x, y, z]`, or place on screen with `"pos": [x, y]` (1080×1920; keep y between 300 and 1300). `from` / `to` are cues.
- **Sound**: checks, crosses, question marks, numbers, stop signs, the closing pill and wide shots make their sounds automatically. Add `sfx` for physical actions: `whistle clatter whoosh thud clank brake` and `pluck select switch bong question tick confirmation error drop click maximize scratch` (`gain` 0.2-0.4; `every` + `until` to repeat). Whenever something visibly happens (a lever, a door, a fall, a train), it should make a sound.
- **Music** is a quiet pad: `music.mood` = `neutral warm dark tense wonder`.

### What makes these work
- Show, don't caption: when the script says a number, a choice or an outcome, something on stage or an overlay must change within half a second.
- Label the viewer's character `YOU` the first time it appears.
- Counting matters in dilemmas: put `number` overlays on the groups when the script compares them.
- A draft sheet with a person's back to the camera, a subject cut off, or a prop in front of a face is a bug: change the preset, `dist` or `azimuth`.

---

## What Jared has asked for (do not break these)

Paintings
- Whole painting first, then circle the detail, then zoom. No sudden cuts into details.
- Do not show only the painting: bring in photos of the place, the view, the people, related works. Use an exact photo when one exists; an illustration or map only as a last resort.
- Classical music on every video, chosen to suit the painting; quiet, slow, good quality. It sits about 12 dB under the voice. (Engine default; do not raise `under_db`.)
- Subtitles: plain white, classy serif, no coloured background, soft shadow only.
- Narration is slow and unhurried. Jared wants a warm male storyteller voice with real emotion, like Clayrified's (2026-12-08); it arrives after the voice test. Until then keep the engine default: do not set `voice` in specs.
- The channel is **davinci decode**: the watermark is the engine default (do not set `brand`).

Philosophy
- Clay and PS2 styles are both approved; choose per idea.
- Subtitles: plain white serif with shadow, no background plate.
- Sound effects on actions (a train gets its whistle).
- Voice: its own warm male storyteller voice with real emotion (2026-12-08); it arrives after the voice test. Until then keep the engine default: do not set `voice` in specs.

General
- No approval step (2026-11-22): scripts go straight to `specs/queue/` and are made. Jared watches every video and his feedback (in `feedback/inbox.md` or a chat) shapes the next ones.
- Scripts must be informative, interesting and complex: real research, one clear question, an escalating story with a payoff (see "Writing the script"). Short, shallow fact lists are not acceptable.
- Longer videos on both channels, built on surprising, little-known facts, never padding (2026-12-22: 65-88 s and 3-4 facts lived through, instead of six or more listed).
- One video per channel every day: `kit.yml` builds the posting page at 7 pm and Jared posts by hand at 8 pm Malaysia time. Keep 1-3 videos ready per channel.
- Every finished video also has its own page at `https://johndoeskipper.github.io/clipper/v/<id>/` (preview, save to phone, copy caption, copy YouTube title, channel, date), listed newest first by channel on **All videos** (`/v/`, with a per-phone "Posted" tick). `engine/kit.py` rebuilds them on every kit run, including right after each render; the newest videos (and tonight's) are kept on Pages within ~850 MB, older pages save from the Releases asset.
- Every script follows the spine: hook (≤12 words, on-screen hook text) → question → three escalating reveals → turn → payoff that answers the question; every sentence linked to the one before with but / so / because / detail / answer; 3-4 facts told properly rather than many facts listed.
- Show what you say: every person, place, object, document or artwork the script names is shown with a real picture while it is said (as many pictures as needed, usually 5-8, all sourced and credited); every sentence puts something on screen that matches it. Philosophy videos use `photo` overlays for this.
- Prove first (2026-12-08): free tools and free trials while the idea is being proven; a paid tool only once Jared has approved it.
- Storytelling (2026-12-08): every video is one story about one person in one moment, told by a storyteller (the story engine), opening with the channel's signature opener.
- Quality first, token use second: spend effort on research and writing; save it everywhere else.

## Corrections log
Add dated one-line entries here whenever Jared corrects a video, and fold lasting rules into the section above.
- 2026-11-17: pipeline created from the two approved sample videos (Starry Night; Trolley Problem in clay and PS2).
- 2026-11-17: first run on GitHub worked (picture search, both renderers, Releases). Music used so far: chopin-nocturne-op9-2 (Starry Night), bach-goldberg-aria (Girl with a Pearl Earring, not yet heard by Jared).
- 2026-11-18: Jared found the first videos not informative, interesting or complex enough. Added the review step (GitHub issues) and the "Writing the script" standard; videos are now 60-80 s (Paintings) and 45-70 s (Philosophy).
- 2026-11-21: Jared asked for longer videos with more surprising, less-known facts, and daily automatic posting at 8 pm MYT. Both channels now 75-88 s (Facebook API max 90 s); surprise rating added to research; post.yml posts to Instagram and Facebook.
- 2026-11-22: Jared dropped the script approval step: scripts go straight to the queue; he watches each video and sends feedback for the next ones (reply on the evening reminder issue → `feedback/inbox.md`).
- 2026-11-23: Jared: new videos are more educational but jump from point to point and cut abruptly. Added the spine (beats + links, checked by build.py), logline, fact budget 5-7, on-screen hook text, automatic beat pacing, a 1.6 s held ending, and camera glides between nearby shots.
- 2026-11-23: Jared: add as many reference pictures as needed, source them all, and make the video show what the script says. Added "Show what you say", Philosophy `photo` overlays and picture requests, and draft-check warnings for sentences with nothing matching on screen.
- 2026-11-24: last remakes done (girl-pearl-earring, experience-machine); the 2026-11-23 remake list is finished.
- 2026-11-24: Jared (chat) asked for 3 extra videos per channel and 4 posts per channel tonight: made mona-lisa, night-watch, las-meninas, chinese-room, platos-cave, drowning-child; `catalog/posting.json` "tonight" {date: n} now sets how many videos per account the kit hands out that night (default 1). One-off, not a new daily rate.
- 2026-12-08: Jared (chat): the storytelling is still lacking; he wants Clayrified-level story, voice and animation, each channel recognisable. Added the story engine (protagonist, opening inside the moment, present tense, real quotes, a motif, a one-line turn, the optional `mirror` beat, a callback ending) and a signature opener per channel. The Paintings channel is now davinci decode (watermark changed in the engine). Male storyteller voices, one per channel, come after the voice test. Two channels are planned: daedalus decode (engineering) and dionysus decode (history figures).
- 2026-12-22: Jared (chat): the storytelling in both channels is still lacking; find a formula. Checked the six scripts made since 12-08: still lists (too many years, studies and connecting words). Added "One scene, told well" (story card, six shapes, 3-4 facts, one time jump, short punches, endings that happen), fixed model scripts in `catalog/model-scripts.md`, and story checks in `engine/story.py`. Length is now 65-88 s.
