# ch3 ep001 fact pack: Trigonometry "prove that" questions and where the step marks sit

Channel 3 (CBSE Class 10 exam strategy, Hinglish narration; fact pack in English). Researched 16 December 2026.
Topic chosen from slot 3 first_topics: **"Trigonometry Proofs: Where the Step Marks Are, From CBSE's Own Marking Schemes"**. I picked it because it rests most fully on what I could read. The sample-paper marking schemes print the mark entries for these questions, and every proof can be checked in code.

## 0. Read this first: what the sources are, and what they are not
- **Read.** I read five official CBSE Sample Question Papers (SQPs) for Class X Mathematics Standard (041), sessions 2022-23 to 2026-27, plus their marking schemes (MS). Read here means read through WebFetch. All are on cbseacademic.nic.in. Full list with links: `data/sources-log.md`.
- **Not read: real board-exam papers.** CBSE publishes the 2024, 2025 and 2026 board papers and marking schemes only as ZIP archives on cbse.gov.in. WebFetch returns "[binary data]" for these, and the shell is blocked from that host. So **none of the questions below come from a board exam.** All of them come from CBSE's own official sample papers. The script must call them "CBSE sample paper" questions, never "board exam" or "PYQ" questions. Coaching-site copies were not used.
- **Tool limit.** WebFetch returns a model's reading of a stored copy of each PDF, not the raw text. Chapter tags for trigonometry questions were confirmed by two separate readings. Tags for other questions come from a single reading. For step marks, the tool reliably reads how many mark entries are printed and what they are, but it often cannot say which working line each entry sits beside. Where the pairing is my inference, I say so.

## 1. Question and three-sentence answer
**Question:** How much of the Class 10 Maths Standard paper is trigonometry, what does the 3-mark "prove that" question look like, and how does CBSE's own marking scheme split its marks?

**Answer:** In all five official Maths Standard sample papers from 2022-23 to 2026-27, trigonometry carries exactly 12 of the 80 marks. That matches the 12 marks the 2026-27 curriculum gives Unit V. Every one of the five papers has exactly one 3-mark Section C trigonometry question that asks the student to prove a result (in 2026-27 this is option B; option A is spotting the error in a student's working). Where the marking scheme could be read, it prints those 3 marks as three to five separate entries of ½, 1 or 1½, never as a single mark for the final line.

## 2. Numbered claims
| # | Claim (exact figure) | Period | Source | Page / clause |
|---|---|---|---|---|
| 1 | Class X Maths: Unit V Trigonometry = 12 of 80 marks. Other units: Number Systems 6, Algebra 20, Coordinate Geometry 6, Geometry 15, Mensuration 10, Statistics & Probability 11. Internal assessment 20. | 2026-27 | [Curriculum 2026-27](https://cbseacademic.nic.in/web_material/CurriculumMain27/SecPart1/Maths_SecP1X_2026-27.pdf) | Class X course structure table |
| 2 | The syllabus line on identities: "Proof and applications of the identity sin2A + cos2A = 1." and "Only simple identities to be given." (the "2" is a lost superscript: sin²A + cos²A) | 2026-27 (same in 2025-26) | [Curriculum 2026-27](https://cbseacademic.nic.in/web_material/CurriculumMain27/SecPart1/Maths_SecP1X_2026-27.pdf); [2025-26](https://www.cbseacademic.nic.in/web_material/CurriculumMain26/Sec/Maths_Sec_2025-26.pdf) | Unit V, Trigonometric Identities |
| 3 | Standard paper design: Remembering/Understanding 43 marks (54%), Applying 19 (24%), Analysing/Evaluating/Creating 18 (22%). | 2026-27 | [Curriculum 2026-27](https://cbseacademic.nic.in/web_material/CurriculumMain27/SecPart1/Maths_SecP1X_2026-27.pdf) | Question paper design table |
| 4 | Each SQP has 38 questions in five sections: A 20×1, B 5×2, C 6×3, D 4×5, E 3×4 (case studies), total 80. | all 5 SQPs | e.g. [SQP 2026-27](https://cbseacademic.nic.in/web_material/SQP/ClassX_2026_27/MathsStandard-SQP.pdf) | General instructions |
| 5 | Trigonometry is 12 marks in each of the 5 SQPs. That is 28 trig questions out of 190, and 60 of 400 marks in total. Split per paper: 2022-23 A3 B2 C3 E4; 2023-24 A3 B2 C3 E4; 2024-25 A2 B2 C3 D5; 2025-26 A3 B2 C3 E4; 2026-27 A2 B2 C3 D5. | 2022-23 to 2026-27 | `data/tagged.csv`; analysis.py section 2 | own tagging |
| 6 | Each SQP has exactly one 3-mark Section C trig question with a "prove" task: 2022-23 Q29; 2023-24 Q30; 2024-25 Q29; 2025-26 Q29 (main and OR); 2026-27 Q31(B). In 2026-27 the other option, Q31(A), asks students to find the error in someone else's simplification. | same | SQPs (links in tagged.csv) | Section C |
| 7 | 2024-25 Q29: "If cosθ + sinθ = 1 , then prove that cosθ - sinθ = ±1". The MS prints three entries for it, **1½, 1, ½** (sum 3). | 2024-25 | [SQP](https://www.cbseacademic.nic.in/web_material/SQP/ClassX_2024_25/MathsStandard-SQP.pdf), [MS](https://www.cbseacademic.nic.in/web_material/SQP/ClassX_2024_25/MathsStandard-MS.pdf) | Q29 |
| 8 | 2023-24 Q30: "If 1 + sin2θ = 3sinθ cosθ , then prove that tanθ = 1 or 1/2" (sin2θ = sin²θ). The MS prints five entries for it, **½, ½, ½, ½, 1** (sum 3). | 2023-24 | [SQP](https://cbseacademic.nic.in/web_material/SQP/ClassX_2023_24/MathsStandard-SQP.pdf), [MS](https://www.cbseacademic.nic.in/web_material/SQP/ClassX_2023_24/MathsStandard-MS.pdf) | Q30 |
| 9 | 2026-27 Q31(B): "If 1/(sin x − cos x) = cosec x/√2, then prove that (1/(sin x + cos x))² = sec²x/2". The MS prints **½, 1, ½, ½, ½** (sum 3). | 2026-27 | [SQP](https://cbseacademic.nic.in/web_material/SQP/ClassX_2026_27/MathsStandard-SQP.pdf), [MS](https://cbseacademic.nic.in/web_material/SQP/ClassX_2026_27/MathsStandard-MS.pdf) | Q31(B) |
| 10 | 2026-27 MS, Section A heading: "SECTION: A (Solution of MCQs of 1 Mark each, no part marks)". | 2026-27 | [MS 2026-27](https://cbseacademic.nic.in/web_material/SQP/ClassX_2026_27/MathsStandard-MS.pdf) | Section A |
| 11 | 2026-27 Q23 (tanθ = 1/√5, evaluate (cosec²θ − sec²θ)/(cosec²θ + sec²θ)): the MS prints ½, ½, 1. The answer is 2/3 (checked in code). | 2026-27 | same SQP and MS | Q23 |
| 12 | 2026-27 general instructions: "Draw neat and clean figures wherever required. Take π = 22/7 wherever required, if not stated." "Use of calculators is not allowed." | 2026-27 | [SQP 2026-27](https://cbseacademic.nic.in/web_material/SQP/ClassX_2026_27/MathsStandard-SQP.pdf) | General Instructions (ix), (x) |
| 13 | What changed (pattern): "There is no change in the question paper design and assessment pattern for the Academic Session 2026-27." | 21-09-2026 | [Notification 132/2026](https://cbseacademic.nic.in/web_material/Notifications/2026/132_Notification_2026.pdf) | para 1 |
| 14 | What changed (exam structure): there are now two board exams in Class X. "It is mandatory for all the students to appear in the first Board examination." Students are "allowed to improve their performance in any of the three subjects out of Science, Mathematics, Social, Science and languages" (punctuation as read). Students who miss three or more subjects in the first exam cannot take the second. | Notification 31/CBSE/CE/2-Board Examination-X/2026, 14.02.2026 | [CBSE](https://www.cbse.gov.in/cbsenew/documents/Notification_Two_Board_Examinations_Class_X_14022026.pdf) | body |
| 15 | The second board exam uses the syllabus prescribed for that year's first exam. The policy was notified on 25 June 2025. (Paraphrased from a Hindi notice.) | 15.04.2026 | [CBSE notice (Hindi)](https://www.cbse.gov.in/cbsenew/documents/Notice_Examination_Reforms_15042026_HINDI.pdf) | body |
| 16 | The section structure (20/5/6/4/3 questions) and the 12 trig marks are the same in all five SQPs from 2022-23 to 2026-27. | 2022-23 to 2026-27 | `data/tagged.csv` | own tagging |

## 3. Original input, worked in python3
- Data: `ep001/data/tagged.csv`. It has 190 rows: 5 SQPs × 38 questions. Columns: paper, session, q_no, section, chapter, marks, asks, step_marks_printed, source_sqp, source_ms, ref, tag_check. Step marks are filled for the 28 trig rows only, and only where they could be read.
- Builder: `ep001/build/make_tagged.py`. Script: `ep001/analysis.py`. Output: `ep001/analysis_output.txt`.
- **The counts rest on 5 papers** (Maths Standard SQPs 2022-23, 2023-24, 2024-25, 2025-26, 2026-27). No board-exam papers are included.
- The tagging passes an internal check: in 4 of 5 papers, the unit totals equal the curriculum weights exactly. The exception is 2022-23 (Number Systems 5, Geometry 16), which points to one ambiguous tag. Q20 in that paper uses both the midpoint formula and the midpoint theorem. Trig = 12 in all five either way.

Output (run 16 Dec 2026):
```
Papers in dataset: 5 (2022-23, 2023-24, 2024-25, 2025-26, 2026-27); questions: 190
1) Marks per unit in each paper vs curriculum unit marks
Unit                              2022-23  2023-24  2024-25  2025-26  2026-27  curric
I Number Systems                        5        6        6        6        6       6
II Algebra                             20       20       20       20       20      20
III Coordinate Geometry                 6        6        6        6        6       6
IV Geometry                            16       15       15       15       15      15
V Trigonometry                         12       12       12       12       12      12
VI Mensuration                         10       10       10       10       10      10
VII Statistics & Probability           11       11       11       11       11      11
Total                                  80       80       80       80       80
Papers whose unit totals differ from 2026-27 curriculum weights: ['2022-23']
2) Trigonometry questions per paper (count, marks, by section)
2022-23: 6 questions, 12 marks; by section A:3, B:2, C:3, E:4
2023-24: 6 questions, 12 marks; by section A:3, B:2, C:3, E:4
2024-25: 5 questions, 12 marks; by section A:2, B:2, C:3, D:5
2025-26: 6 questions, 12 marks; by section A:3, B:2, C:3, E:4
2026-27: 5 questions, 12 marks; by section A:2, B:2, C:3, D:5
All 5 papers: 28 trig questions out of 190; 60 of 400 marks
4) Worked solutions checked in code
E1 (2024-25 Q29): (c+s)^2+(c-s)^2 simplifies to 2
   solutions of cos+sin=1 in solver's range: [0, pi/2] -> cos-sin = [1, -1]
E2 (2023-24 Q30): dividing by cos^2 and putting tan=t gives (t - 1)*(2*t - 1) = 0
   roots: [1/2, 1]; back-substitution of both gives 0
E3 (2026-27 Q31B): given-condition residual 0, claim residual 0
E4 (2026-27 Q23): (cosec2-sec2)/(cosec2+sec2) = 2/3
E5 (A+B=60, A-B=30): {A: 45, B: 15}
C6 (2025-26 Q29 as read): max of sin+cos = sqrt(2) = 1.4142; sqrt3 = 1.7321; reachable: False
```
(The full output, including section 3, is in `analysis_output.txt`.)

## 4. Two real past questions (CBSE sample papers), own solutions, official mark entries
Short references only. Do not show the full paper on screen.

### Q-A: SQP 2024-25, Q29 (3 marks). If cos θ + sin θ = 1, prove cos θ − sin θ = ±1
| Our step | Working | Official MS entry (order as printed) |
|---|---|---|
| 1 | (cos θ + sin θ)² + (cos θ − sin θ)² = 2(cos²θ + sin²θ) = 2 | 1½ |
| 2 | Put cos θ + sin θ = 1: 1 + (cos θ − sin θ)² = 2 | 1 |
| 3 | (cos θ − sin θ)² = 1, so cos θ − sin θ = ±1 | ½ |
Checked in code (E1): the sum of squares simplifies to 2. The two solutions θ = 0° and 90° give +1 and −1, so both signs really occur. **Pairing of entries to lines is inferred.** The MS prints 1½, 1, ½ across four working lines, and the tool could not place each one.

### Q-B: SQP 2023-24, Q30 (3 marks). If 1 + sin²θ = 3 sin θ cos θ, prove tan θ = 1 or ½
| Our step | Working | Official MS entries |
|---|---|---|
| 1 | Divide by cos²θ: sec²θ + tan²θ = 3 tan θ | ½, ½, ½, ½ printed across these steps |
| 2 | sec²θ = 1 + tan²θ, so 1 + 2tan²θ = 3 tan θ | (as above) |
| 3 | 2tan²θ − 3 tan θ + 1 = 0 | (as above) |
| 4 | (tan θ − 1)(2 tan θ − 1) = 0, so tan θ = 1 or ½ | 1 |
Checked in code (E2): the quadratic factors as (t − 1)(2t − 1). Both roots satisfy the original equation. **Order of entries as printed: ½, ½, ½, ½, 1.** The tool could not say which line each entry sits beside.

Optional third example (current paper): SQP 2026-27 Q31(B), checked in code (E3). Entries printed: ½, 1, ½, ½, ½.

## 5. Three ways the scheme withholds marks (with short quotes)
The SQP marking schemes contain **no general instructions to examiners**; the tool checked 2023-24, 2024-25, 2025-26 and 2026-27. The board-exam marking schemes that probably carry such instructions are in the unreadable ZIPs. So points 2 and 3 below are **our reading of how the marks are printed**, not a rule CBSE states. The script must say "the scheme prints marks against steps", not "examiners cut marks".
1. **MCQs give nothing for working.** "1 Mark each, no part marks" (2026-27 MS, Section A). Trig is 2 to 3 marks of Section A in each paper (claim 5). A wrong option scores zero, however good the rough work.
2. **Most of a proof's marks sit before the last line.** The 2026-27 Q31(B) entries are "½, 1, ½, ½, ½"; 2023-24 Q30 is "½, ½, ½, ½, 1". The largest single entry is 1 of 3. Our inference: an answer that jumps to the final line has no working against which the earlier entries can be given.
3. **The last ½ is for finishing exactly what was asked.** 2024-25 Q29 asks for "±1" and its final entry is ½. 2023-24 Q30 asks for "tanθ = 1 or 1/2", which needs both roots. Our inference: stopping at (cos θ − sin θ)² = 1, or giving only one root, leaves the final entry unearned. The pairing of the final entry to the final line is inferred (see section 4).

## 6. Audience setting reasoning (checklist line 11)
- YouTube: "The age of a "kid" in the United States is defined as anyone under the age of 13."
- "General audience content should be set as "not made for kids."" Not-made-for-kids content also includes "content that is intended for a teen or older audience". Source: [YouTube Help 9528076](https://support.google.com/youtube/answer/9528076), stored copy 15 Dec 2026.
- The listed factors include subject matter, with the example "educational content for preschoolers". Our subject is Class X board-exam maths. The audience is students in their final year of secondary school, plus parents and teachers. We use no child actors, toys, cartoon characters or child-directed language.
- **Decision: Not made for kids.** Not verified: the typical age of Class X students. I did not find an official CBSE age figure, so the script should not state one.

## 7. What the sources do not tell us
- Questions from actual board exams (2024 to 2026). They are unreadable here (ZIP), so the counts say nothing about board papers, only about sample papers.
- How examiners treat alternative methods, or how they mark steps. The SQP marking schemes contain no examiner instructions.
- Which exact working line each ½ sits beside. The layout was not readable.
- Whether an SQP predicts the board paper. Nothing official says so. The script must not imply it.
- Phase-1 2027 exam dates. Not checked here.

## 8. Claims I could not verify (the script must NOT use these)
1. The 2025-26 SQP Q29 condition "sinθ + cosθ = √3". Two readings (SQP and MS) say √3. sin θ + cos θ can never exceed √2 (checked in code, C6), so as read, the condition is impossible. Possible causes: a misprint, or an extraction error. **Do not mention it** unless a human opens the PDF and confirms it.
2. The 2023-24 MS Q24 answer for B. The tool read "B = 45°", but the correct value is 15° (E5). This is probably a misreading by the tool. Do not use it.
3. The 2026-27 Q35 "Correct figure" mark. Two readings disagree: 1 mark, or no mark printed.
4. The 2026-27 Q31(A) step marks, and the 2025-26 step marks for Q22, Q29 and Q38.
5. The exact form of the 2022-23 Q29 identity (exponents garbled) and of 2024-25 Q23.
6. Chapter tags for non-trig questions. These come from a single reading, and the 2022-23 Q20 tag is ambiguous.
7. Any claim about board-exam papers, examiner instructions, or students' ages.

## 9. Checklist lines that apply (policy-rulebook Part A)
1. Own teaching: a worked lesson and our own dataset; no swap-the-topic title.
2. Not a reading: only short question references, with our own solutions.
3. No clips.
4. Licences logged for any visuals.
5. Music logged.
7. AI narration stated in the description.
9. No expert persona: say "CBSE's marking scheme prints...", not "as a teacher I...".
10. Titles: no "guaranteed", "leaked" or "predicted paper"; no styling that looks like an official CBSE source; no CBSE logo.
11. Audience: not made for kids (section 6).
12. Advertiser-friendly.
17. Every claim has a source link, traced to cbseacademic.nic.in and cbse.gov.in.
20 and 21 (channel): an un-templated title, and a frequency chart under a minute.
