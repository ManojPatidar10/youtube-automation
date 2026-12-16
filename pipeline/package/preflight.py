#!/usr/bin/env python3
# Extracted verbatim from docs/publishing.md, section (c), "Preflight script".
# Do not edit the checks here without changing publishing.md: they are the upload gate.
# Usage: python3 pipeline/package/preflight.py <package-folder> > <package-folder>/preflight.txt
"""Preflight for one upload package. Usage: python3 preflight.py /path/to/video-folder"""
import json, pathlib, re, struct, subprocess, sys

d = pathlib.Path(sys.argv[1]); fails = []
def check(ok, msg):
    print(("PASS  " if ok else "FAIL  ") + msg)
    if not ok: fails.append(msg)

def probe(path, entries, stream=None):
    cmd = ["ffprobe", "-v", "error", "-of", "json", "-show_entries", entries]
    if stream: cmd += ["-select_streams", stream]
    return json.loads(subprocess.run(cmd + [str(path)], capture_output=True, text=True, check=True).stdout)

# --- text fields
title = (d / "title.txt").read_text(encoding="utf-8").strip("\n")
check(0 < len(title) <= 100, f"title length {len(title)} (limit 100)")
check(not re.search("[<>]", title), "title has no < or >")
desc = (d / "description.txt").read_text(encoding="utf-8")
check(len(desc) <= 5000, f"description length {len(desc)} (limit 5000)")
check(not re.search("[<>]", desc), "description has no < or >")
stamps = re.findall(r"(?m)^(\d{1,2}:\d{2}(?::\d{2})?)\s+\S", desc)
def secs(s):
    p = [int(x) for x in s.split(":")]
    return p[-1] + 60 * p[-2] + (3600 * p[0] if len(p) == 3 else 0)
t = [secs(s) for s in stamps]
check(len(t) >= 3 and t[0] == 0 and t == sorted(t) and all(b - a >= 10 for a, b in zip(t, t[1:])),
      f"chapters: {len(t)} timestamps, first 00:00, ascending, each >= 10 s")
hashtags = len(re.findall(r"(?<!\S)#\w+", desc + " " + title))
check(hashtags <= 60, f"hashtags {hashtags} (more than 60 = all ignored)")
tags = [x.strip() for x in (d / "tags.txt").read_text(encoding="utf-8").split(",") if x.strip()]
n = sum(len(x) + (2 if " " in x else 0) for x in tags) + max(len(tags) - 1, 0)
check(n <= 500, f"tags counted length {n} (limit 500)")

# --- captions
for srt in sorted(d.glob("captions.*.srt")):
    raw = srt.read_bytes()
    try: raw.decode("utf-8"); ok = True
    except UnicodeDecodeError: ok = False
    check(ok and b"-->" in raw and not re.search(rb"<[a-zA-Z/]", raw), f"{srt.name}: UTF-8, timed, no markup")
check(any(d.glob("captions.*.srt")), "at least one captions.<lang>.srt present")

# --- video
v = probe(d / "video.mp4", "stream=codec_name,profile,pix_fmt,width,height,r_frame_rate,field_order", "v:0")["streams"][0]
a = probe(d / "video.mp4", "stream=codec_name,profile,sample_rate,channels", "a:0")["streams"][0]
f = probe(d / "video.mp4", "format=duration,size")["format"]
dur = float(f["duration"])
check(v["codec_name"] == "h264" and v["profile"] == "High", f"video codec {v['codec_name']} {v['profile']}")
check(v["pix_fmt"] == "yuv420p" and v.get("field_order", "progressive") == "progressive", "4:2:0, progressive")
check(a["codec_name"] == "aac" and a["sample_rate"] == "48000" and a["channels"] == 2, "audio AAC, 48 kHz, stereo")
print(f"INFO  {v['width']}x{v['height']} at {v['r_frame_rate']} fps, {dur:.0f} s, {int(f['size'])/1e6:.0f} MB")
if v["width"] <= v["height"] and dur <= 180: print("WARN  square/vertical and <= 3 min: YouTube treats this as a Short")
if dur > 900: print("WARN  longer than 15 min: channel must be phone-verified")
check(dur >= 25, "long enough for an end screen (>= 25 s)")
moov_first = None
with open(d / "video.mp4", "rb") as fh:
    while True:
        h = fh.read(8)
        if len(h) < 8: break
        size, typ = struct.unpack(">I4s", h)
        if typ in (b"moov", b"mdat"): moov_first = (typ == b"moov"); break
        if size == 1: size = struct.unpack(">Q", fh.read(8))[0]; fh.seek(size - 16, 1)
        elif size == 0: break
        else: fh.seek(size - 8, 1)
check(bool(moov_first), "moov atom before mdat (fast start)")

# --- thumbnail
thumbs = [p for p in (d / "thumbnail.jpg", d / "thumbnail.png") if p.exists()]
check(len(thumbs) == 1, "exactly one thumbnail.jpg or thumbnail.png")
if thumbs:
    th = probe(thumbs[0], "stream=width,height", "v:0")["streams"][0]
    mb = thumbs[0].stat().st_size / 1e6
    check(th["width"] >= 640 and abs(th["width"] / th["height"] - 16 / 9) < 0.01 and mb <= 50,
          f"thumbnail {th['width']}x{th['height']}, {mb:.1f} MB (16:9, >= 640 wide, <= 50 MB)")

sys.exit(1 if fails else 0)
