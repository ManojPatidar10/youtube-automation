# ch4 ep001 script: How does an authenticator app work with no internet?

Channel 4 (English technology explainers, global). Written 16 December 2026 from `ep001/factpack.md`. Narration: 1467 words, about 9:47 at 150 words a minute (estimate; real Sarvam speed not yet measured).

Tone: the five tone rules in `ch4/brand/brand.md` (show, then claim; report the misses; curious, not hype; precise words, plain sentences; how it works, never how to defeat it). 'Secret' appears only as the RFCs' technical term 'shared secret', never as hype. Numbers are written as words so the voice reads them the way we intend; on-screen text carries the digits.

**Tags.** `[n]` = numbered claim n in factpack.md. `[E]` = the fact pack's description of what the experiment ran. `[E1]`…`[E10]` = numbered section of `experiment/output/raw_output.txt` (E6 covers 6a and 6b). `[E-net]` = `experiment/output/no_network_run.txt`. `[E-node]` = `experiment/output/node_crosscheck.txt`. Sentences without a tag are questions, signposting or the plan of the video, and state no fact. Nothing from the fact pack's "could not verify" list is used.


## Hook: the everyday moment and the question  (storyboard 0:00–0:18, 45 words)

*[hook-signin · flow · 0:00–0:08] Screen: Own flow diagram (no phone UI, no app branding): website node asks for a six-digit code, phone node shows 198885, the code travels to the website and is accepted; a '?' badge on the website asks how it knew. Caption cites the defaults.*

Your authenticator app shows six digits that change every thirty seconds. [19, 1] How does the website know which code you see?

*[hook-question · title · 0:08–0:18] Screen: Title card spelling out the promise: built from the specs, run offline, checked against published test values.*

We built one from the standards, ran it offline, and checked it against their published test values. [E] Every step, and every mismatch, is on screen.


## The question against what the specification says  (storyboard 0:18–1:45, 218 words)

*[three-options · title · 0:18–0:36] Screen: Title card (brand: title scene for the everyday question, no motif): three candidate answers, posed as questions only. No misconception attributed to anyone.*

Where could the code come from? It could be sent to your phone. Your phone could fetch it. Or your phone could work it out by itself. The specification answers this directly. It is RFC sixty-two thirty-eight, the Time-Based One-Time Password algorithm, known as T-O-T-P. [1]

*[clause-r1-r2 · image · 0:36–1:10] Screen: Clause on screen, typeset by us (not a screenshot): RFC 6238 Section 3, R1 and R2, quoted as in fact pack claim 2. Highlight 'current Unix time' and 'same secret'.*

Section three lists its requirements. [2] The phone, which the RFC calls the prover, and the website, which it calls the verifier, must both know or be able to work out the current Unix time, a count of seconds we come back to in step two. [2, 1] And they must share the same secret. [2] That is the answer in two lines: a shared secret and a shared clock. [2] The requirements ask for those two things, not for a connection at the moment a code is made. [2]

*[hotp-block · flow · 1:10–1:45] Screen: Flow diagram: HOTP box takes Secret and Counter; then the Counter input is replaced by Clock ÷ 30.*

The same section says the algorithm must use an older standard, H-O-T-P, from RFC forty-two twenty-six, as its building block, and that every phone must have its own unique secret. [3] H-O-T-P makes a code from a secret and a counter. [4] T-O-T-P adds one idea: build the counter from the clock. [1] So here is the plan. We follow one code through four steps, using the standards' own definitions. Then we run our own code against the standards' own test tables, and show where it matched and where it did not.


## The mechanism in four steps  (storyboard 1:45–5:38, 582 words)

*[step1-setup · flow · 1:45–2:10] Screen: Own diagram: QR code on a laptop; arrow 'same secret' to a phone vault and to a server vault; then the link is crossed out: 'no more contact needed'.*

Step one happens once, at setup. The website shows a QR code. [2, 19] Inside it is a short address that starts with O-T-P auth, colon, slash, slash, T-O-T-P, and carries a secret written in Base thirty-two. [19] The phone turns those characters back into raw bytes and stores them. [18, 19] The website keeps its own copy. [2] From then on, both sides hold the same secret. [2]

*[step1-base32 · image · 2:10–2:38] Screen: Own diagram: the 16 characters JBSWY3DPEHPK3PXP split into two groups of 8, each group becoming 5 bytes: 48 65 6c 6c 6f | 21 de ad be ef; then 'H e l l o !' and 'DE AD BE EF' labelled. Alphabet strip A–Z 2–7 above.*

Base thirty-two uses the letters A to Z and the digits two to seven, and every five bytes become eight characters. [18] For our demonstration we use the example secret printed on the Google Authenticator wiki page that documents this address format. [19, 20] Decoded, its sixteen characters become ten bytes: the word Hello, an exclamation mark, then four bytes that read dead beef in hexadecimal. [20] It is a public example, not anyone's account.

*[step2-counter · image · 2:38–3:22] Screen: Own diagram: number line of seconds cut into 30-second blocks, each numbered; 'now' (2026-12-16 12:00:07 UTC) falls in block 59,914,080; under it the 8 bytes 00 00 00 00 03 92 37 60.*

Step two turns the clock into a counter. [1] Take Unix time, the number of seconds since midnight U-T-C on the first of January, nineteen seventy. [1] Divide it by thirty, the default step, and drop the remainder. [1] The result, called T, counts the thirty-second steps since then. [1] For our worked example we fixed the time at seven seconds past noon, U-T-C, on the sixteenth of December, twenty twenty-six. That gives a T of fifty-nine million, nine hundred and fourteen thousand and eighty. [E7] H-O-T-P wants the counter as eight bytes, so it is written out in hexadecimal, with leading zeros. [4, E7] Any device that reads the same clock lands in the same step. [1, 2]

*[step3-hmac · flow · 3:22–4:10] Screen: Own diagram: two stacked hash boxes (inner, outer) with ipad 0x36 and opad 0x5C labels feeding a 20-cell byte strip.*

Step three mixes the secret with the counter, using H-MAC, defined in RFC twenty-one oh four, here built on the hash function SHA one. [4, 10] H-MAC is a keyed hash: the secret key goes into the hash along with the message, which here is the counter. [10] It runs the hash twice. First the key is padded to sixty-four bytes, and every byte is combined, by exclusive or, a bit-by-bit mix, with hex three six. [10] That block is hashed together with the counter. [10] Then the key is combined with hex five C instead, and hashed together with the result of the first pass. [10] For our example the output is twenty bytes, starting three D, F seven, and ending nine zero, three eight. [E7]

*[step4-truncate · image · 4:10–5:02] Screen: Own diagram: the 20-cell byte strip with the last cell (38) highlighted, an arrow to cell 8, a 4-cell window e9 b0 de 25 lit up, top bit masked, then 1773198885 with its last six digits boxed: 198885.*

Step four cuts twenty bytes down to six digits. [5, E7] RFC forty-two twenty-six calls this dynamic truncation. [5] Look at the last byte. Its low four bits give a starting position. [5] Here the last byte is three eight, whose low four bits make eight, so we start at byte eight, counting from zero. [E7] Read four bytes from there: E nine, B zero, D E, two five. [E7] Drop the top bit, which leaves a thirty-one-bit number. [5] The RFC gives the reason: to avoid confusion about signed and unsigned arithmetic. [6] Divide that number by one million and keep the remainder, which is its last six digits: one nine eight, eight eight five. [5, E7] That is the code. Thirty seconds later, T goes up by one, and the code becomes six seven six, eight four eight. [E8]

*[verifier · flow · 5:02–5:38] Screen: Own diagram: timeline with the current step and the previous step shaded green at the verifier; a used code is struck through.*

The website does exactly the same arithmetic, with its own copy of the secret and its own clock. [2] Because a code takes a moment to type and send, the specification lets the verifier accept the previous step as well: at most one step for network delay. [11] And once a code has been accepted, the verifier must not accept it a second time. [12] So, four steps: a shared secret, a clock turned into a counter, H-MAC, and truncation, with no message between phone and website while the code is made. [1, 2, 4, 5]


## The experiment  (storyboard 5:38–8:18, 401 words)

*[exp-build · flow · 5:38–6:12] Screen: Own flow diagram on ink: FIPS 180-4 feeds SHA-1/256/512, which feed HMAC (RFC 2104), then HOTP (RFC 4226), then TOTP (RFC 6238); Base32 (RFC 4648) feeds TOTP. Nodes light up as named. Captions carry the run command, the derived constant and the RFC's javax.crypto note.*

Now the experiment. We wrote every piece in Python from the specifications, with plain integers and bytes and no cryptography library: three SHA hash functions from the NIST Secure Hash Standard, then H-MAC, Base thirty-two, H-O-T-P and T-O-T-P. [E] The RFC's own reference code takes its H-MAC from Java's crypto library. [17] We wanted to see every step. Even the SHA two constants are computed from prime numbers, as the standard defines them, [21] and the first starting value came out as the one the standard prints. [E1]

*[exp-crosscheck · image · 6:12–6:30] Screen: Raw terminal output on screen, verbatim from experiment/output/raw_output.txt sections 1 and 2 (see on-screen lines). Real output, set in JetBrains Mono, no edits.*

First, a cross-check against Python's built-in libraries. Our hash functions matched them on all three hundred and three test messages, and our H-MAC on a hundred out of a hundred. [E1, E2] But the real test is the standards' own tables, and one of them did not match. [E6]

*[exp-spec-vectors · image · 6:30–6:44] Screen: Raw terminal output, verbatim from raw_output.txt sections 3, 4 and 5 (excerpt; scroll through Appendix D rows).*

Base thirty-two: seven of seven test vectors match. [E3] The worked example in RFC forty-two twenty-six: offset ten, and the code eight seven two, nine two one. [7, E4] Its Appendix D: forty values out of forty. [E5]

*[exp-mismatch · chart · 6:44–7:02] Screen: Bar chart of Appendix B computed with the single 20-byte secret the RFC text names (raw_output.txt section 6b), then the raw DIFFERENT lines from section 6b in the note.*

Then the T-O-T-P table, Appendix B of RFC sixty-two thirty-eight: eighteen rows, using SHA one, SHA two fifty-six and SHA five twelve. [15] Here is the mismatch. [E6] With the one secret the RFC's text names, the six SHA one rows matched, and all twelve others did not. [15, E6]

*[exp-erratum · image · 7:02–7:19] Screen: Erratum 2866 summary typeset by us: status Verified, type Technical; 32-byte and 64-byte seeds. Then the section 6a lines turn green.*

The reason is a verified erratum, number twenty-eight sixty-six, on the RFC Editor's site: those rows need longer secrets, of thirty-two and sixty-four bytes. [16] With them, all eighteen rows match: fifty-four values, counting the time, the counter and the code in each row. [E6]

*[exp-total · chart · 7:19–7:24] Screen: Bar chart of every comparison against a published spec value, by source. Total 105 matched, 0 did not.*

In total, one hundred and five published test values, and every one matched. [E]

*[exp-offline · image · 7:24–7:48] Screen: Raw output on screen, verbatim from no_network_run.txt and node_crosscheck.txt, plus the PyOTP lines from raw_output.txt section 10.*

Now the question from the start. We ran the generator with no network route at all. [E-net] The connection attempt failed, and the generator still printed one nine eight, eight eight five. [E-net] Node J S, using its built-in crypto, gave the same code. [E-node] So did the Python library Pie O-T-P, which warned that the example secret is only eighty bits. [E10]

*[exp-window · image · 7:48–8:18] Screen: Own timeline diagram built from raw_output.txt section 9: code made at +25 s; green until +34 s, red from +35 s. Second row: phone clock −40 s accepted, +20 s rejected. Label: 'our validator: current step + one back'.*

Last, the window. Our validator accepts the current step and one step back. [E9] A code made twenty-five seconds into a step was accepted up to thirty-four seconds later, and rejected at thirty-five. [E9] Then we checked at twenty-five seconds into a step with the phone's clock set wrong. Forty seconds slow, it passed. Twenty seconds fast, it failed, because our window only looks back. [E9] That is our choice of window, not a claim about any real website. [E9]


## Why it was designed this way, where it fails, sources  (storyboard 8:18–9:47, 221 words)

*[why-design · flow · 8:18–8:41] Screen: Own flow diagram on ink: phone and website each hold 'secret + clock', the same code sits between them, and no wire joins anything; then a '30 s' badge with the RFC 6238 s.5.2 phrase as caption.*

Why build it this way? Once the secret is shared, two devices that agree on the time agree on the code, with no connection between them. [1, 2] And thirty seconds is a trade-off the RFC names directly: a balance between security and usability. [11] The RFC also warns that a longer step gives an attacker a longer window. [11]

*[where-fails · flow · 8:41–9:34] Screen: Flow diagram with three nodes lighting in turn: Clock, Secret copy, Guessing. Badges carry the spec numbers.*

Where does it fail? First, clocks. In the RFC's example, a verifier that allows two steps back tolerates about eighty-nine seconds of drift, and it may record the drift it detects. [13] Second, the secret. The website holds the same secret as your phone, so anyone who obtains a copy can make valid codes too. [2] Third, guessing. RFC forty-two twenty-six says the best possible attack on the function is brute force, and the chance of success grows with the number of tries and the size of the window, so servers should limit failed attempts. [14] Codes must be at least six digits, [8] and secrets at least one hundred and twenty-eight bits, with one hundred and sixty recommended. [9] The wiki's example secret is eighty bits, below that minimum, and that is the size Pie O-T-P's warning named. [20, E10]

*[outro · title · 9:34–9:47] Screen: Title card. Sources pointer and AI-voice note shown on screen as text too.*

The specifications, the erratum, our code and the raw output are all linked in the description, so you can run it yourself. The narration in this video is an AI-generated voice.


## Sources pointer (spoken in the outro; full list in publish.md)

RFC 6238, RFC 6238 errata (2866), RFC 4226, RFC 2104, RFC 4648, FIPS 180-4, Google Authenticator wiki "Key Uri Format"; our code in `ep001/experiment/` and raw output in `ep001/experiment/output/`.
