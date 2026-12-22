"""Story checks for the daily writer (PLAYBOOK: "One scene, told well").

build.py --draft prints each message as a WARNING. They catch the habits that turn a story back into a list:
years and studies piling up, every sentence glued on with "But" or "So", nobody speaking, no short lines.

  python engine/story.py catalog/model-scripts.md     check the model scripts
"""
import re, sys

SHAPES = {"choice", "reversal", "obsession", "secret", "trial", "machine"}
CARD = ("who", "wants", "moment", "obstacle", "change", "shape")
GLUE = re.compile(r"^(but|so|because|and|then|yet|still|now)\b", re.I)
YEAR = re.compile(r"\b(?:1\d{3}|20\d\d)(?:s\b|\b)")
LAB = re.compile(r"\b(psychologists?|researchers?|scientists?|scholars?|study|studies|experiments?|percent|survey|meta-analysis)\b", re.I)
SPEECH = re.compile(r'["“][^"”]+["”]')


def check_card(spec):
    card = spec.get("story")
    if not isinstance(card, dict) or any(not str(card.get(k, "")).strip() for k in CARD):
        return ['"story" must hold the story card, filled in before the script: ' + ", ".join(CARD)]
    if card["shape"] not in SHAPES:
        return ['"story.shape" must be one of ' + ", ".join(sorted(SHAPES))]
    return []


def check_lines(script):
    """script: [{"beat", "text"}]. Returns the list of problems, each with what to do about it."""
    out, text = [], [x["text"] for x in script]
    n = len(text)
    glued = [i for i, t in enumerate(text) if GLUE.match(t.strip())]
    if len(glued) > 0.3 * n:
        out.append(f'{len(glued)} of {n} sentences open with But / So / Because / Then...; keep it under a third: '
                   'let the event itself make the link (the "link" tag stays)')
    years = sorted(set(YEAR.findall(" ".join(text))))
    if len(years) > 2:
        out.append(f"{len(years)} different years ({', '.join(years)}): stay in one scene, with at most one jump in time")
    lab = [i for i, t in enumerate(text) if LAB.search(t)]
    if len(lab) > 3:
        out.append(f"{len(lab)} sentences are about studies, researchers or percentages: tell one of them as a scene, cut the rest")
    if not any(SPEECH.search(t) for t in text):
        out.append("nobody speaks: add one real, sourced line of speech in quotation marks (if none survives, say so in the report)")
    short = sum(len(t.split()) <= 5 for t in text)
    if short < 3:
        out.append(f"{short} sentence(s) of five words or fewer: the voice needs at least 3 short punches")
    turn = next((t for x, t in zip(script, text) if x.get("beat") == "turn"), None)
    if turn and len(turn.split()) > 12:
        out.append(f"the turn opens with {len(turn.split())} words; say the twist in 12 or fewer")
    if len(text[-1].split()) > 14:
        out.append(f"the last sentence has {len(text[-1].split())} words; land on 14 or fewer")
    return out


def read_models(path):
    """{title: script} from the "## title" / "[beat] text" format of catalog/model-scripts.md."""
    out, cur = {}, None
    for line in open(path, encoding="utf-8"):
        if line.startswith("## "):
            cur = out.setdefault(line[3:].strip(), [])
        m = re.match(r"\[(\w+)[^\]]*\] (.+)", line)
        if m and cur is not None:
            cur.append({"beat": m[1], "text": m[2].strip()})
    return {k: v for k, v in out.items() if v}


if __name__ == "__main__":
    for title, script in read_models(sys.argv[1]).items():
        problems = check_lines(script)
        print(f"{title}: {sum(len(x['text'].split()) for x in script)} words, {len(script)} sentences,", "OK" if not problems else "")
        for p in problems:
            print("  WARNING:", p)
