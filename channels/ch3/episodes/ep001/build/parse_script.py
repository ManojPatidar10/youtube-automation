"""Parse script.md into scenes: strip tags and stage notes, count words, estimate durations at 140 wpm."""
import re, json, sys
WPM = 140
def parse(path):
    txt = open(path, encoding="utf-8").read()
    body = txt.split("\n---\n")[1]  # between the two --- rules
    scenes = []
    for block in re.split(r"\n(?=## S\d\d )", body):
        m = re.match(r"## (S\d\d) (\S+)", block.strip())
        if not m: continue
        lines = [l for l in block.strip().split("\n")[1:] if l.strip() and not l.startswith(">")]
        raw = " ".join(lines)
        spoken = re.sub(r"\s*\[(?:calc )?E?\d+\]", "", raw)
        spoken = re.sub(r"\s+", " ", spoken).strip()
        words = len(spoken.split())
        scenes.append({"sid": m.group(1), "name": m.group(2), "text": spoken, "words": words,
                       "dur": round(words * 60 / WPM, 1)})
    return scenes
if __name__ == "__main__":
    sc = parse(sys.argv[1])
    t = 0
    for s in sc:
        print(f"{s['sid']} {s['name']:14s} start {int(t//60)}:{int(t%60):02d}  words {s['words']:4d}  dur {s['dur']}")
        t += s["dur"]
    w = sum(s["words"] for s in sc)
    print("total words", w, "seconds", round(t,1), f"= {int(t//60)}:{int(t%60):02d}")
    bad = [c for s in sc for c in s["text"] if c.isdigit() or c in "θ²√½±/=+"]
    print("digits/symbols in spoken text:", bad)
