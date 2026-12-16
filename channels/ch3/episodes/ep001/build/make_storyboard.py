"""Build storyboard.json from script.md (narration + durations at 140 wpm) and the scene designs below."""
import json, sys, os, re
HERE = os.path.dirname(os.path.abspath(__file__)); EP = os.path.dirname(HERE)
sys.path.insert(0, HERE); from parse_script import parse, WPM
theme = json.load(open(os.path.join(EP, "..", "..", "brand", "theme.json")))["theme"]
S = {s["sid"]: s for s in parse(os.path.join(EP, "script.md"))}

def at(sid, phrase):
    """Seconds into the scene when `phrase` starts being spoken (word offset / 140 wpm)."""
    t = S[sid]["text"]; i = t.find(phrase)
    assert i >= 0, (sid, phrase)
    return round(len(t[:i].split()) * 60 / WPM, 1)

SQP = {
 "2024-25": "https://www.cbseacademic.nic.in/web_material/SQP/ClassX_2024_25/MathsStandard-SQP.pdf",
 "2023-24": "https://cbseacademic.nic.in/web_material/SQP/ClassX_2023_24/MathsStandard-SQP.pdf",
 "2026-27": "https://cbseacademic.nic.in/web_material/SQP/ClassX_2026_27/MathsStandard-SQP.pdf"}
NOTE_PAIR = "कौन सी entry किस line के सामने है: verified नहीं"

def ms_strip(entries, claim, label="Marking scheme में printed entries (इसी order में)"):
    return {"label": label, "entries": entries, "sum": "= 3" if claim != 11 else "= 2",
            "placement": "separate strip under the working, never beside a line", "note": NOTE_PAIR,
            "source": f"fact pack claim {claim}"}

scenes = []
def add(sid, **kw):
    s = S[sid]
    d = {"id": f"{sid.lower()}-{s['name']}", "bg": "paper", "duration": s["dur"]}
    d.update(kw); d["narration"] = s["text"]; scenes.append(d)

# ---- 0:00 hook ----
add("S01", type="answersheet", transition={"type": "cut", "duration": 0},
    heading="तीन marks का *prove that*",
    given="If cos θ + sin θ = 1,", to_prove="prove that cos θ − sin θ = ±1",
    lines=[], margin_boxes=3, margin_boxes_label="?",
    kalam_note={"text": "3 marks, कितने टुकड़ों में?", "at": at("S01", "तो इसके")},
    end_card={"text": "5 official CBSE sample papers · 2 पूरे solutions", "at": at("S01", "पाँच official")},
    data_note="Example question shown is SQP 2024-25 Q29 (claim 7); no marks are shown in this scene.")

# ---- record chart ----
add("S02", type="chart", chart="bar", heading="Trigonometry: हर sample paper में *12 / 80*",
    sub="CBSE Class 10 Maths Standard sample papers, 2022-23 से 2026-27",
    data=[{"label": y, "value": 12} for y in ["2022-23", "2023-24", "2024-25", "2025-26", "2026-27"]],
    decimals=0, highlight="2026-27",
    note="5 sample papers · 190 questions · हर paper के Section C में 1 trig 'prove' question (3 marks; 2026-27 में option B). गिनती सिर्फ़ CBSE sample papers की।",
    source="Own tagging of CBSE SQPs, cbseacademic.nic.in · data/tagged.csv (claims 5, 6, 16)")

# ---- what changed ----
add("S03", type="quote", heading="2026-27 में क्या बदला? · Paper design: कोई बदलाव नहीं",
    quote="There is *no change* in the question paper design and assessment pattern for the Academic Session 2026-27.",
    quote_source="CBSE notification, 21-09-2026 (claim 13)")
add("S04", type="sectiontable", heading="पाँचों sample papers का *ढाँचा*",
    rows=[{"section": "A", "questions": 20, "marks_each": 1, "trig_marks": "2–3"},
          {"section": "B", "questions": 5, "marks_each": 2, "trig_marks": "2"},
          {"section": "C", "questions": 6, "marks_each": 3, "trig_marks": "3", "highlight": True},
          {"section": "D", "questions": 4, "marks_each": 5, "trig_marks": "0 या 5"},
          {"section": "E", "questions": 3, "marks_each": 4, "trig_marks": "0 या 4"}],
    total="38 questions · 80 marks", row_reveal=[at("S04", "पाँचों sample papers"), at("S04", "पाँचों sample papers"), at("S04", "Section C में"), at("S04", "पाँचों sample papers"), at("S04", "पाँचों sample papers")],
    footer=[{"text": "Curriculum 2026-27: Trigonometry = 12 / 80", "at": at("S04", "Curriculum")},
            {"text": "Syllabus: “Only simple identities to be given.”", "at": at("S04", "और identities")}],
    source="SQP general instructions (claim 4); tagged.csv (claims 5, 16); Curriculum 2026-27 (claims 1, 2)")
add("S05", type="flow", heading="अब दसवीं में *दो board exams*",
    nodes=[{"id": "e1", "label": "पहला exam", "sub": "सबके लिए ज़रूरी", "icon": "doc", "x": 0.25, "y": 0.47, "big": True},
           {"id": "e2", "label": "दूसरा exam", "sub": "3 subjects तक improve", "icon": "doc", "x": 0.75, "y": 0.47, "big": True},
           {"id": "syl", "label": "वही syllabus", "sub": "उस साल के पहले exam का", "icon": "check", "x": 0.5, "y": 0.6}],
    edges=[["e1", "e2"], ["e2", "syl"]],
    steps=[{"text": "पहला board exam सबके लिए ज़रूरी", "paths": [], "check": ["e1"]},
           {"text": "दूसरे में Science, Maths, Social Science, languages में से 3 subjects तक improve", "paths": [["e1", "e2"]]},
           {"text": "दूसरा exam उसी साल के पहले exam के syllabus पर", "paths": [["e2", "syl"]], "check": ["syl"]}],
    source="CBSE notification 14.02.2026 (claim 14); CBSE notice 15.04.2026 (claim 15)")

# ---- worked question A: SQP 2024-25 Q29 ----
add("S06", type="refcard", transition={"type": "pushup", "duration": 0.5},
    paper="CBSE Sample Question Paper 2024-25", subject="Maths Standard (041)", q="Q29 · Section C · 3 marks",
    text="If cos θ + sin θ = 1, then prove that cos θ − sin θ = ±1", link=SQP["2024-25"], source="claim 7")
qa_lines = [
    ("(cos θ + sin θ)² + (cos θ − sin θ)²", "Answer sheet पर पहली"),
    ("= 2(cos²θ + sin²θ) = 2", "बचता है"),
    ("1² + (cos θ − sin θ)² = 2      [cos θ + sin θ = 1 रखा]", "दूसरी line"),
    ("(cos θ − sin θ)² = 1", "तीसरी line"),
    ("cos θ − sin θ = ±1      Hence proved.", "और चौथी line")]
add("S07", type="answersheet", heading="Working, line by line",
    ref="SQP 2024-25 · Q29", lines=[{"text": t, "at": at("S07", a)} for t, a in qa_lines],
    margin="empty in this scene",
    kalam_note={"text": "θ = 0° → +1,  θ = 90° → −1  (code में check)", "at": at("S07", "क्या दोनों")},
    source="Our solution, checked in code (analysis_output.txt E1)")
add("S08", type="answersheet", heading="Marking scheme में *तीन entries*",
    ref="SQP 2024-25 · Q29", lines=[{"text": t, "at": 0} for t, _ in qa_lines], lines_dimmed=True,
    ms_strip=dict(ms_strip(["1½", "1", "½"], 7), at=at("S08", "डेढ़")),
    note_at=at("S08", "PDF से"),
    source="CBSE MS 2024-25 Q29 (claim 7)")

# ---- worked question B: SQP 2023-24 Q30 ----
add("S09", type="refcard", transition={"type": "pushup", "duration": 0.5},
    paper="CBSE Sample Question Paper 2023-24", subject="Maths Standard (041)", q="Q30 · Section C · 3 marks",
    text="If 1 + sin²θ = 3 sin θ cos θ, then prove that tan θ = 1 or ½", link=SQP["2023-24"], source="claim 8")
qb_lines = [
    ("÷ cos²θ :  sec²θ + tan²θ = 3 tan θ", "पहली line"),
    ("sec²θ = 1 + tan²θ  ⇒  1 + 2tan²θ = 3 tan θ", "दूसरी line"),
    ("2tan²θ − 3 tan θ + 1 = 0", "तीसरी line"),
    ("(tan θ − 1)(2 tan θ − 1) = 0", "चौथी line"),
    ("tan θ = 1  or  tan θ = ½      Hence proved.", "तो tan theta equals one, या")]
add("S10", type="answersheet", heading="Working, line by line",
    ref="SQP 2023-24 · Q30", lines=[{"text": t, "at": at("S10", a)} for t, a in qb_lines],
    kalam_note={"text": "cos θ = 0 हो तो: 2 ≠ 0, इसलिए ÷ safe", "at": at("S10", "Divide करना safe")},
    end_note={"text": "दोनों roots original equation में: ✓ (code में check)", "at": at("S10", "दोनों roots")},
    source="Our solution, checked in code (analysis_output.txt E2)")
add("S11", type="answersheet", heading="Marking scheme में *पाँच entries*",
    ref="SQP 2023-24 · Q30", lines=[{"text": t, "at": 0} for t, _ in qb_lines], lines_dimmed=True,
    ms_strip=dict(ms_strip(["½", "½", "½", "½", "1"], 8), at=at("S11", "इस question")),
    callout={"text": "सबसे बड़ी entry: 1 (3 में से)", "at": at("S11", "पर एक बात")},
    source="CBSE MS 2023-24 Q30 (claim 8)")

# ---- current paper ----
add("S12", type="stripstack", heading="तीनों papers: 3 marks, *कई entries*",
    intro_card={"paper": "CBSE Sample Question Paper 2026-27", "q": "Q31 · Section C · 3 marks",
                "options": ["(A) एक student की simplification में error ढूँढो", "(B) prove that (1/(sin x + cos x))² = sec²x / 2, given 1/(sin x − cos x) = cosec x / √2"],
                "link": SQP["2026-27"]},
    strips=[{"label": "SQP 2026-27 Q31(B)", "entries": ["½", "1", "½", "½", "½"], "at": at("S12", "Option B के लिए"), "source": "claim 9"},
            {"label": "SQP 2024-25 Q29", "entries": ["1½", "1", "½"], "at": at("S12", "तीनों papers"), "source": "claim 7"},
            {"label": "SQP 2023-24 Q30", "entries": ["½", "½", "½", "½", "1"], "at": at("S12", "तीनों papers"), "source": "claim 8"}],
    note="Entries इसी order में printed; कौन सी किस line के सामने, verified नहीं। Q31(A) के step marks verified नहीं, इसलिए नहीं दिखाए।")

# ---- where marks stop ----
add("S13", type="title", motif=None, kicker="Marking scheme से तीन बातें",
    title="Marks कहाँ रुकते हैं, *और कैसे बचाएँ*",
    sub="1 scheme में लिखी है · 2 और 3 हमारी reading है, CBSE का लिखा rule नहीं")
add("S14", type="quote", heading="1 · MCQ",
    quote="SECTION: A (Solution of MCQs of 1 Mark each, no part marks)",
    quote_source="CBSE Marking Scheme 2026-27, Maths Standard (claim 10)",
    margin_note={"text": "Trig in Section A: हर sample paper में 2–3 marks", "at": at("S14", "और हर sample"), "source": "claim 5"},
    fix={"text": "Fix: answer निकालकर option दोबारा मिलाओ", "at": at("S14", "तो MCQ")})
add("S15", type="slips", heading="2 · बीच के *steps*",
    left={"label": "सिर्फ़ आखिरी line", "lines": ["cos θ − sin θ = ±1", "Hence proved."]},
    right={"label": "हर line", "lines": [re.sub(r" {3,}", "   ", t) for t, _ in qa_lines]},
    between="SQPs में 3 marks, 3 से 5 entries में; सबसे बड़ी entry 1 (2023-24 Q30, 2026-27 Q31B)",
    marks_on_slips=None, illustration_note="Our own illustration, not a real student's answer. No marks drawn on either slip.",
    reveal={"between": at("S15", "जिन तीन"), "right_tick": at("S15", "इसलिए हर line")},
    source="claims 7, 8, 9; the advice is our reading")
add("S16", type="slips", heading="3 · जो पूछा, *वही पूरा*",
    pairs=[{"left": {"label": "यहाँ रुक गया", "lines": ["(cos θ − sin θ)² = 1"]},
            "right": {"label": "पूरा", "lines": ["(cos θ − sin θ)² = 1", "cos θ − sin θ = ±1"]},
            "ref": "SQP 2024-25 Q29 asks for ±1", "at": at("S16", "दो हज़ार चौबीस")},
           {"left": {"label": "एक root", "lines": ["tan θ = 1"]},
            "right": {"label": "दोनों roots", "lines": ["tan θ = 1  or  tan θ = ½"]},
            "ref": "SQP 2023-24 Q30 asks for 1 or ½", "at": at("S16", "दो हज़ार तेईस")}],
    marks_on_slips=None, note={"text": NOTE_PAIR, "at": at("S16", "कौन सी entry")},
    illustration_note="Our own illustration, not a real student's answer. No marks drawn on either slip.",
    source="claims 7, 8 (question wording); the advice is our reading")
add("S17", type="flow", heading="तीन बातें *याद रखो*",
    nodes=[{"id": "a", "label": "MCQ", "sub": "option दोबारा मिलाओ", "icon": "check", "x": 0.2, "y": 0.5},
           {"id": "b", "label": "Proof", "sub": "हर line लिखो", "icon": "doc", "x": 0.5, "y": 0.5},
           {"id": "c", "label": "Answer", "sub": "जो पूछा, वही पूरा", "icon": "check", "x": 0.8, "y": 0.5}],
    edges=[["a", "b"], ["b", "c"]],
    steps=[{"text": "MCQ: option दोबारा मिलाओ", "paths": [], "check": ["a"]},
           {"text": "Proof: हर line लिखो", "paths": [["a", "b"]], "check": ["b"]},
           {"text": "Answer वहीं ख़त्म, जहाँ सवाल ख़त्म", "paths": [["b", "c"]], "check": ["c"]}])

# ---- try one ----
add("S18", type="refcard", paper="CBSE Sample Question Paper 2026-27", subject="Maths Standard (041)", q="Q23 · Section B · 2 marks",
    text="If tan θ = 1/√5, evaluate (cosec²θ − sec²θ) / (cosec²θ + sec²θ)", link=SQP["2026-27"], source="claim 11",
    kalam_note={"text": "Pause · answer sheet पर हर line लिखो", "at": at("S18", "Video pause")}, countdown=None)
add("S19", type="answersheet", heading="Answer", ref="SQP 2026-27 · Q23",
    lines=[{"text": "tan θ = 1/√5  ⇒  cot θ = √5", "at": at("S19", "Working")},
           {"text": "cosec²θ = 1 + cot²θ = 1 + 5 = 6", "at": at("S19", "तो cosec squared")},
           {"text": "sec²θ = 1 + tan²θ = 1 + 1/5 = 6/5", "at": at("S19", "और sec squared")},
           {"text": "(6 − 6/5) / (6 + 6/5) = (24/5) / (36/5) = 2/3", "at": at("S19", "रखने पर")}],
    final_box={"text": "= 2/3", "tone": "ok", "at": at("S19", "रखने पर")},
    ms_strip=dict(ms_strip(["½", "½", "1"], 11), at=at("S19", "Scheme इस")),
    source="CBSE MS 2026-27 Q23 (claim 11); value checked in code (E4)")
add("S20", type="title", motif=None, kicker="Sources: description में links",
    title="CBSE Maths Standard sample papers + marking schemes, *2022-23 से 2026-27*",
    sub="CBSE notifications 21.09.2026, 14.02.2026, 15.04.2026 · Dataset: data/tagged.csv · Independent channel, CBSE से जुड़ा नहीं · Narration: AI voice")

total = round(sum(s["duration"] for s in scenes), 1)
custom = sorted({s["type"] for s in scenes} - {"title", "phone", "flow", "chart", "map", "kinetic", "image"})
sb = {"meta": {"slug": "ch3-ep001-trig-proof-step-marks", "series": "Class 10 Maths · Trigonometry", "lang": "hi", "fps": 30,
               "transition": {"type": "wipe", "duration": 0.5}, "theme": theme, "burnCaptions": False, "counter": False,
               "estimated_total_seconds": total, "estimate_basis": f"{sum(x['words'] for x in S.values())} narration words at {WPM} wpm; replace durations with clip lengths once Sarvam audio exists",
               "custom_types_in_use": custom,
               "scene_types_note": "Visual Director 16 Dec 2026: answersheet, refcard, sectiontable, stripstack, quote and slips are built in the renderer (channel upgrade); the old title/flow/chart fallbacks are removed. refcard countdown is not built and is ignored."},
      "audio": {"narration": "audio/narration.wav"},
      "thumbnail": {"kicker": "CBSE sample papers · Class 10 Maths", "lines": ["Trig proof के", "3 marks", "*कितने टुकड़ों में?*"],
                    "art": {"type": "icon", "icons": ["doc"]},
                    "layout_note": "brand.md layout B (margin-marks strip, ink background): show the real strip ½ · ½ · ½ · ½ · 1 from SQP 2023-24 Q30, labelled with the paper and year. No logo, no seal, no fear words."},
      "scenes": scenes}
json.dump(sb, open(os.path.join(EP, "storyboard.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
t = 0
for s in scenes:
    print(f"{int(t//60)}:{int(t%60):02d}  {s['id']:22s} {s['type']:12s} {s['duration']}")
    t += s["duration"]
print("total", total, "custom types:", custom)
