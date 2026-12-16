# Voice: Sarvam AI text-to-speech for narration

Written 13 December 2026 by the Voice Engineer.

**Headline.** Sarvam's current model, `bulbul:v4-flash`, costs ₹2.00 per 1,000 characters, so a 10-minute narration costs about ₹16 in English or ₹14 in Hindi before GST. The script `tts_sarvam.py` is built and passes its dry run and an offline test, but **no real request has been sent to Sarvam and no voice has been heard**: the shell here cannot reach sarvam.ai. Voice recommendations come from Sarvam's catalogue labels only.

How the facts were gathered: Sarvam's documentation was read on 12–13 December 2026 through a web fetch tool that returns a summary of each page, with exact wording where quoted. Anything the pages did not state is marked "not verified".

## 1. The API

| Item | Fact | Source |
|---|---|---|
| Endpoint | `POST https://api.sarvam.ai/text-to-speech` | [API reference](https://docs.sarvam.ai/api-reference-docs/text-to-speech/convert) |
| Auth | Header `api-subscription-key: <key>` | [API reference](https://docs.sarvam.ai/api-reference-docs/text-to-speech/convert) |
| Request | JSON. Required: `text`, `language_code`. Optional: `speaker`, `model`, `pace`, `pitch`, `loudness`, `temperature`, `speech_sample_rate`, `output_audio_codec`, `enable_preprocessing`, `dict_id`, `enable_cached_responses` (beta) | [API reference](https://docs.sarvam.ai/api-reference-docs/text-to-speech/convert) |
| Response | JSON `{"request_id": ..., "audios": [...]}`. Each item of `audios` is base64-encoded audio, WAV by default. The guide says to decode `audios[0]`; its example has one item | [REST guide](https://docs.sarvam.ai/api-reference-docs/api-guides-tutorials/text-to-speech/rest-api) |
| Timestamps | None. The documented response has only those two fields, so word or sentence times are not returned | [API reference](https://docs.sarvam.ai/api-reference-docs/text-to-speech/convert) |
| Text limit | 2,500 characters per request (REST) | [REST guide](https://docs.sarvam.ai/api-reference-docs/api-guides-tutorials/text-to-speech/rest-api) |
| Streaming variant | `POST https://api.sarvam.ai/text-to-speech/stream` returns a chunked binary audio stream (no base64), MP3 by default, up to 3,500 characters, sample rates up to 24,000 Hz | [Stream reference](https://docs.sarvam.ai/api-reference-docs/text-to-speech/convert-stream.md) |
| WebSocket variant | `/text-to-speech/ws`, 2,500 characters per message, meant for voice agents | [TTS overview](https://docs.sarvam.ai/api/api-guides-tutorials/text-to-speech/overview) |
| Errors | Body `{"error": {"message", "code"}}`. Retry only 429, 500, 502, 503. Do not retry 400, 402 (no credits), 403 (bad key), 422. The guide's example backs off from 1 s, doubling, capped at 60 s, 5 retries | [Errors guide](https://docs.sarvam.ai/api/getting-started/errors-troubleshooting) |

How the API counts "characters" (whether spaces count, and how Devanagari is counted) is **not verified**. Pricing says only "rounded to the nearest character" ([pricing](https://docs.sarvam.ai/api/getting-started/pricing)). The script therefore sends at most 2,000 characters per request by default.

## 2. Models

| Model ID | Status | Voices | Source |
|---|---|---|---|
| `bulbul:v4-flash` | Latest; Sarvam recommends it for new integrations. Launch post dated 13 October 2026 | "200+ persona voices" (launch post: 83 voices, 224 voice-and-style combinations) | [Model page](https://docs.sarvam.ai/api/getting-started/models/bulbul), [launch post](https://www.sarvam.ai/blogs/bulbul-v4-flash/) |
| `bulbul:v3` | Still on the TTS API, and the default when `model` is left out | 37 named speakers | [Model page](https://docs.sarvam.ai/api/getting-started/models/bulbul), [changelog, 11 Nov 2026](https://docs.sarvam.ai/changelog) |
| `bulbul:v2` | Not verified. Current docs do not mention it | | |
| Bulbul V4 Pro | Previewed in the launch post, not released | | [launch post](https://www.sarvam.ai/blogs/bulbul-v4-flash/) |

Because the default is still v3, always send `model` and `speaker` explicitly. The script does.

## 3. Languages

Both models accept the same 11 codes ([model page](https://docs.sarvam.ai/api/getting-started/models/bulbul)):

| Code | Language | Code | Language |
|---|---|---|---|
| `hi-IN` | Hindi | `mr-IN` | Marathi |
| `en-IN` | English (Indian) | `pa-IN` | Punjabi |
| `bn-IN` | Bengali | `ta-IN` | Tamil |
| `gu-IN` | Gujarati | `te-IN` | Telugu |
| `kn-IN` | Kannada | `ml-IN` | Malayalam |
| `od-IN` | Odia | | |

v4-flash has dedicated personas for nine of them. Malayalam and Odia have none; the model page says they "work with any v4 persona", while the [voices page](https://docs.sarvam.ai/api/api-guides-tutorials/text-to-speech/voices) says "v4 Flash personas are not offered for every v3 language yet". Treat v4-flash quality in those two as not verified.

## 4. Voices

### bulbul:v4-flash personas

IDs follow `<name>_<language>_<style>`; `enhi` means English–Hindi code-mixed. The [voices page](https://docs.sarvam.ai/api/api-guides-tutorials/text-to-speech/voices) lists about 220: roughly 116 Hindi, 62 English, 13 `enhi`, 9 Marathi, 4 each for Kannada, Punjabi, Tamil and Telugu, 3 each for Gujarati and Bengali. Gender is stated only for 11 featured voices. There is no SSML; style is chosen through the persona ([best practices](https://docs.sarvam.ai/api/api-guides-tutorials/text-to-speech/best-practices)).

Personas tagged `documentary` or `narration` (all from the voices page):

| Language | Documentary | Narration | Other calm candidates |
|---|---|---|---|
| Hindi | `anand_hi_documentary`, `ratan_hi_documentary`, `mahesh_hi_documentary` | `roopa_hi_narration`, `tanya_hi_narration`, `simran_hi_narration`, `shilpa_hi_narration` | |
| English | `girish_en_documentary` | `shubh_en_narration`, `shubh_en_narration_gentle`, `simran_en_narration`, `sarang_en_narration` | `shubh_en_audiobook` |
| Marathi | | `soham_mr_narration`, `mrunal_mr_narration`, `neha_mr_narration`, `ritu_mr_narration` | |
| Tamil | | `gokul_ta_narration`, `vijay_ta_narration` | |
| Telugu | | `tarun_te_narration`, `kavitha_te_narration` | |
| Kannada | | `chaitra_kn_narration`, `suchitra_kn_narration` | |
| Punjabi | | `harpreet_pa_narration` | |
| Bengali | none listed | none listed | `arnab_bn_conversation`, `roopa_bn_conversational` |
| Gujarati | none listed | none listed | `bhavik_gu_conversation`, `pooja_gu_conversational` |

Sarvam's own description of `anand_hi_documentary`: male, "A clear, low and slow male voice in Hindi. Best for documentary narration." It is the only documentary persona among the featured voices. Gender of the other personas above is not stated on the page.

### bulbul:v3 speakers

Gender and style label as shown on the [voices page](https://docs.sarvam.ai/api/api-guides-tutorials/text-to-speech/voices). The page says v3 voice quality "varies by language".

| Gender | Speakers (style label) |
|---|---|
| Male (23) | shubh (Confident & Bold), aditya (Modern & Crisp), rahul (Deep & Authoritative), rohan (Confident & Bold), amit (Steady & Trustworthy), dev (Casual & Relatable), ratan (Rich & Mature), varun (Casual & Relatable), manan (Clear & Professional), sumit (Deep & Authoritative), kabir (Rich & Cinematic), aayan (Professional & Clear), ashutosh (Traditional & Narrative), advait (Contemporary & Storytelling), anand (Warm & Reassuring), tarun (Professional & Clear), sunny (Cheerful & Upbeat), mani (Calm & Composed), gokul (Trustworthy & Dependable), vijay (Confident & Authoritative), mohit (Versatile & Adaptable), rehan (Youthful & Energetic), soham (Balanced & Natural) |
| Female (14) | ritu (Expressive & Lively), priya (Cheerful & Engaging), neha (Energetic & Warm), pooja (Cheerful & Engaging), simran (Rich & Mature), kavya (Polished & Articulate), ishita (Polished & Articulate), shreya (Energetic & Warm), roopa (Gentle & Soothing), tanya (Friendly & Modern), shruti (Sweet & Melodious), suhani (Pleasant & Soothing), kavitha (Graceful & Articulate), rupali (Elegant & Refined) |

By label, the calm documentary candidates in v3 are mani, anand, ashutosh, advait, kabir and ratan (male) and roopa, suhani and simran (female).

## 5. Recommended voice per language

These are picks from the labels above. None has been listened to, so each needs a short audition before a channel commits to it.

| Language | First choice (model) | Alternatives to audition |
|---|---|---|
| Hindi `hi-IN` | `anand_hi_documentary` (v4-flash) | `ratan_hi_documentary`, `roopa_hi_narration` |
| English `en-IN` | `girish_en_documentary` (v4-flash) | `shubh_en_narration_gentle`, `simran_en_narration` |
| Marathi `mr-IN` | `soham_mr_narration` (v4-flash) | `mrunal_mr_narration` |
| Tamil `ta-IN` | `gokul_ta_narration` (v4-flash) | `vijay_ta_narration` |
| Telugu `te-IN` | `tarun_te_narration` (v4-flash) | `kavitha_te_narration` |
| Kannada `kn-IN` | `chaitra_kn_narration` (v4-flash) | `suchitra_kn_narration` |
| Punjabi `pa-IN` | `harpreet_pa_narration` (v4-flash) | v3 `mani` |
| Bengali `bn-IN` | v3 `mani` (no narration persona in v4-flash) | `arnab_bn_conversation` |
| Gujarati `gu-IN` | v3 `mani` (no narration persona in v4-flash) | `bhavik_gu_conversation` |
| Malayalam `ml-IN`, Odia `od-IN` | v3 `mani` (no v4-flash personas) | v3 `anand`, `roopa` |

Each channel should keep one voice, and different channels should use different voices, so the portfolio does not sound like one template. Use only Sarvam's stock voices; do not use Instant Voice Cloning on any real person's voice (brief rule 3).

## 6. Limits, formats and controls

All from the [API reference](https://docs.sarvam.ai/api-reference-docs/text-to-speech/convert) and [model page](https://docs.sarvam.ai/api/getting-started/models/bulbul); the docs say every control works on both models.

| Setting | Values | Default |
|---|---|---|
| `text` | 1 to 2,500 characters | |
| `output_audio_codec` | `wav`, `mp3`, `aac`, `flac`, `opus`, `linear16`, `mulaw`, `alaw` | `wav` |
| `speech_sample_rate` | 8000, 16000, 22050, 24000, 32000, 44100, 48000 Hz (REST) | 22050 |
| `pace` | 0.5 to 2.0 | 1.0 |
| `pitch` | -0.5 to 0.5 | 0.0 |
| `loudness` | 0.1 to 2.5 | 1.0 |
| `temperature` (expressiveness) | 0.01 to 1.0 | 0.6 |
| `enable_preprocessing` | true or false; normalises numbers and English words | false |
| `dict_id` | ID of a pronunciation dictionary | none |

Notes:
- `opus` fails with a 400 at the default 22,050 Hz.
- Bit depth and channel count of the WAV are not stated. The docs' example response decodes to a 16-bit mono PCM header (checked in code), but it is an empty placeholder. The script converts whatever arrives to 16-bit mono.
- Sarvam's [best practices](https://docs.sarvam.ai/api/api-guides-tutorials/text-to-speech/best-practices): split only at sentence ends (a mid-sentence split "is audible as a seam"); write Indic words in native script and English in Latin script; end Hindi sentences with `।`; turn on `enable_preprocessing` for numbers, dates and currency; suggested pace 0.8–0.9 for instructional content and 1.0 for conversation.

## 7. Price, free credits, rate limits

Prices in ₹ per 1,000 characters, excluding GST ([pricing](https://docs.sarvam.ai/api/getting-started/pricing), matching [sarvam.ai/api-pricing](https://www.sarvam.ai/api-pricing)):

| Plan | Monthly fee | Bulbul v4 Flash | Bulbul v3 | TTS requests per minute |
|---|---|---|---|---|
| Pay as you go | none | 2.00 | 3.00 | 150 |
| Pro | ₹9,999 | 1.85 | 2.85 | 200 |
| Growth | ₹49,999 | 1.70 | 2.70 | 1,000 |
| Business | ₹1,99,999 | 1.60 | 2.60 | 4,000 |

- Free credits: "₹100 worth of free credits for every verified user on signup"; credits "never expire" ([pricing](https://docs.sarvam.ai/api/getting-started/pricing)).
- When credits run out, requests fail with 402 `insufficient_quota_error` ([pricing](https://docs.sarvam.ai/api/getting-started/pricing)).
- The GST rate is not on Sarvam's page. 18% is used below as an assumption, based on a tax blog's statement that SaaS "typically" attracts 18% ([ClearTax](https://cleartax.in/s/gst-on-software), not an official source).
- Commercial use: the [licensing page](https://docs.sarvam.ai/api/getting-started/commercial-licensing) says exported audio may be used in "shipped, sold products, including games, apps, and commercial media", that "Sarvam assigns to you all rights, title, and interest in Output", and that "Free credits count". It names Bulbul v3 and the Text-to-Speech API but does not mention v4 Flash by name (see open questions).
- Which plan the owner's account is on: not verified.

## 8. Cost of one 10-minute video

Assumptions:
- Speed: 150 words per minute, so 1,500 words. Audiobooks are "recommended to be 150–160 words per minute" ([Wikipedia](https://en.wikipedia.org/wiki/Wpm), citing Williams 1998). The real speed of any Bulbul voice is not verified, and no source was found for Hindi narration speed, so Hindi uses the same figure. 130 and 170 are shown as a range.
- Characters per word: measured from the two 300-word samples in `samples/`, counting every character the script would send. English 1,604 characters (5.347 per word); Hindi 1,423 (4.743 per word). Two short samples written for this test; real scripts will differ.
- Price: pay as you go, every character sent is billed.

Code that was run:

```python
import json
samples = {}
for lang in ("en", "hi"):
    t = json.load(open("dryrun/sample_%s.timings.json" % lang, encoding="utf-8"))["totals"]
    samples[lang] = (t["words"], t["characters_sent"], t["sentences"])
PRICE_PER_1K = {"bulbul:v4-flash": 2.00, "bulbul:v3": 3.00}   # INR, pay as you go, excl. GST
GST, FREE_CREDITS, MINUTES = 0.18, 100.0, 10
for lang, (w, c, s) in samples.items():
    for wpm in (130, 150, 170):
        words = wpm * MINUTES
        chars = round(words * c / w)
        for model, price in PRICE_PER_1K.items():
            cost = chars / 1000 * price
            print(lang, wpm, words, chars, model, round(cost, 2), round(cost * (1 + GST), 2),
                  int(FREE_CREDITS // cost), round(words * s / w))
```

Output:

| Language | Words/min | Words | Characters | Model | ₹ ex GST | ₹ with 18% GST | Videos on ₹100 free credits | Sentences |
|---|---|---|---|---|---|---|---|---|
| English | 130 | 1,300 | 6,951 | v4-flash | 13.90 | 16.40 | 7 | 104 |
| English | **150** | **1,500** | **8,020** | **v4-flash** | **16.04** | **18.93** | **6** | 120 |
| English | 170 | 1,700 | 9,089 | v4-flash | 18.18 | 21.45 | 5 | 136 |
| English | 150 | 1,500 | 8,020 | v3 | 24.06 | 28.39 | 4 | 120 |
| Hindi | 130 | 1,300 | 6,166 | v4-flash | 12.33 | 14.55 | 8 | 91 |
| Hindi | **150** | **1,500** | **7,115** | **v4-flash** | **14.23** | **16.79** | **7** | 105 |
| Hindi | 170 | 1,700 | 8,064 | v4-flash | 16.13 | 19.03 | 6 | 119 |
| Hindi | 150 | 1,500 | 7,115 | v3 | 21.34 | 25.19 | 4 | 105 |

The free-credit column divides ₹100 by the ex-GST cost. At 150 words per minute, 100 ten-minute videos on v4-flash cost about ₹1,604 (English) or ₹1,423 (Hindi) before GST. Narration is a small cost; re-takes while tuning a voice are affordable.

One risk to the Hindi figure: the Hindi sample is 1,431 characters but 3,625 bytes. If Sarvam bills by bytes rather than characters (not verified either way), Hindi would cost about 2.5 times the figure above.

## 9. The script

`/home/claude/studio/02-engineering/tts_sarvam.py`. Python 3.8+ standard library only, plus `ffmpeg` and `ffprobe`.

### How to run

```bash
cd /home/claude/studio/02-engineering

# Rehearsal: no key, no network, silent audio. Free.
python3 tts_sarvam.py samples/sample_hi.txt hi-IN anand_hi_documentary --dry-run --out dryrun/sample_hi

# Real run. Type the key into the shell so it is not saved in history or in a file.
read -s SARVAM_API_KEY && export SARVAM_API_KEY
python3 tts_sarvam.py samples/sample_hi.txt hi-IN anand_hi_documentary --out out/sample_hi
python3 tts_sarvam.py samples/sample_en.txt en-IN girish_en_documentary --out out/sample_en

# Same, with exact sentence times (one request per sentence)
python3 tts_sarvam.py samples/sample_hi.txt hi-IN anand_hi_documentary --group sentence --out out/sample_hi_exact

# A bulbul:v3 voice (no underscore in the name selects v3)
python3 tts_sarvam.py script.txt ml-IN mani --out out/script_ml
```

Arguments are the script file, the language code and the voice, in that order. The two real sample runs cost about ₹3.21 (English) and ₹2.85 (Hindi) on v4-flash before GST.

Outputs for `--out P`: `P.wav` (16-bit mono), `P.mp3` (128 kbps) and `P.timings.json`. Without `--out`, the files sit next to the script file. The run exits with an error if the timings do not add up.

### What it does

1. Reads the key only from `SARVAM_API_KEY`. It is never printed or written, and is redacted from any error text the server echoes back. There is no key option on the command line.
2. Reads the text file: blank lines separate paragraphs, single line breaks are treated as spaces.
3. Splits into sentences at `.`, `!`, `?`, `।` and `॥`, keeping decimals (2.5), common abbreviations (Dr., e.g., डॉ.) and closing quotes intact. A sentence longer than the limit is cut at commas, then at spaces.
4. Groups sentences into requests of at most `--max-chars` (default 2,000; the API limit is 2,500).
5. Calls the API at no more than `--rpm` requests a minute (default 120), retrying 429, 500, 502, 503 and 504 responses and network errors up to 5 times with doubling backoff from 1 s to 60 s, honouring `Retry-After`. It stops at once on 400, 402, 403 and 422.
6. Converts each returned clip to 16-bit mono with ffmpeg, adds a short silence between requests, joins everything into one WAV, and encodes the MP3 from that WAV.
7. Writes the timings file and checks it against the finished audio.

### The choice that matters: `--group`

The API returns no timestamps, so a sentence's time is known exactly only when the sentence is its own request.

| `--group` | One request holds | Sentence times | Requests for a 10-minute video |
|---|---|---|---|
| `paragraph` (default) | one paragraph | start and end of each paragraph exact; sentences inside it estimated by share of characters, marked `"estimated"` | about 25 |
| `sentence` | one sentence | exact, marked `"measured"` | about 105–120 |
| `pack` | as many paragraphs as fit in `--max-chars` | estimated over a longer stretch | about 4–5 |

In the dry run the estimate was off by up to 0.87 s (English) and 0.91 s (Hindi) at a sentence boundary inside a paragraph. That compares one simulation with another and is not a measurement of real speech; it only shows the estimate can miss by most of a second. Which grouping sounds better is not verified. Paragraph is the default because it gives the model a paragraph of context; use `sentence` when captions or picture changes must be frame-accurate.

One hint that sentence-sized requests are normal for this model: Sarvam's WebSocket API itself splits incoming text into units of at most 150 characters by default ([how-to](https://docs.sarvam.ai/api-reference-docs/api-guides-tutorials/text-to-speech/how-to/set-maximum-length-for-sentence-splitting)). Nothing equivalent is documented for the REST endpoint.

### Other options

| Option | Default | Purpose |
|---|---|---|
| `--model` | from the voice name | `bulbul:v4-flash` or `bulbul:v3` |
| `--pace`, `--pitch`, `--loudness`, `--temperature` | not sent (API defaults) | delivery controls, ranges as in section 6 |
| `--sample-rate` | 22050 | any rate in section 6 |
| `--no-preprocessing` | off | the script sends `enable_preprocessing: true` unless this is given |
| `--sentence-gap-ms`, `--paragraph-gap-ms` | 200, 500 | silence added between two requests in the same paragraph, or in different paragraphs |
| `--max-retries`, `--backoff-base`, `--timeout` | 5, 1.0 s, 120 s | retry behaviour |
| `--mp3-bitrate` | 128k | MP3 bitrate |
| `--keep-parts` | off | keep the per-request WAV files in `P.parts/` |
| `--api-url` | Sarvam's endpoint | used by the offline test; prints a warning if changed |

### Timings file

Times are seconds from the start of the WAV. Shortened example from the English dry run:

```json
{
  "language_code": "en-IN", "voice": "girish_en_documentary", "model": "bulbul:v4-flash",
  "dry_run": true,
  "audio": {"wav": "sample_en.wav", "mp3": "sample_en.mp3", "duration": 128.0},
  "totals": {"paragraphs": 5, "sentences": 24, "requests": 5, "characters_sent": 1604,
             "words": 300, "sentence_seconds": 126.0, "gap_seconds": 2.0},
  "checks": {"sentence_time_plus_gaps_equals_total": true, "...": true},
  "sentences": [
    {"index": 0, "paragraph": 0, "request": 0,
     "text": "This is a test script for the narration pipeline.",
     "start": 0.0, "end": 4.06, "duration": 4.06, "timing": "estimated"}
  ]
}
```

At the default sample rate the MP3 came out 0.05–0.07 s longer than the WAV (MP3 encoding pads the audio); caption times refer to the WAV.

### What was tested here

| Test | Result |
|---|---|
| Syntax check (`python3 -m py_compile`) | passed |
| Dry run, English, 300 words | 24 sentences, 5 requests, WAV 128.000 s = 126.000 s of sentences + 2.000 s of gaps; MP3 128.052 s |
| Dry run, Hindi, 300 words | 21 sentences, 5 requests, WAV 127.250 s = 125.250 s of sentences + 2.000 s of gaps; MP3 127.321 s |
| Independent check with ffprobe and the raw samples | files exist; sentence times are in order with no overlap; sentence time plus gaps equals the WAV length to the exact sample; last sentence ends at the end of the WAV; every source word appears once, in order |
| Other dry-run settings: `sentence`, `pack`, `--max-chars` 60, 120 and 500, 8,000 and 48,000 Hz, pace 0.9, zero gaps | same checks passed |
| Dry run with networking blocked (Python audit hook, and an empty network namespace) | passed, no network use |
| Offline test of the real path, `python3 test_tts_sarvam_mock.py` | 6 checks passed: request header and body, retry on 429 and 503, no retry on 402 and 403, giving up after the retry limit, exact sentence times, key absent from all output |

The dry-run lengths are simulated (150 words per minute plus 0.25 s per sentence), so those totals say nothing about how long Sarvam's audio will be. The offline test talks to a stand-in server on this machine built from the documentation, so it shows the script matches the docs, not that the docs match the live service.

### Files

- `/home/claude/studio/02-engineering/tts_sarvam.py`: the script
- `/home/claude/studio/02-engineering/test_tts_sarvam_mock.py`: offline test of the real path
- `/home/claude/studio/02-engineering/samples/sample_en.txt`, `sample_hi.txt`: 300-word test scripts (not for publication)
- `/home/claude/studio/02-engineering/dryrun/sample_en.*`, `sample_hi.*`: dry-run WAV, MP3 and timings (silence)

## 10. Open questions

1. **Nothing has run against the live API.** First step with a key: run the two samples (about ₹6 in total, covered by free credits) and confirm the request is accepted, the audio decodes and the checks pass.
2. **No voice has been heard.** Audition the first choice and alternatives in section 5 on the same paragraph before fixing a voice per channel.
3. **Paragraph or sentence requests?** Listen to the same sample with `--group paragraph` and `--group sentence`. If sentence-by-sentence sounds as good, make it the standard, because its timings are exact. If it sounds uneven, try a lower `--temperature`.
4. **Gap lengths.** How much silence Bulbul leaves at the start and end of a clip is not verified; 200 ms and 500 ms are starting values to tune by ear.
5. **How characters are counted** for the 2,500 limit and for billing, especially in Devanagari. Compare `characters_sent` in the timings file with the usage shown in the Sarvam dashboard after the first Hindi run.
6. **Real speaking speed.** Divide `words` by the audio length in the first real timings files to replace the 150 words per minute assumption, then re-run the cost table.
7. **Sample rate.** The docs do not say which rate the model produces natively. Compare 22,050 with 48,000 once; the price is the same.
8. **Numbers and names.** How `enable_preprocessing` reads years, ₹ amounts and lakh/crore figures in Hindi and English is not verified, nor is the pronunciation dictionary (`dict_id`), which may be needed for names.
9. **Licence wording for v4-flash.** The commercial licensing page names Bulbul v3 and the TTS API, not v4 Flash. Read the EULA or ask Sarvam before monetising v4-flash audio.
10. **Account plan and GST.** The owner's plan (price tier, requests per minute) and the GST rate on Sarvam's invoice are not verified.
11. **No resume.** If a run fails part-way, the next run starts again and the finished requests are billed twice. At about ₹16 a video this was not worth extra code; revisit if runs fail often.
12. **Sentence splitter limits.** Unusual abbreviations can cause a wrong split or a missed one. Check the sentence list in the timings file for a new kind of script before paying for a full run (`--dry-run` shows it for free).
13. **Prices move.** All figures were read on 12–13 December 2026; re-check the pricing page before budgeting.
