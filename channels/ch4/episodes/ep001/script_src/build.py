import json, re, sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from scenes import SCENES, SECTIONS

OUT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
WPS = 150 / 60.0
FPS = 30
strip = lambda t: re.sub(r"\s?\[[^\]]+\]", "", t).strip()

def fmt(sec):
    sec = int(round(sec)); return f"{sec//60}:{sec%60:02d}"

words = [len(strip(s["narration"]).split()) for s in SCENES]
total_words = sum(words)
total_sec = round(total_words / WPS, 1)
durs = [round(w / WPS, 1) for w in words]
durs[-1] = round(total_sec - sum(durs[:-1]), 1)
starts, t = [], 0.0
for d in durs:
    starts.append(t); t += d

# narration.txt
paras = [strip(s["narration"]) for s in SCENES]
for p in paras:
    assert len(p) < 2000, p[:40]
open(f"{OUT}/narration.txt", "w").write("\n\n".join(paras) + "\n")

# storyboard.json
sb = {
  "meta": {"slug": "ch4-ep001-totp", "title": "How does an authenticator app work with no internet?",
           "series": "Raw Output", "lang": "en", "fps": FPS,
           "transition": {"type": "wipe", "duration": 0.5},
           "theme": {"ink": "#0A0E0F", "ink-2": "#121A1B", "ink-3": "#22302F", "paper": "#E6EFED",
                     "paper-2": "#C5D3D0", "accent": "#2BF0B4", "accent-2": "#077A5A", "ok": "#2BF0B4",
                     "muted-ink": "#8A9C99", "muted-paper": "#4B5B58"},
           "estimated_narration_seconds": total_sec,
           "estimated_narration_words": total_words,
           "timing_note": "Durations estimated at 150 words per minute from narration word counts. Replace with per-scene audio clips (\"audio\" field) once Sarvam narration exists."},
  "audio": {},
  "thumbnail": {"kicker": "Built from the spec", "lines": ["No internet.", "Same", "*code*"],
                "art": {"type": "route", "icons": ["phone", "server"]}},
  "scenes": []
}
transitions = ["wipe", "push", "pushup", "fade", "zoom"]
for i, (s, d) in enumerate(zip(SCENES, durs)):
    sc = {"id": s["id"], **{k: v for k, v in s["sb"].items() if k not in ("onscreen",)}}
    sc["duration"] = d
    if i: sc["transition"] = {"type": transitions[i % len(transitions)], "duration": 0.5}
    sc["diagram"] = s["stage"]
    if "onscreen" in s["sb"]:
        sc["onscreen_raw_output"] = s["sb"]["onscreen"]
    sc["narration"] = strip(s["narration"])
    sb["scenes"].append(sc)
json.dump(sb, open(f"{OUT}/storyboard.json", "w"), indent=1, ensure_ascii=False)

# script.md
L = []
L.append("# ch4 ep001 script: How does an authenticator app work with no internet?\n")
L.append(f"Channel 4 (English technology explainers, global). Written 16 December 2026 from `ep001/factpack.md`. Narration: {total_words} words, about {fmt(total_sec)} at 150 words a minute (estimate; real Sarvam speed not yet measured).\n")
L.append("Tone: the five tone rules in `ch4/brand/brand.md` (show, then claim; report the misses; curious, not hype; precise words, plain sentences; how it works, never how to defeat it). 'Secret' appears only as the RFCs' technical term 'shared secret', never as hype. Numbers are written as words so the voice reads them the way we intend; on-screen text carries the digits.\n")
L.append("**Tags.** `[n]` = numbered claim n in factpack.md. `[E]` = the fact pack's description of what the experiment ran. `[E1]`…`[E10]` = numbered section of `experiment/output/raw_output.txt` (E6 covers 6a and 6b). `[E-net]` = `experiment/output/no_network_run.txt`. `[E-node]` = `experiment/output/node_crosscheck.txt`. Sentences without a tag are questions, signposting or the plan of the video, and state no fact. Nothing from the fact pack's \"could not verify\" list is used.\n")
for key, title in SECTIONS:
    idx = [i for i, s in enumerate(SCENES) if s["section"] == key]
    sec_start = starts[idx[0]]; sec_end = starts[idx[-1]] + durs[idx[-1]]
    w = sum(words[i] for i in idx)
    L.append(f"\n## {title}  (storyboard {fmt(sec_start)}–{fmt(sec_end)}, {w} words)\n")
    for i in idx:
        s = SCENES[i]
        L.append(f"*[{s['id']} · {s['sb']['type']} · {fmt(starts[i])}–{fmt(starts[i]+durs[i])}] Screen: {s['stage']}*\n")
        L.append(s["narration"] + "\n")
L.append("\n## Sources pointer (spoken in the outro; full list in publish.md)\n")
L.append("RFC 6238, RFC 6238 errata (2866), RFC 4226, RFC 2104, RFC 4648, FIPS 180-4, Google Authenticator wiki \"Key Uri Format\"; our code in `ep001/experiment/` and raw output in `ep001/experiment/output/`.\n")
open(f"{OUT}/script.md", "w").write("\n".join(L))

# chapters
chap = []
for key, title in SECTIONS:
    i = [j for j, s in enumerate(SCENES) if s["section"] == key][0]
    chap.append((fmt(starts[i]), title))
print(total_words, total_sec, fmt(total_sec))
for c in chap: print(c)
for s, st, d in zip(SCENES, starts, durs): print(fmt(st), s["id"], d)
