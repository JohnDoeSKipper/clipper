"""The davinci narrator, locked by the owner on 2026-12-25: one voice for every video (Qwen3-TTS Base, Apache 2.0, free).
It reads like the recording in assets/voice/davinci.wav; nothing here needs a key.

python engine/narrator.py read specs/queue/*.json    reads every Paintings script (own environment: python 3.12, torch, qwen-tts)
                                                     -> cache/takes/<key>/<passage>_<take>.wav
join(spec)                                           -> audio, sample rate, timeline: the best take of every passage, joined (build.py)"""
import difflib, hashlib, json, os, re, subprocess, sys, tempfile, time, wave

import numpy as np

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
REF = os.path.join(ROOT, "assets", "voice", "davinci")          # .wav = the voice that was picked, .txt = the words it says
TAKES, SR = 3, 24000
HOME = 0                                                        # how high the voice sits (Hz); measured once from the recording
LEAD, TAIL = 0.45, 2.9                                          # silence before the first and after the last word
SPEED = 1.05                                                    # for the draft's estimate: how fast the voice reads
WITHIN, BETWEEN, LOOK, BIG = 0.5, 0.8, 1.4, 1.0                 # silence inside a beat, between beats, after the question, before the turn and the payoff


def passages(spec):
    """Which sentences are read in one breath: up to three of the same beat, so the rhythm carries from one to the next."""
    s = spec["script"]
    if spec.get("passages"):
        return spec["passages"]
    out, cur, n = [], [], 0
    for i, x in enumerate(s):
        w = len(x["text"].split())
        if cur and (x.get("beat") != s[cur[-1]].get("beat") or len(cur) == 3 or n + w > 42):
            out.append(cur)
            cur, n = [], 0
        cur.append(i)
        n += w
    return out + [cur]


def gaps(spec):
    """Seconds of silence after every sentence. A "gap" written in the script wins."""
    s, out = spec["script"], []
    for a, b in zip(s, s[1:]):
        x, y = a.get("beat"), b.get("beat")
        out.append(float(a.get("gap", WITHIN if x == y else LOOK if x == "question" else BIG if y in ("turn", "payoff") else BETWEEN)))
    return out + [TAIL]


def spoken(x):
    return x.get("say", x["text"])


def key(spec):
    return hashlib.sha1(json.dumps([[spoken(x) for x in spec["script"]], passages(spec), TAKES, 1]).encode()).hexdigest()[:16]


def folder(spec):
    return os.path.join(ROOT, "cache", "takes", key(spec))


# ---------------------------------------------------------------- reading (python 3.12, qwen-tts)
def read(paths):
    todo = []
    for p in paths:
        spec = json.load(open(p))
        if spec.get("channel") == "paintings":
            todo.append((spec["id"], spec))
    if not todo:
        print("no Paintings script to read")
        return
    import soundfile as sf
    import torch
    from qwen_tts import Qwen3TTSModel
    torch.set_num_threads(os.cpu_count())
    model = Qwen3TTSModel.from_pretrained("Qwen/Qwen3-TTS-12Hz-1.7B-Base", device_map="cpu", dtype=torch.float32, attn_implementation="sdpa")
    prompt = model.create_voice_clone_prompt(ref_audio=REF + ".wav", ref_text=open(REF + ".txt").read().strip())
    for sid, spec in todo:
        d = folder(spec)
        os.makedirs(d, exist_ok=True)
        for take in range(TAKES):
            for i, idx in enumerate(passages(spec)):
                f = os.path.join(d, f"{i}_{take}.wav")
                if os.path.exists(f):
                    continue
                torch.manual_seed(11 + 100 * take + i)
                t0 = time.time()
                wavs, sr = model.generate_voice_clone(text=" ".join(spoken(spec["script"][j]) for j in idx), language="English", voice_clone_prompt=prompt)
                sf.write(f + ".part.wav", wavs[0], sr, subtype="PCM_16")
                os.replace(f + ".part.wav", f)
                print(f"{sid}: take {take + 1}, passage {i + 1}: {len(wavs[0]) / sr:.1f} s of speech in {time.time() - t0:.0f} s", flush=True)


# ---------------------------------------------------------------- joining
def load(path):
    with wave.open(path, "rb") as w:
        x = np.frombuffer(w.readframes(w.getnframes()), np.int16).astype(np.float32) / 32768
        return x.reshape(-1, w.getnchannels()).mean(1), w.getframerate()


def pitch(x, sr):
    out = []
    for i in range(0, len(x) - int(.04 * sr), int(.05 * sr)):
        s = x[i:i + int(.04 * sr)]
        s = s - s.mean()
        r = np.correlate(s, s, "full")[len(s) - 1:]
        lo, hi = int(sr / 320), int(sr / 60)
        k = lo + int(np.argmax(r[lo:hi]))
        if r[k] > .5 * r[0] and r[0] > 1e-2:
            out.append(sr / k)
    return np.array(out or [1.0])


def trim(x, sr):
    q = np.where(np.abs(x) > .02 * np.abs(x).max())[0]
    return x[max(0, q[0] - int(.05 * sr)): q[-1] + int(.2 * sr)]


def tighten(x, sr, longest=.75):
    """A pause inside a take never runs longer than this."""
    h = int(.02 * sr)
    quiet = np.abs(x[:len(x) // h * h]).reshape(-1, h).max(1) < .02 * np.abs(x).max()
    out, run = [], 0
    for i, q in enumerate(quiet):
        run = run + 1 if q else 0
        if run * .02 <= longest:
            out.append(x[i * h:(i + 1) * h])
    return np.concatenate(out)


def slower(x, sr, k):
    """The same pitch at k times the speed."""
    with tempfile.TemporaryDirectory() as d:
        with wave.open(d + "/a.wav", "wb") as w:
            w.setnchannels(1); w.setsampwidth(2); w.setframerate(sr)
            w.writeframes((np.clip(x, -1, 1) * 32767).astype(np.int16).tobytes())
        subprocess.run(["ffmpeg", "-v", "error", "-i", d + "/a.wav", "-af", f"atempo={k:.3f}", d + "/b.wav"], check=True)
        return load(d + "/b.wav")[0]


def heard_as(x, sr, spec, idx):
    """When every word of these sentences is heard: [(sentence, word)], [start or None]"""
    import voice as V
    script = [(i, w) for i in idx for w in spec["script"][i]["text"].split()]
    heard = V.heard_words(x, sr)
    st = [None] * len(script)
    for m in difflib.SequenceMatcher(None, [V._norm(w) for _, w in script], [V._norm(w) for w, _ in heard], autojunk=False).get_matching_blocks():
        for j in range(m.size):
            st[m.a + j] = heard[m.b + j][1]
    return script, st


def join(spec):
    global HOME
    P, G, d = passages(spec), gaps(spec), folder(spec)
    missing = [i for i in range(len(P)) if not os.path.exists(os.path.join(d, f"{i}_0.wav"))]
    if missing:
        raise FileNotFoundError(f'the davinci narrator has not read {spec["id"]} yet: python engine/narrator.py read <spec> comes first (see render.yml)')
    HOME = HOME or float(np.median(pitch(*load(REF + ".wav"))))
    parts, words, t = [np.zeros(int(LEAD * SR), np.float32)], [], LEAD
    for s, idx in enumerate(P):
        best = None
        for k in range(TAKES):
            f = os.path.join(d, f"{s}_{k}.wav")
            if not os.path.exists(f):
                continue
            x, sr = load(f)
            x = tighten(trim(x, sr), sr)
            sc, st = heard_as(x, sr, spec, idx)
            ok, p, wpm = sum(v is not None for v in st), pitch(x, sr), len(st) / (len(x) / sr) * 60
            spread = 12 * np.log2(np.percentile(p, 90) / np.percentile(p, 10))
            # every word clear, lively, unhurried, and in the register of the voice that was picked
            score = ok / len(sc) * 100 + min(spread, 16) * .4 - abs(wpm - 135) * .06 - 1.6 * abs(12 * np.log2(np.median(p) / HOME))
            print(f"  passage {s} take {k}: {len(x) / sr:4.1f} s, {wpm:3.0f} words a minute, clear {ok}/{len(sc)}, {np.median(p):3.0f} Hz", flush=True)
            if best is None or score > best[0]:
                best = (score, x, sr, sc, st, k)
        _, x, sr, sc, st, k = best
        wpm = len(sc) / (len(x) / sr) * 60
        if wpm > 172:
            x = slower(x, sr, max(.86, 172 / wpm))
            sc, st = heard_as(x, sr, spec, idx)
        x = x * (.1 / np.sqrt((x[np.abs(x) > .02 * np.abs(x).max()] ** 2).mean()))
        dur = len(x) / sr
        known = [i for i, v in enumerate(st) if v is not None] or [0]
        if st[known[0]] is None:
            st[0] = 0.0
        for i in range(len(st)):                       # words the recogniser missed sit between their neighbours
            if st[i] is None:
                p, q = max([a for a in known if a < i], default=None), min([a for a in known if a > i], default=None)
                lo, hi = (0, st[q]) if p is None else (st[p], st[q] if q is not None else dur)
                n0, n1 = -1 if p is None else p, len(st) if q is None else q
                st[i] = lo + (hi - lo) * (i - n0) / (n1 - n0)
        h = int(.02 * sr)
        e = np.abs(x[:len(x) // h * h]).reshape(-1, h).max(1)
        quiet, ends = e < .035 * e.max(), []
        for i in range(len(sc)):                       # where each word stops
            nx = st[i + 1] if i + 1 < len(st) else dur
            end = nx
            for q in range(int((st[i] + .12) / .02), min(int(nx / .02), len(quiet) - 3)):
                if quiet[q:q + 4].all():
                    end = q * .02
                    break
            ends.append(max(end, st[i] + .08))
        air, cuts = 0.0, []                            # open the pauses between sentences to what the story asks for
        for i, (li, w) in enumerate(sc):
            if i and li != sc[i - 1][0]:
                gap = max(.12, G[sc[i - 1][0]] - (st[i] - ends[i - 1]))
                w0 = int(.02 * sr)
                lo = max(0, int(ends[i - 1] * sr))
                c = np.arange(lo, max(lo + 1, int(st[i] * sr) - w0), w0 // 2)
                cuts.append((int(c[np.argmin([np.abs(x[q:q + w0]).max() for q in c])]) + w0 // 2, int(gap * sr)))
                air += gap
            words.append((li, w, round(t + air + st[i], 3), round(t + air + ends[i], 3)))
        y, z = [], 0
        for m, n in cuts:
            f = np.linspace(1, 0, 96)
            q = x[z:m].copy()
            q[-96:] *= f[-len(q[-96:]):]
            y += [q, np.zeros(n, np.float32)]
            x[m:m + 96] *= f[::-1][:len(x[m:m + 96])]
            z = m
        x = np.concatenate([*y, x[z:]]).astype(np.float32)
        gap = G[idx[-1]]
        parts += [x, np.zeros(int(gap * sr), np.float32)]
        t += len(x) / sr + int(gap * sr) / sr
        print(f"  passage {s}: take {k}", flush=True)
    audio = np.concatenate(parts)
    total, TL = len(audio) / SR, []
    for i in range(len(spec["script"])):
        ws = [(w, a, b) for li, w, a, b in words if li == i]
        TL.append(dict(words=ws, start=ws[0][1], end=ws[-1][2]))
    for i, tl in enumerate(TL):
        tl["scene_start"] = 0.0 if i == 0 else TL[i - 1]["scene_end"]
        tl["scene_end"] = total if i == len(TL) - 1 else max(tl["end"], TL[i + 1]["start"] - .1)
    print(f"  narration {total:.1f} s, {len(words) / (total - LEAD - TAIL) * 60:.0f} words a minute")
    return audio, SR, TL


if __name__ == "__main__":
    if sys.argv[1:2] == ["read"]:
        read(sys.argv[2:])
