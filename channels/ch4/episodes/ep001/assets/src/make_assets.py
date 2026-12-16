#!/usr/bin/env python3
"""Build the nine ep001 image assets as HTML pages, then shoot them to PNG at 1920x1080
with the brand's Playwright script (brand/src/shot.js).

Layout rule (renderer 'image' scene): the picture is full-bleed; the series tag sits at
top-left (y 62-84) and the heading/sub card sits bottom-left from y ~600 down, over a dark
shade. So every asset keeps its content inside y 130..585 and leaves the lower part plain ink.

Terminal panels: every output line shown is checked to exist verbatim in experiment/output/.
"""
import html, os, subprocess, sys

HERE = os.path.dirname(os.path.abspath(__file__))
EP = os.path.dirname(os.path.dirname(HERE))
ASSETS = os.path.join(EP, 'assets')
OUT = os.path.join(EP, 'experiment', 'output')
BRAND = os.path.join(EP, '..', '..', 'brand')   # channels/chN/brand
FONTS = 'file://' + os.path.abspath(os.path.join(BRAND, 'fonts'))
SHOT = os.path.abspath(os.path.join(BRAND, 'src', 'shot.js'))

RAW = ''
for f in ('raw_output.txt', 'no_network_run.txt', 'node_crosscheck.txt'):
    RAW += open(os.path.join(OUT, f), encoding='utf-8').read() + '\n'
RAW_LINES = set(RAW.splitlines())


def raw(line):
    """Return the line unchanged after checking it exists verbatim in the raw output."""
    if line not in RAW_LINES:
        sys.exit('NOT IN RAW OUTPUT: %r' % line)
    return line


E = html.escape

CSS = """
@font-face { font-family:"Plex"; font-weight:400; src:url(%(f)s/ibm-plex-sans-latin-400-normal.woff2) format("woff2"); }
@font-face { font-family:"Plex"; font-weight:600; src:url(%(f)s/ibm-plex-sans-latin-600-normal.woff2) format("woff2"); }
@font-face { font-family:"Plex"; font-weight:700; src:url(%(f)s/ibm-plex-sans-latin-700-normal.woff2) format("woff2"); }
@font-face { font-family:"JBMono"; font-weight:100 800; src:url(%(f)s/jetbrains-mono-latin-wght-normal.woff2) format("woff2"); }
:root{ --ink:#0A0E0F; --ink-2:#121A1B; --ink-3:#22302F; --paper:#E6EFED; --paper-2:#C5D3D0;
       --acc:#2BF0B4; --acc-dk:#077A5A; --muted:#8A9C99; --muted-p:#4B5B58; --fail:#FF6B6B; }
*{margin:0;padding:0;box-sizing:border-box}
html,body{width:1920px;height:1080px;background:var(--ink);overflow:hidden}
body{font-family:"Plex",sans-serif;color:var(--paper);-webkit-font-smoothing:antialiased;position:relative}
.mono,.kick,.term,pre{font-family:"JBMono",monospace;font-variant-ligatures:none;font-feature-settings:"liga" 0,"calt" 0}
.grid{position:absolute;inset:0;--g:120px;
  background-image:
   linear-gradient(to right, rgba(43,240,180,.10) 1px, transparent 1px),
   linear-gradient(to bottom, rgba(43,240,180,.10) 1px, transparent 1px),
   linear-gradient(to right, rgba(43,240,180,.035) 1px, transparent 1px),
   linear-gradient(to bottom, rgba(43,240,180,.035) 1px, transparent 1px);
  background-size: var(--g) var(--g), var(--g) var(--g), 24px 24px, 24px 24px;}
.sheet{position:absolute;left:0;right:0;top:100px;height:500px;background:var(--paper);color:var(--ink);
  background-image:
   linear-gradient(to right, rgba(7,122,90,.13) 1px, transparent 1px),
   linear-gradient(to bottom, rgba(7,122,90,.13) 1px, transparent 1px),
   linear-gradient(to right, rgba(7,122,90,.05) 1px, transparent 1px),
   linear-gradient(to bottom, rgba(7,122,90,.05) 1px, transparent 1px);
  background-size:120px 120px,120px 120px,24px 24px,24px 24px;}
.sheet::after{content:"";position:absolute;left:0;right:0;bottom:0;height:18px;
  background-image:linear-gradient(to right, var(--muted-p) 2px, transparent 2px);background-size:24px 18px;opacity:.55}
.abs{position:absolute}
.kick{font-family:"JBMono",monospace;font-size:28px;letter-spacing:.01em}
.term{position:absolute;background:var(--ink-2);border:2px solid var(--ink-3);border-radius:14px;overflow:hidden}
.term .bar{height:50px;background:var(--ink-3);display:flex;align-items:center;gap:12px;padding:0 22px;
  font-family:"JBMono",monospace;font-size:22px;color:var(--muted)}
.term .bar i{width:14px;height:14px;border-radius:50%%;border:2px solid var(--muted);display:block}
.term .bar span{margin-left:12px}
.term pre{font-family:"JBMono",monospace;color:var(--paper);padding:16px 26px 18px;white-space:pre-wrap;word-break:normal;overflow-wrap:anywhere}
.term pre .l{display:block;padding:0 8px 0 calc(8px + 2ch);text-indent:-2ch;margin:0 -8px;border-radius:4px}
.term pre .hi{background:rgba(43,240,180,.14);box-shadow:inset 5px 0 0 var(--acc)}
.term pre .bad{background:rgba(255,107,107,.13);box-shadow:inset 5px 0 0 var(--fail)}
.term pre .c{color:var(--muted)}
.term pre .p{color:var(--acc)}
.term pre b{color:var(--acc);font-weight:700}
.term pre u{color:var(--fail);text-decoration:none;font-weight:700}
""" % {'f': FONTS}


def page(name, body, sheet=False):
    doc = ('<!DOCTYPE html><html><head><meta charset="utf-8"><style>%s</style></head><body>'
           '<div class="grid"></div>%s%s</body></html>') % (CSS, '<div class="sheet"></div>' if sheet else '', body)
    p = os.path.join(HERE, name + '.html')
    open(p, 'w', encoding='utf-8').write(doc)
    return p


def term(title, lines, x, y, w, font=28, lh=1.42):
    """lines: list of (kind, text) where kind in '', 'hi', 'bad', 'c' (our comment), 'p' (prompt)."""
    rows = []
    for kind, text in lines:
        if kind in ('c', 'p'):
            rows.append('<span class="l %s">%s</span>' % (kind, E(text)))
        else:
            rows.append('<span class="l %s">%s</span>' % (kind, text))  # text already escaped + marked up
    return ('<div class="term" style="left:%dpx;top:%dpx;width:%dpx">'
            '<div class="bar"><i></i><i></i><i></i><span>%s</span></div>'
            '<pre style="font-size:%dpx;line-height:%s">%s</pre></div>') % (
        x, y, w, E(title), font, lh, ''.join(rows))


def mark(line, words, tag='b'):
    """Escape a verified raw line and wrap each of `words` (exact substrings) in <b> for colour."""
    s = E(raw(line))
    for wd in words:
        we = E(wd)
        if we not in s:
            sys.exit('highlight %r not in %r' % (wd, line))
        s = s.replace(we, '<%s>%s</%s>' % (tag, we, tag))
    return s


# ---------------------------------------------------------------- 1. RFC 6238 s.3 clause
def clause():
    body = """
<div class="abs kick" style="left:110px;top:128px;color:var(--acc-dk)">// RFC 6238 · Section 3 · Algorithm Requirements · p.3</div>
<div class="abs" style="left:110px;top:196px;width:1700px">
  <div style="display:flex;gap:36px;align-items:baseline">
    <div class="mono" style="font-size:40px;font-weight:700;color:var(--acc-dk);width:80px;flex-shrink:0">R1</div>
    <div style="font-size:44px;line-height:1.28;color:var(--ink)"><span style="color:var(--muted-p);font-size:34px" class="mono">prover and verifier&nbsp;</span><br>
      <span style="font-weight:600">“MUST know or be able to derive the <span style="background:rgba(43,240,180,.45);padding:0 8px;border-bottom:4px solid var(--acc-dk)">current Unix time</span>”</span></div>
  </div>
  <div style="display:flex;gap:36px;align-items:baseline;margin-top:44px">
    <div class="mono" style="font-size:40px;font-weight:700;color:var(--acc-dk);width:80px;flex-shrink:0">R2</div>
    <div style="font-size:44px;line-height:1.28;color:var(--ink)"><span style="color:var(--muted-p);font-size:34px" class="mono">prover and verifier&nbsp;</span><br>
      <span style="font-weight:600">“MUST either share the <span style="background:rgba(43,240,180,.45);padding:0 8px;border-bottom:4px solid var(--acc-dk)">same secret</span> or the knowledge of a secret transformation to generate a shared secret.”</span></div>
  </div>
</div>
<div class="abs mono" style="left:226px;top:530px;font-size:22px;color:var(--muted-p)">Quoted from RFC 6238 (IETF, May 2011), Section 3, p.3. Typeset by us; not a screenshot.</div>
"""
    return page('clause-rfc6238-s3', body, sheet=True)


# ---------------------------------------------------------------- 2. Base32 decode
def base32():
    alpha = 'ABCDEFGHIJKLMNOPQRSTUVWXYZ234567'
    secret = 'JBSWY3DPEHPK3PXP'
    used = set(secret)
    cells = ''.join(
        '<div style="width:46px;height:58px;display:flex;flex-direction:column;align-items:center;justify-content:center;'
        'border-right:1px solid var(--paper-2);%s"><div style="font-size:30px;font-weight:700;line-height:1">%s</div>'
        '<div style="font-size:18px;margin-top:2px;opacity:.9">%d</div></div>' % (
            'background:var(--acc-dk);color:var(--paper);' if c in used else 'color:var(--muted-p);', c, i)
        for i, c in enumerate(alpha))
    strip = ('<div class="abs mono" style="left:110px;top:140px;display:flex;border:2px solid var(--muted-p);'
             'background:var(--paper)">%s</div>' % cells)
    strip_lbl = ('<div class="abs mono" style="left:1612px;top:132px;font-size:23px;line-height:1.3;color:var(--muted-p);width:230px">'
                 'RFC 4648 s.6<br>A–Z then 2–7<br>5 bits each</div>')

    def group(chars, byts, words, x):
        vals = ''.join('<div style="width:76px;text-align:center"><div style="font-size:52px;font-weight:700">%s</div>'
                       '<div style="font-size:22px;color:var(--muted-p)">%d</div></div>' % (c, alpha.index(c)) for c in chars)
        bts = ''.join('<div style="width:116px;height:76px;border:3px solid var(--ink);display:flex;align-items:center;'
                      'justify-content:center;font-size:44px;font-weight:700;margin-right:-3px;background:%s">%s</div>' % (bg, b)
                      for b, bg in byts)
        wl = ''.join('<div style="width:113px;text-align:center;font-size:32px;color:%s;font-weight:600">%s</div>' % (col, w)
                     for w, col in words)
        return """
<div class="abs mono" style="left:%dpx;top:240px;width:820px;color:var(--ink)">
  <div style="display:flex;justify-content:center">%s</div>
  <div style="text-align:center;font-size:24px;color:var(--acc-dk);margin:6px 0 4px">8 chars × 5 bits = 40 bits = 5 bytes&nbsp;&nbsp;↓</div>
  <div style="display:flex;justify-content:center">%s</div>
  <div style="display:flex;justify-content:center;margin-top:10px">%s</div>
</div>""" % (x, vals, bts, wl)

    hello = [('48', 'transparent'), ('65', 'transparent'), ('6c', 'transparent'), ('6c', 'transparent'), ('6f', 'transparent')]
    beef = [('21', 'transparent'), ('de', 'rgba(43,240,180,.45)'), ('ad', 'rgba(43,240,180,.45)'),
            ('be', 'rgba(43,240,180,.45)'), ('ef', 'rgba(43,240,180,.45)')]
    g1 = group('JBSWY3DP', hello, [('H', 'var(--ink)'), ('e', 'var(--ink)'), ('l', 'var(--ink)'), ('l', 'var(--ink)'), ('o', 'var(--ink)')], 110)
    g2 = group('EHPK3PXP', beef, [('!', 'var(--ink)'), ('DE', 'var(--acc-dk)'), ('AD', 'var(--acc-dk)'), ('BE', 'var(--acc-dk)'), ('EF', 'var(--acc-dk)')], 990)
    sep = '<div class="abs" style="left:958px;top:250px;width:3px;height:260px;background:var(--paper-2)"></div>'
    foot = ('<div class="abs mono" style="left:110px;top:530px;font-size:22px;color:var(--muted-p)">'
            'Key Uri Format wiki example secret · 16 characters → 10 bytes (80 bits) · decoded by our code, raw_output.txt s.3</div>')
    return page('base32-decode', strip + strip_lbl + g1 + sep + g2 + foot, sheet=True)


# ---------------------------------------------------------------- 3. Counter number line
def counter():
    blocks = [(59914078, '11:59:00'), (59914079, '11:59:30'), (59914080, '12:00:00'), (59914081, '12:00:30'), (59914082, '12:01:00')]
    x0, bw, y = 140, 330, 300
    out = ['<div class="abs kick" style="left:110px;top:136px;color:var(--muted)">// t = Unix time in seconds (UTC) · one block = 30 s (RFC 6238 s.4: X = 30, T0 = 0)</div>']
    for i, (T, hhmm) in enumerate(blocks):
        cur = T == 59914080
        x = x0 + i * bw
        out.append('<div class="abs" style="left:%dpx;top:%dpx;width:%dpx;height:96px;border:2px solid %s;background:%s;'
                   'display:flex;flex-direction:column;align-items:center;justify-content:center">'
                   '<div class="mono" style="font-size:%dpx;font-weight:700;color:%s">T = %s</div>'
                   '<div class="mono" style="font-size:22px;color:%s">from %s UTC</div></div>' % (
                       x, y, bw, 'var(--acc)' if cur else 'var(--ink-3)', 'rgba(43,240,180,.16)' if cur else 'var(--ink-2)',
                       34 if cur else 28, 'var(--acc)' if cur else 'var(--paper)', '{:,}'.format(T),
                       'var(--paper)' if cur else 'var(--muted)', hhmm))
        # tick + seconds at block start
        out.append('<div class="abs" style="left:%dpx;top:%dpx;width:2px;height:22px;background:var(--muted)"></div>' % (x, y + 96))
        out.append('<div class="abs mono" style="left:%dpx;top:%dpx;width:220px;margin-left:-110px;text-align:center;font-size:24px;color:var(--muted)">%d</div>' % (x, y + 124, T * 30))
    out.append('<div class="abs" style="left:%dpx;top:%dpx;width:2px;height:22px;background:var(--muted)"></div>' % (x0 + 5 * bw - 2, y + 96))
    out.append('<div class="abs" style="left:140px;top:%dpx;width:1650px;height:2px;background:var(--muted)"></div>' % (y + 96))
    # now marker: 7 s into block 59914080
    nx = x0 + 2 * bw + int(bw * 7 / 30)
    out.append('<div class="abs" style="left:%dpx;top:%dpx;width:4px;height:52px;background:var(--acc)"></div>' % (nx - 2, y - 52) + '<div class="abs" style="left:%dpx;top:%dpx;width:4px;height:18px;background:var(--acc)"></div>' % (nx - 2, y + 96))
    out.append('<div class="abs mono" style="left:%dpx;top:%dpx;font-size:26px;color:var(--acc);white-space:nowrap">'
               '▼ now: t = 1797422407 (2026-12-16 12:00:07 UTC)</div>' % (nx - 18, y - 92))
    # formula + bytes
    cells = ''.join('<div style="width:84px;height:70px;border:2px solid %s;margin-right:-2px;display:flex;align-items:center;'
                    'justify-content:center;font-size:36px;font-weight:700;color:%s;background:var(--ink-2)">%s</div>' % (
                        'var(--acc)' if b != '00' else 'var(--ink-3)', 'var(--acc)' if b != '00' else 'var(--muted)', b)
                    for b in '00 00 00 00 03 92 37 60'.split())
    out.append('<div class="abs mono" style="left:140px;top:478px;font-size:36px;color:var(--paper)">'
               'T = ⌊1797422407 / 30⌋ = <b style="color:var(--acc)">59914080</b></div>')
    out.append('<div class="abs mono" style="left:1000px;top:466px;display:flex;align-items:center">'
               '<div style="font-size:24px;color:var(--muted);margin-right:18px;line-height:1.2">8 bytes<br>(hex)</div>%s</div>' % cells)
    return page('counter-numberline', ''.join(out))


# ---------------------------------------------------------------- 4. Truncation strip
def truncation():
    hm = '3df7f498dc194bc7e9b0de2547ba046256f99038'
    bs = [hm[i:i + 2] for i in range(0, 40, 2)]
    cw, x0, y = 84, 120, 236
    out = ['<div class="abs kick" style="left:110px;top:122px;color:var(--muted)">// HMAC-SHA-1 output, 20 bytes, numbered from 0 (raw_output.txt s.7)</div>']
    for i, b in enumerate(bs):
        win = 8 <= i <= 11
        last = i == 19
        border = 'var(--acc)' if (win or last) else 'var(--ink-3)'
        bg = 'rgba(43,240,180,.18)' if win else ('rgba(43,240,180,.10)' if last else 'var(--ink-2)')
        col = 'var(--acc)' if (win or last) else 'var(--paper)'
        out.append('<div class="abs mono" style="left:%dpx;top:%dpx;width:%dpx;height:78px;border:2px solid %s;background:%s;'
                   'display:flex;align-items:center;justify-content:center;font-size:36px;font-weight:%d;color:%s">%s</div>' % (
                       x0 + i * cw, y, cw + 2, border, bg, 700 if (win or last) else 500, col, b))
        out.append('<div class="abs mono" style="left:%dpx;top:%dpx;width:%dpx;text-align:center;font-size:22px;color:%s">%d</div>' % (
            x0 + i * cw, y + 84, cw, 'var(--acc)' if (win or last) else 'var(--muted)', i))
    # arrow from last byte back to byte 8 (drawn above the strip)
    xa = x0 + 19 * cw + cw // 2
    xb = x0 + 8 * cw + cw // 2
    out.append('<svg class="abs" style="left:0;top:0" width="1920" height="340"><path d="M %d %d V 206 H %d V %d" fill="none" stroke="#2BF0B4" stroke-width="4"/>'
               '<path d="M %d %d l -10 -16 h 20 z" fill="#2BF0B4"/></svg>' % (xa, y - 2, xb, y - 14, xb, y - 2))
    out.append('<div class="abs mono" style="left:%dpx;top:164px;width:900px;text-align:right;font-size:26px;color:var(--acc)">'
               'last byte 0x38 → low 4 bits = 8 → start at byte 8</div>' % (xa - 900 + 10))
    # window bracket under 8..11
    out.append('<div class="abs" style="left:%dpx;top:%dpx;width:%dpx;height:14px;border:3px solid var(--acc);border-top:none"></div>' % (
        x0 + 8 * cw + 4, y + 114, 4 * cw - 6))
    # pipeline row
    step = ('<div style="display:flex;flex-direction:column;align-items:center">'
            '<div style="font-size:%dpx;font-weight:700;color:%s;border:2px solid %s;padding:8px 18px;border-radius:8px;background:%s">%s</div>'
            '<div style="font-size:22px;color:var(--muted);margin-top:8px">%s</div></div>')
    arrow = '<div style="font-size:28px;color:var(--muted);margin:0 14px;padding-bottom:34px;text-align:center;line-height:1.1">%s<br>→</div>'
    row = (step % (40, 'var(--acc)', 'var(--acc)', 'rgba(43,240,180,.12)', 'e9 b0 de 25', '4 bytes from byte 8')
           + arrow % 'drop top bit'
           + step % (40, 'var(--paper)', 'var(--ink-3)', 'var(--ink-2)', '69 b0 de 25', '31 bits')
           + arrow % '= decimal'
           + step % (40, 'var(--paper)', 'var(--ink-3)', 'var(--ink-2)', '1773<span style="color:var(--acc)">198885</span>', '')
           + arrow % 'mod 10<sup>6</sup>'
           + step % (60, 'var(--ink)', 'var(--acc)', 'var(--acc)', '198885', 'the code'))
    out.append('<div class="abs mono" style="left:110px;top:378px;display:flex;align-items:center">%s</div>' % row)
    out.append('<div class="abs mono" style="left:110px;top:528px;font-size:22px;color:var(--muted)">'
               'RFC 4226 s.5.3 dynamic truncation · e9 = 1110 1001 → top bit cleared → 0110 1001 = 69</div>')
    return page('truncation-strip', ''.join(out))


# ---------------------------------------------------------------- 5. Cross-check terminal
def crosscheck():
    L = [
        ('p', '$ python3 -I run_experiment.py'),
        ('', mark('1. Hash functions written from FIPS 180-4, cross-checked against Python hashlib', [])),
        ('hi', mark('  SHA1: 303/303 messages identical to hashlib', ['303/303'])),
        ('hi', mark('  SHA256: 303/303 messages identical to hashlib', ['303/303'])),
        ('hi', mark('  SHA512: 303/303 messages identical to hashlib', ['303/303'])),
        ('', mark('  derived constants: K256[0]=428a2f98 K256[63]=c67178f2 H256[0]=6a09e667 K512[0]=428a2f98d728ae22 H512[0]=6a09e667f3bcc908', [])),
        ('', mark('2. HMAC from RFC 2104, cross-checked against Python hmac module', [])),
        ('hi', mark('  HMAC-SHA1: 100/100 identical', ['100/100'])),
        ('hi', mark('  HMAC-SHA256: 100/100 identical', ['100/100'])),
        ('hi', mark('  HMAC-SHA512: 100/100 identical', ['100/100'])),
    ]
    t = term('experiment/output/raw_output.txt · sections 1–2 (excerpt: one line and separators omitted)', L, 96, 104, 1728, font=25, lh=1.32)
    return page('term-crosscheck', t)


# ---------------------------------------------------------------- 6. Spec vectors terminal
def vectors():
    L = [
        ('', mark('3. Base32 (RFC 4648 Section 10 test vectors)', [])),
        ('c', '   … 6 more [MATCH] lines'),
        ('hi', mark('  [MATCH] BASE32(\'foobar\'): ours=MZXW6YTBOI====== spec=MZXW6YTBOI======', ['[MATCH]'])),
        ('hi', mark('  [MATCH] Key-URI example decodes to b\'Hello!\'+DEADBEEF: ours=b\'Hello!\\xde\\xad\\xbe\\xef\' spec=b\'Hello!\\xde\\xad\\xbe\\xef\'', ['[MATCH]'])),
        ('', mark('4. RFC 4226 Section 5.4 dynamic truncation example', [])),
        ('hi', mark('  [MATCH] offset: ours=10 spec=10', ['[MATCH]'])),
        ('hi', mark('  [MATCH] 4 bytes (top bit masked): ours=50ef7f19 spec=50ef7f19', ['[MATCH]'])),
        ('hi', mark('  [MATCH] 6-digit value: ours=872921 spec=872921', ['[MATCH]'])),
        ('', mark("5. RFC 4226 Appendix D: HOTP, secret '12345678901234567890', counts 0-9", [])),
        ('hi', mark('  [MATCH] count 0 HOTP: ours=755224 spec=755224', ['[MATCH]'])),
        ('c', '   … 38 more [MATCH] lines'),
        ('hi', mark('  [MATCH] count 9 HOTP: ours=520489 spec=520489', ['[MATCH]'])),
    ]
    t = term('experiment/output/raw_output.txt · sections 3–5 (excerpt)', L, 96, 104, 1728, font=22, lh=1.28)
    return page('term-vectors', t)


# ---------------------------------------------------------------- 7. Erratum 2866
def erratum():
    card = """
<div class="abs" style="left:96px;top:108px;width:1728px;height:262px;background:var(--paper);color:var(--ink);border-radius:14px;padding:22px 34px">
  <div class="mono" style="font-size:24px;color:var(--acc-dk)">// RFC Editor · Errata for RFC 6238 · our summary, not a quote</div>
  <div style="display:flex;align-items:baseline;gap:30px;margin-top:8px">
    <div style="font-size:46px;font-weight:700">Erratum 2866</div>
    <div class="mono" style="font-size:26px;font-weight:700;background:var(--acc-dk);color:var(--paper);padding:2px 14px;border-radius:6px">Verified</div>
    <div class="mono" style="font-size:26px;color:var(--muted-p)">Type: Technical</div>
  </div>
  <div style="font-size:30px;margin-top:6px">Appendix B's SHA256 and SHA512 rows use longer seeds than the one secret the text names:</div>
  <div class="mono" style="font-size:24px;margin-top:8px;line-height:1.4">
    <span style="color:var(--muted-p)">SHA256 · 32 bytes</span> &nbsp;"12345678901234567890123456789012"<br>
    <span style="color:var(--muted-p)">SHA512 · 64 bytes</span> &nbsp;"1234567890" repeated to 64 bytes
  </div>
</div>"""
    L1 = [
        ('bad', mark('    t=59 SHA256: ours=32247374 spec=46119246 DIFFERENT', ['DIFFERENT'], tag='u')),
        ('bad', mark('    t=59 SHA512: ours=69342147 spec=90693936 DIFFERENT', ['DIFFERENT'], tag='u')),
    ]
    L2 = [
        ('hi', mark('  [MATCH] t=59 SHA256: ours=46119246 spec=46119246', ['[MATCH]'])),
        ('hi', mark('  [MATCH] t=59 SHA512: ours=90693936 spec=90693936', ['[MATCH]'])),
        ('hi', mark('  [MATCH] t=20000000000 SHA512: ours=47863826 spec=47863826', ['[MATCH]'])),
    ]
    t1 = term('6b · one 20-byte secret for every mode', L1, 96, 388, 800, font=22, lh=1.4)
    t2 = term('6a · erratum seeds (20/32/64 bytes) · App. B 54/54', L2, 924, 388, 900, font=22, lh=1.4)
    foot = ('<div class="abs mono" style="left:96px;top:600px;font-size:22px;color:var(--muted)">'
            'raw_output.txt section 6 (excerpt) · with the erratum seeds: Appendix B 54/54</div>')
    return page('erratum-2866', card + t1 + t2)


# ---------------------------------------------------------------- 8. Offline terminal
def offline():
    L = [
        ('c', '# no_network_run.txt  (inside a network namespace with no route)'),
        ('', mark('network: unreachable -> [Errno 101] Network is unreachable', ['Network is unreachable'], tag='i')),
        ('hi', mark('code with no network at t=1797422407: 198885', ['198885'])),
        ('c', '# node_crosscheck.txt  (Node.js built-in crypto)'),
        ('hi', mark('node crypto: T=59914080 hmac=3df7f498dc194bc7e9b0de2547ba046256f99038 offset=8 code=198885', ['code=198885'])),
        ('c', '# raw_output.txt section 10  (PyOTP library)'),
        ('', mark('  LIBRARY WARNING (InsecureSecretWarning): Loaded a 80-bit OTP secret. Use a secret of at least 128 bits.', [])),
        ('hi', mark('  pyotp demo code 198885 vs ours 198885: same', ['198885 vs ours 198885'])),
    ]
    t = term('experiment/output/ · three files, lines verbatim', L, 96, 118, 1728, font=25, lh=1.42)
    t = t.replace('<i>Network is unreachable</i>', '<span style="text-decoration:underline;text-decoration-color:#8A9C99;text-underline-offset:6px">Network is unreachable</span>')
    return page('term-offline', t)


# ---------------------------------------------------------------- 9. Window timeline
def window():
    out = ['<div class="abs kick" style="left:110px;top:120px;font-size:24px;color:var(--acc-dk)">// our validator: current step + one step back · RFC 6238 s.5.2: at most one step for network delay</div>']

    # shared scale: -30..90 s across x 330..1810
    def X(s):
        return int(330 + (s + 30) * (1480 / 120))

    # ---- row 1
    r1 = 200
    out.append('<div class="abs" style="left:110px;top:%dpx;width:210px;font-size:28px;font-weight:700;color:var(--ink);line-height:1.15">Late typing<div style="font-size:20px;font-weight:400;color:var(--muted-p);margin-top:4px" class="mono">made at +25 s</div></div>' % r1)
    for a, b, txt in [(-30, 0, 'step T−1'), (0, 30, 'step T'), (30, 60, 'step T+1'), (60, 90, 'step T+2')]:
        out.append('<div class="abs mono" style="left:%dpx;top:%dpx;width:%dpx;height:40px;border:2px solid var(--muted-p);display:flex;align-items:center;justify-content:center;font-size:22px;color:var(--muted-p)">%s</div>' % (X(a), r1, X(b) - X(a), txt))
    # accepted band 25..59, rejected from 60
    out.append('<div class="abs" style="left:%dpx;top:%dpx;width:%dpx;height:26px;background:var(--acc-dk)"></div>' % (X(25), r1 + 52, X(60) - X(25)))
    out.append('<div class="abs" style="left:%dpx;top:%dpx;width:%dpx;height:26px;background:var(--fail)"></div>' % (X(60), r1 + 52, X(90) - X(60)))
    out.append('<div class="abs mono" style="left:%dpx;top:%dpx;font-size:20px;color:var(--paper);font-weight:700;padding-left:8px;line-height:26px">accepted</div>' % (X(25), r1 + 52))
    out.append('<div class="abs mono" style="left:%dpx;top:%dpx;font-size:20px;color:var(--ink);font-weight:700;padding-left:8px;line-height:26px">rejected</div>' % (X(60), r1 + 52))
    out.append('<div class="abs" style="left:%dpx;top:%dpx;width:4px;height:86px;background:var(--ink)"></div>' % (X(25) - 2, r1 - 6))
    out.append('<div class="abs mono" style="left:%dpx;top:%dpx;font-size:22px;color:var(--ink);font-weight:700">made +25 s</div>' % (X(25) - 60, r1 - 34))
    out.append('<div class="abs mono" style="left:%dpx;top:%dpx;font-size:22px;color:var(--acc-dk);font-weight:700;text-align:right;width:330px">✓ 34 s later</div>' % (X(59) - 336, r1 + 84))
    out.append('<div class="abs mono" style="left:%dpx;top:%dpx;font-size:22px;color:var(--ink);background:var(--fail);padding:0 8px;font-weight:700">✗ 35 s later</div>' % (X(60) + 6, r1 + 84))
    out.append('<div class="abs mono" style="left:330px;top:%dpx;font-size:20px;color:var(--muted-p);line-height:1.35">%s<br>%s</div>' % (
        r1 + 118,
        E(raw('  code made at boundary+25s, checked 34s later -> accepted at step offset -1')),
        E(raw('  code made at boundary+25s, checked 35s later -> REJECTED'))))

    # ---- row 2: validator checks at boundary+25 s; phone time = 25 + drift
    r2 = 410
    out.append('<div class="abs" style="left:110px;top:%dpx;width:210px;font-size:28px;font-weight:700;color:var(--ink);line-height:1.15">Phone clock off<div style="font-size:20px;font-weight:400;color:var(--muted-p);margin-top:4px" class="mono">checked at +25 s</div></div>' % r2)
    for a, b, txt in [(-30, 0, 'step T−1'), (0, 30, 'step T'), (30, 60, 'step T+1'), (60, 90, 'step T+2')]:
        out.append('<div class="abs mono" style="left:%dpx;top:%dpx;width:%dpx;height:40px;border:2px solid var(--muted-p);display:flex;align-items:center;justify-content:center;font-size:22px;color:var(--muted-p)">%s</div>' % (X(a), r2, X(b) - X(a), txt))
    out.append('<div class="abs mono" style="left:%dpx;top:%dpx;width:%dpx;height:26px;background:var(--acc-dk);color:var(--paper);font-size:20px;font-weight:700;line-height:26px;padding-right:12px;text-align:right">validator window: T−1 and T</div>' % (X(-30), r2 + 50, X(30) - X(-30)))
    out.append('<div class="abs" style="left:%dpx;top:%dpx;width:0;height:52px;border-left:3px dashed var(--ink)"></div>' % (X(25) - 1, r2 - 10))
    out.append('<div class="abs mono" style="left:%dpx;top:%dpx;font-size:20px;color:var(--ink)">website +25 s</div>' % (X(25) - 70, r2 - 34))
    out.append('<div class="abs mono" style="left:%dpx;top:%dpx;font-size:20px;color:var(--muted-p)">phone shows:</div>' % (X(-30) - 0, r2 + 90))
    for d, ok in [(-40, True), (+20, False)]:
        px = X(25 + d)
        col = 'var(--acc-dk)' if ok else 'var(--fail)'
        out.append('<div class="abs" style="left:%dpx;top:%dpx;width:4px;height:%dpx;background:%s"></div>' % (px - 2, r2 + 40, 50, col))
        out.append('<div class="abs" style="left:%dpx;top:%dpx;width:28px;height:28px;border-radius:50%%;background:%s;border:3px solid var(--ink)"></div>' % (px - 14, r2 + 88, col))
        out.append('<div class="abs mono" style="left:%dpx;top:%dpx;font-size:22px;font-weight:700;color:%s;white-space:nowrap"><span style="%s">%s phone clock %s s</span></div>' % (
            px + 22, r2 + 89, 'var(--acc-dk)' if ok else 'var(--ink)', '' if ok else 'background:var(--fail);padding:0 8px', '✓' if ok else '✗', ('−40' if d < 0 else '+20')))
    out.append('<div class="abs mono" style="left:330px;top:%dpx;font-size:20px;color:var(--muted-p);line-height:1.35">%s · %s</div>' % (
        r2 + 128, E(raw('  phone clock -40s -> accepted (offset -1)').strip()), E(raw('  phone clock +20s -> REJECTED').strip())))
    return page('window-timeline', ''.join(out), sheet=True)


BUILDERS = {'clause-rfc6238-s3': clause, 'base32-decode': base32, 'counter-numberline': counter,
            'truncation-strip': truncation, 'term-crosscheck': crosscheck, 'term-vectors': vectors,
            'erratum-2866': erratum, 'term-offline': offline, 'window-timeline': window}

if __name__ == '__main__':
    names = sys.argv[1:] or list(BUILDERS)
    for n in names:
        p = BUILDERS[n]()
        subprocess.run(['node', SHOT, p, os.path.join(ASSETS, n + '.png'), '1920', '1080'], check=True)
