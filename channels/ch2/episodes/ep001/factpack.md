# ch2 ep001 fact pack: Do girls stay in school after Class 10?

Researcher: ch2 Topic Researcher. Prepared 16 Dec 2026. Language of this pack: English (video narration Hindi).
Episode shape: **claim check** (the claim tested: "a low dropout rate means girls are staying in school").
Based on slot 2 first topic 1 ("Which Districts Keep Girls in School After Class 10?").

**Level: state, not district.** District-level UDISE+ tables were not captured: the official source is the UDISE+ dashboard, which the fetch tool cannot read, and the parliamentary annexures used here are state-wise. Title must say "States", not "Districts". Suggested title: *10वीं के बाद लड़कियाँ स्कूल में रहती हैं? राज्यवार आँकड़े (UDISE+ 2024-25)*.

Method note: every figure below was read through the WebFetch tool from the official page or PDF (stored copies, retrieved Dec 2026) and transcribed into CSV. I did not see the raw PDFs myself. Spot-check one row per table against the live PDF before the script is locked.

## Question and three-sentence answer

**Question:** In which states do girls stay in school through and after Class 10, and is the dropout rate the right number to judge that?

**Answer:** In 2024-25 girls dropped out of Class 9-10 less than boys (9.6% vs 13.3%) in India and in 35 of 36 States/UTs, and girls' dropout fell from 15.4% in 2022-23. But the dropout rate only counts girls already enrolled: Bihar has a below-average girls' dropout rate (6.8%) and the lowest girls' Class 9-10 enrolment ratio of any State/UT (54.8). After Class 10 enrolment falls sharply everywhere (all students: GER 78.7 in Class 9-10 vs 58.4 in Class 11-12), and states with higher income per person keep more girls in Class 9-12 (Spearman rho 0.67 across 33 States/UTs), though income does not explain states like Gujarat, Sikkim or Himachal Pradesh.

## Datasets

| # | Dataset | Publisher | Data year | Link | Limitation |
|---|---|---|---|---|---|
| A1 | Girls' GER and dropout, secondary (Class 9-10), State/UT-wise, 3 years | Ministry of Education (UDISE+), Annexure to Rajya Sabha Unstarred Q 538, answered 4 Feb 2026 | 2022-23, 2023-24, 2024-25 | [RSUQ_538_en.pdf](https://www.education.gov.in/sites/upload_files/mhrd/files/parliament_annexure_en/RSUQ_538_en.pdf) | Odisha and Tripura show identical GER in all three years (suspected copy error, not verified). GER uses a projected population denominator and can exceed 100. |
| A2 | Dropout, secondary, boys/girls/total by State/UT | Ministry of Education (UDISE+), Annexure to RS Unstarred Q 3723, answered 25 Mar 2026 | 2024-25 | [RSUQ_3723_en.pdf](https://www.education.gov.in/sites/upload_files/mhrd/files/parliament_annexure_en/RSUQ_3723_en.pdf) | Dropout is computed among enrolled pupils; says nothing about children never enrolled. Formula not read today. |
| A3 | Dropout, secondary, overall and girls by State/UT (cross-check) | Ministry of Education (UDISE+), Annexure to Lok Sabha Unstarred Q 5964, answered 30 Mar 2026 | 2024-25 | [LSUQ_5964.pdf](https://www.education.gov.in/sites/upload_files/mhrd/files/parliament_annexure_en/LSUQ_5964.pdf) | Also has SC/ST columns: deliberately NOT captured or used (channel rule: no ranking of caste groups). |
| A4 | GER by level (Class 9-10 and 11-12), all students, by State/UT | Ministry of Education (UDISE+), Annexure to RS Unstarred Q 536, answered 4 Feb 2026 | 2022-23 and 2024-25 | [RSUQ_536_en.pdf](https://www.education.gov.in/sites/upload_files/mhrd/files/parliament_annexure_en/RSUQ_536_en.pdf) | Not split by sex. Fetch tool reported the first table's header reads "2023-24" while the continuation table reads 2024-25; year label to be checked on the PDF. |
| B1 | GER, NEP "Secondary" stage (Class 9-12), boys/girls/total by State/UT | Reserve Bank of India, Handbook of Statistics on Indian States, Table 1 (posted 11 Dec 2025); source UDISE+ 2024-25 report | 2024-25 | [RBI page](https://rbi.org.in/scripts/PublicationsView.aspx?id=23450) | Covers Class 9-12 together; Class 11-12 for girls alone is not published in what I read. Republished UDISE+ figures, so not an independent measurement of enrolment. |
| B2 | Per capita Net State Domestic Product, current prices (base 2011-12) | Reserve Bank of India, Handbook of Statistics on Indian States, Table 9 (posted 29 Aug 2025); source NSO | 2023-24 (and 2022-23) | [RBI page](https://rbi.org.in/Scripts/PublicationsView.aspx?id=23183); [XLSX](https://rbidocs.rbi.org.in/rdocs/Publications/DOCs/09T_2908202582956A1D380840F5870B18841EEEF815.XLSX) | No values for Ladakh, Lakshadweep, DNH&DD. Income year (2023-24) is one year before the school year (2024-25). Average income per person, not household income of pupils. India row is per capita NNI, not NSDP. |

The second dataset (B2, a different publisher and a different survey: state accounts from NSO) is what each explanation is tested against. B1 is the same UDISE+ source, republished by RBI.

## Numbered claims

All figures are percentages unless stated. "GER" = Gross Enrolment Ratio. Data year in brackets on every figure; it must appear on screen.

| # | Claim | Figure | Period | Source and reference |
|---|---|---|---|---|
| 1 | Secondary (Class 9-10) dropout rate, India | boys 13.3, girls 9.6, total 11.5 | 2024-25 | A2, India row |
| 2 | Girls' secondary dropout rate, India, three years | 15.4 → 12.6 → 9.6 | 2022-23, 2023-24, 2024-25 | A1, India row |
| 3 | Girls' dropout is below boys' in 35 of 36 States/UTs; exception Lakshadweep (girls 5.0, boys 3.2) | count from A2 | 2024-25 | A2; count in analysis.py section 1 |
| 4 | Girls' GER, Class 9-10, India | 80.2 | 2024-25 | A1, India row |
| 5 | Bihar: girls' GER Class 9-10 54.8 (lowest of 36 States/UTs); girls' dropout 6.8 (India 9.6) | 54.8; 6.8 | 2024-25 | A1, Bihar row |
| 6 | Uttar Pradesh: girls' GER Class 9-10 64.3 (second lowest); girls' dropout 5.1 | 64.3; 5.1 | 2024-25 | A1, UP row |
| 7 | Across 36 States/UTs, girls' dropout and girls' GER (Class 9-10) are barely related | Spearman rho -0.17, p = 0.31 | 2024-25 | Own calculation on A1 (analysis.py section 2) |
| 8 | All students, India: GER Class 9-10 78.7, Class 11-12 58.4, a step-down of 20.3 points | 78.7; 58.4 | 2024-25 (year label: see A4 limitation) | A4, India row |
| 9 | Largest step-downs from Class 9-10 to 11-12 (all students): West Bengal 99.4 → 51.5; Meghalaya 86.2 → 39.7; Mizoram 95.5 → 53.9; Karnataka 101.3 → 61.4 | as stated | 2024-25 | A4 |
| 10 | Girls' GER, Class 9-12 (NEP secondary stage), India: girls 70.5, boys 66.8 | 70.5; 66.8 | 2024-25 | B1, All India row |
| 11 | Girls' GER Class 9-12 is above boys' in 34 of 36 States/UTs; Rajasthan (girls 73.2, boys 75.1) and Uttar Pradesh (60.8 vs 61.0) are the exceptions | as stated | 2024-25 | B1; count in analysis.py section 3 |
| 12 | Method check: the published Class 9-12 GER equals the average of Class 9-10 and 11-12 GER to within 1.0 point in all 37 rows (mean error 0.16), all students | India 68.5 published vs 68.55 computed | 2024-25 | Own calculation on A4 and B1 (section 4) |
| 13 | DERIVED ESTIMATE, not a published figure: girls' GER Class 11-12, India about 61 (60.8) = 2 x 70.5 - 80.2 | ~61 | 2024-25 | Own arithmetic on A1 + B1, valid only under claim 12's check; must be called "अनुमान" on screen |
| 14 | DERIVED ESTIMATE: lowest girls' Class 11-12 GER: Bihar ~40, Nagaland ~42, Meghalaya ~45, Arunachal Pradesh ~46, Jammu and Kashmir ~46, Assam ~47 | as stated | 2024-25 | Own arithmetic, section 4b (Odisha and Tripura excluded) |
| 15 | Per capita NSDP at current prices: Bihar Rs 60,180; West Bengal Rs 1,49,515; All-India per capita NNI Rs 1,88,892 | as stated | 2023-24 | B2 |
| 16 | H1 test: states with higher per capita NSDP have higher girls' Class 9-12 GER | Spearman rho 0.67, p < 0.001, 33 States/UTs | NSDP 2023-24 vs GER 2024-25 | Own calculation on B1 + B2 (section 5) |
| 17 | Doing better than income rank predicts: Himachal Pradesh (96.5), Puducherry (103.5), Meghalaya (72.7), Punjab (89.0). Doing worse: Sikkim (63.7 with Rs 5,87,743, the highest income), Gujarat (61.4 with Rs 2,97,722), Arunachal Pradesh (59.4), Nagaland (54.8) | girls' 9-12 GER; per capita NSDP | 2024-25; 2023-24 | Own rank comparison, section 5 |
| 18 | H2 test: across States/UTs, the change in girls' dropout (2022-23 to 2024-25) is not matched by a change in girls' GER | rho -0.12, p = 0.49 | 2022-23 to 2024-25 | Own calculation on A1 (section 6) |
| 19 | Bihar girls' dropout fell 28.8 → 6.8 while girls' GER fell 67.9 → 54.8. Jharkhand dropout fell 25.5 → 2.4 while GER rose 63.3 → 75.8 | as stated | 2022-23 vs 2024-25 | A1 |
| 20 | Side by side: West Bengal girls' dropout 16.7 (boys 23.4), girls' GER Class 9-10 104.8, Class 9-12 80.6; Bihar girls' dropout 6.8 (boys 7.0), GER 9-10 54.8, 9-12 47.6 | as stated | 2024-25 | A1, A2, B1 |

## Hypotheses (label as hypotheses in the script)

| # | Hypothesis | Tested against | Result |
|---|---|---|---|
| H1 | Richer states keep more girls in school through Class 12 | B2, per capita NSDP 2023-24 (RBI/NSO) | Consistent: rho 0.67. Correlation only; Sikkim, Gujarat break the pattern. Not a cause. |
| H2 | The big falls in girls' dropout since 2022-23 mean more girls are staying in school | A1 GER over the same years (and B1 for 2024-25 level) | Not supported: dropout changes and GER changes are unrelated (rho -0.12). Bihar's dropout fell while enrolment fell. A change in how UDISE+ counts pupils is a possible reason; **not verified**, do not state it as fact. |
| H3 | Low dropout means high enrolment | A1 GER vs dropout, same year | Not supported (rho -0.17). Bihar and UP: low dropout, lowest enrolment. |

## Charts the video should show (no maps)

1. **Opening chart (0:00):** grouped horizontal bar, two bars per state for 2024-25: girls' dropout Class 9-10 (A1) and girls' GER Class 9-10 (A1). Sorted by GER. Highlight Bihar and Uttar Pradesh (low on both) and West Bengal (high on both). Footer: "UDISE+ 2024-25, Ministry of Education".
2. **National picture:** line chart, x = year (2022-23, 2023-24, 2024-25), y = girls' dropout Class 9-10, India (15.4, 12.6, 9.6). Add 2024-25 boys' point 13.3 as a single labelled dot.
3. **Boys vs girls:** dot plot (dumbbell), one row per State/UT, boys' and girls' dropout 2024-25 (A2). Highlight Lakshadweep as the only row where girls are higher, and West Bengal (largest gap of the big states, 23.4 vs 16.7).
4. **After Class 10:** slope chart, left axis GER Class 9-10, right axis GER Class 11-12, all students 2024-25 (A4). All states in grey; highlight India, West Bengal, Meghalaya, Kerala (98.7 → 89.5, small fall) for contrast. On-screen note: "सभी छात्र, लड़के-लड़कियाँ अलग नहीं".
5. **Method box:** simple table showing India 9-10 = 78.7, 11-12 = 58.4, average 68.55, published 9-12 = 68.5; then girls' 2 x 70.5 - 80.2 ≈ 61 labelled "अनुमान (estimate)".
6. **H1 test:** scatter plot, x = per capita NSDP 2023-24 (Rs, log scale optional, say so if used), y = girls' GER Class 9-12, 2024-25. 33 points. Label Bihar, West Bengal, Kerala, Himachal Pradesh, Sikkim, Gujarat. Caption "rho = 0.67; correlation, not cause".
7. **H2 test:** scatter, x = change in girls' dropout 2022-23 to 2024-25, y = change in girls' GER same period. Label Bihar (-22.0, -13.1) and Jharkhand (-23.1, +12.5).
8. **Side by side (5:30 slot):** two-column card, Bihar vs West Bengal, with the six figures in claim 20 plus per capita NSDP (claim 15).

## What the sources do not tell us

- Why any girl left school. No reason-for-dropout data was used.
- District figures. Not captured; state averages hide district differences.
- Girls' Class 11-12 GER by state as a published figure (only derived here).
- Exactly how UDISE+ computes the dropout rate, and whether its method or coverage changed between 2022-23 and 2024-25.
- Children who never enrolled, or study in unrecognised schools or through open schooling (coverage not checked).
- Whether GER above 100 reflects over-age pupils, cross-state enrolment or population projection error, for any specific state.
- Household income of the pupils; per capita NSDP is a state average and includes non-household income.

## Could not verify (the script must not use these)

- Why Bihar's and Jharkhand's girls' dropout fell so sharply (any explanation, including a data-method change).
- Odisha and Tripura girls' GER rows in A1 (identical across all three years). Do not show either state's girls' GER.
- The year label of A4's first table (fetch tool read "2023-24" in one header). Treat A4 as 2024-25 only after a human checks the PDF.
- NFHS-5 / NFHS-6 state figures on early marriage and women's schooling: official state fact sheets could not be fetched (dhsprogram copies only returned the contents page; nhm.gov.in unreachable; no official NFHS-6 link found). Not used.
- RBI GER table PDF (blocked by a captcha); figures read from the RBI HTML page instead.

## Checklist lines that apply (policy-rulebook Part A)

- 1 (own argument: own calculations, method check, two hypothesis tests), 2 (not a reading of a report), 3, 4 (charts drawn by us; log fonts), 5 (music licence), 6 (no realistic synthetic scenes expected; answer No unless that changes), 7 (AI narration note), 8, 9 (narrator not an expert persona), 10 (title must say states, not districts; no government styling or emblem), 11 (not made for kids: general audience), 12 (no exploitation framing of girls), 16 (no India map used; if a map is ever added, Survey of India check needed), 17 (every figure in this pack has a source), 20, 21.
- Line 13 (health) does not apply: no health figures used. Line 15 (elections): no election content. Channel rule respected: SC/ST columns in A3 not captured, no caste or religion comparison.

## Files

- Data: `ep001/data/*.csv` (six files, source URL and table reference on every row)
- Script: `ep001/analysis.py`; output: `ep001/analysis_output.txt` (reproduced below)

## Script output (python3 analysis.py, run 16 Dec 2026)

```
== 0. Cross-checks between official tables ==
Rows compared across RSUQ3723 / LSUQ5964 / RSUQ538: 37; mismatches: 0

== 1. National picture, Class 9-10 dropout (UDISE+) ==
2024-25 dropout: boys 13.3%, girls 9.6%, total 11.5%
Girls dropout trend: 2022-23 15.4% -> 2023-24 12.6% -> 2024-25 9.6%
States/UTs where girls' dropout is LOWER than boys': 35 of 36
Exceptions (girls >= boys): Lakshadweep

== 2. Girls 2024-25, Class 9-10: dropout vs GER ==
Spearman rho (GER vs dropout, 36 States/UTs): -0.17 (p=0.31)
Lowest 5 girls' dropout, with their girls' GER:
                      state  ger_sec_girls_2024_25  dropout_sec_girls_2024_25
                 Chandigarh                  118.7                        1.1
                  Jharkhand                   75.8                        2.4
                Uttarakhand                   96.0                        3.0
                 Puducherry                  102.2                        3.1
Andaman and Nicobar Islands                   94.6                        3.5
Lowest 5 girls' GER (Class 9-10), with their dropout:
            state  ger_sec_girls_2024_25  dropout_sec_girls_2024_25
            Bihar                   54.8                        6.8
    Uttar Pradesh                   64.3                        5.1
         Nagaland                   67.2                       11.2
Jammu and Kashmir                   67.5                       12.2
   Madhya Pradesh                   68.2                       14.6

== 3. All students: GER Class 9-10 vs Class 11-12, 2024-25 (RS USQ 536) ==
state  ger_sec_all_2024_25  ger_hs_all_2024_25  drop_9_10_to_11_12_pts
India                 78.7                58.4                    20.3
Largest step-downs (percentage points):
                                   state  ger_sec_all_2024_25  ger_hs_all_2024_25  drop_9_10_to_11_12_pts
                             West Bengal                 99.4                51.5                    47.9
                               Meghalaya                 86.2                39.7                    46.5
                                 Mizoram                 95.5                53.9                    41.6
                               Karnataka                101.3                61.4                    39.9
Dadra and Nagar Haveli and Daman and Diu                104.9                68.4                    36.5
                                   Assam                 79.6                43.5                    36.1

Girls' Class 9-12 GER above boys' (RBI/UDISE+ 2024-25): 34 of 36; exceptions: Rajasthan, Uttar Pradesh

== 4. Method check: does 9-12 GER equal the mean of 9-10 and 11-12 GER? (all students) ==
States/UTs matched: 37; mean abs error 0.16 pts; max abs error 1.00 pts (Mizoram)
India: published 9-12 total 68.5, mean of 9-10 and 11-12 = 68.55
Rows with error > 2 pts (exclude these from girls' estimate):
none
Excluded from estimate: Odisha, Tripura (identical girls' GER rows in RS USQ 538, unverified)

== 4b. Derived estimate: girls' GER Class 11-12, 2024-25 (own arithmetic, approximate) ==
state  ger_sec_girls_2024_25  ger_9to12_girls_2024_25  girls_11_12_est
India                   80.2                     70.5             60.8
Lowest 6 (estimate):
            state  ger_sec_girls_2024_25  ger_9to12_girls_2024_25  girls_11_12_est
            Bihar                   54.8                     47.6             40.4
         Nagaland                   67.2                     54.8             42.4
        Meghalaya                  100.1                     72.7             45.3
Arunachal Pradesh                   72.7                     59.4             46.1
Jammu and Kashmir                   67.5                     56.8             46.1
            Assam                   89.7                     68.2             46.7

== 5. H1 test: per capita NSDP 2023-24 (RBI/NSO) vs girls' GER Class 9-12, 2024-25 ==
Spearman rho, 33 States/UTs: 0.67 (p=0.000)
Spearman rho vs derived girls' 11-12 GER, 31 States/UTs: 0.64 (p=0.000)
States doing better on girls' 9-12 GER than their income rank suggests (top 4):
           state  pc_nsdp_2023_24_rs  ger_9to12_girls_2024_25
Himachal Pradesh              234782                     96.5
      Puducherry              267124                    103.5
       Meghalaya              136948                     72.7
          Punjab              195031                     89.0
...and worse (bottom 4):
            state  pc_nsdp_2023_24_rs  ger_9to12_girls_2024_25
           Sikkim              587743                     63.7
          Gujarat              297722                     61.4
Arunachal Pradesh              220209                     59.4
         Nagaland              158730                     54.8

== 6. H2 test: girls' dropout change vs girls' GER change, 2022-23 -> 2024-25 (Class 9-10) ==
Spearman rho (change in dropout vs change in GER), 36 States/UTs: -0.12 (p=0.49)
Biggest falls in girls' dropout and what GER did:
        state  dropout_sec_girls_2022_23  dropout_sec_girls_2024_25  ger_sec_girls_2022_23  ger_sec_girls_2024_25  d_ger
    Jharkhand                       25.5                        2.4                   63.3                   75.8   12.5
        Bihar                       28.8                        6.8                   67.9                   54.8  -13.1
        Assam                       29.9                       16.7                   83.3                   89.7    6.4
      Haryana                       13.9                        4.1                   91.1                   90.2   -0.9
Uttar Pradesh                       14.4                        5.1                   67.2                   64.3   -2.9

== 7. Side by side: Bihar vs West Bengal ==
Bihar: girls' dropout 9-10 6.8% (boys 7.0%); girls' GER 9-10 54.8; girls' GER 9-12 47.6; all-student GER 11-12 38.1; girls' 11-12 est 40.4; per capita NSDP 2023-24 Rs 60,180
West Bengal: girls' dropout 9-10 16.7% (boys 23.4%); girls' GER 9-10 104.8; girls' GER 9-12 80.6; all-student GER 11-12 51.5; girls' 11-12 est 56.4; per capita NSDP 2023-24 Rs 149,515
```

## Update from review (16 Dec 2026)
The year label of UDISE+ table RS 536 was checked against the source during review and is settled as 2024-25. Any "unchecked" note on that table elsewhere in this pack or in data/ is superseded by this line.
