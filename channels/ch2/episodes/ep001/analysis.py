"""ch2 ep001: Do girls stay in school after Class 10? State-level analysis.

Inputs (all transcribed from official tables, source URL on every row):
  data/udise_girls_secondary_ger_dropout.csv          MoE, RS USQ 538 annexure (UDISE+ 2022-23..2024-25), girls, Class 9-10
  data/udise_dropout_secondary_by_sex_2024_25.csv     MoE, RS USQ 3723 annexure (UDISE+ 2024-25), boys/girls/total, Class 9-10
  data/udise_dropout_secondary_overall_girls_2024_25.csv  MoE, LS USQ 5964 annexure (cross-check only)
  data/udise_ger_all_students_sec_hs.csv              MoE, RS USQ 536 annexure (UDISE+), all students, Class 9-10 and 11-12
  data/rbi_udise_ger_nep_secondary_9to12_by_sex_2024_25.csv  RBI HSIS Table 1 (UDISE+ 2024-25), Class 9-12 by sex
  data/rbi_per_capita_nsdp_current.csv                RBI HSIS Table 9 (NSO), per capita NSDP current prices

Run:  python3 analysis.py   (from the ep001 folder)
"""
import os
import pandas as pd
from scipy.stats import spearmanr, pearsonr

D = os.path.join(os.path.dirname(os.path.abspath(__file__)), "data")
rd = lambda f: pd.read_csv(os.path.join(D, f))

girls = rd("udise_girls_secondary_ger_dropout.csv")
dsex = rd("udise_dropout_secondary_by_sex_2024_25.csv")
dchk = rd("udise_dropout_secondary_overall_girls_2024_25.csv")
gall = rd("udise_ger_all_students_sec_hs.csv")
nep = rd("rbi_udise_ger_nep_secondary_9to12_by_sex_2024_25.csv")
inc = rd("rbi_per_capita_nsdp_current.csv")
inc["state"] = inc["state"].replace({"India (per capita NNI)": "India"})

def line(t=""): print(t)

# ---------- 0. consistency checks between sources ----------
line("== 0. Cross-checks between official tables ==")
m = dsex.merge(dchk, on="state", suffixes=("", "_chk")).merge(girls[["state", "dropout_sec_girls_2024_25"]], on="state", suffixes=("", "_538"))
bad = m[(m.dropout_sec_girls_2024_25 != m.dropout_sec_girls_2024_25_chk) |
        (m.dropout_sec_total_2024_25 != m.dropout_sec_overall_2024_25) |
        (m.dropout_sec_girls_2024_25 != m.dropout_sec_girls_2024_25_538)]
line(f"Rows compared across RSUQ3723 / LSUQ5964 / RSUQ538: {len(m)}; mismatches: {len(bad)}")
if len(bad): line(bad[["state"]].to_string())

# ---------- 1. National picture ----------
line("\n== 1. National picture, Class 9-10 dropout (UDISE+) ==")
ind = dsex[dsex.state == "India"].iloc[0]
line(f"2024-25 dropout: boys {ind.dropout_sec_boys_2024_25}%, girls {ind.dropout_sec_girls_2024_25}%, total {ind.dropout_sec_total_2024_25}%")
gi = girls[girls.state == "India"].iloc[0]
line(f"Girls dropout trend: 2022-23 {gi.dropout_sec_girls_2022_23}% -> 2023-24 {gi.dropout_sec_girls_2023_24}% -> 2024-25 {gi.dropout_sec_girls_2024_25}%")
st = dsex[dsex.state != "India"].copy()
st["gap_boys_minus_girls"] = st.dropout_sec_boys_2024_25 - st.dropout_sec_girls_2024_25
line(f"States/UTs where girls' dropout is LOWER than boys': {(st.gap_boys_minus_girls > 0).sum()} of {len(st)}")
line("Exceptions (girls >= boys): " + ", ".join(st[st.gap_boys_minus_girls <= 0].state))

# ---------- 2. Dropout vs enrolment: does low dropout mean girls are in school? ----------
line("\n== 2. Girls 2024-25, Class 9-10: dropout vs GER ==")
g = girls[girls.state != "India"][["state", "ger_sec_girls_2024_25", "dropout_sec_girls_2024_25"]]
r, p = spearmanr(g.ger_sec_girls_2024_25, g.dropout_sec_girls_2024_25)
line(f"Spearman rho (GER vs dropout, {len(g)} States/UTs): {r:.2f} (p={p:.2f})")
line("Lowest 5 girls' dropout, with their girls' GER:")
line(g.nsmallest(5, "dropout_sec_girls_2024_25").to_string(index=False))
line("Lowest 5 girls' GER (Class 9-10), with their dropout:")
line(g.nsmallest(5, "ger_sec_girls_2024_25").to_string(index=False))

# ---------- 3. After Class 10: the step down from 9-10 to 11-12 ----------
line("\n== 3. All students: GER Class 9-10 vs Class 11-12, 2024-25 (RS USQ 536) ==")
a = gall.copy()
a["drop_9_10_to_11_12_pts"] = a.ger_sec_all_2024_25 - a.ger_hs_all_2024_25
line(a[a.state == "India"][["state", "ger_sec_all_2024_25", "ger_hs_all_2024_25", "drop_9_10_to_11_12_pts"]].to_string(index=False))
line("Largest step-downs (percentage points):")
line(a[a.state != "India"].nlargest(6, "drop_9_10_to_11_12_pts")[["state", "ger_sec_all_2024_25", "ger_hs_all_2024_25", "drop_9_10_to_11_12_pts"]].to_string(index=False))

# ---------- 4. Girls in Class 11-12: derived estimate ----------
# UDISE+ publishes Class 9-12 GER by sex (RBI table) and Class 9-10 GER for girls (MoE).
# If the 14-15 and 16-17 age populations are about equal, GER(9-12) ~ mean(GER 9-10, GER 11-12),
# so GER(11-12) ~ 2*GER(9-12) - GER(9-10). Validate on ALL students first, where all three are published.
nn = nep[nep.state != "India"]
line(f"\nGirls' Class 9-12 GER above boys' (RBI/UDISE+ 2024-25): {(nn.ger_9to12_girls_2024_25 > nn.ger_9to12_boys_2024_25).sum()} of {len(nn)}; "
     "exceptions: " + ", ".join(nn[nn.ger_9to12_girls_2024_25 <= nn.ger_9to12_boys_2024_25].state))
line("\n== 4. Method check: does 9-12 GER equal the mean of 9-10 and 11-12 GER? (all students) ==")
v = a.merge(nep, on="state")
v["approx_9_12"] = (v.ger_sec_all_2024_25 + v.ger_hs_all_2024_25) / 2
v["err"] = v.approx_9_12 - v.ger_9to12_total_2024_25
line(f"States/UTs matched: {len(v)}; mean abs error {v.err.abs().mean():.2f} pts; max abs error {v.err.abs().max():.2f} pts ({v.loc[v.err.abs().idxmax(), 'state']})")
line(f"India: published 9-12 total {v[v.state=='India'].ger_9to12_total_2024_25.iloc[0]}, mean of 9-10 and 11-12 = {v[v.state=='India'].approx_9_12.iloc[0]:.2f}")
big = v[v.err.abs() > 2][["state", "approx_9_12", "ger_9to12_total_2024_25", "err"]]
line("Rows with error > 2 pts (exclude these from girls' estimate):")
line(big.to_string(index=False) if len(big) else "none")

e = girls.merge(nep, on="state")
e["girls_11_12_est"] = 2 * e.ger_9to12_girls_2024_25 - e.ger_sec_girls_2024_25
e = e[~e.state.isin(big.state)]
# RS USQ 538 shows identical girls' GER for Odisha and Tripura in all three years: suspected copy error, exclude.
e = e[~e.state.isin(["Odisha", "Tripura"])]
line("Excluded from estimate: Odisha, Tripura (identical girls' GER rows in RS USQ 538, unverified)")
line("\n== 4b. Derived estimate: girls' GER Class 11-12, 2024-25 (own arithmetic, approximate) ==")
cols = ["state", "ger_sec_girls_2024_25", "ger_9to12_girls_2024_25", "girls_11_12_est"]
line(e[e.state == "India"][cols].round(1).to_string(index=False))
big_states = e[(e.state != "India")]
line("Lowest 6 (estimate):")
line(big_states.nsmallest(6, "girls_11_12_est")[cols].round(1).to_string(index=False))

# ---------- 5. Hypothesis H1: richer states keep more girls in school past Class 10 ----------
line("\n== 5. H1 test: per capita NSDP 2023-24 (RBI/NSO) vs girls' GER Class 9-12, 2024-25 ==")
h = nep.merge(inc, on="state")
h = h[h.state != "India"]
r1, p1 = spearmanr(h.pc_nsdp_2023_24_rs, h.ger_9to12_girls_2024_25)
line(f"Spearman rho, {len(h)} States/UTs: {r1:.2f} (p={p1:.3f})")
h2 = h.merge(e[["state", "girls_11_12_est"]], on="state")
r2, p2 = spearmanr(h2.pc_nsdp_2023_24_rs, h2.girls_11_12_est)
line(f"Spearman rho vs derived girls' 11-12 GER, {len(h2)} States/UTs: {r2:.2f} (p={p2:.3f})")
h["resid_rank"] = h.ger_9to12_girls_2024_25.rank() - h.pc_nsdp_2023_24_rs.rank()
line("States doing better on girls' 9-12 GER than their income rank suggests (top 4):")
line(h.nlargest(4, "resid_rank")[["state", "pc_nsdp_2023_24_rs", "ger_9to12_girls_2024_25"]].to_string(index=False))
line("...and worse (bottom 4):")
line(h.nsmallest(4, "resid_rank")[["state", "pc_nsdp_2023_24_rs", "ger_9to12_girls_2024_25"]].to_string(index=False))

# ---------- 6. Hypothesis H2: the sharp fall in girls' dropout reflects more girls staying ----------
line("\n== 6. H2 test: girls' dropout change vs girls' GER change, 2022-23 -> 2024-25 (Class 9-10) ==")
c = girls[girls.state != "India"].copy()
c["d_dropout"] = c.dropout_sec_girls_2024_25 - c.dropout_sec_girls_2022_23
c["d_ger"] = c.ger_sec_girls_2024_25 - c.ger_sec_girls_2022_23
r3, p3 = spearmanr(c.d_dropout, c.d_ger)
line(f"Spearman rho (change in dropout vs change in GER), {len(c)} States/UTs: {r3:.2f} (p={p3:.2f})")
line("Biggest falls in girls' dropout and what GER did:")
line(c.nsmallest(5, "d_dropout")[["state", "dropout_sec_girls_2022_23", "dropout_sec_girls_2024_25", "ger_sec_girls_2022_23", "ger_sec_girls_2024_25", "d_ger"]].to_string(index=False))

# ---------- 7. Side by side: Bihar and West Bengal ----------
line("\n== 7. Side by side: Bihar vs West Bengal ==")
for s in ["Bihar", "West Bengal"]:
    gg = girls[girls.state == s].iloc[0]; ds = dsex[dsex.state == s].iloc[0]
    aa = a[a.state == s].iloc[0]; nn = nep[nep.state == s].iloc[0]; ii = inc[inc.state == s].iloc[0]
    est = e[e.state == s].girls_11_12_est
    line(f"{s}: girls' dropout 9-10 {gg.dropout_sec_girls_2024_25}% (boys {ds.dropout_sec_boys_2024_25}%); "
         f"girls' GER 9-10 {gg.ger_sec_girls_2024_25}; girls' GER 9-12 {nn.ger_9to12_girls_2024_25}; "
         f"all-student GER 11-12 {aa.ger_hs_all_2024_25}; girls' 11-12 est {est.iloc[0]:.1f}; "
         f"per capita NSDP 2023-24 Rs {ii.pc_nsdp_2023_24_rs:,}")
