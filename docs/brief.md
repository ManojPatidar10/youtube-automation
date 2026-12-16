# Studio brief (read this first)

Date: 13 December 2026. Owner is based in India (IST).

## What the owner wants
- A portfolio of 10+ faceless YouTube channels, each in a different niche, built to earn ad revenue.
- A team of specialised agents doing the work in parallel, checking and critiquing each other.
- Narration audio will come from the Sarvam AI text-to-speech API (the owner has access). Sarvam is strong in Indian languages, so Hindi and regional-language channels are in scope as well as English.
- Uploading will happen later through the owner's own signed-in browser. Nobody uploads anything yet.
- Possible first-hand expertise: the owner works on Smart Gurukul, school software for Indian schools. A niche where that gives real insight deserves a fair look, but it is one candidate, not a requirement.

## Facts already checked today (re-verify anything you build on)
- YouTube Partner Program, ad revenue tier: 1,000 subscribers plus either 4,000 public watch hours in 12 months or 10 million public Shorts views in 90 days.
- Reported change (vidIQ, not yet confirmed on an official YouTube page): from 1 February 2027 the thresholds double to 8,000 hours or 20 million Shorts views; subscribers stay at 1,000.
- YouTube "inauthentic content" policy, clarified July 2026. Three kinds of video cannot be monetised: generic, repetitive or template-based content; off-putting or distressing content; AI personas of real people discussing sensitive topics. Using AI tools is allowed. Faceless is allowed.
- January 2026: YouTube terminated 16 channels (35 million combined subscribers) for mass-produced, low-effort uploads.

## Rules every agent follows
1. No invented facts, statistics, channel names or numbers. Every factual claim carries a source link. If you could not verify something, say "not verified".
2. Mark vendor or blog estimates as estimates. Prefer official YouTube / Google pages for policy.
3. No plans that depend on reused clips, other creators' footage, real people's likenesses or voices, or copyrighted music.
4. Write your report to the file named in your task, in plain Markdown, with short sections and tables where they help comparison.
5. Do not publish, upload, email or post anything. Work only inside /home/claude/studio. Do not start other agents.
6. Your final message back is a summary of at most 150 words: the headline finding, the file path(s) you wrote, and anything you could not do.

## Shared candidate niche list (use these exact numbers so reports line up)
1. India explained: how everyday Indian systems work (UPI, railways, elections, monsoon, GST)
2. Personal finance for Indian salaried earners (tax, SIPs, insurance, loans)
3. Business and startup case studies (Indian companies and brands)
4. AI tools and productivity tutorials (screen recordings)
5. Science and space explainers
6. Indian history and civilisation documentaries
7. Geography, maps and geopolitics explainers
8. Health and nutrition explainers
9. Study skills, exam strategy and career guidance for Indian students
10. School leadership, parenting and education-system explainers
11. Psychology and self-improvement
12. Technology explainers: how things work (chips, networks, EVs)
13. Mythology and epics storytelling (Ramayana, Mahabharata, Puranas)
14. Kids' learning content
15. True crime and mystery
16. Ambient, relaxation and study music
17. Farming and agriculture how-to in regional languages
18. Government schemes, jobs and exam news
19. Cricket and sports analysis without match footage
20. Book summaries and big ideas

You may add up to 3 niches of your own (number them 21+). Put most effort into the 12 that look strongest through your lens; the rest can get a one-line verdict.

## Owner decisions so far (13 Dec 2026)
- Four channels launch right now, in four different niches; six more follow later (ten in total).
- One new video per channel per day.
- Each video 8 to 10 minutes, long-form.
- Narration voice: Sarvam AI text-to-speech.
- Quality gate stays: a video that fails the fact check or the policy check is not uploaded; the channel skips that day.
- Uploads go up private first.
- Found by the Publishing Engineer: one phone number can verify only 2 channels per year.
- The owner has two phone numbers now, so four channels can be verified. Launch order: the four strongest niches launch first with daily videos; the other six get their brand and a three-video library prepared, and launch as more numbers arrive (one number per two channels).
- Confirmed on YouTube Help (support.google.com/youtube/answer/12843009): from 1 February 2027 new creators need 1,000 subscribers plus 8,000 qualified watch hours in 365 days, or 20 million Shorts views in 90 days. Plan every channel against the 8,000-hour bar.

## The four launch channels (picked by the Niche Judge, 13 Dec 2026)
Full concepts, formats, cadence rules and risks are in /home/claude/studio/03-channels/channels.json (slots 1 to 4) and /home/claude/studio/01-strategy/niche-decision.md. The rulebook is /home/claude/studio/01-strategy/policy-rulebook.md (Part A is the pass/fail checklist).
- ch1 (slot 1): Indian business case studies told from company filings. Hindi. Folder 03-channels/ch1
- ch2 (slot 2): India in data, own analysis of public datasets. Hindi. Folder 03-channels/ch2
- ch3 (slot 3): CBSE Class 10 exam strategy from official papers and marking schemes. Hinglish. Folder 03-channels/ch3
- ch4 (slot 4): Technology explainers with a reproducible experiment. English, global. Folder 03-channels/ch4
Tools already built: narration script 02-engineering/tts_sarvam.py (see voice.md), video renderer 02-engineering/video (see video.md), upload runbook 02-engineering/publishing.md.
