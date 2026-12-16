#!/usr/bin/env python3
"""Build one upload package, exactly as docs/publishing.md section (c) specifies, from an episode folder.

    python3 pipeline/package/make_package.py channels/ch4/episodes/ep001 \
        [--video render.mp4] [--srt render.srt] [--thumbnail thumb.jpg] [--publish-date 2027-01-05]

Writes packages/<chN>/<video-id>/ with:
    video.mp4              the render re-encoded with publishing.md's encoding command
    thumbnail.jpg|.png     exactly one
    title.txt              title option 1 from publish.md
    description.txt        the Description block from publish.md (+ channel footer if missing)
    tags.txt               the Tags line from publish.md, one line, comma-separated
    captions.<lang>.srt    the renderer's SRT, plain UTF-8 (timed to the final video)
    settings.yaml          publishing.md's template, filled from channel.yaml and the episode
    sources.md             fact pack, description sources, and origin/licence of every asset
    preflight.txt          output of preflight.py (publishing.md's script)
    .package.json          what the package was built from (used by reruns and the uploader)

Safe to rerun: the slow re-encode is skipped when the source render has not changed, and
upload-log.md (written by the uploader) is never touched. A package whose episode has already
been uploaded is not rebuilt unless --force is given.

Exit code: 0 when preflight passes, 1 when preflight reports FAIL lines, 2 on a usage error.
"""
import argparse
import datetime as dt
import hashlib
import json
import os
import pathlib
import re
import shutil
import subprocess
import sys

import yaml

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[2]))
from pipeline import common  # noqa: E402

HERE = pathlib.Path(__file__).resolve().parent
PREFLIGHT = HERE / "preflight.py"
ENCODE_VERSION = 1   # bump when the encoding command changes, so packages re-encode

# docs/publishing.md section (c), "Encoding command" (master.mov -> video.mp4). -r and -g are
# filled from the storyboard's frame rate (-g is half the frame rate, as the spec says).
def encode_command(src, dst, fps=30):
    return [
        "ffmpeg", "-y", "-v", "error", "-i", str(src),
        "-c:v", "libx264", "-profile:v", "high", "-pix_fmt", "yuv420p", "-preset", "slow",
        "-b:v", "8M", "-maxrate", "12M", "-bufsize", "16M", "-bf", "2", "-g", str(max(1, fps // 2)),
        "-flags", "+cgop", "-r", str(fps),
        "-color_primaries", "bt709", "-color_trc", "bt709", "-colorspace", "bt709", "-color_range", "tv",
        "-c:a", "aac", "-b:a", "384k", "-ar", "48000", "-ac", "2",
        "-movflags", "+faststart", "-use_editlist", "0", str(dst),
    ]


# publishing.md section (c), "settings.yaml template", with the example values replaced by
# placeholders. Comments are kept so the file reads the same as the spec.
SETTINGS_TEMPLATE = """\
package_version: 1
channel_slug: {channel_slug}         # folder name of the channel
channel_handle: {channel_handle}             # must match what Studio shows after switching
video_id: {video_id}     # same as the folder name
format: long                          # long | short
language: {language}                          # narration, title and description language
audience_made_for_kids: {made_for_kids}         # true only for content made for children
age_restricted: false
paid_promotion: false
altered_content: {altered_content}                # true | false, decided by the producer
altered_content_reason: {altered_content_reason}
allow_automatic_chapters: true
license: standard                     # standard | creative_commons
allow_embedding: true
notify_subscribers: true
shorts_remixing: default              # default | restricted
category: {category}                   # exact name from the Studio dropdown
comments: on                          # on | pause | off
comment_moderation: basic             # none | basic | strict | hold_all
show_like_count: true
playlists:{playlists}
captions:
  - file: {caption_file}
    language: {language}
end_screen:
  length_seconds: 20
  elements:
    - {{type: video, choice: best_for_viewer}}
    - {{type: subscribe}}{end_screen_playlist}
cards: []                             # up to 5: {{type: video, target: <link>, at: "MM:SS", teaser: "", message: ""}}
visibility_initial: private           # always private
schedule:
  date: {date}
  time: {time}
  timezone: {timezone}
release_approved_by: ""               # name and date; empty means do not schedule
"""

PLACEHOLDER_RE = re.compile(r"\[[^\]\n]*\b(link|todo|tbd)\b[^\]\n]*\]", re.I)


def q(s):
    """A YAML double-quoted scalar (JSON strings are valid YAML)."""
    return json.dumps("" if s is None else str(s), ensure_ascii=False)


# ---------------------------------------------------------------------------------------------
# publish.md parsing
# ---------------------------------------------------------------------------------------------

def md_sections(text):
    """{heading text: body} for every '## ' heading."""
    out, cur, buf = {}, None, []
    for line in text.splitlines():
        if line.startswith("## "):
            if cur is not None:
                out[cur] = "\n".join(buf)
            cur, buf = line[3:].strip(), []
        elif cur is not None:
            buf.append(line)
    if cur is not None:
        out[cur] = "\n".join(buf)
    return out


def find_section(sections, *words):
    for k, v in sections.items():
        if all(w.lower() in k.lower() for w in words):
            return k, v
    return None, None


def strip_md(s):
    s = re.sub(r"\*\*(.+?)\*\*", r"\1", s)
    s = re.sub(r"(?<!\w)\*(.+?)\*(?!\w)", r"\1", s)
    return s.replace("`", "")


def parse_title(sections):
    _, body = find_section(sections, "title")
    if body is None:
        raise ValueError("publish.md has no '## Title options' section")
    for line in body.splitlines():
        m = re.match(r"\s*1\.\s+(.*)$", line)
        if m:
            t = strip_md(m.group(1)).strip()
            t = re.sub(r"\s*\(\d+(\s+characters?)?\)\s*$", "", t)   # trailing "(65)" length note
            return t.strip()
    raise ValueError("publish.md title section has no option '1.'")


def parse_description(sections):
    _, body = find_section(sections, "description")
    if body is None:
        raise ValueError("publish.md has no '## Description' section")
    m = re.search(r"```[a-z]*\n(.*?)\n```", body, re.S)
    if m:
        text = m.group(1)
    else:
        # Unfenced: drop editor notes, i.e. paragraphs wholly wrapped in parentheses.
        paras = [p for p in re.split(r"\n\s*\n", body.strip())]
        paras = [p for p in paras if not (p.strip().startswith("(") and p.strip().endswith(")"))]
        text = "\n\n".join(paras)
    return text.strip("\n") + "\n"


def parse_tags(sections):
    _, body = find_section(sections, "tags")
    if body is None:
        raise ValueError("publish.md has no '## Tags' section")
    for line in body.splitlines():
        if line.strip() and "," in line:
            return [t.strip() for t in line.split(",") if t.strip()]
    raise ValueError("publish.md tags section has no comma-separated line")


def parse_altered(sections):
    """(value, reason, note). If the producer's answer cannot be read, answer True: the team
    default in publishing.md is 'if in doubt, answer Yes'."""
    head, body = find_section(sections, "altered")
    if body is None:
        return True, "No altered-content answer found in publish.md; team default when in doubt is Yes.", \
            "publish.md has no altered-content section: set to true (team default when in doubt)"
    text = head + "\n" + body
    m = re.search(r"answer[:\s*]*\**\s*(yes|no)\b", text, re.I)
    if not m:
        return True, "Producer's answer could not be read from publish.md; team default when in doubt is Yes.", \
            "altered-content answer not found in publish.md: set to true (team default when in doubt)"
    value = m.group(1).lower() == "yes"
    r = re.search(r'reason:\s*"([^"]+)"', body)
    if r:
        reason = r.group(1)
    else:
        plain = strip_md(body)
        plain = re.sub(r"^\s*answer[:\s]*(yes|no)\.?\s*", "", plain.strip(), flags=re.I)
        plain = " ".join(plain.split())
        sentences = re.split(r"(?<=[.!?।])\s+", plain)
        reason = " ".join(sentences[:2])[:400]
    return value, "Producer's answer in publish.md: " + ("Yes. " if value else "No. ") + reason, None


# ---------------------------------------------------------------------------------------------
# helpers
# ---------------------------------------------------------------------------------------------

def file_fingerprint(p):
    st = p.stat()
    return {"path": str(p.resolve()), "size": st.st_size, "mtime": int(st.st_mtime)}


def sha256(p):
    h = hashlib.sha256()
    with open(p, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def short_slug(meta_slug, channel, episode):
    s = meta_slug or episode
    s = re.sub(rf"^{channel}-{episode}-?", "", s)
    s = re.sub(r"[^a-z0-9-]+", "-", s.lower()).strip("-")
    return s or episode


def build_description(text, footer):
    """Append the channel footer if the description does not already carry it, above the
    hashtag line if the description ends with one."""
    if not footer or footer.strip() in text:
        return text
    lines = text.rstrip("\n").split("\n")
    if lines and re.fullmatch(r"\s*(#\w+\s*)+", lines[-1]):
        return "\n".join(lines[:-1] + [footer.strip(), "", lines[-1]]) + "\n"
    return text.rstrip("\n") + "\n\n" + footer.strip() + "\n"


def clean_srt(raw):
    text = raw.decode("utf-8-sig")
    text = text.replace("\r\n", "\n").replace("\r", "\n")
    return text.strip("\n") + "\n"


def audio_is_silent(video):
    """True if the loudest sample is below -90 dB (the renderer's silent placeholder track)."""
    try:
        r = subprocess.run(["ffmpeg", "-v", "info", "-nostats", "-i", str(video), "-vn", "-af", "volumedetect",
                            "-f", "null", "-"], capture_output=True, text=True, timeout=600)
        m = re.search(r"max_volume:\s*(-?inf|-?[\d.]+) dB", r.stderr)
        if not m:
            return None
        return m.group(1).endswith("inf") or float(m.group(1)) <= -90
    except Exception:
        return None


def image_size(p):
    try:
        out = subprocess.run(["ffprobe", "-v", "error", "-of", "json", "-show_entries", "stream=width,height", str(p)],
                             capture_output=True, text=True, check=True).stdout
        s = json.loads(out)["streams"][0]
        return s["width"], s["height"]
    except Exception:
        return None


def fonts_lines(ep_dir):
    lines = []
    brand_fonts = ep_dir.parent.parent / "brand" / "fonts"
    renderer_fonts = common.REPO / "pipeline" / "video" / "fonts"
    for d, label in ((brand_fonts, "channel brand"), (renderer_fonts, "renderer")):
        if d.exists():
            lics = sorted(p.name for p in d.glob("LICENSE*"))
            faces = sorted({re.sub(r"-(latin-ext|latin|devanagari|greek).*$", "", p.stem) for p in d.glob("*.woff2")} |
                           {p.stem for p in d.glob("*.ttf")})
            rel = d.relative_to(common.REPO) if d.is_relative_to(common.REPO) else d
            lines.append(f"- Fonts ({label}, `{rel}/`): {', '.join(faces)}. Licence files: {', '.join(lics) or 'NONE FOUND'}.")
    return lines


def build_sources(ep_dir, channel, episode, title, description, storyboard, altered, altered_reason, silent, timings):
    rel_ep = ep_dir.relative_to(common.REPO) if ep_dir.is_relative_to(common.REPO) else ep_dir
    out = [f"# Sources: {title}", "",
           f"Built from `{rel_ep}` ({channel}/{episode}) on {dt.date.today().isoformat()}.", ""]
    out += ["## Main sources (as listed in the description)", ""]
    urls = re.findall(r"https?://\S+", description)
    out += [f"- {u}" for u in urls] or ["- No links found in the description."]
    out += ["", "Every factual claim in the video, with its exact source and clause or page, is in the fact pack copied at the end of this file.", ""]

    out += ["## Pictures, fonts and sound", ""]
    out.append("- Scenes, diagrams, charts and the thumbnail: drawn in code by this repository's renderer "
               "(`pipeline/video`) from the episode's `storyboard.json`. Own work. No stock footage, stock icons or logos.")
    assets = ep_dir / "assets"
    if assets.exists():
        files = sorted(p.name for p in assets.iterdir() if p.is_file())
        if files:
            src = "`assets/src/`" if (assets / "src").exists() else "not recorded"
            out.append(f"- Episode images (`assets/`): {', '.join(files)}. Made by the team; sources in {src}.")
    images = [sc.get("src") for sc in storyboard.get("scenes", []) if sc.get("type") == "image" and sc.get("src")]
    missing = [s for s in images if not (ep_dir / s).exists()]
    if missing:
        out.append(f"- MISSING images referenced by the storyboard: {', '.join(sorted(set(missing)))}.")
    out += fonts_lines(ep_dir)
    music = (storyboard.get("audio") or {}).get("music")
    out.append(f"- Music: {music} (licence NOT RECORDED: add it here before upload)." if music else "- Music: none.")
    if silent:
        out.append("- Narration: none in this render. The audio track is the renderer's silent placeholder.")
    elif timings and not timings.get("dry_run"):
        out.append(f"- Narration: Sarvam AI text-to-speech, voice `{timings.get('voice')}`, model `{timings.get('model')}`, "
                   f"language `{timings.get('language_code')}` (stock voice, not a clone of any person).")
    elif timings:
        out.append("- Narration: the episode's narration timings are from a --dry-run (silence); real narration not recorded.")
    else:
        out.append("- Narration: no timings file found under the episode's `audio/`; origin of the audio track not recorded.")
    out += ["", "## Altered or synthetic content", "",
            f"- `altered_content: {'true' if altered else 'false'}`. {altered_reason}", ""]

    fp = ep_dir / "factpack.md"
    out += ["## Fact pack", ""]
    if fp.exists():
        body = fp.read_text(encoding="utf-8").strip()
        body = re.sub(r"(?m)^(#+)", r"##\1", body)   # nest its headings under this section
        out += [body, ""]
    else:
        out += ["NO FACT PACK FOUND (factpack.md). Brief rule 1 requires a source for every claim.", ""]
    return "\n".join(out)


# ---------------------------------------------------------------------------------------------
# main
# ---------------------------------------------------------------------------------------------

def existing_package(channel, episode):
    root = common.PACKAGES / channel
    if not root.exists():
        return None
    for mf in sorted(root.glob("*/.package.json")):
        try:
            m = json.loads(mf.read_text(encoding="utf-8"))
        except ValueError:
            continue
        if m.get("episode") == episode:
            return mf.parent
    return None


def resolve_episode(path):
    ep = pathlib.Path(path).resolve()
    if not (ep / "storyboard.json").exists() and not (ep / "publish.md").exists():
        raise SystemExit(f"{ep} does not look like an episode folder (no storyboard.json or publish.md)")
    episode = ep.name
    channel = ep.parent.parent.name
    if ep.parent.name != "episodes" or not common.CHANNEL_RE.match(channel):
        raise SystemExit(f"{ep}: expected channels/<chN>/episodes/<epNNN>")
    return ep, channel, episode


def default_publish_date():
    ist = dt.timezone(dt.timedelta(hours=5, minutes=30))
    return (dt.datetime.now(ist).date() + dt.timedelta(days=1)).isoformat()


def find_default(ep_dir, names):
    for n in names:
        for p in (ep_dir / "render" / n, ep_dir / n):
            if p.exists():
                return p
    return None


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("episode_dir", help="channels/<chN>/episodes/<epNNN>")
    ap.add_argument("--video", help="rendered MP4 (default: <episode>/render/<epNNN>.mp4)")
    ap.add_argument("--srt", help="captions timed to the video (default: the .srt next to the video)")
    ap.add_argument("--thumbnail", help="thumbnail JPG or PNG (default: <episode>/render/thumbnail.jpg)")
    ap.add_argument("--publish-date", help="planned publish date YYYY-MM-DD (default: the existing package's, else tomorrow IST)")
    ap.add_argument("--out-root", help="packages root (default: packages/)")
    ap.add_argument("--force", action="store_true", help="rebuild even if the episode was already uploaded; always re-encode")
    a = ap.parse_args(argv)

    if a.out_root:
        common.PACKAGES = pathlib.Path(a.out_root).resolve()
    ep_dir, channel, episode = resolve_episode(a.episode_dir)
    ch = common.load_channel(channel)
    notes = []

    uploaded = common.read_state().get(f"{channel}/{episode}", {})
    if uploaded.get("video_id") and not a.force:
        print(f"{channel}/{episode} was already uploaded as video {uploaded['video_id']}; not rebuilding its package "
              f"(use --force to rebuild anyway).")
        return 0

    # ---- inputs ----
    video = pathlib.Path(a.video).resolve() if a.video else find_default(ep_dir, [f"{episode}.mp4"])
    if not video or not video.exists():
        print(f"error: no rendered video. Render first, or pass --video. Looked for {ep_dir / 'render' / (episode + '.mp4')}",
              file=sys.stderr)
        return 2
    srt = pathlib.Path(a.srt).resolve() if a.srt else video.with_suffix(".srt")
    if not srt.exists():
        print(f"error: captions not found: {srt} (pass --srt)", file=sys.stderr)
        return 2
    thumb = pathlib.Path(a.thumbnail).resolve() if a.thumbnail else find_default(ep_dir, ["thumbnail.jpg", "thumbnail.png"])
    if not thumb or not thumb.exists():
        print("error: no thumbnail. Run the render step (it makes render/thumbnail.jpg) or pass --thumbnail.", file=sys.stderr)
        return 2
    if thumb.suffix.lower() not in (".jpg", ".jpeg", ".png"):
        print("error: thumbnail must be JPG or PNG", file=sys.stderr)
        return 2

    storyboard = json.loads((ep_dir / "storyboard.json").read_text(encoding="utf-8"))
    meta = storyboard.get("meta", {})
    fps = int(meta.get("fps") or 30)
    sections = md_sections((ep_dir / "publish.md").read_text(encoding="utf-8"))
    title = parse_title(sections)
    description = build_description(parse_description(sections), ch.get("description_footer", ""))
    tags = parse_tags(sections)
    altered, altered_reason, note = parse_altered(sections)
    if note:
        notes.append("NOTE  " + note)
    language = str(ch.get("language") or meta.get("lang") or "en")

    # ---- package folder ----
    prev = existing_package(channel, episode)
    if a.publish_date:
        dt.date.fromisoformat(a.publish_date)
        date = a.publish_date
    elif prev is not None:
        date = prev.name[:10]
    else:
        date = default_publish_date()
    video_id = f"{date}-{short_slug(meta.get('slug'), channel, episode)}"
    pkg = common.PACKAGES / channel / video_id
    if prev is not None and prev != pkg:
        if (prev / "upload-log.md").exists():
            print(f"error: {prev} has an upload log; not moving it to a new date", file=sys.stderr)
            return 2
        prev.rename(pkg) if not pkg.exists() else None
        notes.append(f"NOTE  package moved from {prev.name} to {pkg.name} (new publish date)")
    pkg.mkdir(parents=True, exist_ok=True)
    manifest_path = pkg / ".package.json"
    old = json.loads(manifest_path.read_text(encoding="utf-8")) if manifest_path.exists() else {}

    # ---- video.mp4: re-encode with the spec command, skipped when nothing changed ----
    src_fp = file_fingerprint(video)
    out_mp4 = pkg / "video.mp4"
    if (not a.force and out_mp4.exists() and old.get("source_video") == src_fp
            and old.get("encode_version") == ENCODE_VERSION and old.get("fps") == fps):
        print(f"video.mp4 is up to date (source unchanged): {out_mp4}")
    else:
        tmp = pkg / "video.encoding.mp4"
        cmd = encode_command(video, tmp, fps)
        print("encoding:", " ".join(cmd))
        subprocess.run(cmd, check=True)
        tmp.replace(out_mp4)

    # ---- thumbnail: exactly one of .jpg / .png ----
    ext = ".png" if thumb.suffix.lower() == ".png" else ".jpg"
    for e in (".jpg", ".png"):
        if e != ext and (pkg / f"thumbnail{e}").exists():
            (pkg / f"thumbnail{e}").unlink()
    shutil.copyfile(thumb, pkg / f"thumbnail{ext}")
    size = image_size(thumb)
    if size and size != (3840, 2160):
        notes.append(f"NOTE  thumbnail is {size[0]}x{size[1]}; publishing.md recommends 3840x2160 (minimum width 640)")

    # ---- text files ----
    (pkg / "title.txt").write_text(title + "\n", encoding="utf-8")
    (pkg / "description.txt").write_text(description, encoding="utf-8")
    (pkg / "tags.txt").write_text(", ".join(tags) + "\n", encoding="utf-8")
    for old_srt in pkg.glob("captions.*.srt"):
        old_srt.unlink()
    caption_file = f"captions.{language}.srt"
    (pkg / caption_file).write_text(clean_srt(srt.read_bytes()), encoding="utf-8")

    for m in PLACEHOLDER_RE.finditer(description):
        notes.append(f"BLOCKER  description still has a placeholder: {m.group(0)} (the uploader refuses until it is replaced)")
    last = description.rstrip("\n").split("\n")[-1]
    n_tags_last = len(re.findall(r"(?<!\S)#\w+", last))
    if n_tags_last != 3:
        notes.append(f"NOTE  description's last line has {n_tags_last} hashtags; publishing.md (c) asks for exactly three")
    if any(re.search(r"(?i)chapter", l) and re.search(r"(?i)estimat|re-?time", l)
           for l in (ep_dir / "publish.md").read_text(encoding="utf-8").splitlines()):
        notes.append("NOTE  publish.md says chapter times are estimates; re-time them from the real narration before upload")

    # ---- settings.yaml ----
    playlists = [str(p) for p in (ch.get("playlists") or [])]
    settings = SETTINGS_TEMPLATE.format(
        channel_slug=ch.get("channel_slug", channel),
        channel_handle=q(ch.get("channel_handle", "")),
        video_id=video_id,
        language=language,
        made_for_kids="true" if ch.get("audience_made_for_kids") else "false",
        altered_content="true" if altered else "false",
        altered_content_reason=q(altered_reason),
        category=ch.get("default_category", "Education"),
        playlists=("\n" + "\n".join(f"  - {q(p)}" for p in playlists)) if playlists else " []",
        caption_file=caption_file,
        end_screen_playlist=(f"\n    - {{type: playlist, name: {q(playlists[0])}}}" if playlists else ""),
        date=date,
        time=q(ch.get("default_publish_time", "18:30")),
        timezone=ch.get("timezone", "Asia/Kolkata"),
    )
    yaml.safe_load(settings)   # must parse
    (pkg / "settings.yaml").write_text(settings, encoding="utf-8")
    if not ch.get("channel_handle"):
        notes.append("NOTE  channel_handle is empty in channel.yaml (owner fills it in); settings.yaml has it blank")
    if not ch.get("channel_id"):
        notes.append("NOTE  channel_id is empty in channel.yaml (owner fills it in); the uploader will refuse to upload")

    # ---- sources.md ----
    timings = None
    for tf in sorted((ep_dir / "audio").glob("*.timings.json")) if (ep_dir / "audio").exists() else []:
        timings = json.loads(tf.read_text(encoding="utf-8"))
        if timings.get("dry_run"):
            notes.append(f"NOTE  narration timings {tf.name} come from a --dry-run (silent audio)")
        break
    silent = audio_is_silent(out_mp4)
    if silent:
        notes.append("NOTE  the video's audio track is silent (no narration in this render)")
    (pkg / "sources.md").write_text(
        build_sources(ep_dir, channel, episode, title, description, storyboard, altered, altered_reason, silent, timings),
        encoding="utf-8")

    # ---- manifest ----
    manifest = {
        "package_version": 1, "channel": channel, "episode": episode, "video_id": video_id,
        "built": dt.datetime.now(dt.timezone.utc).isoformat(timespec="seconds"),
        "episode_dir": str(ep_dir.relative_to(common.REPO)) if ep_dir.is_relative_to(common.REPO) else str(ep_dir),
        "source_video": src_fp, "source_srt": file_fingerprint(srt), "source_thumbnail": file_fingerprint(thumb),
        "encode_version": ENCODE_VERSION, "fps": fps, "video_sha256": sha256(out_mp4), "notes": notes,
    }
    manifest_path.write_text(json.dumps(manifest, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")

    # ---- preflight ----
    r = subprocess.run([sys.executable, str(PREFLIGHT), str(pkg)], capture_output=True, text=True)
    out = r.stdout
    if r.returncode not in (0, 1) or r.stderr.strip():
        out += "FAIL  preflight script crashed:\n" + "\n".join("      " + l for l in r.stderr.strip().splitlines()) + "\n"
    (pkg / "preflight.txt").write_text(out, encoding="utf-8")

    print(f"\npackage: {pkg}")
    print(out.rstrip())
    for n in notes:
        print(n)
    fails = [l for l in out.splitlines() if l.startswith("FAIL")]
    print(f"\npreflight: {'FAIL (' + str(len(fails)) + ')' if fails else 'all checks pass'}")
    return 1 if fails else 0


if __name__ == "__main__":
    sys.exit(main())
