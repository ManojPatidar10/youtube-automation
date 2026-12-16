# ch3 ep001 review: Fact Checker and Retention Critic

Reviewer: Fact Checker + Retention Critic, 16 December 2026. Files reviewed: factpack.md, data/tagged.csv, data/sources-log.md, analysis.py and its output, script.md, narration.txt, storyboard.json, publish.md, brand/brand.md, policy-rulebook.md Part A.

## Upload blockers (must be cleared before upload, whatever the verdict)

1. **Dataset link must be live before upload.** publish.md still has `[dataset link, to be added at upload]`, and the S20 narration says the dataset link is in the description. Publish `data/tagged.csv` (plus analysis.py and analysis_output.txt), open the public link to check it works, and paste it in. Until then Part A line 17 and the spoken promise in S20 are not met.
2. **Chapter times must be redone from the real audio.** The times below (and in publish.md) come from 140 words a minute. Once the Sarvam audio exists, take the scene starts from the final storyboard durations.
3. **Listen to the first audio take for the maths words.** Check that Sarvam `hi-IN` says "cos", "sec", "cosec", "theta" and "root five" as a maths teacher would (not "kos" or "second"). If not, respell them in narration.txt only (for example "कॉस", "सेक", "को-सेक") and keep script.md as is.
4. **Custom scene types.** Six types (answersheet, slips, refcard, sectiontable, stripstack, quote) do not exist in the renderer yet. Each has a `fallback`. If fallbacks are used, check that S07 and S10 still show the working line by line. A flow-node fallback with five long formulas may not be readable.

## Verdict

- **Before fixes: FIX** (11 fixes, below).
- **After fixes: PASS** for facts, maths, retention and policy content, subject to the four upload blockers above.

## Pass 1: facts and maths

### Worked solutions, recomputed independently in code (`/tmp/critic_ch3/verify.py`, sympy)

| Solution | What I checked | Result |
|---|---|---|
| Q-A, SQP 2024-25 Q29 | (cos θ + sin θ)² + (cos θ − sin θ)² expands to 2 (the ±2 sin θ cos θ terms cancel, as narrated); 1 + d² = 2 gives d = ±1; all solutions of cos θ + sin θ = 1 in [0, 2π) are 0 and π/2, giving +1 and −1 | Correct. Both signs really occur, as the script says |
| Q-B, SQP 2023-24 Q30 | Dividing by cos²θ gives sec²θ + tan²θ = 3 tan θ (residual 0); 1 + 2t² = 3t; 2t² − 3t + 1 = (t − 1)(2t − 1); both roots satisfy the original equation; cos θ = 0 gives 2 on the left, 0 on the right | Correct |
| SQP 2026-27 Q31(B) | Given condition and claim both hold at tan x = 1/(1 − √2) on both branches; also proved by hand: (s − c)² = 2s² gives 2sc = 1 − 2s², so (s + c)² = 2c² | Correct (not worked on screen, only its entries shown) |
| SQP 2026-27 Q23 (try-it) | cot θ = √5; cosec²θ = 6; sec²θ = 6/5; (24/5)/(36/5) = 2/3 | Correct |
| Mark entries | 1½ + 1 + ½ = 3; ½ × 4 + 1 = 3; ½ + 1 + ½ + ½ + ½ = 3; ½ + ½ + 1 = 2; largest entry 1½, 1, 1, 1 respectively | Correct; "largest entry is 1 of 3" is true for 2023-24 Q30 and 2026-27 Q31(B) only, which is what S11 and S15 say |
| Dataset | 190 rows, 38 per paper; every paper A 20×1, B 5×2, C 6×3, D 4×5, E 3×4 = 80; trig 12 per paper; 28 trig questions, 60 of 400 marks; Section A trig 3, 3, 2, 3, 2 | Matches claims 4, 5, 16 and S14's "दो या तीन" |

### Each step against the official marking scheme (spot checks with WebFetch)

| Claim | Source opened | Finding |
|---|---|---|
| 7 (Q-A entries and method) | MS 2024-25 | Entries 1½, 1, ½ confirmed. The MS uses the same method as our solution: add the two squares, use the identity to get 2, put in the given value, take square roots. Line placement "not clear" in this reading too, so the separate-strip treatment stays right |
| 8 (Q-B entries and method) | MS 2023-24 | Entries ½, ½, ½, ½, 1 confirmed. Same method as ours: divide by cos²θ, sec²θ = 1 + tan²θ, quadratic, factorise. The MS has one extra line (substitute x = tan θ); ours has four lines and is complete |
| 9, 10, 11 | MS 2026-27 | Section A heading quoted exactly. Q31(B) entries ½, 1, ½, ½, ½ confirmed. Q23 entries ½, ½, 1 and answer 2/3 confirmed. **Finding:** the MS's first Q23 line is "tan θ = 1/√5 ⇒ cot θ = √5", which our answer screen left out, so a student copying our three lines would skip a line the scheme writes out. Fixed (fix 2) |
| 13 | Notification, 21-09-2026 | Quote confirmed. The document's own number reads "CBSE/Academic/AP&AD(PV)/2026"; "132/2026" comes from the file name only. Fixed on screen and in the description (fix 8) |
| 1, 2 | Curriculum 2026-27 | Unit V = 12, total 80 + 20 internal assessment, "Only simple identities to be given." confirmed |
| 14 | Notification 31/…/2026, 14.02.2026 | First exam mandatory confirmed. Improvement is "any of the three subjects" in item 2 and "up to 3 main subjects" in item 6(a). The script's "किन्हीं तीन subjects" (any three) could be heard as "exactly three". Fixed to "तीन subjects तक" (fix 7) |
| 15 | Notice 15.04.2026 (Hindi) | "द्वितीय बोर्ड परीक्षा उस वर्ष के लिए निर्धारित प्रथम परीक्षा के पाठ्यक्रम पर आधारित होगी।" confirmed |

Seven claims were spot-checked against the original sources (1, 2, 7, 8, 9, 10, 11, 13, 14, 15).

### Tagging, overstatement, "sample paper" rule
- Every factual sentence carries a claim tag. One new gloss sentence added in S08 is tagged [7] [8] [9].
- **Sample paper vs board exam: PASS.** Every count, question and mark entry is called "sample paper" in script, narration, storyboard and publish sheet. "Board exam" appears only in S05 (the two-exam policy, claim 14), never about the data. S02 says plainly that no official source says the real paper will look the same.
- Overstatements found and fixed: the hook asked "marks printed कहाँ हैं?", a question the video cannot answer because the line pairing is not verified (fix 1). The S02 line saying every Section C trig question asks for a proof needed the 2026-27 option nuance; it is reworded to "prove करने वाला हिस्सा होता है", and S12 still explains options A and B (fix 6).
- Nothing from the fact pack's "could not verify" list is used. 2025-26 Q29 is not named.

## Pass 2: retention

| Time | Scene | Note |
|---|---|---|
| 0:00 | S01 hook | Strong everyday moment ("रात के दस बजे"). The promise was partly unpayable ("कहाँ printed हैं?"). Now it promises "कितने टुकड़ों में", which S08, S11 and S12 pay off in full |
| 0:24 to 2:09 | S02 to S05 | **Main drop risk.** About 1 min 45 s of context before the first solution. S03 and S05 are the channel format's "what changed" slot, so they stay. S04 read the whole five-row section table aloud (about 40 words of numbers already on screen); that line is cut to the one row that matters (Section C) (fix 4). A bridge "अब पहला पूरा solution।" now opens S06, so the viewer hears that the promise is starting (fix 5) |
| 2:25 to 3:41 | S07 working | 76 s, under 90 s; a new line appears about every 12 s. Fine |
| 3:41 | S08 | The meta line about the "PDF reading" was jargon; now plain ("PDF से हम ये पक्का नहीं पढ़ पाए") (fix 9). "Marking scheme" was never explained; now glossed at first use (fix 10) |
| 4:30 to 5:48 | S10 working | 78 s, under 90 s, five line reveals plus the margin note. Fine |
| 6:14 to 8:43 | S12 to S17 | Each scene has a new layout (stripstack, title, quote, slips × 2, flow). The repeated "not verified" caveat is honest and kept short |
| 8:54 to 9:36 | S18, S19 | The try-it answer was only "two by three" with no working. That is a weak payoff after a pause, and it left out the cot θ line. Now four lines on screen and a short spoken walk-through (fix 2) |

No section runs past 90 s without a new visual or turn. Hook promise: paid off.

### Spoken formulas (heard, not read)
- S07 "two into, sin squared theta plus cos squared theta" could be heard as 2 sin²θ + cos²θ, and it skipped saying that sin²θ + cos²θ = 1. Now: "two into bracket, …, bracket close। और sin squared theta plus cos squared theta one होता है, तो ये बनता है two।" (fix 3)
- S10 "tan theta minus one, into, two tan theta minus one" could be heard as one long expression. Now "bracket में … into, bracket में …". The divide-by-cos²θ step is now spoken term by term, because that is where students lose the thread (fix 3).
- S18 "A, divided by, B" with long A and B is hard to hold in the ear. Now "एक fraction: ऊपर …, और नीचे …" (fix 3).
- Already clear: "whole square", "plus or minus one", "one by root five", "one by two", "theta zero degree". Narration still has no digits or symbols (parse_script check: empty list).

## Pass 3: policy (Part A, line by line)

| # | Result | Note |
|---|---|---|
| 1 | PASS | Two of our own worked solutions plus our own dataset make up the bulk (2:09 to 8:54) |
| 2 | PASS | Short question references only; one 10-word quoted heading |
| 3 | PASS | No clips |
| 4 | PASS (note) | Fonts OFL. Assets added later by the Video Engineer must be logged |
| 5 | N/A | No music |
| 6 | PASS | "No" is right: drawn diagrams only; slips are labelled illustrations |
| 7 | PASS | AI voice stated in the description and spoken in S20 |
| 8 | PASS | Stock voice, no faces |
| 9 | PASS | Narrator is "हम"; points 2 and 3 are labelled as our reading, not examiner rules |
| 10 | PASS after fix 1 | The thumbnail line "कहाँ printed हैं?" promised something the video does not show; now "कितने टुकड़ों में?", which matches title 1. Notification label corrected (fix 8). No logo, seal, "guaranteed", "leaked" or "predicted" |
| 11 | PASS | Not made for kids, reasoning recorded |
| 12 | PASS | Calm study content. Fear-language scan of all four files (fail, zero marks, danger, last chance, guaranteed, pakka, leaked, predicted, PYQ, countdown): none. "Marks कहाँ रुकते हैं, और कैसे बचाएँ" follows brand tone rule 1 (fix beside the mistake) |
| 13 to 16 | N/A | |
| 17 | PASS, pending blocker 1 | Every claim traces to cbseacademic.nic.in or cbse.gov.in; the dataset link is still missing |
| 18, 19 | N/A | |
| 20 to 25 | Channel-level | Not judged here; 25 is pending until the audio is generated |

## Fixes applied (most important first)

1. **Hook and thumbnail promise** (script S01, storyboard S01 Kalam note and fallback, thumbnail lines, publish chapter 0:00): "printed कहाँ हैं?" becomes "कितने टुकड़ों में बँटे हैं? / कितने टुकड़ों में?". The video cannot say where each mark sits, so the old promise was unpayable and misleading on the thumbnail.
2. **Try-it answer matches the marking scheme's working** (S19): added the line "tan θ = 1/√5 ⇒ cot θ = √5" (the MS's first line) plus a short spoken walk-through tagged [calc E4]. Line reveals are now timed to the narration, and the green answer box appears after the working.
3. **Spoken formulas made clear when heard** (S07, S10, S18): bracket wording, the sin²θ + cos²θ = 1 step said aloud, the divide-by-cos²θ step spoken term by term, and the fraction said as "ऊपर / नीचे".
4. **S04 trimmed**: the spoken five-row section list (numbers already on the table) is replaced by the one row that matters, "Section C … trigonometry का proof यहीं आता है" [4] [6]. Table rows now reveal at the start and Section C at its sentence.
5. **Re-hook bridge at 2:09** (S06): "अब पहला पूरा solution।"
6. **S02 overstatement**: "जिसमें कुछ prove करना होता है" becomes "जिसमें prove करने वाला हिस्सा होता है" (2026-27 has it as option B only). The storyboard chart note adds "2026-27 में option B".
7. **S05 wording**: "किन्हीं तीन subjects" becomes "तीन subjects तक", per notification item 6(a); this matches the storyboard's "3 subjects तक".
8. **Notification label**: "Notification 132/2026" (a file-name number, not printed as such) becomes "CBSE notification, 21-09-2026" in storyboard S03 and S20 and in the publish.md source list.
9. **S08 jargon**: "हमें जो PDF reading मिली" becomes "PDF से हम ये पक्का नहीं पढ़ पाए"; the meta line "lines के सामने नहीं" is cut.
10. **"Marking scheme" glossed at first use** (S08), tagged [7] [8] [9].
11. **S19 strip note and S16 caveat**: the Q23 strip now carries the same "pairing verified नहीं" note as the others (tagged.csv says pairing is not printed beside lines). The S16 caveat is shortened.

Also updated: script.md header word count and claim map; publish.md chapters (0:24, 1:03, 2:09, 4:14, 6:14, 6:45, 8:54, 9:36), try-it time (9:18), slip time range, Part A notes, and the dataset-link line marked as an upload blocker. `build/make_storyboard.py` was patched for the anchors and texts above. Then `build/parse_script.py` and `build/make_storyboard.py` were rerun, and narration.txt was regenerated from the parser. I checked that the narration in storyboard.json matches narration.txt for all 20 scenes.

Length after fixes: 1,381 words, an estimated 9 min 52 s at 140 wpm (before: 1,311 words, 9:21). This is within the 8 to 10 minute format, slightly above the 1,350-word Hindi guide. If the real audio runs past 10:00, cut S08's last sentence and S12's last sentence first.

Backups of the pre-review files: `/tmp/critic_ch3/backup/`.

## Left unresolved
- The upload blockers above (dataset link, re-timing from audio, pronunciation check, custom scene types).
- The channel format asks for step marks "beside each step". That cannot be done honestly until a human opens the MS PDFs and confirms the line pairing (my WebFetch readings agree with the fact pack's likely pairing but call it approximate). The separate strip stays.
