"""Episode 1 experiment: does our from-the-spec TOTP reproduce the RFC test vectors?
Run: python3 -I run_experiment.py  (from this folder; writes output/results.json and prints a log)
"""
import warnings
warnings.simplefilter("always")
warnings.showwarning = lambda m, c, *a, **k: print(f"  LIBRARY WARNING ({c.__name__}): {m}")
import csv, json, os, random, sys, datetime
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from otp_from_spec import (sha1, sha256, sha512, hmac, b32encode, b32decode, hotp, totp,
                           time_step, verify, dynamic_truncation, K256, H256, K512, H512)

HERE = os.path.dirname(os.path.abspath(__file__))
DATA = os.path.join(HERE, "..", "data")
OUT = os.path.join(HERE, "output")
os.makedirs(OUT, exist_ok=True)
results = {}
tally = {"match": 0, "mismatch": 0}


def rows(name):
    with open(os.path.join(DATA, name)) as f:
        return list(csv.DictReader(f))


def check(label, got, want):
    ok = got == want
    tally["match" if ok else "mismatch"] += 1
    print(f"  [{'MATCH' if ok else 'MISMATCH'}] {label}: ours={got} spec={want}")
    return ok


print("=" * 70)
print("1. Hash functions written from FIPS 180-4, cross-checked against Python hashlib")
import hashlib
random.seed(2026)
msgs = [b"", b"abc", b"12345678901234567890"] + [os.urandom(random.randint(0, 300)) for _ in range(300)]
hres = {}
for name, fn, ref in (("SHA1", sha1, hashlib.sha1), ("SHA256", sha256, hashlib.sha256), ("SHA512", sha512, hashlib.sha512)):
    agree = sum(fn(m) == ref(m).digest() for m in msgs)
    hres[name] = f"{agree}/{len(msgs)}"
    print(f"  {name}: {agree}/{len(msgs)} messages identical to hashlib")
print(f"  SHA256('abc') = {sha256(b'abc').hex()}")
print(f"  derived constants: K256[0]={K256[0]:08x} K256[63]={K256[63]:08x} H256[0]={H256[0]:08x} "
      f"K512[0]={K512[0]:016x} H512[0]={H512[0]:016x}")
results["hash_crosscheck"] = hres

print("=" * 70)
print("2. HMAC from RFC 2104, cross-checked against Python hmac module")
import hmac as std_hmac
agree = {}
for alg in ("SHA1", "SHA256", "SHA512"):
    n = 0
    for m in msgs[:100]:
        key = m[:random.randint(0, 200)] or b"k"
        n += hmac(alg, key, m) == std_hmac.new(key, m, alg.lower()).digest()
    agree[alg] = f"{n}/100"
    print(f"  HMAC-{alg}: {n}/100 identical")
results["hmac_crosscheck"] = agree

print("=" * 70)
print("3. Base32 (RFC 4648 Section 10 test vectors)")
for r in rows("rfc4648_base32_vectors.csv"):
    check(f"BASE32({r['input_ascii']!r})", b32encode(r["input_ascii"].encode()), r["base32"])
uri = rows("keyuri_example.csv")[0]
dec = b32decode(uri["base32_secret"])
print(f"  Key-URI example {uri['base32_secret']} decodes to bytes {dec!r} (hex {dec.hex()})")
check("Key-URI example decodes to b'Hello!'+DEADBEEF", dec, b"Hello!" + bytes.fromhex("deadbeef"))

print("=" * 70)
print("4. RFC 4226 Section 5.4 dynamic truncation example")
ex = rows("rfc4226_sec5_4_example.csv")[0]
off, snum = dynamic_truncation(bytes.fromhex(ex["hmac_result_hex"]))
check("offset", off, int(ex["offset"]))
check("4 bytes (top bit masked)", f"{snum:08x}", ex["dbc_hex"])
check("6-digit value", snum % 10**6, int(ex["hotp"]))

print("=" * 70)
print("5. RFC 4226 Appendix D: HOTP, secret '12345678901234567890', counts 0-9")
K = b"12345678901234567890"
hotp_rows = []
for r in rows("rfc4226_appendixD.csv"):
    tr = {}
    code = hotp(K, int(r["count"]), 6, "SHA1", trace=tr)
    a = check(f"count {r['count']} HMAC", tr["hmac"], r["hmac_sha1_hex"])
    b = check(f"count {r['count']} truncated", f"{tr['snum']:08x}", r["truncated_hex"])
    c = check(f"count {r['count']} decimal", tr["snum"], int(r["truncated_decimal"]))
    d = check(f"count {r['count']} HOTP", code, r["hotp_6digit"])
    hotp_rows.append({"count": r["count"], "all_match": a and b and c and d})
results["hotp_appendixD"] = hotp_rows

print("=" * 70)
print("6. RFC 6238 Appendix B: TOTP, 8 digits, X=30, T0=0")
seeds = {"SHA1": b"12345678901234567890",
         "SHA256": b"12345678901234567890123456789012",
         "SHA512": b"1234567890123456789012345678901234567890123456789012345678901234"}
print("  6a. Keys as in the RFC's reference code: 20 / 32 / 64-byte repetitions of '1234567890'")
tot = []
for r in rows("rfc6238_appendixB.csv"):
    t = int(r["time_sec"])
    utc = datetime.datetime.fromtimestamp(t, datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%S")
    a = check(f"t={t} UTC", utc, r["utc_time"])
    b = check(f"t={t} T", f"{time_step(t):016X}", r["T_hex"])
    c = check(f"t={t} {r['mode']}", totp(seeds[r["mode"]], t, 8, r["mode"]), r["totp_8digit"])
    tot.append({"t": t, "mode": r["mode"], "all_match": a and b and c})
results["totp_appendixB"] = tot
print("  6b. Same rows using only the 20-byte secret for every mode (what the table's caption suggests)")
naive = {"match": 0, "mismatch": 0}
for r in rows("rfc6238_appendixB.csv"):
    got = totp(seeds["SHA1"], int(r["time_sec"]), 8, r["mode"])
    naive["match" if got == r["totp_8digit"] else "mismatch"] += 1
    if r["mode"] != "SHA1":
        print(f"    t={r['time_sec']} {r['mode']}: ours={got} spec={r['totp_8digit']} {'same' if got == r['totp_8digit'] else 'DIFFERENT'}")
print(f"  20-byte key everywhere: {naive}")
results["totp_appendixB_20byte_key_only"] = naive

print("=" * 70)
print("7. One code worked step by step (demo secret from the Key-URI page, fixed time)")
demo_key = dec
demo_t = int(datetime.datetime(2026, 12, 16, 12, 0, 7, tzinfo=datetime.timezone.utc).timestamp())
tr = {}
code = totp(demo_key, demo_t, 6, "SHA1", trace=tr)
print(f"  secret (Base32) {uri['base32_secret']} -> {len(demo_key)} bytes {demo_key.hex()}")
print(f"  Unix time {demo_t} (2026-12-16 12:00:07 UTC) // 30 = T = {demo_t // 30}")
print(f"  T as 8 bytes      {tr['counter_bytes']}")
print(f"  HMAC-SHA1         {tr['hmac']}")
print(f"  last byte         {tr['hmac'][-2:]} -> low 4 bits = offset {tr['offset']}")
print(f"  4 bytes at offset {tr['four_bytes']} -> mask top bit -> {tr['snum']}")
print(f"  {tr['snum']} mod 10^6 = {code}")
results["demo"] = {"t": demo_t, **tr, "code": code}

print("=" * 70)
print("8. When does the code change? (step boundaries, X=30)")
b0 = demo_t - demo_t % 30
for dt in (-1, 0, 15, 29, 30):
    t = b0 + dt
    print(f"  t = boundary{dt:+d}s  T={time_step(t)}  code={totp(demo_key, t)}")

print("=" * 70)
print("9. Validator accepting current step plus one step back (RFC 6238 Sec 5.2)")
gen = b0 + 25
c = totp(demo_key, gen)
for delay in (0, 4, 5, 34, 35, 64, 65):
    d = verify(demo_key, c, gen + delay, back=1, fwd=0)
    print(f"  code made at boundary+25s, checked {delay:>2}s later -> {'accepted at step offset ' + str(d) if d is not None else 'REJECTED'}")
print("  Clock drift on the phone, validator window back=1 fwd=0:")
for drift in (-40, -20, 0, 20, 40, 90):
    d = verify(demo_key, totp(demo_key, gen + drift), gen, back=1, fwd=0)
    print(f"  phone clock {drift:+d}s -> {'accepted (offset ' + str(d) + ')' if d is not None else 'REJECTED'}")

print("=" * 70)
print("10. Library cross-check (pyotp, independent implementation), if installed")
try:
    import pyotp
    pt = pyotp.TOTP(uri["base32_secret"])
    print(f"  pyotp demo code {pt.at(demo_t)} vs ours {code}: {'same' if pt.at(demo_t) == code else 'DIFFERENT'}")
    results["pyotp_demo_same"] = pt.at(demo_t) == code
    ok = all(pyotp.HOTP(b32encode(K).rstrip("=")).at(i) == r["hotp_6digit"] for i, r in enumerate(rows("rfc4226_appendixD.csv")))
    print(f"  pyotp agrees with RFC 4226 Appendix D: {ok}")
    results["pyotp_version"] = pyotp.__version__ if hasattr(pyotp, "__version__") else "unknown"
except ImportError:
    print("  pyotp not installed; skipped")

print("=" * 70)
print(f"TOTAL spec comparisons: {tally['match']} matched, {tally['mismatch']} did not")
results["tally"] = tally
with open(os.path.join(OUT, "results.json"), "w") as f:
    json.dump(results, f, indent=1)
