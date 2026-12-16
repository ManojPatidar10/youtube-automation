# ch4 brand: "the lab notebook"

Channel: technology explainers, each proved with one reproducible experiment (slot 4). Language: English (Indian English voice), global audience. Author: Brand Designer, 16 December 2026.

## Files

| File | What it is | Checked |
|---|---|---|
| `profile.png` | 800 x 800, "RO" monogram in JetBrains Mono, `$_` prompt, ruler ticks, measurement grid | Pixel size confirmed. Viewed in a circle crop at 98 x 98: "RO" and the green prompt readable; grid fades out as intended |
| `banner.png` | 2560 x 1440, all text inside the centred 1546 x 423 safe area | Pixel size confirmed. Safe area cropped and viewed: no overlap, nothing cut |
| `thumb-a.jpg` | 1280 x 720 for "We Decoded a QR Code by Hand". Layout: artefact + headline, dark | Viewed full size and at 320 x 180. The QR is real (version 1, level M, encodes "RAW OUTPUT", made with npm `qrcode-generator` 2.0.4, matrix in `src/qr-matrix.json`); re-encode it with the episode's real payload |
| `thumb-b.jpg` | 1280 x 720 for "One Web Page, One Journey: We Traced Every Hop". Layout: headline over a journey band, light | Viewed full size and at 320 x 180. Hop count is deliberately "01 02 03 ??": no invented measurements |
| `theme.json` | Colour keys for the renderer's `meta.theme`, plus font and scene notes | Valid JSON |
| `fonts/` | IBM Plex Sans and JetBrains Mono woff2 files with their OFL licences | |
| `src/` | HTML sources and `shot.js` (Playwright, exact pixel size). Re-render: `node src/shot.js src/thumb-a.html thumb-a.jpg 1280 720` from this folder | |

## Specs used

`02-engineering/publishing.md` does not hold channel name, handle, description, profile or banner specs, so these come from YouTube Help: profile renders at 98 x 98, up to 15 MB; banner at least 2048 x 1152, 2560 x 1440 recommended, 6 MB or smaller, safe area 1235 x 338 at minimum size ([Manage your channel branding](https://support.google.com/youtube/answer/10456525?hl=en)); handles 3 to 30 characters, letters, numbers, `_` `-` `.` `·` not at start or end ([YouTube handles](https://support.google.com/youtube/answer/11585688?hl=en)); name can change twice in 14 days ([channel profile](https://support.google.com/youtube/answer/2657964)). The 1,000-character description limit is from a third-party page and not verified officially ([Influencer Marketing Hub](https://influencermarketinghub.com/youtube-character-limits/)).

## Name options (ranked)

English channel, so no Hindi name is proposed (Devanagari not applicable).

| Rank | Name | Why | Clash search |
|---|---|---|---|
| 1 | **Raw Output** | Says the channel's promise: we show what the experiment actually printed, including where it disagreed with the spec. Works for a global audience, reads well in a terminal style, short monogram "RO". | Searched `"Raw Output" YouTube channel technology` and `"Raw Output" channel OR podcast OR company name`. No channel, podcast or company of that name found; results were unrelated how-to pages. Availability of the handle not checked. |
| 2 | **Bench Notes** | The lab-notebook idea directly: notes from the test bench. | Searched `"Bench Notes" YouTube channel` and `"Bench Notes" technology OR science OR company`. No channel of that name found. Results were dominated by Benchling's lab-notebook software, a near neighbour in the same "lab notebook" space; mild confusion risk. |
| 3 | **Clause & Effect** | A pun on reading the spec clause and showing its effect. | Searched `"Clause and Effect" YouTube channel`. Found an existing podcast, "Clause & Effect", on the legal side of the creative industries ([Apple Podcasts](https://podcasts.apple.com/us/podcast/clause-effect/id1850794872?l=vi)). Different field, but the same name exists; use only if 1 and 2 are taken. |

Searches run 16 December 2026; YouTube's own search and handle availability were not checked.

## Handle candidates (availability not checked)

1. `@RawOutput`
2. `@RawOutputLab`
3. `@RawOutputTech`
4. `@TheRawOutput`
5. `@RawOutput.Explained`

## Tagline

Read the spec. Run the experiment.

## Channel description (English only; 752 characters, counted with Python)

> Raw Output explains the technology you use every day (QR codes, GPS, web pages, authenticator apps, image compression) from its published specification, then proves the explanation with one small experiment we run ourselves.
>
> Every video:
> • quotes the spec or standard by clause, on screen
> • runs one experiment: a traffic capture, a hand encoding, a simulation or a measurement
> • shows the raw output, including where it did not match what we expected
> • links the code and raw results so you can run it yourself
>
> No experiment, no video.
>
> We explain how systems work, never how to break or bypass them.
>
> The narration is an AI voice (text-to-speech). Research, experiments, diagrams and fact-checks are done by our team.
>
> New explainers most weekdays.

## Five tone rules

1. **Show, then claim.** No sentence states a behaviour the video has not either cited (clause on screen) or measured (raw output on screen).
2. **Report the misses.** When the experiment disagrees with the spec or with our expectation, say so plainly and keep it in. That is the channel's character.
3. **Curious, not hype.** No "insane", "mind-blowing", "secret", "hack". Questions are framed as "how does it actually...?".
4. **Precise words, plain sentences.** Name the real term once (for example "Reed-Solomon error correction"), then explain it in everyday words. Units always shown.
5. **How it works, never how to defeat it.** No bypassing security, no attacking other people's systems, no brand bashing (from channels.json risks).

## Palette

| Role | Hex | Use | Contrast |
|---|---|---|---|
| Near-black | `#0A0E0F` (`ink`) | Main background | |
| Ink 2 / Ink 3 | `#121A1B` / `#22302F` | Panels, terminal windows, grid lines | |
| Off-white | `#E6EFED` (`paper`) | Text on dark; light "notebook page" scenes | 16.6:1 on ink |
| Paper 2 | `#C5D3D0` | Hairlines on paper | |
| Cyan-green | `#2BF0B4` (`accent`, `ok`) | The one bright accent: prompts, cursor, highlighted bits, the result that matched | 13.1:1 on ink |
| Deep green | `#077A5A` (`accent-2`) | Emphasis on paper scenes only | 4.6:1 on paper |
| Muted | `#8A9C99` on ink, `#4B5B58` on paper | Comments, units, sources | 6.7:1, 6.1:1 |
| Fail (functional) | `#FF6B6B` | Only for a result that did not match; never decoration | 7.0:1 on ink |

No orange, yellow or navy (renderer sample look), and no teal-plus-vermilion pairing (ch2's direction).

## Fonts (all SIL Open Font License 1.1)

| Role | Font | Source |
|---|---|---|
| Labels, clause numbers, terminal output, axis ticks | JetBrains Mono (variable) | Already in `02-engineering/video/fonts/`; copied to `fonts/` |
| Headings and body | IBM Plex Sans 400, 600, 700 (Latin) | npm `@fontsource/ibm-plex-sans` 5.3.1; files and licence in `fonts/`. Until the renderer loads it, Anek is the fallback |

## Motif

The lab notebook: a millimetre-style measurement grid (major and minor lines in faint cyan-green), ruler ticks along edges, `//` comment labels and `$` prompts in mono, and terminal panels holding real output. The blinking-cursor block (`_`) is the signature mark: it ends the channel name on the banner and the profile prompt.

## Thumbnail system

One look, four layouts, chosen by the episode's own experiment; rotate so no two consecutive uploads share one.

| Layout | When | Example |
|---|---|---|
| A. Artefact + headline (dark) | The experiment produces a visible object: a bit grid, a waveform, an image block | `thumb-a.jpg` |
| B. Journey band (light top, dark band) | The topic is a path or sequence: packets, hops, handshakes | `thumb-b.jpg` |
| C. Terminal crop | One striking line of the episode's real raw output, enlarged, with a two-word headline | Not drawn yet |
| D. Spec vs result | Clause number and its promise on the left, the measured value on the right, green tick or red cross | Not drawn yet |

Rules: four to six words of headline; every number or output line comes from the episode's published raw output; no product photos, manufacturer renders, brand logos or imitation of real apps' screens; no faces; `//` kicker names the topic in mono.

## Renderer scene layouts

| Use | Why |
|---|---|
| `flow` (bg ink) | Mechanisms in three or four steps: packets, hops, encode and decode stages |
| `chart` (bg paper or ink) | Measurements from the experiment; real values only, `countUp` off |
| `title` (bg ink, `motif: null`) | The everyday question at 0:00 and section breaks |
| `map` (bg ink, pins on the lat/lon grid only) | Only for the GPS episode, with no country outlines at all (rulebook line 16) |

| Avoid | Why |
|---|---|
| `phone` | Its screens are UPI payment screens; an authenticator episode needs its own drawn screen |
| `kinetic` | Slogan words read as a template and add no evidence |
| `image` | No stock images or manufacturer pictures |
| `bg: "accent"` | Hard-coded marigold colours in `studio.css`, and a full cyan-green frame is harsh |

Scene requests for the Video Engineer (colour alone does not answer the template-risk warning):
1. **Terminal scene**: real raw output typed or streamed line by line, with highlight bars on the lines the narration discusses. Core of the 5:30 experiment section.
2. **Spec clause scene**: clause number, a short quoted sentence and its source, on a paper background.
3. **Bit grid scene**: a matrix of cells that can be highlighted region by region (QR, JPEG blocks, packet headers).
4. Load IBM Plex Sans in `studio.css` and allow `font` to be set from the theme.

## Could not do

- Handle availability and YouTube's own search were not checked.
- The 1,000-character description limit is from a third-party page, not an official one.
- Thumbnail layouts C and D are described, not drawn.
- The renderer cannot yet use IBM Plex Sans, a grid background or a terminal scene; `theme.json` changes colours only.
