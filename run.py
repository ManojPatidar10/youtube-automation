#!/usr/bin/env python3
"""One command per episode: narration -> render -> upload package -> private upload.

    python3 run.py ch4 ep001                                   # all steps
    python3 run.py ch4 ep001 --steps voice,render              # only some steps
    python3 run.py ch4 ep001 --steps package,upload --dry-run  # no network, nothing uploaded
    python3 run.py ch4 ep001 --steps package,upload --video /path/render.mp4 --srt /path/render.srt

Steps (each can be skipped and is safe to rerun):
  voice    narration.txt -> audio/narration.{wav,mp3,timings.json} with Sarvam (SARVAM_API_KEY).
           Skipped when the audio is newer than narration.txt and was not a dry run, so a rerun
           never pays twice. --dry-run makes silent audio with real timings instead (free).
  render   storyboard.json -> render/<ep>.mp4 + .srt, and render/thumbnail.jpg.
           Skipped when the render is newer than every episode file. --dry-run runs the layout
           check (--check) only.
  package  render -> packages/<chN>/<video-id>/ per docs/publishing.md (c), then preflight.
           Local only, so it also runs under --dry-run. Stops the run if preflight has a FAIL.
  upload   package -> YouTube, private, via pipeline/upload/youtube_upload.py. Never uploads an
           episode twice. --dry-run prints the exact API requests and makes no network call.
"""
import argparse
import json
import os
import pathlib
import subprocess
import sys

REPO = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(REPO))
from pipeline import common  # noqa: E402
from pipeline.package import make_package  # noqa: E402

STEPS = ("voice", "render", "package", "upload")
VIDEO_DIR = REPO / "pipeline" / "video"


def say(msg):
    print(f"\n== {msg}", flush=True)


def newest_input(ep, exclude=("render", "out", "__pycache__")):
    newest = 0.0
    for p in ep.rglob("*"):
        if p.is_file() and not any(part in exclude for part in p.relative_to(ep).parts):
            newest = max(newest, p.stat().st_mtime)
    return newest


def step_voice(ch, ep, a):
    text = ep / "narration.txt"
    if not text.exists():
        print(f"no narration.txt in {ep}; skipping voice")
        return 0
    v = ch.get("voice") or {}
    if not v.get("language_code") or not v.get("speaker"):
        print("channel.yaml has no voice.language_code / voice.speaker; skipping voice")
        return 1
    out = ep / "audio" / "narration"
    timings = out.with_suffix(".timings.json")
    if timings.exists() and out.with_suffix(".wav").exists() and timings.stat().st_mtime >= text.stat().st_mtime:
        was_dry = json.loads(timings.read_text(encoding="utf-8")).get("dry_run")
        if a.dry_run or not was_dry:
            print(f"narration is up to date: {timings} (dry run: {bool(was_dry)})")
            return 0
    if not a.dry_run and not os.environ.get("SARVAM_API_KEY"):
        print("SARVAM_API_KEY is not set (read -s SARVAM_API_KEY && export SARVAM_API_KEY). Skipping voice.")
        return 1
    out.parent.mkdir(parents=True, exist_ok=True)
    cmd = [sys.executable, str(REPO / "pipeline" / "voice" / "tts_sarvam.py"), str(text), v["language_code"], v["speaker"],
           "--group", v.get("group", "sentence"), "--out", str(out)]
    if a.dry_run:
        cmd.append("--dry-run")
    print(" ".join(cmd))
    return subprocess.run(cmd).returncode


def step_render(ch, ep, a):
    sb = ep / "storyboard.json"
    if not (VIDEO_DIR / "node_modules").exists():
        print(f"renderer dependencies missing: run `npm ci` in {VIDEO_DIR} (and `npx playwright install chromium` once)")
        return 1
    if a.dry_run:
        cmd = ["node", "render.js", str(sb), "--check"]
        print(" ".join(cmd))
        return subprocess.run(cmd, cwd=VIDEO_DIR).returncode
    mp4 = ep / "render" / f"{ep.name}.mp4"
    thumb = ep / "render" / "thumbnail.jpg"
    story = json.loads(sb.read_text(encoding="utf-8"))
    if (ep / "audio" / "narration.wav").exists() and not (story.get("audio") or {}).get("narration") \
            and not any(sc.get("audio") for sc in story.get("scenes", [])):
        print("warning: audio/narration.wav exists but storyboard.json does not use it "
              "(set audio.narration and scene 'sentences'; see docs/video.md). Rendering as written.")
    stale = newest_input(ep)
    rc = 0
    if mp4.exists() and mp4.with_suffix(".srt").exists() and mp4.stat().st_mtime >= stale:
        print(f"render is up to date: {mp4}")
    else:
        rc = subprocess.run(["node", "render.js", str(sb), "-o", str(mp4)], cwd=VIDEO_DIR).returncode
    if rc == 0 and (not thumb.exists() or thumb.stat().st_mtime < sb.stat().st_mtime):
        rc = subprocess.run(["node", "thumbnail.js", str(sb), "-o", str(thumb)], cwd=VIDEO_DIR).returncode
    return rc


def step_package(ch, ep, a):
    args = [str(ep)]
    for flag in ("video", "srt", "thumbnail", "publish_date"):
        val = getattr(a, flag)
        if val:
            args += ["--" + flag.replace("_", "-"), val]
    return make_package.main(args)


def step_upload(ch, ep, a):
    rec = common.read_state().get(f"{a.channel}/{a.episode}") or {}
    pkg = make_package.existing_package(a.channel, a.episode)
    if pkg is None:
        if rec.get("video_id"):
            print(f"already uploaded as {rec['video_id']}; no package on this machine, nothing to do")
            return 0
        print("no package for this episode: run the package step first")
        return 1
    cmd = [sys.executable, str(REPO / "pipeline" / "upload" / "youtube_upload.py"), "upload", str(pkg)]
    if a.dry_run:
        cmd.append("--dry-run")
    print(" ".join(cmd))
    return subprocess.run(cmd).returncode


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("channel", help="ch1, ch2, ...")
    ap.add_argument("episode", help="ep001, ep002, ...")
    ap.add_argument("--steps", default=",".join(STEPS), help="comma-separated subset of: " + ",".join(STEPS))
    ap.add_argument("--dry-run", action="store_true", help="no network calls and no upload: silent TTS, layout check, "
                                                           "real package + preflight, uploader --dry-run")
    ap.add_argument("--video", help="package this MP4 instead of render/<ep>.mp4")
    ap.add_argument("--srt", help="captions for --video (default: same name, .srt)")
    ap.add_argument("--thumbnail", help="thumbnail for the package (default: render/thumbnail.jpg)")
    ap.add_argument("--publish-date", help="planned publish date YYYY-MM-DD for the package folder and settings.yaml")
    a = ap.parse_args(argv)

    steps = [s.strip() for s in a.steps.split(",") if s.strip()]
    bad = [s for s in steps if s not in STEPS]
    if bad:
        ap.error(f"unknown step(s): {', '.join(bad)}")
    ep = common.episode_dir(a.channel, a.episode)
    if not ep.exists():
        ap.error(f"{ep} not found")
    ch = common.load_channel(a.channel)

    results = {}
    for name in STEPS:
        if name not in steps:
            continue
        say(f"{name} ({a.channel}/{a.episode}){' [dry run]' if a.dry_run else ''}")
        rc = {"voice": step_voice, "render": step_render, "package": step_package, "upload": step_upload}[name](ch, ep, a)
        results[name] = rc
        if rc != 0:
            if name == "package" and a.dry_run and "upload" in steps:
                print("package has preflight FAILs; continuing to the uploader's dry run, which will refuse")
                continue
            print(f"\nstep {name} failed (exit {rc}); stopping.")
            break
    say("summary: " + ", ".join(f"{k} {'ok' if v == 0 else 'FAILED'}" for k, v in results.items()))
    return 0 if results and all(v == 0 for v in results.values()) else 1


if __name__ == "__main__":
    sys.exit(main())
