"""ch3 ep001: Trigonometry 'prove that' questions in CBSE Class X Maths Standard sample papers.
Input: data/tagged.csv (5 official SQPs, 2022-23 to 2026-27, 38 questions each).
Run: python3 analysis.py"""
import csv, collections, os
import sympy as sp
HERE=os.path.dirname(os.path.abspath(__file__))
rows=list(csv.DictReader(open(os.path.join(HERE,"data","tagged.csv"))))
UNIT={"Real Numbers":"I Number Systems","Polynomials":"II Algebra","Pair of Linear Equations":"II Algebra",
 "Quadratic Equations":"II Algebra","Arithmetic Progressions":"II Algebra","Coordinate Geometry":"III Coordinate Geometry",
 "Triangles":"IV Geometry","Circles":"IV Geometry","Introduction to Trigonometry":"V Trigonometry",
 "Some Applications of Trigonometry":"V Trigonometry","Areas Related to Circles":"VI Mensuration",
 "Surface Areas and Volumes":"VI Mensuration","Statistics":"VII Statistics & Probability","Probability":"VII Statistics & Probability"}
# Curriculum 2026-27 unit marks (Maths_SecP1X_2026-27.pdf)
CURR={"I Number Systems":6,"II Algebra":20,"III Coordinate Geometry":6,"IV Geometry":15,"V Trigonometry":12,"VI Mensuration":10,"VII Statistics & Probability":11}
sessions=sorted({r["session"] for r in rows})
print(f"Papers in dataset: {len(sessions)} ({', '.join(sessions)}); questions: {len(rows)}")
print("\n1) Marks per unit in each paper vs curriculum unit marks")
tab=collections.defaultdict(lambda: collections.Counter())
for r in rows: tab[r["session"]][UNIT[r["chapter"]]]+=int(r["marks"])
print(f"{'Unit':32}"+"".join(f"{s:>9}" for s in sessions)+"  curric")
for u in CURR: print(f"{u:32}"+"".join(f"{tab[s][u]:>9}" for s in sessions)+f"{CURR[u]:>8}")
print(f"{'Total':32}"+"".join(f"{sum(tab[s].values()):>9}" for s in sessions))
mism=[s for s in sessions if any(tab[s][u]!=CURR[u] for u in CURR)]
print("Papers whose unit totals differ from 2026-27 curriculum weights:",mism or "none")
print("\n2) Trigonometry questions per paper (count, marks, by section)")
trig=[r for r in rows if UNIT[r["chapter"]]=="V Trigonometry"]
for s in sessions:
    t=[r for r in trig if r["session"]==s]
    by=collections.Counter(); 
    for r in t: by[r["section"]]+=int(r["marks"])
    print(f"{s}: {len(t)} questions, {sum(int(r['marks']) for r in t)} marks; by section "+", ".join(f"{k}:{v}" for k,v in sorted(by.items())))
print(f"All 5 papers: {len(trig)} trig questions out of {len(rows)}; {sum(int(r['marks']) for r in trig)} of {sum(int(r['marks']) for r in rows)} marks")
print("\n3) The 3-mark Section C trigonometry question in each paper")
for r in trig:
    if r["section"]=="C": print(f"{r['session']} Q{r['q_no']}: {r['asks']} | step marks printed: {r['step_marks_printed']}")
print("\n4) Worked solutions checked in code")
th,x=sp.symbols('theta x',real=True)
# Example 1: SQP 2024-25 Q29: cos+sin=1 => cos-sin=+-1
sols=sp.solve(sp.Eq(sp.cos(th)+sp.sin(th),1),th)
lhs=sp.expand((sp.cos(th)+sp.sin(th))**2+(sp.cos(th)-sp.sin(th))**2)
print("E1 (2024-25 Q29): (c+s)^2+(c-s)^2 simplifies to", sp.simplify(lhs))
print("   solutions of cos+sin=1 in solver's range:",sols,"-> cos-sin =",[sp.simplify(sp.cos(a)-sp.sin(a)) for a in sols])
# Example 2: SQP 2023-24 Q30: 1+sin^2 = 3 sin cos => tan = 1 or 1/2
t=sp.symbols('t')
quad=sp.expand((1+sp.sin(th)**2-3*sp.sin(th)*sp.cos(th))/sp.cos(th)**2)
quad_t=sp.expand(quad.subs(sp.sin(th),t*sp.cos(th))).subs(1/sp.cos(th)**2,1+t**2)  # sec^2 = 1+tan^2
print("E2 (2023-24 Q30): dividing by cos^2 and putting tan=t gives", sp.factor(sp.expand(quad_t)),"= 0")
roots=sp.solve(2*t**2-3*t+1,t); print("   roots:",roots)
for rt in roots:
    a=sp.atan(rt); print(f"   back-substitute tan={rt}: 1+sin^2-3 sin cos =",sp.simplify(1+sp.sin(a)**2-3*sp.sin(a)*sp.cos(a)))
# Example 3: SQP 2026-27 Q31(B)
a=sp.atan(1/(1-sp.sqrt(2)))  # sin x - cos x = sqrt2 sin x  <=> tan x = 1/(1-sqrt2)
g=sp.N(1/(sp.sin(a)-sp.cos(a)) - 1/sp.sin(a)/sp.sqrt(2)); c=sp.N((1/(sp.sin(a)+sp.cos(a)))**2 - 1/sp.cos(a)**2/2)
print(f"E3 (2026-27 Q31B): at tan x = 1/(1-sqrt2): given-condition residual {g:.1e}, claim residual {c:.1e}")
# Example 4: SQP 2026-27 Q23
T=1/sp.sqrt(5); cs2=1+1/T**2; s2=1+T**2
print("E4 (2026-27 Q23): (cosec2-sec2)/(cosec2+sec2) =",sp.nsimplify((cs2-s2)/(cs2+s2)))
# Example 5: tan(A+B)=sqrt3, tan(A-B)=1/sqrt3 (2026-27 Q8, 2023-24 Q24)
A,B=sp.symbols('A B'); print("E5 (A+B=60, A-B=30):",sp.solve([A+B-60,A-B-30],[A,B]))
# Check 6: condition in 2025-26 Q29 (as read): sin+cos = sqrt3. Max of sin+cos:
mx=sp.maximum(sp.sin(th)+sp.cos(th),th,sp.Interval(0,2*sp.pi))
print(f"C6 (2025-26 Q29 as read): max of sin+cos = {mx} = {sp.N(mx):.4f}; sqrt3 = {sp.N(sp.sqrt(3)):.4f}; reachable: {bool(mx>=sp.sqrt(3))}")
print("   2022-23 Q8 uses sin+cos=sqrt2 (reachable at 45 deg): tan+cot at 45 =",sp.tan(sp.pi/4)+sp.cot(sp.pi/4))
