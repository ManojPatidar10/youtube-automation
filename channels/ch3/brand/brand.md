# ch3 brand: "the answer sheet"

Channel: CBSE Class 10 exam strategy from official papers and marking schemes (slot 3). Language: Hinglish (Hindi narration, English subject terms). Author: Brand Designer, 16 December 2026.

## Files

| File | What it is | Checked |
|---|---|---|
| `profile.png` | 800 x 800, "SM" monogram on ruled paper, red tick and circled "+1" | Pixel size confirmed. Viewed in a circle crop at 98 x 98: "SM", the tick and "+1" stay readable |
| `banner.png` | 2560 x 1440, all text inside the centred 1546 x 423 safe area (x 507 to 2053, y 508 to 931) | Pixel size confirmed. Safe area cropped and viewed: nothing cut, Devanagari shapes correctly |
| `thumb-a.jpg` | 1280 x 720 for first topic 1 (Maths question types). Layout: checklist card | Viewed full size and at 320 x 180 |
| `thumb-b.jpg` | 1280 x 720 for first topic 2 (Science case-study marks). Layout: answer strip with margin marks, ink background | Viewed full size and at 320 x 180 |
| `theme.json` | Colour keys for the renderer's `meta.theme`, plus font and scene notes | Valid JSON |
| `fonts/` | Anek (copied from the renderer) and Kalam woff2 files with their OFL licences | |
| `src/` | HTML sources and `shot.js` (Playwright, renders at exact pixel size). Re-render: `node src/shot.js src/thumb-a.html thumb-a.jpg 1280 720` from this folder | |

## Specs used

`02-engineering/publishing.md` does not hold channel name, handle, description, profile or banner specs (it covers uploads only), so I took them from YouTube Help and one third-party page:

| Item | Spec | Source |
|---|---|---|
| Profile picture | Renders at 98 x 98; JPG, GIF, BMP or PNG; up to 15 MB. 800 x 800 is the brief's working size, not on the page | [Manage your channel branding](https://support.google.com/youtube/answer/10456525?hl=en) |
| Banner | At least 2048 x 1152, 16:9, 6 MB or smaller; 2560 x 1440 recommended; safe area 1235 x 338 at minimum size (1546 x 423 at 2560 x 1440 is the same area scaled, per the brief) | [Manage your channel branding](https://support.google.com/youtube/answer/10456525?hl=en) |
| Handle | 3 to 30 characters; letters or numbers, plus `_` `-` `.` `·` not at start or end; not case-sensitive | [YouTube handles](https://support.google.com/youtube/answer/11585688?hl=en) |
| Channel name | No length limit on the official page; can be changed twice in 14 days | [Manage your channel's profile](https://support.google.com/youtube/answer/2657964) |
| Channel description | 1,000 characters. Third-party figure, not verified on an official page | [Influencer Marketing Hub](https://influencermarketinghub.com/youtube-character-limits/) |

## Name options (ranked)

No option uses "CBSE", a board emblem or words such as "official" or "board" in the name. "CBSE" appears only in video titles and descriptions, as a plain description of which papers we study.

| Rank | Name | Devanagari | Why | Clash search |
|---|---|---|---|---|
| 1 | **Step Marks** | स्टेप मार्क्स | Names the channel's one promise: where each step's mark is won or lost. Students already say "step marks", so it is searchable and self-explaining in Hinglish. Short enough for the profile monogram "SM". | Searched `"Step Marks" YouTube channel` and `"stepmarks" OR "step marks" class 10 board exam channel`. No channel of that name found. The phrase is common in articles on step-wise marking (for example [Careers360](https://school.careers360.com/boards/cbse/cbse-step-wise-marking-scheme-2026), [PW on UP Board step marking](https://www.pw.live/state-boards/upmsp/exams/up-board-2026-introduces-step-marking-for-class-10-12)), which helps search but means the name is descriptive and harder to own. Availability of the handle not checked. |
| 2 | **Poore Number** | पूरे नंबर | "Full marks" in everyday Hindi; warm and aspirational without pressure. | Searched `"Poore Number" YouTube channel` and `"पूरे नंबर" यूट्यूब चैनल बोर्ड परीक्षा`. No channel of that name found; results were unrelated channels and news tips articles. Risk: reads as a promise of full marks, which brushes against tone rule 2 below. |
| 3 | **Tick Mark** | टिक मार्क | The examiner's tick; short and visual. | Searched `"Tick Mark" YouTube channel education Class 10` and `"TickMark" OR "Tick Mark" YouTube channel`. No education channel of that name found; results were trading "TICK" indicator pages. Less specific to marking schemes than option 1. |

Search results are what the web search returned on 16 December 2026; YouTube's own search and handle availability were not checked.

## Handle candidates (availability not checked)

1. `@StepMarks`
2. `@StepMarksHindi`
3. `@StepMarks10`
4. `@StepMarksClass10`
5. `@StepMarks.Hinglish`

## Tagline

हर step के marks, official marking scheme से। (Har step ke marks, official marking scheme se.)
English: Every step's marks, from the official marking scheme.

## Channel description

Two versions, each under 1,000 characters (counted in Unicode code points with Python, blank lines included: Hinglish 792, English 807). Both state the AI voice and independence from any exam board.

**Hinglish**

> Step Marks पर हर video एक question type लेता है: पिछले official question papers और marking schemes से गिनकर देखते हैं कि वो कितनी बार आया, marks किस step पर मिलते हैं, और full-marks answer कैसे लिखें। Worked solutions हमारी अपनी हैं और marking scheme से मिलाकर check की जाती हैं।
>
> Class 10 के students, parents और teachers के लिए। Hindi में समझाते हैं, subject terms English में।
>
> ज़रूरी बातें:
> • यह एक independent channel है। हम CBSE या किसी भी exam board से जुड़े नहीं हैं, न ही उनकी तरफ़ से बोलते हैं।
> • Narration एक AI voice है (text-to-speech)। Script, solutions और fact-check हमारी team करती है।
> • हर video के description में official paper का link और हमारा dataset link होता है।
> • कोई "leaked" या "guaranteed" paper नहीं। सिर्फ़ official papers से।
>
> Board season में रोज़ एक नया video।

**English**

> Each Step Marks video takes one question type from Class 10 board papers. We count how often it appeared in past official question papers and marking schemes, show where the marking scheme awards each step's marks, and write the full-marks answer. Worked solutions are our own, checked against the official marking scheme.
>
> For Class 10 students, parents and teachers. Explained in Hindi, with subject terms in English.
>
> Good to know:
> • This is an independent channel. We are not affiliated with CBSE or any exam board and do not speak for them.
> • The narration is an AI voice (text-to-speech). Scripts, solutions and fact-checks are done by our team.
> • Every video links the official paper and our dataset.
> • No "leaked" or "guaranteed" papers. Official papers only.
>
> A new video every day in board season.

The last line must change when cadence drops to three or four a week after phase 1 of the 2027 exam (channels.json).

## Five tone rules

1. **Friendly teacher, never a threat.** No "fail", "zero marks", "danger", "last chance", countdown clocks or red-alert framing. Mistakes are shown as "yahan marks kat-te hain, aise bachao", always with the fix beside them.
2. **No promises.** Never "guaranteed", "100/100 pakka", "leaked", "predicted paper" or "important questions confirmed" (rulebook line 10).
3. **Show the source.** Every claim about marks points to a named paper and year on screen; say "not verified" when it is not.
4. **Hinglish as students speak it.** Hindi sentences, English subject terms (theorem, balanced equation, case study). Write Hindi words in Devanagari on screen, English terms in Latin script.
5. **Independent, and say so.** Never imply we are the board, an examiner or a teacher persona. The narrator is "hum" (the team), not "main teacher hoon".

## Palette

| Role | Hex | Use | Contrast |
|---|---|---|---|
| Paper | `#FFFFFF` | Main background | |
| Rule | `#D3E1F0` | Ruled lines, hairlines (`paper-2`) | |
| Blue-black ink | `#1B2440` | Text, dark scenes (`ink`) | 15.3:1 on paper |
| Ink 2 / Ink 3 | `#26335A` / `#3B4B7E` | Raised surfaces and lines on ink | |
| Red marking pen | `#E0394F` (`accent`), `#D7263D` (images), `#C8102E` (`accent-2`, red text on paper) | Ticks, step marks, margin line, emphasis | 5.0:1 (`#D7263D`) and 6.6:1 (`#B8152E`) on paper; 3.5:1 on ink, so large shapes only there |
| Ball-pen blue | `#24408F` | Handwritten working in Kalam | |
| Correct | `#17734B` (`ok`) | A correct final answer box; never a second accent | |
| Muted | `#5A6685` on paper, `#AEB8D6` on ink | Small print, sources | 5.7:1, 7.7:1 |

Red is the only loud colour. No orange, yellow or navy-with-orange (renderer sample look).

## Fonts (all SIL Open Font License 1.1)

| Role | Font | Source |
|---|---|---|
| Headings, body, captions, Devanagari | Anek (variable; Latin and Devanagari) | Already in `02-engineering/video/fonts/`; copied to `fonts/` |
| Handwriting accent | Kalam 400 and 700 (Latin and Devanagari, Indian Type Foundry) | npm `@fontsource/kalam` 5.3.1; files and licence in `fonts/` |

Kalam is for step labels, margin marks and one short note per scene. Never for body text, captions or anything a student must read quickly.

## Motif

The answer sheet: white ruled paper, a red double margin line, blue-black type, working written in ball-pen blue, and red examiner marks in the margin (ticks, circled step marks). The profile picture and banner both use it; every video should open on it.

## Thumbnail system

One look, four layouts, chosen by what the episode actually contains. Rotate them so no two consecutive uploads share a layout.

| Layout | When | Example |
|---|---|---|
| A. Checklist card | Episodes comparing question types or chapters | `thumb-a.jpg` |
| B. Margin-marks strip (ink background) | Episodes on how one question's marks are split | `thumb-b.jpg` |
| C. Wrong vs right | "Where marks are lost": two small answer slips, red cross on one, tick on the other | Not drawn yet |
| D. One real number | A single count from the team's tagged dataset, circled in red, with its paper range in small print. Only verified figures | Not drawn yet |

Rules: headline of six words or fewer, Hindi in Devanagari, subject terms in English; one red element; no board emblem, logo or seal, nothing styled like an official circular; no faces; no fear words (tone rule 1). Marks shown as "?" until the episode's own checked data fills them; the two sample thumbnails deliberately show no figures because the dataset is not built yet.

## Renderer scene layouts

Current types (see `02-engineering/video/video.md`): title, phone, flow, chart, map, kinetic, image.

| Use | Why |
|---|---|
| `chart` (bg paper) | The question-type frequency chart, kept under a minute |
| `title` (bg paper, `motif: null`) | Opening question and section breaks |
| `flow` (bg paper) | The order of steps in a worked answer, one node per step with a badge for the step mark |

| Avoid | Why |
|---|---|
| `phone` | Built for UPI screens; nothing in this niche happens on a phone |
| `map` | No land outlines, and a map of India must match Survey of India borders (rulebook line 16). Map-work episodes need their own approved base map or should be skipped |
| `image` | No stock images; we have no own photographs |
| `kinetic` | Word-by-word slogans read as a template; at most one short use per video |
| `bg: "accent"` | Hard-coded marigold colours in `studio.css` |

Scene requests for the Video Engineer (the template-risk warning says colour alone is not enough):
1. **Answer-sheet scene**: ruled paper, red margin, working revealed line by line in Kalam blue, step marks appearing in the margin. This is the core of every episode (the 2:00 to 6:30 worked solutions).
2. **Wrong vs right scene**: two answer slips side by side, the marking scheme's comment between them.
3. **Paper reference card**: paper name, year, question number, link text, so every on-screen claim shows its source.
4. Load Kalam as a second font family in `studio.css`.

## Could not do

- Handle availability and YouTube's own search were not checked (no signed-in browser; brief says nothing is uploaded yet).
- The 1,000-character description limit is from a third-party page, not an official one.
- Layouts C and D of the thumbnail system are described, not drawn.
- The renderer cannot yet use Kalam or a ruled-paper background; `theme.json` changes colours only.
