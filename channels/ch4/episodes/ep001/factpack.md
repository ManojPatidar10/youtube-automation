# ch4 Episode 1 fact pack: How does an authenticator app work with no internet?

Working title: "How Does an Authenticator App Work With No Internet? We Built One From the Specification" (slot 4 first_topics, item 4).
Prepared 16 December 2026 by the ch4 Topic Researcher. All web sources were read through a fetch tool that returns stored copies (retrieval dates noted below) and answers questions about them; short quotes are as that tool returned them. Spot-check any quote against the live page before it goes on screen.

## Why this topic, not the QR episode
The QR standard (ISO/IEC 18004) is paywalled, so its clauses could not be read or cited here. The TOTP chain is free IETF and NIST text, and both RFCs publish test vectors, so the experiment has an objective pass/fail. It runs fully offline.

## The question and a three-sentence answer
**Question:** The six-digit code on your phone changes every 30 seconds and still works in airplane mode. How does the website know which code your phone is showing?

**Answer:** When you scan the QR code during setup, the phone and the server each store the same secret key, and after that both know the current time. Every 30 seconds each side counts how many 30-second steps have passed since 1 January 1970, mixes that number with the secret using HMAC-SHA-1, and cuts the result down to six digits, so both get the same code without talking to each other (RFC 6238 s.4, RFC 4226 s.5.3). We wrote every piece ourselves from the specifications, with no crypto library, and it reproduced all 105 published test values. The only mismatch came from the RFC's own test table, and a verified erratum fixes it.

## Specifications used (all free)
| Spec | Exact name | Version / date | Publisher | Link | Clauses used |
|---|---|---|---|---|---|
| RFC 6238 | TOTP: Time-Based One-Time Password Algorithm (M'Raihi, Machani, Pei, Rydell) | May 2011, Informational, ISSN 2070-1721 | IETF / RFC Editor | https://www.rfc-editor.org/rfc/rfc6238.txt (retrieved 15 Dec 2026) | s.3 R1-R5 (pp.3-4), s.4 (p.4), s.5.1 (p.5), s.5.2 (p.6), s.6, Appendix A (p.9), Appendix B Table 1 (pp.14-15) |
| RFC 6238 errata | Errata for RFC 6238 | 10 records; 2866 Verified | RFC Editor | https://www.rfc-editor.org/errata/rfc6238 (retrieval date not given) | Errata 2866 (Verified), 5132 (Reported) |
| RFC 4226 | HOTP: An HMAC-Based One-Time Password Algorithm (M'Raihi, Bellare, Hoornaert, Naccache, Ranen) | December 2005, Informational | IETF / RFC Editor | https://www.rfc-editor.org/rfc/rfc4226.txt (retrieved 10 Dec 2026) | s.4 R4, R6; s.5.1-5.4 (pp.6-7); s.6; s.7.3, s.7.4; Appendix D (p.32) |
| RFC 2104 | HMAC: Keyed-Hashing for Message Authentication (Krawczyk, Bellare, Canetti) | February 1997, Informational | IETF | https://www.rfc-editor.org/rfc/rfc2104.txt (retrieved 15 Dec 2026) | s.2 (p.3), s.3 (p.4) |
| FIPS 180-4 | Secure Hash Standard (SHS) | August 2015 | NIST, US Dept of Commerce | https://nvlpubs.nist.gov/nistpubs/FIPS/NIST.FIPS.180-4.pdf (retrieved 16 Dec 2026) | 4.1.1-4.1.3, 4.2.1-4.2.3, 5.1.1, 5.3.1, 5.3.3, 5.3.5, 6.1.2, 6.2.2, 6.4.2 |
| RFC 4648 | The Base16, Base32, and Base64 Data Encodings (Josefsson) | October 2006, Standards Track | IETF | https://www.rfc-editor.org/rfc/rfc4648.txt (retrieved 16 Dec 2026) | s.6 (pp.8-9), s.10 (pp.12-13) |
| Key URI Format | Google Authenticator wiki, "Key Uri Format" (not a standard; vendor documentation) | undated wiki page | Google (GitHub) | https://github.com/google/google-authenticator/wiki/Key-Uri-Format (retrieved 21 Nov 2026) | Secret, Algorithm, Digits, Period sections; Examples |

## Numbered claims
| # | Claim (exact) | Source, clause |
|---|---|---|
| 1 | TOTP is defined as TOTP = HOTP(K, T), where T = floor((Current Unix time − T0) / X). Default X = 30 seconds, T0 = 0 (the Unix epoch). | RFC 6238 s.4.2, p.4 |
| 2 | Prover and verifier "MUST know or be able to derive the current Unix time" and "MUST either share the same secret or the knowledge of a secret transformation to generate a shared secret." | RFC 6238 s.3 R1, R2, p.3 |
| 3 | "The algorithm MUST use HOTP [RFC4226] as a key building block." "There MUST be a unique secret (key) for each prover." | RFC 6238 s.3 R3, R5, pp.3-4 |
| 4 | HOTP(K,C) = Truncate(HMAC-SHA-1(K,C)); C is an 8-byte counter. | RFC 4226 s.5.1-5.2 |
| 5 | Dynamic truncation: the low 4 bits of the last HMAC byte give an offset, 4 bytes are read from there, and the top bit is dropped (31 bits). The result is taken modulo 10^Digit. | RFC 4226 s.5.3, pp.6-7 |
| 6 | Reason for dropping the top bit: "to avoid confusion about signed vs. unsigned modulo computations." | RFC 4226 s.5.3 |
| 7 | Worked example: last byte 0x5a gives offset 10, bytes 0x50ef7f19, 6-digit value 872921. | RFC 4226 s.5.4, p.7 |
| 8 | "The HOTP value must be at least a 6-digit value." | RFC 4226 s.4 R4 |
| 9 | "The length of the shared secret MUST be at least 128 bits"; 160 bits recommended. | RFC 4226 s.4 R6 |
| 10 | HMAC = H(K XOR opad, H(K XOR ipad, text)); ipad = 0x36 repeated B times, opad = 0x5C repeated B times; B = 64 bytes for SHA-1. | RFC 2104 s.2, p.3 |
| 11 | Recommended time step is 30 seconds, "a balance between security and usability"; at most one time step is allowed for network delay; a larger step widens the window an attacker has. | RFC 6238 s.5.2, p.6 |
| 12 | A verifier must not accept the same OTP a second time after a successful validation (paraphrase from the fetch tool). | RFC 6238 s.5.2 |
| 13 | Clock drift example: 30-second step and two backward steps allowed gives maximum drift of "around 89 seconds" (29 + 60). The validator may record the drift it detected. | RFC 6238 s.6 |
| 14 | "the best possible attack against the HOTP function is the brute force attack"; success probability is roughly s·v/10^Digit (s = look-ahead window, v = attempts). Servers should throttle failed attempts. | RFC 4226 s.6, s.7.3 |
| 15 | RFC 6238 Appendix B lists 18 test vectors (6 times × SHA1/SHA256/SHA512, 8 digits). The text names one secret, "12345678901234567890". | RFC 6238 Appendix B Table 1, pp.14-15 |
| 16 | Erratum 2866 (Technical, Verified): SHA-256 and SHA-512 test vectors need a 32-byte and a 64-byte secret, "12345678901234567890123456789012" (32 bytes) and the same pattern to 64 bytes. | RFC 6238 errata page |
| 17 | The RFC's reference implementation is Java and uses javax.crypto for HMAC. | RFC 6238 Appendix A, p.9 |
| 18 | Base32 alphabet is A-Z then 2-7; "=" pads; 5 bytes become 8 characters. | RFC 4648 s.6, pp.8-9 |
| 19 | Setup QR codes carry an `otpauth://totp/...?secret=...` URI. The secret is Base32, algorithm defaults to SHA1, digits default to 6, period defaults to 30. The page says "Currently, the algorithm parameter is ignored by the Google Authenticator implementations" and the same for period. | Google Authenticator wiki, Key Uri Format |
| 20 | The wiki's example secret JBSWY3DPEHPK3PXP decodes to "Hello!" followed by 0xDEADBEEF. That is 10 bytes (80 bits), below RFC 4226's 128-bit minimum. (The decoding is the wiki's claim and our experiment; the 80-bit count and the comparison are our arithmetic.) | Wiki Examples; RFC 4226 s.4 R6; experiment step 3 |
| 21 | SHA-256 round constants are the first 32 bits of the fractional parts of the cube roots of the first 64 primes; initial values are the same for the square roots of the first 8 primes. SHA-512 uses 64 bits and 80 primes. | FIPS 180-4 4.2.2, 4.2.3, 5.3.3, 5.3.5 |

## Mechanism in four steps (own diagrams)
1. **Setup: one secret, two copies.** The website shows a QR code holding `otpauth://totp/...?secret=<Base32>`. The phone decodes the Base32 into raw bytes and stores them; the server keeps its own copy (claims 2, 18, 19). *Diagram:* the QR code on a laptop, one arrow labelled "same secret" going to a phone vault and one to a server vault. After this the arrow is crossed out with "no more contact needed".
2. **The clock becomes a counter.** Unix time ÷ 30, rounded down, gives T, written as 8 bytes (claims 1, 4). *Diagram:* a number line of seconds cut into 30-second blocks, each block numbered; "now" falls into block 59,914,080; under it the 8 hex bytes `00 00 00 00 03 92 37 60`.
3. **Mix secret and counter with HMAC-SHA-1.** Pad the key, XOR with 0x36, hash with the counter, XOR the key with 0x5C, and hash again, giving 20 bytes (claim 10). *Diagram:* two stacked hash boxes (inner, outer) with ipad and opad labels feeding a 20-cell byte strip.
4. **Cut to six digits.** The last byte's low 4 bits pick a start position. Read 4 bytes there, drop the top bit, and take mod 1,000,000 (claims 5-7). *Diagram:* the 20-cell byte strip with the last cell highlighted, an arrow from it to cell 8, a 4-cell window lit up, and the decimal number with its last six digits boxed.
The verifier does the same and also tries the previous step (claim 11). *Diagram:* a timeline with the current and previous blocks shaded green.

## Common picture vs what the spec says
No citable source for a "common picture" (for example "the app fetches the code from the server") was found or checked. Skip this beat, or present it only as a question ("Where does the code come from?") answered by RFC 6238 s.3 R1-R2. Do not attribute a misconception to anyone.

## The experiment (original input)
**What was run:** `ep001/experiment/otp_from_spec.py` implements SHA-1, SHA-256 and SHA-512 (FIPS 180-4), HMAC (RFC 2104), Base32 (RFC 4648), HOTP (RFC 4226) and TOTP (RFC 6238) using only Python integers and bytes. SHA-2 constants are not typed in: they are computed from primes as FIPS 180-4 defines them. SHA-1 constants are typed in from 4.2.1 and 5.3.1. `run_experiment.py` compares it against the transcribed test vectors in `ep001/data/*.csv` (every row carries URL and page/clause). Libraries are used only as cross-checks: Python hashlib/hmac, PyOTP 2.12.5, Node v22 crypto (`crosscheck_node.js`).
**Run command:** `cd ep001/experiment && python3 -I run_experiment.py` (Python 3.13). Raw output: `ep001/experiment/output/raw_output.txt`, `results.json`, `node_crosscheck.txt`, `no_network_run.txt`.

**Results (from raw_output.txt):**
| Check | Result |
|---|---|
| Our SHA-1/256/512 vs hashlib, 303 messages each (3 fixed and 300 random) | 303/303 identical for all three |
| Derived constants | K256[0]=428a2f98, H256[0]=6a09e667, K512[0]=428a2f98d728ae22, H512[0]=6a09e667f3bcc908. H256[0] and H512[0] match the values FIPS 180-4 5.3.3/5.3.5 print, as returned by the fetch tool. |
| Our HMAC vs Python hmac, 100 key/message pairs per hash | 100/100 for all three |
| RFC 4648 Base32 vectors | 7/7 match |
| Key-URI example decodes to "Hello!"+DEADBEEF | match (bytes 48656c6c6f21deadbeef) |
| RFC 4226 s.5.4 truncation example | offset 10, 50ef7f19, 872921: 3/3 match |
| RFC 4226 Appendix D, counts 0-9 (HMAC, truncated hex, decimal, HOTP) | 40/40 match |
| RFC 6238 Appendix B, 18 rows (UTC time, T hex, TOTP), with 20/32/64-byte seeds | 54/54 match |
| **Did not match:** Appendix B with the single 20-byte secret named in the RFC text | 6 match (all SHA1), 12 do not (every SHA256 and SHA512 row), e.g. t=59 SHA256: ours 32247374 vs table 46119246. Explained by Verified erratum 2866 (claim 16). |
| Total spec comparisons | 105 matched, 0 did not (with corrected seeds) |
| PyOTP cross-check | same demo code; agrees with Appendix D. PyOTP printed "InsecureSecretWarning: Loaded a 80-bit OTP secret. Use a secret of at least 128 bits." for the wiki's example secret |
| Node crypto cross-check | T=59914080, same HMAC, offset 8, code 198885 |
| No internet | inside a network namespace with no route (`unshare -n`), a connection attempt failed with "[Errno 101] Network is unreachable" and the generator still produced 198885 |

**Worked code for on-screen (secret JBSWY3DPEHPK3PXP, 2026-12-16 12:00:07 UTC):** Unix time 1797422407; T = 59914080 = 0x0000000003923760; HMAC-SHA1 = 3df7f498dc194bc7e9b0de2547ba046256f99038; last byte 0x38, so offset 8; bytes e9b0de25, top bit dropped gives 1773198885; mod 10^6 = **198885**. The previous step gives 917365 and the next gives 676848.

**Window behaviour (our validator: current step plus one back, per RFC 6238 s.5.2):** a code made 25 s into a step was accepted up to 34 s later and rejected at 35 s. With the phone clock slow by 40 s it was accepted (offset −1). With the phone clock fast by 20 s it was rejected, because this validator looks back only. This is a property of the window we chose, not a claim about any real service.

## Why it was designed this way, and where it fails
- **Designed for no connection and cheap hardware:** RFC 4226 s.4 targets "low-cost hardware that may provide minimal user interface capabilities", and R3 requires it to work on tokens with no numeric input. Time replaces the counter so codes expire quickly (RFC 6238 Abstract, paraphrased).
- **Interoperability:** the RFC 4226 Abstract says "a common and shared algorithm will facilitate adoption of two-factor authentication on the Internet." Any app can serve any site.
- **30 seconds is a trade-off:** a longer step is easier for users, and RFC 6238 s.5.2 says it also gives an attacker a longer window.
- **Where it fails (as the specs state):** it depends on clocks (s.6 drift limits); the shared secret sits on the server and must be stored securely (RFC 6238 s.5.1), and anyone holding a copy can make valid codes (follows from claim 2); a six-digit code can be guessed, so servers must throttle (RFC 4226 s.6, s.7.3). Where vendor documentation departs from the spec: the wiki says Google Authenticator ignores the algorithm and period parameters, and its own example secret is 80 bits against a 128-bit MUST (claims 19, 20).
- **Channel rule:** explain the mechanism only. Do not describe attacks beyond the RFC's own one-line statements on brute force and throttling.

## What the sources do not tell us
- Which algorithm, digit count and secret length any particular site or app actually uses today. The wiki page is undated and its repository may be old.
- How real services size their acceptance windows or throttling, or whether they keep the single-use rule.
- How a phone keeps its own clock accurate (out of scope; possible future NTP episode).
- How common TOTP is compared with SMS codes or passkeys. No usage data was gathered.

## Claims not verified (the script must not use them)
- Any statement that a "common belief" exists about authenticator apps needing the internet.
- That current Google Authenticator versions still ignore the algorithm/period parameters (the wiki says "Currently" with no date).
- The exact FIPS 180-4 page numbers. They are from the fetch tool, not checked against the PDF.
- Exact wording of RFC 6238 s.5.2 single-use and s.6 drift sentences. The fetch tool paraphrased them; quote them on screen only after checking the live text.
- Erratum 5132 is "Reported", not verified. Cite 2866 only.
- Anything about Microsoft Authenticator, Authy, or other apps' behaviour.

## Checklist lines that apply (policy-rulebook Part A)
1 (own teaching and an experiment, not templated), 2 (not a reading: own code and output), 3 and 4 (own diagrams, own code, terminal output; RFC text is quoted briefly with attribution; no app screenshots or logos needed, and if any phone UI is drawn it must be generic), 5 (music licence if used), 6 (no realistic synthetic imagery planned, so answer No unless that changes), 7 (AI narration note in the description), 10 (title matches: "built one from the specification" is true), 11 (not made for kids), 12 (security topic framed as how it works, no attack instructions), 17 (sources in description), 20/21 (channel level). Not applicable: 8, 9, 13, 14, 15, 16, 18, 19. Line 18 applies only if an affiliate link is added. The secret shown on screen is the public wiki example, not a real account secret.
