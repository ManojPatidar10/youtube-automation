# Builds data/tagged.csv from tags transcribed from WebFetch readings of official CBSE PDFs.
import csv
U = "https://cbseacademic.nic.in/web_material/SQP/ClassX_{}/MathsStandard-SQP.pdf"
MS = "https://cbseacademic.nic.in/web_material/SQP/ClassX_{}/MathsStandard-MS.pdf"
A = dict(RN="Real Numbers", PO="Polynomials", PLE="Pair of Linear Equations", QE="Quadratic Equations",
         AP="Arithmetic Progressions", TR="Triangles", CG="Coordinate Geometry", IT="Introduction to Trigonometry",
         AT="Some Applications of Trigonometry", CI="Circles", ARC="Areas Related to Circles",
         SAV="Surface Areas and Volumes", ST="Statistics", PR="Probability")
papers = {
 "2026_27": "RN PO PLE QE AP TR CG IT PR ARC SAV ST PR CG ARC ST AT PR CG PO RN TR IT ARC PR RN PO AP CI CG IT QE TR SAV AT PLE CI ST",
 "2025_26": "RN CG PLE CI IT QE ARC PR IT RN SAV QE ARC TR PR CG ST CI RN IT AP IT TR ARC CI CI RN PO IT PR PLE QE TR SAV ST AP CG AT",
 "2024_25": "PO PLE CI AP SAV IT CI PO ST CI QE IT SAV PR CG ST CG PR RN ARC RN PR IT CG CG TR QE PO IT ARC RN PLE CI AT ST AP TR SAV",
 "2023_24": "RN PO PLE QE AP CG CG TR CI CI IT IT AT ARC ARC PR PR ST SAV AP RN TR CI IT ARC RN PO PLE CI IT ST QE TR SAV ST AP CG AT",
 "2022_23": "RN QE PO PLE CG TR IT IT TR TR CI ARC SAV ST ARC ST PR IT RN CG PLE TR CI ARC IT RN PO QE IT CI PR QE TR SAV ST CG AP AT",
}
def marks(q): return 1 if q<=20 else 2 if q<=25 else 3 if q<=31 else 5 if q<=35 else 4
def sec(q): return "A" if q<=20 else "B" if q<=25 else "C" if q<=31 else "D" if q<=35 else "E"
# trig rows: (year,q): (what it asks, step marks as printed in MS (order), source ref, confidence note)
trig = {
 ("2026_27",8):("tan(A+B), tan(A-B) given; find A,B","1 (no part marks)","SQP Q8; MS Sec A",""),
 ("2026_27",17):("kite height from string length and angle","1 (no part marks)","SQP Q17",""),
 ("2026_27",23):("tan=1/sqrt5; evaluate (cosec2-sec2)/(cosec2+sec2)","1/2,1/2,1 (sum 2)","SQP Q23; MS Q23","line-to-mark pairing not printed beside lines"),
 ("2026_27",31):("(A) find error in student's simplification; (B) prove (1/(sinx+cosx))^2=sec2x/2 given 1/(sinx-cosx)=cosecx/sqrt2","B: 1/2,1,1/2,1/2,1/2 (sum 3)","SQP Q31; MS Q31","31(A) step marks not reliably read"),
 ("2026_27",35):("(A) kite distance, two elevation angles; (B) lighthouse height, two depression angles","not reliably read; 'Correct figure' line present","SQP Q35; MS Q35","figure mark: two readings disagree"),
 ("2025_26",5):("sec+tan=x; find sec-tan","1 (no part marks)","SQP Q5",""),
 ("2025_26",9):("2 sin5x=sqrt3; find x","1 (no part marks)","SQP Q9",""),
 ("2025_26",20):("assertion-reason on cosA+cos2A=1","1","SQP Q20","exponents garbled in extraction"),
 ("2025_26",22):("sin(A+B)=1, cos(A-B)=sqrt3/2; find A,B","not reliably read","SQP Q22; MS Q22",""),
 ("2025_26",29):("main: sin+cos=sqrt3 => prove tan+cot=1; OR: (cosA-sinA+1)/(cosA+sinA-1)=cosecA+cotA","not reliably read","SQP Q29; MS Q29",""),
 ("2025_26",38):("case study: India Gate elevation angles (1+1+2)","not reliably read","SQP Q38; MS Q38",""),
 ("2024_25",6):("tan=5/2; evaluate (4sin+cos)/(4sin-cos)","1","SQP Q6; MS Q6",""),
 ("2024_25",12):("3 tan 30 value","1","SQP Q12; MS Q12",""),
 ("2024_25",23):("evaluate expression in sin60, tan30, sec45","1 1/2, 1/2 (sum 2)","SQP Q23; MS Q23","expression garbled in extraction"),
 ("2024_25",29):("cos+sin=1 => prove cos-sin=+-1","1 1/2, 1, 1/2 (sum 3)","SQP Q29; MS Q29","pairing of marks to lines inferred"),
 ("2024_25",34):("balloon height, 60 then 30 deg, wind 3 m/s, eye 1.35 m","1,1,1,1 + final (sum 5)","SQP Q34; MS Q34","final-step mark not read"),
 ("2023_24",11):("sin=a/b; find cos","1","SQP Q11",""),
 ("2023_24",12):("simplify (secA+tanA)(1-sinA)","1","SQP Q12",""),
 ("2023_24",13):("6 m pole, 2sqrt3 m shadow; sun's elevation","1","SQP Q13",""),
 ("2023_24",24):("tan(A+B)=sqrt3, tan(A-B)=1/sqrt3; OR find x in 2cosec2 30 + x sin2 60 - 3/4 tan2 30 = 10","1/2 x4 (sum 2)","SQP Q24; MS Q24","MS value of B read as 45; not verified"),
 ("2023_24",30):("1+sin2=3 sin cos => prove tan=1 or 1/2","1/2,1/2,1/2,1/2,1 (sum 3)","SQP Q30; MS Q30","pairing of marks to lines not printed beside lines"),
 ("2023_24",38):("case study: bird on 80 m tree, elevation/depression","not read","SQP Q38",""),
 ("2022_23",7):("x tan60 cos60 = sin60 cot60; find x","1","SQP Q7",""),
 ("2022_23",8):("sin+cos=sqrt2; find tan+cot","1","SQP Q8",""),
 ("2022_23",18):("5 tan b=4; evaluate ratio","1","SQP Q18",""),
 ("2022_23",25):("sin(A+B)=1, cos(A-B)=sqrt3/2 find A,B; OR acute angle from (cos-sin)/(cos+sin)","not read","SQP Q25",""),
 ("2022_23",29):("prove identity in tan^3, cot^3, sec cosec (layout garbled)","not read","SQP Q29","exact form not verified"),
 ("2022_23",38):("case study: airplane at 3000sqrt3 m, elevation angles","not read","SQP Q38",""),
}
notes = {("2022_23",20):"assertion uses midpoint formula and midpoint theorem; tagged CG, could be TR",
         ("2022_23",28):"OR option tagged Pair of Linear Equations"}
rows=[]
for y,s in papers.items():
    t=s.split(); assert len(t)==38,(y,len(t))
    for i,c in enumerate(t,1):
        tr=trig.get((y,i))
        rows.append(dict(paper="CBSE SQP Class X Maths Standard (041)", session=y.replace("_","-"), q_no=i, section=sec(i),
            chapter=A[c], marks=marks(i), asks=tr[0] if tr else "", step_marks_printed=tr[1] if tr else "",
            source_sqp=U.format(y), source_ms=MS.format(y), ref=tr[2] if tr else f"SQP Q{i}",
            tag_check=("trig: two separate readings agree" if tr else "single reading")+("; "+tr[3] if tr and tr[3] else "")+("; "+notes[(y,i)] if (y,i) in notes else "")))
assert all(r["chapter"] in ("Introduction to Trigonometry","Some Applications of Trigonometry") for r in rows if (r["session"].replace("-","_"),r["q_no"]) in trig)
with open(__import__("pathlib").Path(__file__).resolve().parents[1] / "data" / "tagged.csv","w",newline="") as f:
    w=csv.DictWriter(f,fieldnames=list(rows[0])); w.writeheader(); w.writerows(rows)
print(len(rows),"rows")
