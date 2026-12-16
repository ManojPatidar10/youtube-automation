"""TOTP built from the specifications, with no crypto library.

Every function names the clause it implements.
  SHA-1 / SHA-256 / SHA-512 : NIST FIPS 180-4 (Aug 2015)
  HMAC                      : RFC 2104 Section 2
  Base32                    : RFC 4648 Section 6
  HOTP                      : RFC 4226 Section 5.3
  TOTP                      : RFC 6238 Section 4
Only Python built-ins are used here (int, bytes). Library cross-checks live in run_experiment.py.
"""

# ---------- helpers: primes and integer roots (to derive constants as FIPS 180-4 defines them) ----------

def first_primes(n):
    ps, k = [], 2
    while len(ps) < n:
        if all(k % p for p in ps if p * p <= k):
            ps.append(k)
        k += 1
    return ps


def iroot(x, r):
    """floor(x ** (1/r)) for big integers, by Newton's method."""
    if x < 2:
        return x
    y = 1 << ((x.bit_length() + r - 1) // r)
    while True:
        z = ((r - 1) * y + x // y ** (r - 1)) // r
        if z >= y:
            return y
        y = z


def frac_bits_of_root(p, r, bits):
    """First `bits` bits of the fractional part of p**(1/r)."""
    return iroot(p << (r * bits), r) & ((1 << bits) - 1)


# FIPS 180-4 4.2.2: first 32 bits of fractional parts of cube roots of first 64 primes
K256 = [frac_bits_of_root(p, 3, 32) for p in first_primes(64)]
# FIPS 180-4 5.3.3: first 32 bits of fractional parts of square roots of first 8 primes
H256 = [frac_bits_of_root(p, 2, 32) for p in first_primes(8)]
# FIPS 180-4 4.2.3: first 64 bits of fractional parts of cube roots of first 80 primes
K512 = [frac_bits_of_root(p, 3, 64) for p in first_primes(80)]
# FIPS 180-4 5.3.5: first 64 bits of fractional parts of square roots of first 8 primes
H512 = [frac_bits_of_root(p, 2, 64) for p in first_primes(8)]
# FIPS 180-4 4.2.1 and 5.3.1 (stated as literals in the standard)
K1 = [0x5A827999, 0x6ED9EBA1, 0x8F1BBCDC, 0xCA62C1D6]
H1 = [0x67452301, 0xEFCDAB89, 0x98BADCFE, 0x10325476, 0xC3D2E1F0]


def pad(msg, block_bytes, len_bytes):
    """FIPS 180-4 5.1.1 (64-byte blocks, 8-byte length) and 5.1.2 (128-byte blocks, 16-byte length)."""
    ml = len(msg) * 8
    m = msg + b"\x80"
    while (len(m) + len_bytes) % block_bytes:
        m += b"\x00"
    return m + ml.to_bytes(len_bytes, "big")


M32, M64 = 0xFFFFFFFF, 0xFFFFFFFFFFFFFFFF
rotl32 = lambda x, n: ((x << n) | (x >> (32 - n))) & M32
rotr32 = lambda x, n: ((x >> n) | (x << (32 - n))) & M32
rotr64 = lambda x, n: ((x >> n) | (x << (64 - n))) & M64


def sha1(msg):
    """FIPS 180-4 6.1.2, functions 4.1.1."""
    H = H1[:]
    m = pad(msg, 64, 8)
    for i in range(0, len(m), 64):
        W = [int.from_bytes(m[i + 4 * t:i + 4 * t + 4], "big") for t in range(16)]
        for t in range(16, 80):
            W.append(rotl32(W[t - 3] ^ W[t - 8] ^ W[t - 14] ^ W[t - 16], 1))
        a, b, c, d, e = H
        for t in range(80):
            if t < 20:
                f = (b & c) ^ (~b & d)            # Ch
            elif t < 40 or t >= 60:
                f = b ^ c ^ d                     # Parity
            else:
                f = (b & c) ^ (b & d) ^ (c & d)   # Maj
            T = (rotl32(a, 5) + f + e + K1[t // 20] + W[t]) & M32
            e, d, c, b, a = d, c, rotl32(b, 30), a, T
        H = [(x + y) & M32 for x, y in zip(H, (a, b, c, d, e))]
    return b"".join(h.to_bytes(4, "big") for h in H)


def _sha2(msg, words, rounds, K, H0, wbytes, rot, S0r, S1r, s0r, s1r, mask, blk, lbytes):
    """FIPS 180-4 6.2.2 (SHA-256) and 6.4.2 (SHA-512); functions 4.1.2 / 4.1.3."""
    H = H0[:]
    m = pad(msg, blk, lbytes)
    for i in range(0, len(m), blk):
        W = [int.from_bytes(m[i + wbytes * t:i + wbytes * (t + 1)], "big") for t in range(16)]
        for t in range(16, rounds):
            x, y = W[t - 15], W[t - 2]
            s0 = rot(x, s0r[0]) ^ rot(x, s0r[1]) ^ (x >> s0r[2])
            s1 = rot(y, s1r[0]) ^ rot(y, s1r[1]) ^ (y >> s1r[2])
            W.append((s1 + W[t - 7] + s0 + W[t - 16]) & mask)
        a, b, c, d, e, f, g, h = H
        for t in range(rounds):
            S1 = rot(e, S1r[0]) ^ rot(e, S1r[1]) ^ rot(e, S1r[2])
            ch = (e & f) ^ (~e & g)
            T1 = (h + S1 + ch + K[t] + W[t]) & mask
            S0 = rot(a, S0r[0]) ^ rot(a, S0r[1]) ^ rot(a, S0r[2])
            mj = (a & b) ^ (a & c) ^ (b & c)
            T2 = (S0 + mj) & mask
            h, g, f, e, d, c, b, a = g, f, e, (d + T1) & mask, c, b, a, (T1 + T2) & mask
        H = [(x + y) & mask for x, y in zip(H, (a, b, c, d, e, f, g, h))]
    return b"".join(x.to_bytes(wbytes, "big") for x in H)


def sha256(msg):
    return _sha2(msg, 32, 64, K256, H256, 4, rotr32, (2, 13, 22), (6, 11, 25), (7, 18, 3), (17, 19, 10), M32, 64, 8)


def sha512(msg):
    return _sha2(msg, 64, 80, K512, H512, 8, rotr64, (28, 34, 39), (14, 18, 41), (1, 8, 7), (19, 61, 6), M64, 128, 16)


HASHES = {"SHA1": (sha1, 64), "SHA256": (sha256, 64), "SHA512": (sha512, 128)}  # (function, block size B in bytes)


def hmac(alg, key, text):
    """RFC 2104 Section 2: H(K XOR opad, H(K XOR ipad, text))."""
    H, B = HASHES[alg]
    if len(key) > B:                 # keys longer than B are hashed first
        key = H(key)
    k0 = key + b"\x00" * (B - len(key))                  # step 1
    inner = H(bytes(x ^ 0x36 for x in k0) + text)       # steps 2-4
    return H(bytes(x ^ 0x5C for x in k0) + inner)       # steps 5-7


B32 = "ABCDEFGHIJKLMNOPQRSTUVWXYZ234567"  # RFC 4648 Table 3


def b32encode(data):
    """RFC 4648 Section 6."""
    bits = "".join(f"{b:08b}" for b in data)
    bits += "0" * (-len(bits) % 5)
    out = "".join(B32[int(bits[i:i + 5], 2)] for i in range(0, len(bits), 5))
    return out + "=" * (-len(out) % 8)


def b32decode(s):
    s = s.rstrip("=").upper()
    bits = "".join(f"{B32.index(c):05b}" for c in s)
    return bytes(int(bits[i:i + 8], 2) for i in range(0, len(bits) - len(bits) % 8, 8))


def dynamic_truncation(hs):
    """RFC 4226 Section 5.3 Step 2. Returns (offset, 31-bit number)."""
    offset = hs[-1] & 0x0F
    p = hs[offset:offset + 4]
    return offset, int.from_bytes(p, "big") & 0x7FFFFFFF


def hotp(key, counter, digits=6, alg="SHA1", trace=None):
    """RFC 4226 Section 5.3 (RFC 6238 Section 1.2 allows SHA-256 / SHA-512)."""
    c = counter.to_bytes(8, "big")                  # C is an 8-byte counter (Section 5.1)
    hs = hmac(alg, key, c)                         # Step 1
    offset, snum = dynamic_truncation(hs)          # Step 2
    code = snum % 10 ** digits                     # Step 3
    if trace is not None:
        trace.update(counter_bytes=c.hex(), hmac=hs.hex(), offset=offset,
                     four_bytes=hs[offset:offset + 4].hex(), snum=snum, code=code)
    return str(code).zfill(digits)


def time_step(unix_time, X=30, T0=0):
    """RFC 6238 Section 4.2: T = floor((Current Unix time - T0) / X)."""
    return (unix_time - T0) // X


def totp(key, unix_time, digits=6, alg="SHA1", X=30, T0=0, trace=None):
    """RFC 6238 Section 4.2: TOTP = HOTP(K, T)."""
    return hotp(key, time_step(unix_time, X, T0), digits, alg, trace)


def verify(key, code, unix_time, back=1, fwd=0, **kw):
    """A validator in the shape RFC 6238 Section 5.2 / 6 describes: accept the current step
    and up to `back` steps behind (network delay). Returns the step offset that matched, or None."""
    for d in range(-back, fwd + 1):
        if totp(key, unix_time + d * kw.get("X", 30), **kw) == code:
            return d
    return None
