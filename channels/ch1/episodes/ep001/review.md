# ch1 ep001 review: Fact Checker + Retention Critic

Reviewer: Critic, 16 Dec 2026. Files read: factpack.md, data/sources_log.csv, analysis_output.txt, script.md, narration.txt, storyboard.json, publish.md, brand/brand.md, policy-rulebook.md Part A, channels.json (ch1 format).

## UPLOAD BLOCKERS (this review does not clear these)
1. **Sheet link must be live before upload.** The description still has `[link to the published sheet: owner to add before upload]`, and the narration says twice that the full sheet is in the description. Publish the unit-economics sheet and code, then paste the live link. Until then, do not upload.
2. Narration is not yet generated on the owner's Sarvam account (Part A line 25). Every duration and timestamp here is an estimate at 140 words a minute. Replace them with the real clip lengths, then re-time the chapter list in publish.md.
3. A person listens for pronunciation (IRCTC, SEBI, BHIM, non-AC, the number words).

Note: the old blocker "fonts not wired" looks resolved. `node render.js storyboard.json --check` (run 16 Dec 2026 after the fixes) reports Martel and Hind for every scene and says "no text is clipped, off-frame or overlapping at the sampled frames; no system fonts". The ledger-sheet and citation-card scene types (brand.md section 10, item 2) are still not built. They are not a blocker.

## Verdict
**Before fixes: FIX** (11 fixes, listed below with the most important first). **After fixes: PASS** on facts, retention and Part A. Upload is still held by the blockers above.

## Fix list (all applied)
1. **Hook ran long and overstated its source.** The opening (hook + number + disclaimer) took 56.6 s, so money flow started at 0:56 and unit economics at 3:00, against a format of 0:40 and 2:30. The hook also said the answer "is on page 111" (`जवाब ... पन्ना एक सौ ग्यारह पर है`). That is not true: the per-ticket figure is our own division of p.111 and pp.24-25. *Applied:* the hook is now the question plus a 2016 question (14.1 s). The first number (₹1,295.31 crore, AR p.111) is on screen from 0:14 and spoken by about 0:20. The number scene now says that the per-ticket division is our own calculation, and the not-investment-advice line is one sentence (4.7 s). Money flow now starts at **0:40** and unit economics at **2:37**. The 2016 promise moved from the second scene into the hook.
2. **Who withdrew the charge: the prospectus gives two answers.** Spot-check: prospectus p.134 says "Ministry of Finance, Government of India on November 22, 2016 removed the charges", while p.23 and p.120 say the Ministry of Railways. The fact pack records only the date conflict. *Applied:* the narration now says "सरकार" (the government), which both readings support, in the hook and decision scenes and in the description. The decision screen cites pp.23, 120 and 134. No new fact is added. **Researcher:** add this conflict to the fact pack's unverified list.
3. **Title 1 overstated the source.** "a Fee It Doesn't Set" conflicts with claim 17 (p.134): on 5 Aug 2019 the Ministry authorised IRCTC to decide its own service charges. *Applied:* the title is now "How IRCTC Earns From a Fee the Ministry Mostly Sets: One E-Ticket" (65 characters). "Mostly" matches the prospectus wording "primarily" (p.23). The rationale in publish.md is updated.
4. **A spoken number was missing from the screen.** In the `segments` scene the narration gives the ticketing segment result (≈₹1,268 crore), but the chart showed revenue only. *Applied:* the sub now reads "इंटरनेट टिकटिंग का सेगमेंट नतीजा ₹1,267.92 करोड़" (NSE filing 26 May 2026, segment information).
5. **The `drop` scene never named its document.** The data labels and sub said "पृ. 126-127" and the source line said "पृ. 134, 23", but none of them said which document. *Applied:* "प्रॉस्पेक्टस 2019, पृ. 126-127" is now in both the sub and the source line.
6. **Overstatements about the Ministry.** The number scene said the Ministry "stopped this income" (`यह कमाई रोकी`). That line is gone, because the Ministry withdrew the charge and also paid a reimbursement. The flow scene said "दाम पर मुहर मंत्रालय की है" (the Ministry's stamp is on the price), which dropped the source's "primarily". It now reads "फ़ीस पर मुख्य फ़ैसला मंत्रालय का". In the margins scene, the claim that the Ministry sets the fee is now credited to the prospectus.
7. **"Segment" was never explained.** It is used more than 15 times. *Applied:* the `sheet` scene now explains it at first use: "रिपोर्ट हर कारोबार की कमाई और मुनाफ़ा अलग-अलग दिखाती है; इन हिस्सों को सेगमेंट कहते हैं। [1, 2]"
8. **Attention dip in the `check` scene** (41.6 s of arithmetic checking). *Applied:* trimmed to 33.9 s with the same check and the same claims. This is also what keeps unit economics near 2:30.
9. **Wrong page attributed to PIB.** The `restore` step put "UPI ₹10 / ₹20" next to the PIB citation. The spot-check found that the PIB release does not mention BHIM/UPI. *Applied:* the step now reads "non-AC ₹15, AC ₹30 + GST (पृ. 134; PIB 22 नवं. 2019); UPI ₹10 / ₹20 (पृ. 134)".
10. **A rate had no page.** In `unknowns`, "₹15 / ₹30 की दरें" carried no page. *Applied:* "(प्रॉस्पेक्टस पृ. 134)" added.
11. **Description wording.** "4,529.83 लाख टिकट बेचे" (sold) became "ऑनलाइन बुक हुए", which matches the source ("booked"). The 2016 sentence now says "सरकार", reads "the next year" instead of implying a cause, and carries its pages. Chapters re-timed. The `scale` scene's "उस साल" became an explicit "दो हज़ार तेईस-चौबीस में" because the disclaimer now sits between it and its year.

## Change log by file
- **script.md:** the scene text above is changed. Every scene header (start, seconds, word count), every section time and the length line were re-computed at 140 wpm, giving 1,310 words and about 9:21 (was 1,343 words and 9:35). The `hook`, `number`, `decision` and `drop` screen lines are updated. Claim tags are kept on every factual sentence. New sentences carry their tags: hook [14, 15]; number [1, 4 | हमारा हिसाब]; segment definition [1, 2].
- **narration.txt:** regenerated from script.md with tags removed. It matches the storyboard scene narration exactly (checked by diff).
- **storyboard.json:** the narration and duration of every scene are synced. Screen fields changed: hook sub; number sub; segments sub; decision kicker and sub; drop sub and source; restore step 3; unknowns step 3; a note added to meta `_notes`. Total 561.4 s. Render check passed.
- **publish.md:** title 1 and its rationale; the description (टिकट बुक हुए, सरकार, pages, chapters 00:40 / 02:37 / 04:47 / 05:41 / 07:08 / 08:02 / 08:36, a re-timing note); header word count and length; the hook and timing notes; the Part A line 9 timestamp (0:35); the sheet link is now marked as an upload blocker; a note on fonts.
- Originals were backed up to `/tmp/*.orig.*` for this session only.

## Pass 1: facts
**Arithmetic:** every derived figure was recomputed and all of them hold:
- 1,295.31 cr ÷ 4,529.83 lakh = ₹28.60; 1,067.59 ÷ 4,529.83 = ₹23.57; the difference is ₹5.03; the margin is 82.4%.
- 12.38 × 366 = 4,531.08; 8,025.06 ÷ 4,529.83 = 1.77.
- FY23→FY24 change: +97.28 and +46.66.
- FY26 lakh-to-crore conversions and the margins: 82.6, 10.4, 14.3, 13.7.
- FY26 shares: 29.3% (of gross segment revenue, 5,23,185.13 lakh) and 74.5%. The four segment results add up to 1,70,098.27.
- FY17-19 conversion from million to crore: 469.31, 207.13, 234.59. Per booking: 22.45, 8.39, 8.26. ₹80 and ₹88 crore. 28.60 ÷ 30 = 95%.

**Spot-checks against the original documents (WebFetch, 16 Dec 2026):** 9 claims checked.
| Claim | Source | Result |
|---|---|---|
| 1, 2, 3 | AR24 p.111: Internet Ticketing 1,295.31 / 1,198.03; profit 1,067.59 / 1,020.93 | Match |
| 4, 7 | AR24 p.24: 4,529.83 lakh tickets; 8,025.06 lakh passengers | Match |
| 5, 6 | AR24 p.49 "Highest ever average per day 12.38 lakh"; p.2 82.68% | Match. p.2 calls it the share "in reserved ticket booking"; the online sense comes from context |
| 23 | AR24 p.106 (Regulatory Risk), quoted sentence | Exact match |
| 11, 12, 13 | NSE iXBRL 26 May 2026: all four segments, total 1,70,098.27, PBT 1,87,508.02, PAT 1,39,336.68, revenue 5,21,486.31 (lakh) | Match. Segment result is "before tax and interest" |
| 14, 16, 21 | PRO19 p.23: ₹20 / ₹40; ₹800 m and ₹880 m for FY18 and FY19; the "primarily determined by the Ministry of Railways" quote | Match |
| 15, 17, 18 | PRO19 p.120 (MoR, w.e.f. 23 Nov 2016); p.134 (22 Nov 2016, **Ministry of Finance**; DEA 19 Jul 2019; MoR 5 Aug 2019; ₹15/30, UPI ₹10/20 from 1 Sep 2019) | Match, apart from the ministry conflict (fix 2) |
| 18 | PIB 22 Nov 2019: ₹15 / ₹30 + GST w.e.f. 01.09.2019 | Match; no UPI rates there (fix 9) |
| 19, 20 | PRO19 p.127: 4,693.07 (30.16%), 2,071.28 (13.63%), 2,345.86 (12.35%); p.120: ~209 / ~247 / ~284 m | Match |
| 22 | irctc.com: 13.88 lakh a day, 86.38%, 8,911 lakh passengers | Match |

One finding to note, with no change to the script: p.120 describes the ~209 / 247 / 284 m figures as "Rail tickets booked", so they are probably tickets rather than passengers. The script's caveat ("साफ़ नहीं") is still cautious and correct, because the figures are rounded industry (CRISIL) numbers. The researcher may want to tighten this in the fact pack.

**Untagged facts:** none left. The lines without tags are questions, connecting lines, the disclaimer and the AI-voice note. **Nothing from the "could not verify" list is used** (no 14.53 lakh a day, no 89%, no 2021 order, no FY25 segment figures, no earnings call).

**Channel checks:**
- **Page reference on screen for every number:** yes, scene by scene after fixes 4, 5 and 10. The exceptions are the NSE iXBRL filing and irctc.com, which have no printed pages. They are cited as "NSE फ़ाइलिंग 26 मई 2026, सेगमेंट जानकारी" and "IRCTC वेबसाइट, इंटरनेट टिकटिंग पेज", which is the most precise locator available.
- **Per-ticket figures labelled as our own calculation:** yes. This covers `divide`, `sheet`, `fees`, `recap`, `perbooking` (also marked "अनुमानित"), `check`, `margins`, `risk`, `unknowns` and the description.
- **Share price, valuation or investing:** none in the script, screens, tags or titles. The not-investment-advice line is spoken at 0:35 and 9:03, shown on screen in `disclaimer` and `close`, and in the description.
- **Defamation:** nothing alleges wrongdoing. Every statement about the Ministry or the company is a filing's own wording, attributed to it. There is no adjective beyond what the source supports.

## Pass 2: retention
- **First dull moment (fixed):** the old opening went from the number into a 12 s standalone disclaimer at 0:44, before any payoff. That is a classic exit point. It is now one 4.7 s sentence, and the hook carries a second open question (2016) that the viewer waits for.
- **`check` (1:01, 33.9 s):** this was the weakest stretch, a check of the company's own arithmetic. It is trimmed. It still sits before the money diagram; if the real clips run long, cut the passenger sentence next.
- **`flow` (62.1 s):** the longest scene, but it has four step reveals and a turn ("और यह शुल्क तय कौन करता है?"), so it is not a static minute.
- **No stretch over 90 s without a new visual or turn.** The longest scene is 62.1 s, and every scene changes the visual.
- **`yoy` (4:23):** a small detour from the per-ticket story. It is kept because it is short and honest about the missing FY23 ticket count.
- **Jargon:** prospectus (explained), margin (explained), segment (now explained, fix 7), GST/UPI (common), "सेगमेंट नतीजा" (clear from context alongside the margin line).
- **Hook promise paid off:** "how much did IRCTC itself earn on one ticket" is answered at 2:37 to 3:44 (₹28.60 revenue, ₹23.57 segment profit, with the caveat that segment revenue is not the same as the fee). "What happened in 2016" is answered at 5:41 to 7:08. Both are tied together in `recap`.
- **Format timings after fixes:** 0:00 / 0:40 / 2:37 / 5:41 / 8:02, against the format's 0:00 / 0:40 / 2:30 / 6:00 / 8:00.

## Pass 3: policy (Part A, line by line)
| # | Result | Note |
|---|---|---|
| 1 | PASS | The argument is the fee decision and its effect on IRCTC's own lines; swapping the name breaks it. |
| 2 | PASS | Our own division, reconciliation, margins and unknowns carry the video; the filings are quoted for single figures. |
| 3 | PASS | No footage, clips or songs. |
| 4 | PASS | Own renderer; OFL fonts (Martel and Hind confirmed by the render check); no images. |
| 5 | N/A | No music. |
| 6 | PASS | Altered content: No. Type, charts and diagrams only. |
| 7 | PASS | AI narration is stated in the description and spoken at the close. |
| 8 | PASS | No real person's face or voice; no one is named. |
| 9 | PASS | Framed as "हमारा हिसाब", not advice; not-investment-advice is said twice. |
| 10 | PASS after fix 3 | Title 1 no longer overstates; no logos; the thumbnail stamp is a real page (AR p.111). |
| 11 | PASS (to record) | `audience_made_for_kids: false`. |
| 12 | PASS | Neutral, no shock framing. |
| 13 | N/A | No health content. |
| 14 | PASS | No price, valuation, return, dividend or buy/sell/hold; no price data of any period. |
| 15 | N/A | No election content. |
| 16 | PASS | No map. |
| 17 | PASS | Every claim traces to factpack.md and sources_log.csv with a URL and page. |
| 18 | PASS | No sponsorship. |
| 19 | N/A | Not applicable. |
| 20-25 | C, noted | Channel and account level. Line 25 (Sarvam account) is open, see blocker 2. |

## Unresolved
- The upload blockers listed at the top.
- The fact pack should record the Ministry of Finance vs Ministry of Railways conflict (PRO19 p.134 vs pp.23 and 120). It could also note that p.120 calls the ~209 / 247 / 284 m figures "Rail tickets booked".
- Style choice for the owner: the thumbnail says "IRCTC कमाता" (masculine), while the narration uses "IRCTC ... लेती थी" (feminine, treating it as कंपनी). Both read naturally; pick one.
