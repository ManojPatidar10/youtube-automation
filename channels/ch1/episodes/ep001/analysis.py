"""ch1 ep001 - IRCTC internet ticketing: one-page unit-economics sheet.
Every input is read from data/sources_log.csv (each row carries URL + page)."""
import csv, os
HERE = os.path.dirname(os.path.abspath(__file__))
rows = list(csv.DictReader(open(os.path.join(HERE, "data", "sources_log.csv"), encoding="utf-8")))
def v(item, period):
    for r in rows:
        if r["item"] == item and r["period"].startswith(period):
            return float(r["value"]), r["page_or_table"]
    raise KeyError((item, period))
CR = 1e7; LAKH = 1e5; MN = 1e6
out = []
def line(label, val, fmt, src):
    out.append((label, fmt.format(val), src))

# ---- FY2023-24: every input from the 25th Annual Report ----
rev, p1 = v("seg_rev_internet_ticketing", "FY2023-24")
prof, p2 = v("seg_profit_internet_ticketing", "FY2023-24")
tix, p3 = v("tickets_booked_online", "FY2023-24")
pax, p4 = v("passengers_eticket", "FY2023-24")
perday, p5 = v("tickets_per_day_online", "FY2023-24")
tickets = tix * LAKH
line("Internet ticketing segment revenue (Rs crore)", rev, "{:,.2f}", "AR FY24 " + p1)
line("Online tickets booked (lakh)", tix, "{:,.2f}", "AR FY24 " + p3)
line("Revenue per ticket (Rs)", rev * CR / tickets, "{:.2f}", "derived")
line("Segment profit per ticket (Rs)", prof * CR / tickets, "{:.2f}", "derived from " + p2)
line("Segment cost per ticket (Rs) = revenue - profit", (rev - prof) * CR / tickets, "{:.2f}", "derived")
line("Segment margin (%)", prof / rev * 100, "{:.1f}", "derived")
line("Revenue per passenger (Rs)", rev * CR / (pax * LAKH), "{:.2f}", "derived from " + p4)
line("Check: tickets/day x 366 days (lakh)", perday * 366, "{:,.1f}", "FY24 is a leap year; vs reported " + f"{tix:,.2f}")

# segment share of profit FY24
segs = ["catering", "railneer", "internet_ticketing", "tourism", "state_teertha"]
tot_rev = sum(v("seg_rev_" + s, "FY2023-24")[0] for s in segs)
tot_prof = sum(v("seg_profit_" + s, "FY2023-24")[0] for s in segs)
line("Ticketing share of segment revenue FY24 (%)", rev / tot_rev * 100, "{:.1f}", "derived, p.111")
line("Ticketing share of segment profit FY24 (%)", prof / tot_prof * 100, "{:.1f}", "derived, p.111")

# ---- FY2025-26 latest audited (NSE integrated filing, Rs lakh) ----
r26, _ = v("segment_revenue_internet_ticketing", "FY2025-26")
p26, _ = v("segment_result_internet_ticketing", "FY2025-26")
s26 = ["catering", "railneer", "internet_ticketing", "tourism"]
tr26 = sum(v("segment_revenue_" + s, "FY2025-26")[0] for s in s26)
tp26 = sum(v("segment_result_" + s, "FY2025-26")[0] for s in s26)
line("FY26 ticketing segment revenue (Rs crore)", r26 / 100, "{:,.2f}", "NSE filing 26 May 2026")
line("FY26 ticketing segment result (Rs crore)", p26 / 100, "{:,.2f}", "NSE filing 26 May 2026")
line("FY26 ticketing margin (%)", p26 / r26 * 100, "{:.1f}", "derived")
line("FY26 ticketing share of segment revenue (%)", r26 / tr26 * 100, "{:.1f}", "derived")
line("FY26 ticketing share of segment result (%)", p26 / tp26 * 100, "{:.1f}", "derived")
cat_r, _ = v("segment_revenue_catering", "FY2025-26"); cat_p, _ = v("segment_result_catering", "FY2025-26")
line("FY26 catering margin (%) for contrast", cat_p / cat_r * 100, "{:.1f}", "derived")
pbt26, _ = v("profit_before_tax", "FY2025-26"); un26, _ = v("unallocable_net", "FY2025-26")
line("Check: FY26 segment result + net unallocable = PBT (Rs lakh)", tp26 + un26, "{:,.2f}", f"reported PBT {pbt26:,.2f}")

# ---- The decision: fee withdrawn Nov 2016, restored Sep 2019 (prospectus) ----
out.append(("", "", ""))
for fy, label in [("FY2016-17", "FY17 (fee charged until 23 Nov 2016)"),
                  ("FY2017-18", "FY18 (no fee; MoR reimbursement Rs 800m)"),
                  ("FY2018-19", "FY19 (no fee; MoR reimbursement Rs 880m)")]:
    r, _ = v("seg_rev_internet_ticketing", fy); b, _ = v("online_rail_bookings", fy)
    line(label + ": revenue per online booking (Rs)", r * MN / (b * MN), "{:.2f}", "prospectus pp.120,126-127 (bookings 'about')")
line("FY24 (fee Rs15/30 + GST from 1 Sep 2019): revenue per ticket (Rs)", rev * CR / tickets, "{:.2f}", "AR FY24")

# ---- Bound check against posted 2019 fee rates ----
lo, _ = v("fee_rate_from_2019_upi_nonac", "from 1 Sep 2019"); hi, _ = v("fee_rate_from_2019_ac", "from 1 Sep 2019")
out.append(("", "", ""))
line("Lowest posted 2019 fee (UPI, non-AC) Rs", lo, "{:.0f}", "prospectus p.134")
line("Highest posted 2019 fee (AC, other modes) Rs", hi, "{:.0f}", "prospectus p.134; PIB 22 Nov 2019")
line("FY24 revenue per ticket as % of highest posted fee", (rev * CR / tickets) / hi * 100, "{:.0f}", "derived")

w = max(len(a) for a, _, _ in out)
print("IRCTC INTERNET TICKETING - ONE-PAGE UNIT-ECONOMICS SHEET")
print("=" * (w + 40))
for a, b, c in out:
    print(f"{a:<{w}}  {b:>12}  {c}" if a else "-" * (w + 40))
