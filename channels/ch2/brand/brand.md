# ch2 brand: "the survey sheet"

Author: Brand Designer. Date: 16 December 2026. Channel: slot 2, India in data (own analysis of public datasets), Hindi narration, numerals and chart labels in Western digits.
Nothing here has been uploaded or claimed on YouTube. Handle availability is **unchecked**.

## 1. Name: three ranked options

| Rank | Name (Devanagari) | Transliteration | Meaning | Why | Clash search (16 Dec 2026) |
|---|---|---|---|---|---|
| **1** | **नाप-जोख** | **Naap-Jokh** | "Measuring and weighing up" | Everyday Hindi for careful measurement and assessment: exactly what the channel does, and it carries no claim to be official. Short, rhythmic, easy to say. Gives the profile mark "नाप" on a measured axis. | Searches for "Naap Jokh" / "नाप-जोख" YouTube channel and "Naapjokh" / "Naap-Jokh" data India returned no channel, brand or company of that name (only unrelated pages and place names). **Not a YouTube-search check**: the owner should search YouTube itself before creating the channel. |
| 2 | ज़िला-दर-ज़िला | Zila-dar-Zila | "District by district" | States the method (national, state, district zoom) and is memorable. Weaker: locks the channel to districts, while some episodes are mandis, states or rainfall stations. | Search for "Zila dar Zila" / "ज़िला दर ज़िला" YouTube returned only news channels and charts pages, no channel of that name. Kept as a recurring kicker on thumbnails instead. |
| 3 | आँकड़ों का भारत | Aankdon Ka Bharat | "India in numbers" | Plain and searchable. Weaker: generic, and "Bharat" names crowd YouTube search with news channels (Republic Bharat, Bharat Tak and others appeared in results). | Search for "Aankdon Ka Bharat" / "आँकड़ों का भारत" returned no exact match, but many "Bharat" news channels. |

## 2. Handle candidates (availability unchecked)

Rules checked on [YouTube Help: handles](https://support.google.com/youtube/answer/11585688?hl=en): 3 to 30 characters; letters or numbers; underscores, hyphens and periods allowed but not at the start or end; one script per handle; cannot look like a URL or phone number.

1. `@NaapJokh`
2. `@नापजोख` (Devanagari handle; allowed as a single-script handle)
3. `@NaapJokhData`
4. `@Naap-Jokh`
5. `@NaapJokhHindi`

## 3. Channel description (872 characters, Hindi and English)

YouTube's help pages I read ([channel profile](https://support.google.com/youtube/answer/2657964?hl=en)) state no description limit. The 1,000-character limit comes from third-party guides only (**not verified** on an official page), so the text is kept under 1,000 including both languages. Counted with Python: 872 characters.

```
नाप-जोख का हर वीडियो भारत के बारे में एक सवाल लेता है और सार्वजनिक डेटासेट (जनगणना, स्वास्थ्य सर्वे, स्कूल के आँकड़े, वर्षा रिकॉर्ड, मंडी भाव) के हमारे अपने विश्लेषण से उसका जवाब देता है: पहले देश, फिर राज्य, फिर ज़िला। हर वीडियो में डेटा का साल, तरीका और उसकी सीमाएँ बताई जाती हैं, और हमारी स्प्रेडशीट साथ मिलती है। हम किसी सरकारी संस्था से जुड़े नहीं हैं। आवाज़ AI (टेक्स्ट-टू-स्पीच) की है; विश्लेषण और जाँच हमारी टीम करती है।

Naap-Jokh takes one question about India per video and answers it with our own analysis of public datasets (census, health surveys, school statistics, rainfall records, market prices): national picture, then states, then districts. Each video states the data year, the method and its limits, and links our spreadsheet. Not affiliated with any government body. Narration is an AI text-to-speech voice; analysis and checks are done by our team.
```

It covers checklist line 20 (who makes it and how), line 7 (AI narration) and line 10 (nothing styled as an official government source: the non-affiliation line). The owner may add a contact email.

## 4. Tagline

**पहले आँकड़े, फिर राय।** ("Data first, then opinion.")

## 5. Five tone rules

1. **Curious, not alarmed.** Every video opens on a question ("कहाँ", "कितना", "क्यों"), never on a scare. No "shocking", "भयानक", "देश बर्बाद" framing (checklist lines 10 and 12).
2. **Data year in the same breath as the number.** "2011 की जनगणना के मुताबिक…"; never present an old table as today.
3. **Explanations are hypotheses until tested.** Say "एक संभावना यह है…" and then show the second dataset; never state a cause the data cannot show.
4. **No ranking of people.** States and districts may be compared; religious or caste groups are never ranked, and health figures are statistics, never advice (lines 9 and 13).
5. **Clear over clever.** One chart answers one question; short Hindi sentences; numbers spoken plainly and rounded only as the sheet rounds them.

## 6. Palette

| Role | Hex | Where |
|---|---|---|
| Sand (main background) | `#EFE6D3` | Almost every scene, banner, profile, thumbnails |
| Sand 2 (surfaces) | `#E2D5BA` | Cards, plot backgrounds |
| Dot grid | `#C9BA98` | The fine survey-sheet dot grid |
| Ink (text, axes) | `#1F2A2C` | Text, axes, ticks; dark method scenes |
| Ink 2 / Ink 3 | `#2B393C` / `#44575A` | Surfaces and hairlines on ink |
| Muted on sand | `#5D5A4E` | Secondary labels |
| **Deep teal (data colour 1)** | `#0E6B6B` | Main data series; also a full-bleed background for one thumbnail layout |
| **Vermilion (data colour 2)** | `#D8432A` | The one value the narration is about; measured points |
| Context teal | `#9FB9B4` | Non-focus series |
| Light teal (accent on ink) | `#4FB3A9` | Emphasis on dark scenes |
| Salmon on teal | `#FFB4A3` | Emphasised word on the teal thumbnail only (large text) |

Contrast (WCAG ratio, computed): ink on sand 11.9; teal on sand 5.1; muted on sand 5.6; light teal on ink 5.9; vermilion on sand **3.6**, so vermilion is for marks and text 32 px or larger only, never small labels.

## 7. Fonts (open licence)

| Use | Font | Weights | Scripts | Licence and source |
|---|---|---|---|---|
| Everything: headings, labels, axis ticks, numerals | **Poppins** (geometric sans with Devanagari) | 400, 500, 600, 700, 800 | Devanagari, Latin | SIL OFL 1.1, npm `@fontsource/poppins` 5.3.1 |

Files and licence text: `/home/claude/studio/03-channels/ch2/brand/fonts/`. One family keeps the sheet clean; hierarchy comes from weight and size. The renderer does not load Poppins yet (see section 10).

## 8. Motif

**The survey sheet.** Light sand with a fine dot grid, as on surveyors' graph paper, and black axis lines with evenly spaced tick marks. Two recurring marks:
- **The measured point**: a vermilion ring with dashed projection lines to the axes. It marks the one value that matters in a chart (profile picture, banner corner).
- **Axis frame**: tick marks along an edge, framing titles and charts like the border of a data sheet.

No outline map of India appears in brand assets. Maps in episodes need a Survey of India-compliant outline (checklist line 16) that the studio does not yet have; district comparisons use tiles, dot strips or tables instead.

## 9. Thumbnail system

Every thumbnail has: (1) a Hindi question of 8 words or fewer in Poppins 700; (2) one data object drawn for that episode; (3) a source line with dataset and data year. Layouts follow the five episode shapes in channels.json:

| Layout | Episode shape | Data object | Sample |
|---|---|---|---|
| A. Question + tile grid | Comparison across districts or states | Grid of tiles, a few in vermilion; in the final thumbnail tiles carry real names or values from the analysis | `thumb-a.jpg` (girls in school after Class 10) |
| B. Split band, measured line | Follow one unit through a system / distance or quantity | Teal band with the question; sand band with a ruler-style measurement | `thumb-b.jpg` (nearest bank branch) |
| C. One line, one ring | Change over time | A single line with the vermilion ring on the key year | not drawn yet |
| D. Claim vs sheet | Claim check | The claim in a box, the sheet's figure beside it | not drawn yet |
| E. One district card | Single-district deep dive | A data card for that district, no map outline | not drawn yet |

Rules: question marks or real figures only, never invented values; data year always visible on the source line; teal background at most one in three consecutive uploads; no map of India; no government emblems or logos; at most one ranking-style thumbnail a week, matching the episode rule.

Samples (1280 x 720 JPG, as the task asks; publishing.md recommends 3840 x 2160 for upload, so final thumbnails should be rendered at 3x scale from the same HTML in `src/`):
- `thumb-a.jpg`: "Which Districts Keep Girls in School After Class 10?". Text: "कक्षा 10 के बाद लड़कियाँ कहाँ पढ़ती रहती हैं?", kicker "ज़िला-दर-ज़िला · स्कूल के आँकड़े", 12 tiles marked "?", source "स्कूल शिक्षा के आँकड़े, वर्ष __". The tiles hold no data and the two vermilion tiles are decorative; the episode team replaces them with real districts.
- `thumb-b.jpg`: "How Far Is the Nearest Bank Branch? Central Bank Data for Every District". Text: "सबसे पास का बैंक कितनी दूर है?", a house, a generic columned building (no bank logo) and "? किमी" on a measured line.

## 10. Renderer: what to use, what to avoid

Theme: `theme.json` (copy its `theme` object into `meta.theme`). Tested: a three-scene storyboard with this theme rendered stills correctly (title on sand, bar chart with vermilion highlight, title on ink).

| Scene type | Verdict | Why |
|---|---|---|
| `chart` (bar and line) | **Use**, `bg: paper` | The core of every episode; fill `source` with dataset and year; set `highlight` (an index) to the bar the narration is about |
| `title` | Use for the question at 0:00 and section heads | |
| `flow` | Use only for "follow one unit through a system" episodes | |
| `map` | **Avoid** until the studio has a Survey of India-compliant India outline | The scene draws pins on a bare grid, which explains nothing, and any outline carries legal risk (line 16) |
| `kinetic` | Avoid | Reads as hype; tone rule 1 |
| `phone` | Avoid | UPI-specific; shared look with other channels |
| `image` | Avoid | No stock images; nothing to photograph |
| `bg: accent` | Never | studio.css hard-codes amber surfaces for accent scenes |

**Template-risk warning (video.md).** `meta.theme` changes colours only. In the test render, non-highlight bars were drawn in ink (near-black), not teal, and the background dot texture is not a theme key, so ch2 would look like the other channels apart from one colour. Before ch2 publishes, the Video Engineer needs to: (1) load Poppins (`@font-face` for the files in `fonts/`, then set `--font`); (2) add a theme key for the main series colour so bars use teal `#0E6B6B`; (3) add data-sheet scenes this channel needs and others will not share: dot strip (all districts on one axis), small multiples, two-district side-by-side, scatter for the second-dataset test, and a "data year and limits" card.

## 11. Files

| File | Size checked | Notes |
|---|---|---|
| `profile.png` | 800 x 800 | "नाप" in teal on a ticked axis, vermilion measured point with dashed projections, dot grid. Checked downscaled to 98 x 98 in a circle and at 48 px: wordmark and point readable |
| `banner.png` | 2560 x 1440 | All text inside the centred 1546 x 423 safe area (x 507 to 2053, y 508 to 931), checked by cropping. Outside: dot grid, axis ticks, a decorative curve and a measured point (shapes, no data). Specs from [YouTube Help: channel branding](https://support.google.com/youtube/answer/10456525?hl=en): minimum 2048 x 1152, recommended 2560 x 1440, at most 6 MB; profile renders at 98 x 98, at most 15 MB |
| `theme.json` | | Renderer colour theme, data colours, fonts, scene rules |
| `thumb-a.jpg`, `thumb-b.jpg` | 1280 x 720 each | Two layouts (A and B above) |
| `fonts/` | | Poppins woff2 plus OFL licence text |
| `src/` | | HTML sources and `shoot.js` (Playwright) to re-render any asset: `node src/shoot.js src/banner.html 2560 1440 banner.png` |

The banner's small bar chart in the safe area is decorative: four bars with no axis values or labels, standing for "data", not for any dataset.

Specs note: publishing.md does not contain channel name, handle, description, profile or banner specs; they were taken from the YouTube Help pages linked above.
