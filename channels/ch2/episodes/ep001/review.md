# ch2 ep001 review: Fact Checker + Retention Critic

Reviewer: Fact Checker and Retention Critic. Date: 16 Dec 2026. Files read: factpack.md, analysis.py, analysis_output.txt, data/*.csv, script.md, narration.txt, storyboard.json, publish.md, brand/brand.md, brand/theme.json, policy-rulebook.md Part A, 02-engineering/video.md and video/player/scenes (to see which fields the renderer draws).

## UPLOAD BLOCKERS

1. **Spreadsheet link must be live before upload.** The outro narration and outro card promise "स्प्रेडशीट का लिंक डिस्क्रिप्शन में है", and the description still reads `[LINK TO ADD BEFORE UPLOAD]`. Publish the sheet (the six CSVs, analysis.py, analysis_output.txt), open the link logged out, and paste it in. Do not upload until then.
2. **Thumbnail needs its data object** (fix 11). brand.md section 9 requires one data object drawn for the episode with real values. The renderer's thumbnail supports only icons. The Video Engineer must draw it from the spec now in storyboard.json `thumbnail.brand_spec`, or edit brand/src/thumb-a.html to match that spec.

Still open from publish.md, not created by this review: music not chosen (line 5); re-time chapters from the real Sarvam audio; a person checks the analysis on upload day (line 21).

## Verdict

- **Before fixes: FIX.** 12 fixes, listed below, most important first.
- **After fixes: PASS for voicing and render.** Upload stays blocked until the two blockers above are cleared.

## Extra checks for this channel

| Check | Result |
|---|---|
| Rerun analysis.py | Ran `python3 analysis.py` on 16 Dec 2026. Exit 0. Output is **byte-identical** to analysis_output.txt (`diff` empty). |
| Every script figure matches the output | Yes. I checked every spoken figure in all 23 beats against analysis_output.txt, and every number on screen in storyboard.json mechanically. Three on-screen figures are not printed by analysis.py: Lakshadweep boys' dropout 3.2, India boys' Class 9-12 GER 66.8 and India per capita NNI Rs 1,88,892. All three come straight from the CSVs and matched the sources (spot-checks below). |
| Girls' Class 11-12 figures always called our estimate | Yes after fix 6. Spoken: method-estimate ("हमारी अपनी गणना है, एक अनुमान"), estimate-lowest ("ये भी हमारे अनुमान हैं"), would-change ("हमारे अनुमान"), answer (now "हमारे अनुमान के मुताबिक़", fix 6). On screen: method-estimate heading, step and badge; estimate-lowest heading, sub and source; answer sub. Description: labelled. Before the fix, the answer's "बड़ी गिरावट दसवीं के बाद आती है" relied on the girls' estimate without saying so. |
| Income link is correlation and hypothesis, never cause | Yes after fix 4. Two lines leaned causal: "यह फ़र्क़ क्यों है?" put income forward as the answer to a "why" question, and "आय एक सुराग़ हो सकती है, पूरी व्याख्या नहीं" ("not the full explanation") implies a partial cause. Both are rephrased. |
| Data year on every chart | Yes. All 10 chart scenes show the year in the sub, source or axis labels. Fix 2 replaced "वर्ष-लेबल की जाँच बाक़ी" with "2024-25" on after-class-10. The title cards that carry figures (rank-test, change-test, income-test, answer) also show the years. Note: `flow` scenes do not draw a `source` field (player/scenes/flow.js). Their years are carried in node subs and step text instead. |

## RS USQ 536 year label: settled

I fetched RSUQ_536_en.pdf twice with WebFetch (a stored copy, read through the fetch tool), using differently worded prompts. My shell download was blocked by the network proxy, so I could not see the PDF directly.

- Table title: "State/UT wise Gross Enrolment Ratio (GER) by level of education from the year 2022-23 and 2024-25".
- The first table carries **two** year blocks, "2022-23" then "2023-24". The "(cont.)" table is headed "2024-25". The "2023-24" header the researcher's fetch saw is the middle year, not a mislabel of our data.
- The values used sit under 2024-25: India 78.7 / 58.4, West Bengal 99.4 / 51.5, Meghalaya 86.2 / 39.7, Mizoram 95.5 / 53.9, Karnataka 101.3 / 61.4, Assam 79.6 / 43.5, Kerala 98.7 / 89.5, Bihar 51.1 / 38.1. The 2023-24 India values are different (77.4 / 56.2). The fetch answered "No" when asked whether any heading labels 78.7 / 58.4 as 2023-24.
- The CSV's 2022-23 columns match the PDF's 2022-23 block (India 79.2 / 56.8, Bihar 62.4 / 29.5).
- Independent check: RBI Table 1 gives the 2024-25 all-student Class 9-12 GER for India as 68.5. The mean of the 2024-25 A4 figures is 68.55, and across all 37 rows the mean error is 0.16. The 2023-24 figures would give 66.8.

**Conclusion: A4 is 2024-25.** No line had to be removed. All holds in script.md, storyboard.json and publish.md are cleared. Two files outside this task's edit list still carry the old caveat: factpack.md (A4 limitation and the "could not verify" list) and the `source_ref` column of data/udise_ger_all_students_sec_hs.csv. The Researcher should update them.

## Pass 1: facts

### Spot-checks against the original sources (WebFetch, 16 Dec 2026)

| Source | Rows checked | Result |
|---|---|---|
| RSUQ_538 (A1) | India, Bihar, UP, Jharkhand, West Bengal, Odisha, Tripura, all six columns | All match the CSV. Odisha and Tripura GER rows are identical in the source too (80.8, 82.6, 85), so this is in the source, not a transcription error. They stay excluded. |
| RSUQ_3723 (A2) | India, Lakshadweep, West Bengal, Bihar, Secondary boys / girls / total | All match (13.3 / 9.6 / 11.5; 3.2 / 5 / 4.1; 23.4 / 16.7 / 20; 7 / 6.8 / 6.9). Title confirms 2024-25. |
| RSUQ_536 (A4) | India, WB, Meghalaya, Mizoram, Karnataka, Assam, Kerala, Bihar | All match (see above). |
| RBI Table 1 (B1) | All India, Bihar, WB, Sikkim, Gujarat, HP, Rajasthan, UP, Nagaland, Meghalaya | All match. "Secondary (Class IX to XII)" and "UDISE+ 2024-25" confirmed. |
| RBI Table 9 (B2) | Bihar, WB, Sikkim, Gujarat, HP, All-India | All match. Current prices, base 2011-12, All-India row labelled "per capita NNI", source NSO. |

### Robustness (own check, not used on screen)

- H3 and H2 correlations include Odisha and Tripura, whose GER rows are suspect. With both excluded: H3 rho = -0.17 (p = 0.33, 34 States/UTs), and H2 rho = -0.10 (p = 0.56). The conclusions do not change, so the figures as run stay.
- "Sikkim has the highest income of these states" is correct, but only just: Sikkim has Rs 5,87,743 and Goa Rs 5,85,953.
- Bihar's girls' Class 9-10 GER ranks lowest of all 36 States/UTs, Odisha and Tripura included.

### Sentence-level findings

- definitions: "अनुमानित आबादी से निकलने के कारण यह सौ से ऊपर भी जा सकता है" gave a reason why GER goes above 100. The fact pack says the cause is unknown for any state (over-age pupils, cross-state enrolment or projection error). This overstated the source. Fixed (fix 5).
- side-by-side: "ज़्यादा ड्रॉपआउट वाले राज्य की कक्षाओं में कहीं ज़्यादा लड़कियाँ दर्ज हैं" reads as a head count. GER is a ratio, and Bihar's population is far larger, so in absolute numbers this may be false. Fixed (fix 3).
- All other tagged sentences match their claims. Untagged factual sentences: none found. The new lines are tagged ([A2][5], [13], [7], [H1]). The definition of the rho scale is our own method (analysis.py), tagged [7].
- Title lengths verified with Python: 65, 62 and 65 characters.

## Pass 2: retention

- **Hook (0:00 to 0:38):** strong. The everyday moment and the Bihar paradox ("ये दोनों बातें एक साथ कैसे सच हैं?") sit on a chart by 0:17. **Promise not explicitly paid off:** the answer never came back to the Bihar paradox. Fixed (fix 6): the answer now says dropout counts only enrolled girls, so both Bihar facts can be true at once.
- **Attention drop 1: 0:38 to 1:44.** That is 66 s of sources, definitions and limits before any analysis. The format slot requires it, so I kept it but added an open-loop line that points back to the Bihar puzzle (fix 9).
- **Attention drop 2: change-over-time.** It was 46 s on one bar chart with 108 words and 10 decimal figures, the densest beat in the video. I split it into a 32 s chart and a 15 s result card (fix 8).
- **Jargon:** "स्पीयरमैन रैंक सह-संबंध … माइनस शून्य दशमलव एक सात" had no scale, so a viewer cannot tell whether -0.17 is big. I added one sentence giving the scale (fix 7). GER is explained. NSDP and NNI appear only on screen. The narration says "प्रति व्यक्ति आय", so this is acceptable.
- **No section runs over 90 s without a new visual or turn.** The longest scene is now 36.9 s (income-test).
- **Weak spot left as is:** income, income-test and income-exceptions run 6:09 to 7:53 (104 s) across three different visuals, but with similar wording. This is acceptable now. It will improve once the planned scatter replaces the income-test title card.

## Pass 3: policy (Part A)

| # | Result | Note |
|---|---|---|
| 1 | PASS | Own argument: a claim check, three tested hypotheses, own correlations and a derived estimate. |
| 2 | PASS | Not a reading. |
| 3 | PASS | No third-party clips. |
| 4 | PASS | Visuals drawn in code. Fonts are OFL. The layout check after my fixes reports no system fonts (I replaced the ρ glyph, which fell back to Liberation Sans, with "rho"). |
| 5 | OPEN | No music chosen yet. Not a fail while there is no music. |
| 6 | PASS | Answer: No. No realistic synthetic imagery. |
| 7 | PASS | AI narration is disclosed in the description and in the final spoken line. |
| 8 | PASS | No real person is depicted. |
| 9 | PASS | No expert persona. |
| 10 | PASS with blocker | Titles say states (राज्यवार). The thumbnail must get its data object and must not use thumb-a's "ज़िला-दर-ज़िला" kicker (upload blocker 2). No government styling. |
| 11 | PASS | Not made for kids. |
| 12 | PASS | Neutral framing. No reasons for leaving school are guessed. |
| 13 to 15 | N/A | No health, securities or election content. |
| 16 | PASS | No map. |
| 17 | PASS | Every claim is sourced. A4 holds resolved. Nothing from the "could not verify" list is used. |
| 18, 19 | N/A | |
| 20 to 25 | C | Channel-level lines are as in publish.md. Line 21: the brand's "avoid kinetic" rule is now followed (fix 10). |

## Fix list (most important first) and changes made

1. **Spreadsheet link (upload blocker).** I cannot fix this myself. It is now flagged at the top of publish.md, script.md (production holds) and this file.
2. **A4 year label.** Verified as 2024-25. script.md: production hold and the after-class-10 stage note now say resolved. storyboard.json after-class-10: source now "… · 2024-25", `check` field removed. publish.md: line 17 holds marked resolved, and description source 4 now names its years.
3. **Head count vs ratio (side-by-side).** Now "…राज्य में, उम्र की आबादी के अनुपात में, कहीं ज़्यादा लड़कियाँ दर्ज हैं", tagged [20][A1]. Applied to script.md, narration.txt and storyboard.json. Also added "2024-25" to the side-by-side data node, because flow scenes do not draw their `source`.
4. **Income causal leakage.**
   - income: "यह फ़र्क़ क्यों है?" became "क्या यह फ़र्क़ किसी दूसरे आँकड़े के साथ चलता है?".
   - income-exceptions: "आय एक सुराग़ हो सकती है, पूरी व्याख्या नहीं" became "यानी आय के साथ एक मेल दिखता है, पर यह कारण नहीं बताता, और हर राज्य पर लागू भी नहीं होता" [16][17][H1].
   - publish.md description bullet: added the income year and "इससे यह साबित नहीं होता कि आय की वजह से…".
5. **GER above 100 (definitions).** Now "यह आबादी के अनुमान पर टिका है, और सौ से ऊपर भी जा सकता है" [A1]. It no longer gives a reason.
6. **Answer: hook payoff and estimate labelling.** Added "ड्रॉपआउट रेट सिर्फ़ दाख़िल लड़कियों को गिनता है, इसीलिए बिहार में कम ड्रॉपआउट और सबसे कम नामांकन, दोनों एक साथ सच हो सकते हैं" [A2][5]. The after-Class-10 fall is now split into "सभी छात्रों के सरकारी आँकड़ों में [8], और हमारे अनुमान के मुताबिक़ लड़कियों में भी [13]". The on-screen sub says the same.
7. **Rho scale explained (rank-test).** Added "यह माप माइनस एक से एक तक जाता है, और शून्य के पास का मतलब है लगभग कोई रिश्ता नहीं" [7]. The on-screen sub says the same.
8. **change-over-time split.** The chart keeps the Bihar and Jharkhand narration. A new title scene `change-test` carries rho = -0.12 (p = 0.49) and the line "we will not guess why". The scatter `visual_spec` moved to the new scene. script.md has the new beat.
9. **Open loop after the limits.** Added "इन्हें ध्यान में रखकर, अब बिहार की पहेली खोलते हैं".
10. **Kinetic scenes replaced by title scenes** (brand.md section 10: "Avoid … reads as hype"). This covers limits, rank-test, income-test and answer, with the same content, years and labels. Titles were shortened after the layout check flagged two overflows. ρ was replaced by "rho" and "−" by "-" to avoid a system-font fallback. Final `node render.js --check` on a copy without audio: "no text is clipped, off-frame or overlapping … no system fonts".
11. **Thumbnail data object (upload blocker 2).** Added `thumbnail.brand_spec` to storyboard.json, with real 2024-25 tiles (Bihar 54.8, UP 64.3, India 80.2, WB 104.8), a source line and no estimate figures. The Video Engineer has to draw it. publish.md line 10 now points to it.
12. **Timings and housekeeping.** Durations were recomputed at 140 wpm: **1,283 words, about 9:10, 23 beats** (was 1,192 words, 8:31, 22 beats). Updated script.md headings and totals, storyboard meta, publish.md length and all ten chapter times (0:00, 0:38, 1:44, 2:27, 4:06, 4:55, 5:38, 6:09, 7:53, 8:51; each over 10 s). narration.txt was regenerated from storyboard.json. Its paragraphs match the script.md narration exactly, with tags stripped (verified by script). publish.md's stale "kinetic" references were removed.

Backups of the pre-review files: /tmp/ch2ep001_*.orig.* (temporary).

## Unresolved

- Upload blockers 1 and 2 above.
- factpack.md and the A4 CSV `source_ref` still say the year label is unchecked. The Researcher should update them; I left them alone because they are outside this task's edit list.
- LSUQ 5964 (the cross-check table) was not refetched. analysis.py section 0 shows 0 mismatches against the two tables I did verify.
- The planned scatter, slope, dumbbell and grouped-bar visuals still depend on new renderer features. The current stand-ins are accurate but plain.
- The chapter times are estimates. Re-time them from the real Sarvam clips.
