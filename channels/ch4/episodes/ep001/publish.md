# ch4 ep001 publish sheet

**UPLOAD BLOCKER: the code link must be live before upload.** The outro narration and outro card promise that our code and raw output are linked in the description. Replace the `[CODE LINK ...]` placeholder below with a working public link first.

Episode: How does an authenticator app work with no internet? Narration 1,467 words, about 9:47 at 150 words a minute (storyboard total 586.8 s). Nothing here has been uploaded. Revised by the critic on 16 December 2026 (see `review.md`).

## Title options (all under 70 characters)

1. How Does an Authenticator App Work With No Internet? We Built One (65)
2. Six Digits, No Internet: We Built an Authenticator From the Spec (64)
3. Where Your Login Code Comes From: TOTP Built and Tested From the RFC (68)

All three are true to the video: the generator was written from RFC 6238, RFC 4226, RFC 2104, RFC 4648 and FIPS 180-4 and produced the same code with no network route (`experiment/output/no_network_run.txt`).

## Description

Under the TOTP standard (RFC 6238), the six-digit login code needs no connection to be made: your phone and the website share one secret at setup, then each turns the current time into the same code.
We wrote the whole chain from the published standards in Python, with no crypto library, ran it with the network cut off, and matched 105 of 105 published test values; the one table that did not match is explained by a verified RFC erratum.

What you will see: the specification's own requirements on screen, the four steps (Base32 secret, 30-second counter, HMAC-SHA-1, dynamic truncation) worked for one real code, our raw terminal output, the table rows that did not match with the secret the RFC text names, and why, and what our acceptance window did with a slow or fast clock.

The secret shown is the public example from the Google Authenticator wiki, not a real account. This video explains how the system works; it is not security advice for any particular service.

Code and raw output: [CODE LINK: add before upload: public copy of ep001/experiment/ and ep001/data/]

Sources
- RFC 6238, TOTP: Time-Based One-Time Password Algorithm (IETF, May 2011): https://www.rfc-editor.org/rfc/rfc6238.txt
- Errata for RFC 6238 (erratum 2866, Verified): https://www.rfc-editor.org/errata/rfc6238
- RFC 4226, HOTP: An HMAC-Based One-Time Password Algorithm (IETF, December 2005): https://www.rfc-editor.org/rfc/rfc4226.txt
- RFC 2104, HMAC: Keyed-Hashing for Message Authentication (IETF, February 1997): https://www.rfc-editor.org/rfc/rfc2104.txt
- RFC 4648, The Base16, Base32, and Base64 Data Encodings (IETF, October 2006): https://www.rfc-editor.org/rfc/rfc4648.txt
- FIPS 180-4, Secure Hash Standard (NIST, August 2015): https://nvlpubs.nist.gov/nistpubs/FIPS/NIST.FIPS.180-4.pdf
- Google Authenticator wiki, Key Uri Format (vendor documentation, undated): https://github.com/google/google-authenticator/wiki/Key-Uri-Format

Narration in this video is an AI-generated voice (Sarvam AI text-to-speech). Diagrams and code are our own.

Chapters
0:00 The question
0:18 What the specification requires
1:45 Step 1: one secret, two copies
2:38 Step 2: the clock becomes a counter
3:22 Step 3: HMAC-SHA-1
4:10 Step 4: cutting to six digits
5:02 How the website checks
5:38 The experiment: built from the specs
6:44 Where the RFC table did not match
7:24 No network, same code
7:48 Our acceptance window
8:18 Why 30 seconds, and where it fails
9:34 Sources and code

(Chapter times are the storyboard's estimated scene starts. Re-time them from the real narration audio before upload.)

## Tags (14)

authenticator app, TOTP, HOTP, one-time password, two-factor authentication, RFC 6238, RFC 4226, HMAC, SHA-1, Base32, how it works, technology explained, Python from scratch, offline login code

## Altered or synthetic content question

**Answer: No.** Reasoning from the rulebook, line 6: the label is required when a picture or sound "seems realistic": realistic generated scenes, altered real places or events, or AI music that is the main focus. This video has none of those. Every picture is a drawn diagram, typeset text or our own terminal output; the phone is a generic drawing; there is no music in the plan; no real person's face or voice is generated (line 8). The narration is a stock synthetic voice, not a clone of anyone. Whether plain text-to-speech narration needs the label is not addressed on the disclosure page (rulebook Part D item 2), so per line 7 the AI voice is disclosed in the description and in the narration's last line instead. If music or any realistic generated imagery is added later, revisit this answer.

Audience setting: **Not made for kids** (general adult and student audience, technical topic; rulebook line 11).

## Open items before upload

1. Nine image assets referenced by the storyboard do not exist yet (renderer `--check` reports 404s for them; layout otherwise passes): `assets/clause-rfc6238-s3.png`, `base32-decode.png`, `counter-numberline.png`, `truncation-strip.png`, `term-crosscheck.png`, `term-vectors.png`, `erratum-2866.png`, `term-offline.png`, `window-timeline.png`. Each scene's `diagram` and `onscreen_raw_output` fields say what to draw; terminal lines are copied verbatim from `experiment/output/`.
2. **Upload blocker:** the code link is a placeholder. The outro promises it, so the video must not go up until the link is live.
3. The RFC 6238 s.3 quote on screen (clause scene) and the s.5.2 phrase "a balance between security and usability" come through a fetch tool's stored copy (re-checked by the critic on 16 Dec 2026, same tool, consistent; the raw RFC host was blocked from this environment). Check both against the live RFC text before rendering.
4. Scene durations are estimates. Generate narration per scene and let the renderer take lengths from the clips, then re-time the chapters.
5. Brand: `ch4/brand/brand.md` and `theme.json` now exist. The storyboard uses the theme.json colours (muted keys added), no `phone` or `kinetic` scenes and no `bg: accent`, per brand.md. The series label is "Raw Output" (brand.md rank 1; handle availability still unchecked).

## Part A checklist review (script, storyboard and this sheet reread against each line)

| # | Result | Note |
|---|---|---|
| 1 | PASS | Own teaching plus an experiment unique to this topic (spec-built TOTP, erratum finding, window test). Swapping the topic word would not give another episode. |
| 2 | PASS | Not a reading. Spec text appears only as two short attributed quotes (RFC 6238 s.3, s.5.2); the rest is explanation and our own output. |
| 3 | PASS | No clips, footage or songs from others. No app screenshots or logos. |
| 4 | PASS (conditional) | Diagrams, code and output are ours; fonts are OFL (renderer fonts, ch4 Plex/JetBrains Mono). Condition: the nine assets must be drawn by us and logged. |
| 5 | N/A | No music planned. If a bed is added, it must be Audio Library or logged licence. |
| 6 | PASS | Answered No, reasoning above. |
| 7 | PASS | Description and final narration line state the voice is AI-generated; nothing presents it as human. |
| 8 | PASS | No real person's face or voice. |
| 9 | PASS | Narrator is not framed as an expert persona; the description says it is not security advice for any service. |
| 10 | PASS | Titles, thumbnail text ("No internet. Same code.") and description match what the experiment shows. No logos, nothing styled as official. The hook no longer uses the renderer's phone scene, whose screens are UPI payment screens (critic fix). |
| 11 | PASS | Not made for kids, recorded above. |
| 12 | PASS | Security topic framed as how it works. The only attack statements are the RFC's own one-liners on brute force and throttling; no instructions to defeat anything. |
| 13 | N/A | No health content. |
| 14 | N/A | No securities. |
| 15 | N/A | No election content. |
| 16 | N/A | No map. |
| 17 | PASS | Every factual sentence in script.md carries a fact-pack claim number or a raw-output section; the fact pack holds the source links; the description lists every source. Nothing from the "could not verify" list is used (no claim about current Google Authenticator behaviour, no other apps, no common-belief claim, no erratum 5132, no FIPS page numbers). |
| 18 | N/A | No sponsorship or affiliate link. |
| 19 | N/A | No simulated deceased or abused individuals. |
| 20 | OPEN (channel) | Channel-level. ch4 brand.md now exists with a draft About text; channel name, handle and About section still to be set by the owner. |
| 21 | PASS for this episode / channel watch | Layouts vary (flow, title, image, chart); no kinetic slogan scenes (brand.md: template risk); no music. Upload pace is the owner's call. |
| 22 | N/A here (channel) | No strikes or claims exist; 2-Step Verification is an account task. |
| 23 | N/A here (channel) | AdSense set-up is an owner task. |
| 24 | PASS | ch4 is not a replacement channel. |
| 25 | OPEN (production) | Narration must be generated on the owner's Sarvam account with credits; no audio file distributed on its own; no Sarvam logo used (none in the storyboard). |

Result: no FAIL. Upload remains blocked by open item 2 (code link must be live) and item 1 (missing assets), and by the channel-level lines 20 and 25, which are outside this script.
