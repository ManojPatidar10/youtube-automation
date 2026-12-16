# Video engineering report

Date: 13 December 2026, upgraded 16 December 2026 (see "Channel upgrade" below, which overrides anything older in this file). Author: Video Engineer.

## Headline

A finished 1920x1080, 30 fps explainer renders here with no outside services. A 29.6 second sample took 70 seconds to render on this 2-core machine, about 2.4 minutes of rendering per minute of video. The renderer is reusable: one storyboard JSON in, MP4 plus `.srt` out. The pictures are good enough to publish for diagram-led topics. The sample is silent, and sound is now the biggest gap.

## What was built

Everything is under `/home/claude/studio/02-engineering/video/`.

| Path | What it is |
|---|---|
| `render.js` | Storyboard JSON to MP4 and `.srt`. Also makes stills and runs a layout check. |
| `thumbnail.js` | 1280x720 thumbnail from the storyboard's `thumbnail` block. |
| `lib/common.js` | Timing, captions, local page server, Chromium launch. |
| `player/` | The page that draws the video: `core.js`, `studio.css`, `icons.js`, one file per scene type in `scenes/`, and `thumb.js`. |
| `fonts/` | Anek Latin, Anek Devanagari and JetBrains Mono (all SIL Open Font License, licences included). Installed from npm, no downloads. |
| `examples/upi/storyboard.json` | The sample storyboard. |
| `examples/selftest/storyboard.json` | Hindi test: Devanagari text, line chart, burnt-in captions, per-scene audio (test tones). |
| `sample/upi-payment.mp4` | The sample video. |
| `sample/upi-payment.srt` | Its captions (8 cues). |
| `sample/upi-payment-thumb.jpg` | The sample thumbnail, with a 320x180 preview beside it. |
| `sample/frames/` | Contact sheets and full-size frames pulled from the MP4. |
| `sample/upi-payment.render.json` | ffprobe results and timings from the final render. |
| `sample/.build/` | Cached scene files. Safe to delete; the next render rebuilds them. |

No stock footage, stock icons, music or logos are used. All icons and the phone are drawn in code. The QR code on the phone is seeded noise and does not decode.

## How to run it

```bash
cd /home/claude/studio/02-engineering/video
npm install                 # once; already done in this workspace

node render.js examples/upi/storyboard.json --check          # 1. text clipped, off-frame or overlapping?
node render.js examples/upi/storyboard.json --stills auto    # 2. three PNG stills per scene, to look at
node render.js examples/upi/storyboard.json -o sample/upi-payment.mp4   # 3. full render
node thumbnail.js examples/upi/storyboard.json -o sample/upi-payment-thumb.jpg
```

| Option | Effect |
|---|---|
| `-o file.mp4` | Output path. Default: `out/<slug>.mp4` beside the storyboard. The `.srt` gets the same name. |
| `--stills auto` or `--stills 2.5,7,12` | Write PNG stills (at those seconds) instead of rendering. |
| `--check` | Layout check only. Exit code 2 if anything is found. |
| `--force` | Ignore cached scene files. |
| `--workers N` | Parallel Chromium pages. Default: 2. |
| `--crf N` | x264 quality. Default 18. |

Needs: Node, ffmpeg and ffprobe on the PATH, and the Playwright Chromium build. On another machine run `npx playwright install chromium` once.

### How it works

1. The page builds every scene. `Studio.seek(frame)` poses any frame; nothing runs on the clock, so frames can be captured in any order. I checked this: 200 out of 200 captured frames matched the frame asked for.
2. Each scene is captured as JPEG screenshots piped straight into its own ffmpeg, giving one H.264 file per scene. Transitions are drawn by the page, so they sit inside those files.
3. Scene files are joined by stream copy, then the audio track is added with the video copied again. Nothing is encoded twice.
4. Scene files are cached by content hash. Change one scene and only that scene and the next one render again.

## Storyboard JSON format

```json
{
  "meta": { "slug": "upi-payment", "series": "How it works", "lang": "en", "fps": 30,
            "transition": { "type": "wipe", "duration": 0.5 } },
  "audio": { "narration": "voice.wav", "music": "bed.mp3", "musicVolume": 0.12 },
  "thumbnail": { "kicker": "How it works", "lines": ["How UPI", "moves your", "*money*"],
                 "art": { "type": "route", "icons": ["phone", "bank"] } },
  "scenes": [
    { "id": "hook", "type": "title", "bg": "ink", "duration": 3.2,
      "title": "How a UPI payment moves in *seconds*", "narration": "..." }
  ]
}
```

Text in `*stars*` is the emphasised part. Paths are relative to the storyboard file.

### Top level

| Field | Meaning |
|---|---|
| `meta.slug` | Output file name. |
| `meta.series` | Small label, top left of every frame. Leave out to hide it. |
| `meta.lang` | `en`, `hi`, and so on. Non-English switches on looser line spacing and turns off letter tracking. |
| `meta.fps` | Default 30. |
| `meta.transition` | Default transition into each scene. |
| `meta.theme` | Colour overrides, for example `{ "accent": "#2EC4B6", "ink": "#101820" }`. Keys: `ink`, `ink-2`, `ink-3`, `paper`, `paper-2`, `accent`, `accent-2`, `ok`. |
| `meta.burnCaptions` | `true` draws captions into the picture. Scene content shrinks to 88% to leave them a band. |
| `meta.counter` | `true` shows "03 / 06" top right. Off by default because it reads as slides. |
| `meta.pad` | Seconds of air after a narration clip when the scene takes its length from audio. Default 0.5. |
| `audio.narration` | One narration file for the whole video, starting at 0. |
| `audio.music`, `audio.musicVolume` | Looped bed under the voice. Default volume 0.12. |
| `captions` | Optional `[{ "start": 1.2, "end": 3.4, "text": "..." }]` in absolute seconds. Overrides everything below. |
| `thumbnail` | `kicker`, `lines` (up to three), `art` (`route` with two icons, or `icon` with one). Takes its language and theme from `meta`. |

With no audio at all, the MP4 gets a silent stereo AAC track.

### Every scene

| Field | Meaning |
|---|---|
| `type` | `title`, `phone`, `flow`, `chart`, `map`, `kinetic`, `image`, plus the 16 channel types in "Channel upgrade". |
| `id` | Name used in logs and file names. |
| `bg` | `ink` (dark), `paper` (light) or `accent`. |
| `duration` | Seconds. With `audio`, the clip sets the length and `duration` only acts as a minimum (see "Channel upgrade"). |
| `audio`, `audioDelay` | Narration clip for this scene, and the pause before it starts (default 0.2 s). |
| `narration` | The spoken text. Used for the `.srt`: split into cues and timed across the scene, or across its audio clip. |
| `captions` | Optional exact cues for this scene, in seconds from the scene start. |
| `transition` | `wipe`, `push`, `pushup`, `zoom`, `fade` or `cut`, with a `duration`. |

### Scene types

| Type | Fields |
|---|---|
| `title` | `kicker`, `title`, `sub`, `motif`: `{ "type": "route", "icons": [a, b, c] }`, `{ "type": "rings" }` or `null`. |
| `phone` | `heading`, `steps`: each has `screen` (`scan`, `amount`, `pin`, `done`), `label`, and per screen `value`, `payee`, `digits`, `header`, `hint`, `title`. |
| `flow` | `heading`, `nodes` (`id`, `label`, `sub`, `icon`, `x`, `y` as fractions of the frame, `big`), `edges`, `steps`: each has `text`, `paths` (lists of node ids; paths in one step move together), optional `badge` (`node`, `text`, `tone`: `debit`, `credit`, `ok`) and `check` (node ids). |
| `chart` | `chart` (`bar` or `line`), `heading`, `sub`, `data` (`label`, `value`), `decimals`, `highlight`, `note`, `source`, `countUp`. |
| `map` | `heading`, `sub`, `bounds` (`lon`, `lat` ranges), `grid`, `pins` (`id`, `lat`, `lon`, optional `label` and `at`), `arcs`, optional `outline` (GeoJSON file). |
| `kinetic` | `words` (one per beat), `tagline`, `foot`. |
| `image` | `src`, `heading`, `sub`, `credit`, `zoom`, `focus`. Full-bleed picture with a slow push-in. `zoom` is `[from, to]` or one number, read as the end zoom starting from 1 (`1.03` = 1 to 1.03). A missing `src` is warned at load and drawn as a textured placeholder with "image missing: path" in the credit line. |

Icons available: `phone`, `bank`, `hub`, `shop`, `lock`, `check`, `arrow`, `rupee`, `user`, `server`, `doc`, `globe`, `bolt`, `clock`, `pin`.

Chart value labels show only the real figure. They appear when the bar lands and do not count up, so a paused frame never shows a number that is not in the data. `countUp: true` turns counting on.

## Render time

Measured on this machine: 2 CPU cores, 7 GB RAM, no GPU.

| Run | Video length | Render time | Per minute of video |
|---|---|---|---|
| Sample, 2 workers (default) | 29.6 s | 69.6 s | 141 s |
| Sample, 1 worker | 29.6 s | 88.9 s | 180 s |
| Hindi self-test, 2 workers | 15.5 s | about 33 s | 127 s |
| Sample, nothing changed (all scenes cached) | 29.6 s | 3.1 s | not applicable |
| Self-test after editing one scene of four | 15.5 s | 19.2 s in total | not applicable |

So expect about 2.1 to 2.4 minutes of rendering per minute of video here with two workers. A 10-minute video would take roughly 21 to 24 minutes; that figure is extrapolated, not run. Capture in Chromium is the slow part (about 16 frames a second on a simple page), so more cores should help; I could not test that here.

## The sample video

`sample/upi-payment.mp4`: 29.6 s, six scenes, six layouts.

| Time | Scene | Type |
|---|---|---|
| 0.0 | Title, with a coin running phone to switch to bank | `title` |
| 3.2 | Phone walks through scan, amount, PIN | `phone` |
| 8.0 | Request travels between five nodes in four steps | `flow` |
| 16.8 | Yearly UPI transactions, five bars | `chart` |
| 22.0 | City pins and arcs on a latitude and longitude grid | `map` |
| 26.0 | Five words on the beat, then the closing line | `kinetic` |

### Checks done

| Check | Result |
|---|---|
| ffprobe | H.264 High, 1920x1080, yuv420p, BT.709, 30/1 fps, 888 frames, 29.600 s. AAC 48 kHz stereo, 29.600 s. |
| Full decode with `ffmpeg -v error` | No errors. |
| Audio level | Peak -91 dB: silent, as intended. |
| Layout check (`--check`, 12 frames per scene) | Nothing clipped, off-frame or overlapping. The check does catch faults: a deliberately crowded test storyboard was flagged for both overlap and off-frame text. |
| Frames looked at | 27 frames across the MP4 on three contact sheets, plus about 30 full-size stills during the build. |
| Frozen frames | 97% of consecutive frame pairs differ visibly. The longest still stretch is 0.2 s, at the very start. This counts the drifting background dots too, so it shows the picture never freezes, not that every moment has meaningful motion. |

Problems found by looking and then fixed: step captions crowding the bank labels; a pulse ring crossing the "NPCI" label; a debit badge sitting on a wire; a map label under a pin; two giant words colliding in the outro; an underline cutting through descenders; burnt-in captions covering chart labels; letter tracking breaking Hindi labels.

I could not play the video, only inspect frames. Smoothness in motion is judged from frame sequences and the frame-difference numbers above.

### Facts on screen and their sources

| On screen | Source | Status |
|---|---|---|
| UPI transactions per financial year, in crore: 4,596 (2021-22), 8,371 (2022-23), 13,113 (2023-24), 18,587 (2024-25), 24,162 (2025-26) | RBI Payment System Indicators, row "2.6 UPI", volume in lakh divided by 100 and rounded: [July 2022](https://rbi.org.in/Scripts/PSIUserView.aspx?Id=14), [July 2023](https://rbi.org.in/Scripts/PSIUserView.aspx?Id=26), [July 2024](https://rbi.org.in/Scripts/PSIUserView.aspx?Id=38), [July 2025](https://rbi.org.in/Scripts/PSIUserView.aspx?Id=50), [July 2026](https://rbi.org.in/SCRIPTS/PSIUserView.aspx?Id=62) | Verified today. RBI marks the data provisional. Months that appear on two pages agree. |
| "5.3× in four years" | My arithmetic on the row above: 24,161.69 / 4,595.61 = 5.26 | Derived |
| NPCI runs the UPI switch; transfers are bank to bank in real time | [RBI Payment Systems Report, June 2025](https://www.rbi.org.in/scripts/PublicationsView.aspx?id=23436): "Developed and managed by NPCI, UPI enables real-time interbank transfers through mobile devices." | Verified |
| Pay request goes to NPCI; NPCI sends a debit request to the remitter bank and a credit request to the beneficiary bank; both parties are notified | [Oracle Banking Payments, India UPI guide](https://docs.oracle.com/cd/G15796_01/RHTML/India_UPI/Responsive%20HTML5/UPI/UPI/UPI.htm) | Vendor documentation, not an NPCI page. NPCI's own pages need JavaScript or block automated reading, so against NPCI itself this is not verified. |
| "Your app sends a pay request to NPCI" | Same Oracle guide: the request goes from the app provider's UPI switch to the NPCI switch | Simplified. The app's provider sits in between. |
| City positions on the map | General knowledge, to about a tenth of a degree | Not verified against a source. Replace from a gazetteer before publishing. |
| 4-dot UPI PIN on the phone | None | Not verified. Illustrative. |
| ₹120 payment | None needed | Made-up example amount, not a statistic. |

"In seconds" comes from the working title. No time figure is shown on screen.

## Honest verdict on quality

What works: type is sharp, layouts differ scene to scene, one palette and one type family hold it together, something moves in every scene, and Hindi renders correctly in the same typeface. For "how a system works" topics this is publishable picture quality.

What a viewer would find weak:

| Weakness | Why it matters |
|---|---|
| Silence | No voice, music or sound effects. This alone makes it feel unfinished. Pacing was guessed, not set by a voice. |
| Too fast to read | Flow steps last about 1.8 s each. Without narration the viewer cannot keep up. Real scene lengths should come from the audio clips. |
| Thin visual vocabulary | Flat shapes and line icons only. No illustration, photos, texture or characters. Fine for 30 seconds; over 8 to 10 minutes the seven scene types will repeat and feel like a template. |
| Mechanical motion | Every move is an easing curve. No hand-tuned secondary motion, no camera travel across a large canvas, no shape morphing between scenes. Transitions are wipes and pushes. |
| Map without land | Pins and arcs on a grid, no coastline or borders. I bundled no boundary data: I could not confirm that any map package on the registry shows India's borders as an Indian channel would need. Border depiction is a sensitive point and I have not verified the legal position. The scene accepts a GeoJSON outline; I tested that only with a made-up island. |
| Caption timing | Cues are spread by character count, not aligned to words. They will drift against a real voice inside a scene. |
| Thumbnail | Clear at 320 pixels wide and on-brand, but plain: big type and icons, no striking image. |
| Template risk | The brief notes that template-based content cannot be monetised. If every channel uses these same seven layouts with a different palette, the videos will look templated. `meta.theme` changes colour only. |

Niches that lean on imagery (history, mythology, true crime, kids) are not served by this renderer as it stands; the `image` scene is a bare minimum.

## What would raise quality most

In order of effect:

1. **Narration and sound.** Sarvam voice per scene, scene lengths taken from the clips (already supported with `"audio"` per scene), a music bed (supported), and short sound effects on transitions and arrivals (not built). Music and effects must be original or properly licensed.
2. **Word-level caption timing.** Either timestamps from the speech service (whether Sarvam returns them is not verified) or a local forced aligner.
3. **Bespoke art per video.** An illustration or animated SVG scene, with drawings made for the topic. This is what separates a real explainer from animated slides.
4. **More scene types, and different ones per channel.** Timeline, side-by-side comparison, big number, quote, list, plus a camera that travels across one large diagram. Each channel should get its own layouts and fonts, not just colours.
5. **A correct India outline** for the map scene, from a source the owner trusts on borders.
6. **Vertical 1080x1920 output** for Shorts. Not built; layouts are fixed at 1920x1080.

## Not done

- No narration, music or sound effects. The sample has a silent track, as asked.
- NPCI's own description of the flow could not be read; the flow rests on RBI and vendor documentation.
- No land outlines on the map.
- Not tested on other machines or with more than two workers.
- Nothing was published, uploaded or sent.


---

# Channel upgrade (16 December 2026)

## What changed

| Area | Now |
|---|---|
| Channel | `meta.channel: "ch1"`..`"ch4"` loads that channel's `03-channels/chN/brand/theme.json` and every font in `brand/fonts/`. A storyboard inside `03-channels/chN/` gets its channel from the folder when `meta.channel` is missing (so the Script Writers' storyboards need no edit). `meta.theme` still overrides single colours. Code: `lib/channels.js`. |
| Fonts | `@font-face` rules are generated from the fontsource file names (family, weight, subset, unicode-range). Roles per channel: ch1 Martel headings and figures, Hind body and labels; ch2 Poppins for everything; ch3 Anek type, Kalam for handwriting (`.hand`); ch4 IBM Plex Sans, JetBrains Mono for labels and terminal output. Every stack ends in the renderer's Anek (Devanagari) and `StudioSym` (JetBrains Mono Greek and Latin-ext, plus a bundled DejaVu Sans for arrows, maths operators and ✓), so no glyph ever falls to a font of the rendering machine. All faces are loaded before the first frame is measured. |
| Theme | All ten colour keys plus `data_colours` (ch2) and `functional_colours.fail` (ch4) become CSS variables. New derived variables replace every colour that was hard-coded: chart bars (`--series-paper`, `--series-ink`), highlight (`--hi-paper`, `--hi-ink`), context series, rule and grid colour, stamp colour, pen colour, wipe band, progress bar, caption box (`--cap-bg`, `--cap-fg`, `--cap-font`, `--cap-radius`), phone, image shade, `bg: accent` surfaces. `scene_rules.default_bg` / `scene_bg_default` is used for scenes without `bg`; `scene_rules.transition` becomes the default transition; a `bg` the brand rules out (`accent`) is replaced with a warning. |
| Texture | Per channel instead of the drifting dots: ch1 ruled ledger with a double green margin rule; ch2 fine dot grid with tick rulers on two edges; ch3 ruled answer paper with a red double margin; ch4 millimetre grid with ruler ticks. `meta.texture` overrides (`dots`, `ledger`, `dotgrid`, `ruled`, `mmgrid`). |
| Narration | See "Narration and captions" below. |
| Check | `--check` now also asks Chromium which font drew every visible element (reports any font from the machine, i.e. a box or fallback risk for Devanagari, Greek or symbols) and, for channel storyboards, scans every visible element for colours of the old sample palette. |
| Text | `*stars*` next to punctuation no longer leave a gap ("*marks*)" prints "marks)"). `chart.highlight` can be the bar's label as well as its index. A long chart `note` wraps and the plot leaves room for it. |

## Narration and captions

| Case | Behaviour |
|---|---|
| Scene has `audio` | Scene length = `audioDelay` (default 0.2 s) + clip + `meta.pad` (0.5 s). `duration` or `minDuration` can only make it longer. |
| Clip has timings | `tts_sarvam.py` writes `P.wav`, `P.mp3`, `P.timings.json`; the renderer finds `P.timings.json` next to the clip (or `"timings": "path"`). Captions are then one or more cues per spoken sentence, at the sentence's own time (long sentences are split by length inside the sentence). A timings file whose length disagrees with the clip by more than 0.3 s is warned about. |
| One narration for the whole video | `audio.narration` + its timings (auto or `audio.timings`). Captions come from it. A scene with `"sentences": [first, last]` lasts from its first sentence to the next scene's first sentence (picture changes `meta.lead` = 0.25 s before the voice). Give every scene a range, or the start-time warning fires. |
| Beats tied to speech | Any `"at"` (or `"until"`) in a scene may be `"s2"` (start of sentence 2), `"s2e"` (its end) or `"s2+0.4"`; it is turned into scene seconds before rendering. Sentence numbers are those in the scene's own timings file, or the global file. |
| Narration file missing | Warning, render continues silent (storyboards are written before the voice exists). |

## Scene types added

All take `heading` (with `*stars*`), `source`, `bg`, and the overlays below. Times (`at`) are seconds from scene start or `"sN"` anchors.

### Overlays, on any scene

| Field | Meaning |
|---|---|
| `stamp` | Page-reference stamp: string or `{ text, sub, at, x, y, right, bottom, rotate, size }` (or a list). Rotated rubber-stamp box in the stamp colour that thumps in at `at`. ch1: "स्रोत: वार्षिक रिपोर्ट 2023-24, पृ. 111". |
| `marginNote` | Margin note: string or `{ text, at, x, y, w }` (or a list). Writes itself in the hand font with a bar on its left. In `ledger` it sits in the margin column. |
| `year` | Data-year tag top right ("डेटा 2024-25" / "Data 2024-25"); `yearLabel` changes the first word. Headings narrow to leave it room. |

### ch1, the ledger

| Type | Fields |
|---|---|
| `ledger` | `unit` (line above the figures), `rows`: `{ label, value, kind: "add"\|"less"\|"total"\|"note", page, at }`, `decimals`. Line-by-line sheet; labels write in, values land, rules draw; `less` gets a minus sign; `total` sits under a double rule in the highlight colour. Strings are printed as given ("?", "नहीं मिला"). The left 520 px are the margin column for `marginNote`. |
| `citation` | `doc`, `page`, `lines` (re-typeset excerpt, never a screenshot), `underline` (index or list), `firstLine`, `kicker`. A page card ("held to the light" on `bg: ink`); the underlined line is marked in green, the rest dims; a stamp "स्रोत: doc, page" is added unless `stamp` is given. |
| `compare` | `columns` (2 or 3), `rows`: `{ label, note, values, sub, hi (column index), highlight (row), decimals, at }`. Two-year or two-district table. Also ch2's "two-column card". |

### ch2, the survey sheet (all with `year`, `highlight`: list of labels, `decimals`)

| Type | Fields |
|---|---|
| `scatter` | `x`, `y`: `{ label, min, max, log, decimals }`; `points`: `{ label, x, y }`; `highlight` (labelled, ring plus dashed projections to both axes); `caption` (e.g. "ρ = −0.17 · हमारी गणना"); `trend: true` adds a least-squares line; `valueLabels: true` adds (x, y) to labels. Says "(log)" on an axis drawn on a log scale. |
| `groupedbar` | `series`: `[{ name }, { name }]`; `rows`: `{ label, values: [a, b] }`; `sort` (series index to sort by, descending); `max`. Horizontal grouped bars; works to about 36 rows (values printed for 14 rows or fewer, and always for highlighted rows). |
| `dumbbell` | `series`: `["लड़कियाँ", "लड़के"]`; `rows`: `{ label, a, b }`; `sort`: `"a"`, `"b"` or `"gap"`; `unit`; `axis`: `{ min, max }`. |
| `slope` | `columns`: `["कक्षा 9-10", "कक्षा 11-12"]`; `rows`: `{ label, a, b }`; `highlight` drawn and labelled at both ends (labels pushed apart), others in the context colour; `note`; `axis`. |
| `dotstrip` | `points`: `{ label, value }`; `axis`: `{ min, max, label }`; `unit`. All units on one axis, stacked where they would touch; highlighted points get the measured-point ring and a label. |
| `chart` (existing) | Now themed: bars in the series colour, highlight in vermilion; `year` supported. |

### ch3, the answer sheet (field names follow `ch3/ep001/storyboard.json`)

| Type | Fields |
|---|---|
| `answersheet` | `ref` (red box, top right), `given`, `to_prove` (printed question), `lines`: `{ text, at }` written in Kalam ball-pen blue on the scene's own ruling, `lines_dimmed` (working fades when the strip arrives), `margin_boxes` + `margin_boxes_label` (empty dashed circles in the margin column; never marks), `ms_strip`: `{ label, entries, sum, note, at }` (circled red entries in printed order in a separate strip under the working, never beside a line), `note_at` (when the strip note appears), `kalam_note`, `end_note`, `callout`, `end_card` (each `{ text, at }`), `final_box`: `{ text, tone: "ok", at }`. `margin`, `placement`, `data_note`, `source` inside the strip are not drawn. |
| `refcard` | `paper`, `subject`, `q`, `text`, `link`, `kalam_note`. `countdown` is ignored (not built). |
| `sectiontable` | `rows`: `{ section, questions, marks_each, trig_marks, highlight }`, `row_reveal` (one time per row), `total`, `footer`: `[{ text, at }]`. `columns` and `keys` override the four column titles and field names. |
| `stripstack` | `intro_card`: `{ paper, q, options, link }` on the left; `strips`: `{ label, entries, sum, source, at }` stacked on the right (two strips at the same `at` come 0.8 s apart); `note`. |
| `quote` | `heading` (small red kicker), `quote` (big, `*stars*` allowed), `quote_source`, `margin_note`: `{ text, at, source }` in Kalam, `fix`: `{ text, at }` boxed. |
| `slips` | Either `left` + `right` (`{ label, lines }`) or `pairs`: `[{ left, right, ref, at }]` shown one after another. The left label is struck through with a red cross; the right gets a green tick at `reveal.right_tick` (or 2.2 s after its pair appears); `between` text at `reveal.between`; `note`; `illustration_note` is printed small ("Illustration · ..."). No marks are drawn on any slip. |

### ch4, the lab notebook

| Type | Fields |
|---|---|
| `terminal` | `title` (window label), `lines`: strings or `{ text, kind, hi, at }`, `highlight` (line indexes), `cps` (typing speed, default 28). Lines starting `$ ` type out; others stream. Kind is guessed when not given: `cmd`, `comment` (`//`, `#`), `ok` ([MATCH], identical), `fail` (MISMATCH, REJECTED: drawn in the fail colour), `out`. Highlight bars sweep in after the last line. Font size is chosen so the longest line fits (18 to 40 px); text is shown verbatim. Long output scrolls. |
| `clause` | `ref` ("RFC 6238 §3", shown as `// ref`), `title`, `quote` (`*stars*` = phrases highlighted with a marker sweep), `source`, `result`: `{ text, ok, at }` (✓ in accent or ✗ in the fail colour: spec vs measured). |
| `bitgrid` | `rows`, `cols`, and either `cells` (strings of 0/1) or `labels` (one per cell, e.g. hex bytes); `regions`: `{ label, cells: [[r0, c0, r1, c1], ...], tone: "hi"\|"fail"\|"muted", at }`. Cells fill in, then each region lights in turn with its legend line; earlier regions keep an outline. |
| `measure` | Measurement grid ruler. `axis`: `{ min, max, step, unit, label, decimals }`; `spec`: `{ from, to, label }` (band); `readings`: `{ label, value, ok, at }` (pointer and label; `ok: false` in the fail colour). |

## The proof: four 15-second tests

Storyboards: `video/tests/chN/storyboard.json`, built by `video/tests/build/make_tests.py` from the channels' own data files (UDISE+ CSVs, IRCTC fact pack figures, `raw_output.txt`, `node_crosscheck.txt`). Narration clips: `tts_sarvam.py --dry-run --group sentence` (silent audio with real timings files), one scene per channel, so scene length, sentence-anchored beats (`"at": "s1"`) and captions are exercised. Captions are burnt in to show their styling.

| File | Scenes | Length | Render (2 workers) |
|---|---|---|---|
| `tests/ch1-test.mp4` | ledger (audio, margin note, stamp), citation, compare, chart (stamp) | 15.0 s | 24.6 s |
| `tests/ch2-test.mp4` | scatter (audio), dumbbell, slope, groupedbar | 14.8 s | 24.7 s |
| `tests/ch3-test.mp4` | refcard, answersheet (audio, ms_strip, Kalam note), slips, quote | 15.6 s | 24.1 s |
| `tests/ch4-test.mp4` | terminal (audio), clause, bitgrid, measure | 15.2 s | 23.6 s |
| `tests/four-channels.jpg` | 2x2 contact sheet, one frame per channel | | |

Each MP4: H.264 1920x1080 30 fps, AAC 48 kHz stereo, full decode without errors. Render speed: about 93 to 100 seconds per minute of video, faster than before (141) because the new scenes are lighter; the episode-length figure is extrapolated, not run. `--check` on all four: nothing clipped, off-frame or overlapping, no machine fonts, no sample-palette colours. Fixed by looking at frames: shrink-to-nothing text in margin notes, table cells and slips (wrong fit width), a missing Greek face (θ, ρ fell to Liberation Sans because the symbol faces had different weight ranges), a stamp over a bar value, gaps before punctuation after `*stars*`, a terminal window far taller than its output, heading crowding the series tag.

The Script Writers' storyboards (not edited) were also checked: ch1, ch3 and ch4 `ep001` build with their real scene types; ch3's six new types (`answersheet`, `refcard`, `sectiontable`, `stripstack`, `quote`, `slips`) render instead of their fallbacks.

## Notes for the Script Writers

| Storyboard | Finding |
|---|---|
| ch2 ep001 | Switch the stand-ins to the new types: `hook-chart` → `groupedbar`, `boys-girls` → `dumbbell`, `rank-test`, `change-over-time`, `income-test` → `scatter` (put `caption` for ρ), `after-class-10` → `slope`, `side-by-side` → `compare`; add `year` to each. `--check` today flags `method-estimate` (flow: "लड़कियाँ 9-12" overlaps "≈ 61 (अनुमान)") and `income-test` (kinetic tagline off-frame). |
| ch3 ep001 | `s05-two-exams` (flow): the node at y 0.7 collides with the step bar; move it up to about 0.6. `audio/narration.wav` does not exist yet, so it renders silent. |
| ch1 ep001 | Can now use `ledger` for `sheet` and `recap`, `citation` for `risk`, `compare` for `yoy`, and `stamp` on any number. |
| ch4 ep001 | `zoom` as one number now works (1 to that value). Assets in `ep001/assets/` are present. Raw-output image scenes (`exp-crosscheck`, `exp-spec-vectors`, `exp-offline`, ...) can become `terminal` scenes from their `onscreen_raw_output`, which keeps the output real text; the clause image can become `clause`, the truncation strip `bitgrid`, the window timeline `measure`. |

## Requested scene types (asked for in brand.md or storyboards, not built)

| Type | Asked by | Note |
|---|---|---|
| Small multiples | ch2 brand.md | Grid of mini line charts. |
| Data year and limits card | ch2 brand.md | Partly covered by `year` and `compare`; no dedicated card. |
| Countdown on `refcard` | ch3 ep001 `s18-try` (`countdown`, currently null) | Ignored. |
| Spec-vs-result thumbnail layout D, terminal-crop thumbnail C | ch4 brand.md | `thumbnail.js` still has one layout; channel themes and fonts are not applied to thumbnails yet. |
| Vertical 1080x1920 | earlier report | Not built. |

## Still weak

- Narration has only been tested with dry-run (silent) clips; no real Sarvam voice has been through the pipeline, and captions are sentence-level, not word-level.
- Kalam has no Greek: θ in handwritten working is drawn by JetBrains Mono, which looks typed inside handwriting.
- Layouts of the new scenes are tuned on these tests; dense real data (36-row grouped bars, long ledgers) will need a look with `--stills`.
- Thumbnails do not yet use channel fonts, colours or layouts.
