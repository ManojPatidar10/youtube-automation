#!/usr/bin/env python3
"""Upload one package to YouTube with the official YouTube Data API v3. Always private.

    # once per channel: sign in and pick THAT channel on Google's screen
    export YT_CLIENT_SECRETS=/path/outside/the/repo/client_secret.json
    python3 pipeline/upload/youtube_upload.py auth --channel ch4

    # check everything and print the exact API requests, with no network calls
    python3 pipeline/upload/youtube_upload.py upload packages/ch4/2027-01-05-totp --dry-run

    # upload (private), then thumbnail, captions and playlists
    python3 pipeline/upload/youtube_upload.py upload packages/ch4/2027-01-05-totp

Rules this script enforces (docs/publishing.md and docs/upload.md):
  * refuses if preflight.txt is missing, has any FAIL line, or is older than the package files;
  * refuses unless the signed-in channel's id equals channel_id in channels/<chN>/channel.yaml;
  * privacyStatus is always "private"; nothing is scheduled or published (sitting 2 is a person);
  * refuses if the description still carries a "[... link ...]" placeholder;
  * refuses settings the API cannot honour (age restriction, paid promotion) so they are done by hand;
  * never uploads the same episode twice: the video id is recorded in state/uploads.json and in the
    package's upload-log.md, and a rerun only finishes the steps that are still missing.

Secrets: the OAuth client file is read from YT_CLIENT_SECRETS and must live outside the repository
(or match the git-ignored client_secret*.json). Tokens go to tokens/<chN>.json (git-ignored).
"""
import argparse
import datetime as dt
import json
import os
import pathlib
import re
import sys
import time

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[2]))
from pipeline import common  # noqa: E402

SCOPES = [
    "https://www.googleapis.com/auth/youtube.upload",     # videos.insert, thumbnails.set
    "https://www.googleapis.com/auth/youtube.force-ssl",  # captions.insert, playlistItems.insert, channels.list, playlists.list
]

# Quota units, from https://developers.google.com/youtube/v3/determine_quota_cost (read 15 Dec 2026).
# videos.insert is charged to its own "Video Uploads" bucket (1 per call, 100 uploads a day by default);
# everything else comes out of the general 10,000 units a day.
QUOTA = {"videos.insert": 1, "channels.list": 1, "playlists.list": 1, "thumbnails.set": 50,
         "captions.insert": 400, "playlistItems.insert": 50}
UPLOAD_BUCKET = {"videos.insert"}

# Studio category name -> API categoryId. These are the standard YouTube ids (videoCategories.list
# with regionCode IN/US returns the same assignable set); `categories` re-checks them live (1 unit).
CATEGORY_IDS = {
    "Film & Animation": "1", "Autos & Vehicles": "2", "Music": "10", "Pets & Animals": "15", "Sports": "17",
    "Travel & Events": "19", "Gaming": "20", "People & Blogs": "22", "Comedy": "23", "Entertainment": "24",
    "News & Politics": "25", "Howto & Style": "26", "Education": "27", "Science & Technology": "28",
    "Nonprofits & Activism": "29",
}
LICENSES = {"standard": "youtube", "creative_commons": "creativeCommon"}
PLACEHOLDER_RE = re.compile(r"\[[^\]\n]*\b(link|todo|tbd)\b[^\]\n]*\]", re.I)
RETRIABLE_STATUS = {500, 502, 503, 504}
MAX_RETRIES = 8

# settings.yaml fields the Data API cannot set: they stay manual steps in Studio (publishing.md (b)).
MANUAL_FIELDS = ["comments", "comment_moderation", "show_like_count", "shorts_remixing", "allow_automatic_chapters",
                 "end_screen", "cards"]


class Refused(Exception):
    """A rule says no. The message says which rule."""


# ---------------------------------------------------------------------------------------------
# package loading and validation (shared by --dry-run and the real run)
# ---------------------------------------------------------------------------------------------

def read_text(p):
    return p.read_text(encoding="utf-8")


def load_package(pkg):
    pkg = pathlib.Path(pkg).resolve()
    if not pkg.is_dir():
        raise Refused(f"package folder not found: {pkg}")
    settings = common.load_yaml(pkg / "settings.yaml") if (pkg / "settings.yaml").exists() else None
    if settings is None:
        raise Refused("settings.yaml missing")
    manifest = json.loads(read_text(pkg / ".package.json")) if (pkg / ".package.json").exists() else {}
    channel = manifest.get("channel") or settings.get("channel_slug")
    episode = manifest.get("episode") or settings.get("video_id")
    thumbs = [p for p in (pkg / "thumbnail.jpg", pkg / "thumbnail.png") if p.exists()]
    return {
        "dir": pkg, "settings": settings, "manifest": manifest, "channel": channel, "episode": episode,
        "key": f"{channel}/{episode}",
        "video": pkg / "video.mp4", "thumbnail": thumbs[0] if len(thumbs) == 1 else None, "thumbs": thumbs,
        "title": read_text(pkg / "title.txt").strip("\n") if (pkg / "title.txt").exists() else None,
        "description": read_text(pkg / "description.txt") if (pkg / "description.txt").exists() else None,
        "tags": [t.strip() for t in read_text(pkg / "tags.txt").split(",") if t.strip()] if (pkg / "tags.txt").exists() else [],
    }


def check_preflight(pkg_dir, files):
    pf = pkg_dir / "preflight.txt"
    if not pf.exists():
        raise Refused("preflight.txt missing: run pipeline/package/preflight.py (make_package.py does) first")
    lines = read_text(pf).splitlines()
    fails = [l for l in lines if l.startswith("FAIL")]
    if fails:
        raise Refused("preflight.txt has FAIL lines:\n  " + "\n  ".join(fails))
    if not any(l.startswith("PASS") for l in lines):
        raise Refused("preflight.txt has no PASS lines: it is empty or incomplete")
    newest = max((f.stat().st_mtime for f in files if f and f.exists()), default=0)
    if pf.stat().st_mtime + 1 < newest:
        raise Refused("preflight.txt is older than the package files: re-run the preflight")


def validate(pkg, ch):
    """Check everything. Returns (problems, warnings); any problem means no upload."""
    s, d = pkg["settings"], pkg["dir"]
    problems, warnings = [], []

    def need(ok, msg):
        if not ok:
            problems.append(msg)

    captions = s.get("captions") or []
    caption_paths = [d / c.get("file", "") for c in captions]
    need(pkg["video"].exists(), "video.mp4 missing from the package")
    need(pkg["title"], "title.txt missing or empty")
    need(pkg["description"] is not None, "description.txt missing")
    need(len(pkg["thumbs"]) == 1, "package needs exactly one thumbnail.jpg or thumbnail.png")
    try:
        check_preflight(d, [pkg["video"], pkg["thumbnail"], d / "title.txt", d / "description.txt", d / "tags.txt",
                            d / "settings.yaml", *caption_paths])
    except Refused as e:
        problems.append(str(e))
    need(s.get("package_version") == 1, f"settings.yaml package_version {s.get('package_version')!r} is not 1")
    need(s.get("visibility_initial") == "private", "settings.yaml visibility_initial must be private")
    need(s.get("channel_slug") == pkg["channel"],
         f"settings.yaml channel_slug {s.get('channel_slug')!r} does not match the package's channel {pkg['channel']!r}")
    need((s.get("channel_handle") or "") == (ch.get("channel_handle") or ""),
         "settings.yaml channel_handle does not match channel.yaml: rebuild the package")
    need(s.get("video_id") == d.name, f"settings.yaml video_id {s.get('video_id')!r} is not the folder name {d.name!r}")
    need(not s.get("age_restricted"),
         "age_restricted is true: the Data API cannot set an age restriction; upload this one in Studio")
    need(not s.get("paid_promotion"),
         "paid_promotion is true: declare it in Studio by hand; this script does not upload sponsored videos")
    need(isinstance(s.get("altered_content"), bool), "altered_content must be true or false (decided by the producer)")
    need(isinstance(s.get("audience_made_for_kids"), bool), "audience_made_for_kids must be true or false")
    need(category_id(s.get("category")) is not None, f"unknown category {s.get('category')!r}; use an exact Studio category name")
    need(s.get("license", "standard") in LICENSES, f"license must be one of {sorted(LICENSES)}")
    need(bool(s.get("language")), "settings.yaml language is empty")
    need(bool(captions), "settings.yaml lists no captions")
    for c, p in zip(captions, caption_paths):
        need(bool(c.get("file")) and p.exists(), f"caption file listed in settings.yaml is missing: {c.get('file')}")
        need(bool(c.get("language")), f"caption {c.get('file')} has no language")
    for m in PLACEHOLDER_RE.finditer(pkg["description"] or ""):
        problems.append(f"description still has a placeholder: {m.group(0)}")
    need(bool(ch.get("channel_id")),
         f"channel_id is empty in channels/{pkg['channel']}/channel.yaml: the owner fills it in, then runs "
         f"`auth --channel {pkg['channel']}`")
    if s.get("release_approved_by"):
        warnings.append("release_approved_by is filled, but this script never schedules; scheduling is sitting 2, by hand")
    return problems, warnings


def category_id(name):
    if name is None:
        return None
    if str(name).isdigit():
        return str(name)
    return CATEGORY_IDS.get(str(name).strip())


# ---------------------------------------------------------------------------------------------
# request bodies
# ---------------------------------------------------------------------------------------------

def video_body(pkg):
    s = pkg["settings"]
    lang = str(s["language"])
    return {
        "snippet": {
            "title": pkg["title"],
            "description": pkg["description"],
            "tags": pkg["tags"],
            "categoryId": category_id(s["category"]),
            "defaultLanguage": lang,
            "defaultAudioLanguage": lang,
        },
        "status": {
            "privacyStatus": "private",                      # always; never from settings
            "selfDeclaredMadeForKids": bool(s["audience_made_for_kids"]),
            "containsSyntheticMedia": bool(s["altered_content"]),
            "embeddable": bool(s.get("allow_embedding", True)),
            "license": LICENSES[s.get("license", "standard")],
        },
    }


def planned_requests(pkg, done=None, playlist_ids=None):
    """The requests a run will make, in order, as plain dicts (no file bytes)."""
    done = done or {}
    s, d = pkg["settings"], pkg["dir"]
    vid = done.get("video_id") or "<VIDEO_ID from videos.insert>"
    reqs = [{"method": "channels.list", "params": {"part": "id,snippet", "mine": True},
             "why": "confirm the signed-in channel is channel.yaml's channel_id"}]
    if not done.get("video_id"):
        reqs.append({"method": "videos.insert", "http": "POST https://youtube.googleapis.com/upload/youtube/v3/videos?uploadType=resumable",
                     "params": {"part": "snippet,status", "notifySubscribers": bool(s.get("notify_subscribers", True))},
                     "body": video_body(pkg),
                     "media": media_info(pkg["video"], "video/mp4", resumable=True)})
    if not done.get("thumbnail"):
        mime = "image/png" if pkg["thumbnail"].suffix == ".png" else "image/jpeg"
        reqs.append({"method": "thumbnails.set", "params": {"videoId": vid}, "media": media_info(pkg["thumbnail"], mime)})
    for c in s.get("captions") or []:
        if c["language"] in (done.get("captions") or []):
            continue
        reqs.append({"method": "captions.insert", "params": {"part": "snippet"},
                     "body": {"snippet": {"videoId": vid, "language": str(c["language"]), "name": caption_name(c),
                                          "isDraft": False}},
                     "media": media_info(d / c["file"], "application/octet-stream")})
    wanted = [p for p in (s.get("playlists") or []) if p not in (done.get("playlists") or [])]
    if wanted:
        reqs.append({"method": "playlists.list", "params": {"part": "snippet", "mine": True, "maxResults": 50},
                     "why": "find the playlist ids of: " + ", ".join(wanted)})
        for name in wanted:
            pid = (playlist_ids or {}).get(name, f"<id of playlist {name!r}, if it exists>")
            reqs.append({"method": "playlistItems.insert", "params": {"part": "snippet"},
                         "body": {"snippet": {"playlistId": pid, "resourceId": {"kind": "youtube#video", "videoId": vid}}}})
    return reqs


def caption_name(c):
    return str(c.get("name") or f"Narration ({c['language']})")


def media_info(path, mime, resumable=False):
    return {"file": path.name, "bytes": path.stat().st_size, "mimetype": mime, "resumable": resumable}


def quota_of(reqs):
    general = sum(QUOTA[r["method"]] for r in reqs if r["method"] not in UPLOAD_BUCKET)
    uploads = sum(QUOTA[r["method"]] for r in reqs if r["method"] in UPLOAD_BUCKET)
    return general, uploads


def quota_line(general, uploads):
    return (f"quota: {general} units from the general bucket (10,000 a day by default) + {uploads} from the "
            f"Video Uploads bucket (100 uploads a day by default)")


# ---------------------------------------------------------------------------------------------
# auth
# ---------------------------------------------------------------------------------------------

def client_secrets_path():
    p = os.environ.get("YT_CLIENT_SECRETS")
    if not p:
        raise Refused("YT_CLIENT_SECRETS is not set: point it at the OAuth desktop client JSON, kept outside this repository")
    path = pathlib.Path(p).expanduser().resolve()
    if not path.exists():
        raise Refused(f"YT_CLIENT_SECRETS file not found: {path}")
    try:
        inside = path.is_relative_to(common.REPO)
    except AttributeError:   # pragma: no cover
        inside = str(path).startswith(str(common.REPO))
    if inside and not (re.match(r"client_secrets?.*\.json$", path.name) or path.is_relative_to(common.TOKENS)):
        raise Refused(f"{path} is inside the public repository and not covered by .gitignore; move it outside the repo")
    return path


def token_path(channel):
    common.channel_dir(channel)   # validates the name
    return common.TOKENS / f"{channel}.json"


def load_credentials(channel):
    from google.auth.transport.requests import Request
    from google.oauth2.credentials import Credentials
    tp = token_path(channel)
    if not tp.exists():
        raise Refused(f"no token for {channel}: run `python3 pipeline/upload/youtube_upload.py auth --channel {channel}`")
    creds = Credentials.from_authorized_user_file(str(tp), SCOPES)
    if not creds.valid:
        if creds.expired and creds.refresh_token:
            creds.refresh(Request())
            save_token(tp, creds)
        else:
            raise Refused(f"token for {channel} is invalid: run auth again")
    return creds


def save_token(tp, creds):
    tp.parent.mkdir(parents=True, exist_ok=True)
    os.chmod(tp.parent, 0o700)
    fd = os.open(tp, os.O_WRONLY | os.O_CREAT | os.O_TRUNC, 0o600)
    with os.fdopen(fd, "w") as f:
        f.write(creds.to_json())


def build_service(creds):
    from googleapiclient.discovery import build
    return build("youtube", "v3", credentials=creds, cache_discovery=False)


def authenticated_channel(service):
    resp = service.channels().list(part="id,snippet", mine=True).execute()
    items = resp.get("items") or []
    if len(items) != 1:
        raise Refused(f"the token sees {len(items)} channels; sign in again and pick exactly one channel")
    return items[0]["id"], items[0].get("snippet", {}).get("title", "")


def confirm_channel(service, ch, channel):
    cid, title = authenticated_channel(service)
    want = ch.get("channel_id") or ""
    if not want:
        raise Refused(f"channel_id is empty in channels/{channel}/channel.yaml. The token belongs to {title!r} ({cid}); "
                      f"if that is the right channel, the owner pastes {cid} into channel.yaml")
    if cid != want:
        raise Refused(f"signed-in channel {title!r} ({cid}) is not {channel}'s channel_id {want}. Nothing was uploaded.")
    return cid, title


def cmd_auth(args, flow_factory=None, service_factory=build_service):
    ch = common.load_channel(args.channel)
    secrets = client_secrets_path()
    if flow_factory is None:
        from google_auth_oauthlib.flow import InstalledAppFlow
        flow_factory = InstalledAppFlow.from_client_secrets_file
    flow = flow_factory(str(secrets), SCOPES)
    print(f"A browser window opens. Sign in, and on Google's screen pick the channel for {args.channel} "
          f"({ch.get('channel_name') or 'name not set'}).")
    creds = flow.run_local_server(port=0, prompt="consent select_account", open_browser=not args.no_browser)
    service = service_factory(creds)
    cid, title = authenticated_channel(service)
    want = ch.get("channel_id") or ""
    if want and cid != want:
        print(f"REFUSED: you picked {title!r} ({cid}), but channels/{args.channel}/channel.yaml says {want}. "
              f"The token was not saved. Run auth again and pick the right channel.", file=sys.stderr)
        return 1
    tp = token_path(args.channel)
    save_token(tp, creds)
    print(f"Saved token for {args.channel} to {tp} (git-ignored). Channel: {title!r} ({cid}).")
    if not want:
        print(f"channel_id is still empty in channels/{args.channel}/channel.yaml. If {title!r} is the right channel, "
              f"paste this there:\n  channel_id: \"{cid}\"\nUploads are refused until it is filled in.")
    return 0


# ---------------------------------------------------------------------------------------------
# upload
# ---------------------------------------------------------------------------------------------

def resumable_upload(request, log=print, sleep=time.sleep):
    """Drive a resumable MediaFileUpload to the end, retrying transient failures with backoff."""
    from googleapiclient.errors import HttpError
    response, retry = None, 0
    while response is None:
        try:
            status, response = request.next_chunk()
            if status is not None:
                log(f"  uploaded {int(status.progress() * 100)}%")
            retry = 0
        except HttpError as e:
            if e.resp.status not in RETRIABLE_STATUS:
                raise
            err = f"HTTP {e.resp.status}"
        except (ConnectionError, TimeoutError, OSError) as e:
            err = f"{type(e).__name__}: {e}"
        else:
            continue
        retry += 1
        if retry > MAX_RETRIES:
            raise Refused(f"upload failed after {MAX_RETRIES} retries ({err})")
        wait = min(2 ** retry, 64)
        log(f"  retriable error ({err}); retrying in {wait} s")
        sleep(wait)
    return response


def media(path, mime, resumable=False):
    from googleapiclient.http import MediaFileUpload
    if resumable:
        return MediaFileUpload(str(path), mimetype=mime, chunksize=8 * 1024 * 1024, resumable=True)
    return MediaFileUpload(str(path), mimetype=mime, resumable=False)


def list_playlists(service):
    found, token, pages = {}, None, 0
    while True:
        resp = service.playlists().list(part="snippet", mine=True, maxResults=50, pageToken=token).execute()
        pages += 1
        for it in resp.get("items") or []:
            found.setdefault(it["snippet"]["title"], it["id"])
        token = resp.get("nextPageToken")
        if not token:
            return found, pages


def write_log(pkg, ch, rec, used, notes):
    s = pkg["settings"]
    vid = rec.get("video_id")
    lines = [
        f"# Upload log: {pkg['dir'].name}", "",
        f"- Date: {dt.datetime.now(dt.timezone.utc).astimezone(dt.timezone(dt.timedelta(hours=5, minutes=30))).strftime('%Y-%m-%d %H:%M IST')}",
        f"- Channel: {pkg['channel']} ({ch.get('channel_name', '')}, {ch.get('channel_id', '')})",
        f"- Episode: {pkg['key']}",
        f"- Video id: {vid}",
        f"- Video link: https://youtu.be/{vid}" if vid else "- Video link: none",
        f"- Studio: https://studio.youtube.com/video/{vid}/edit" if vid else "",
        "- Visibility: private (uploaded by the API; nothing scheduled)",
        f"- Scheduled time: not scheduled. Planned {s.get('schedule', {}).get('date')} {s.get('schedule', {}).get('time')} "
        f"{s.get('schedule', {}).get('timezone')}; schedule in sitting 2 only once release_approved_by is filled.",
        f"- Thumbnail set: {'yes' if rec.get('thumbnail') else 'no'}",
        f"- Captions: {', '.join(rec.get('captions') or []) or 'none'}",
        f"- Playlists: {', '.join(rec.get('playlists') or []) or 'none'}",
        f"- Quota this run: {used[0]} general units, {used[1]} Video Uploads units",
        "", "## Still to do by hand in Studio (the API cannot set these)", "",
    ]
    for f in MANUAL_FIELDS:
        lines.append(f"- {f}: {json.dumps(s.get(f), ensure_ascii=False)}")
    lines.append(f"- altered content: check Studio shows {'Yes' if s.get('altered_content') else 'No'} "
                 "(sent as status.containsSyntheticMedia)")
    if notes:
        lines += ["", "## Anything unusual", ""] + [f"- {n}" for n in notes]
    (pkg["dir"] / "upload-log.md").write_text("\n".join(l for l in lines if l is not None) + "\n", encoding="utf-8")


def cmd_upload(args, service_factory=None, log=print, sleep=time.sleep):
    pkg = load_package(args.package)
    ch = common.load_channel(pkg["channel"])
    state = common.read_state()
    rec = dict(state.get(pkg["key"]) or {})
    if rec.get("package") and rec["package"] != pkg["dir"].name:
        log(f"note: {pkg['key']} was recorded with package {rec['package']}; continuing with its video id")

    # ---- validate everything first (dry run and real run alike) ----
    problems, warnings = validate(pkg, ch)
    for w in warnings:
        log("warning: " + w)
    if problems and not args.dry_run:
        raise Refused("nothing was uploaded:\n  " + "\n  ".join(problems))

    reqs = planned_requests(pkg, rec) if pkg["thumbnail"] and pkg["video"].exists() else []
    if args.dry_run:
        log(f"DRY RUN for {pkg['dir']} ({pkg['key']}). No network calls are made.\n")
        tp = token_path(pkg["channel"])
        log(f"token: {tp} {'exists' if tp.exists() else 'MISSING (run auth --channel ' + pkg['channel'] + ')'}")
        if rec.get("video_id"):
            log(f"already uploaded as {rec['video_id']}: videos.insert will be skipped")
        for i, r in enumerate(reqs, 1):
            log(f"--- request {i}: {r['method']}")
            log(json.dumps({k: v for k, v in r.items() if k != "method"}, indent=2, ensure_ascii=False))
        general, uploads = quota_of(reqs)
        log("\n" + quota_line(general, uploads))
        if problems:
            log("\nREFUSED (a real run would stop here):\n  " + "\n  ".join(problems))
            return 1
        log("\nall checks pass; a real run would make the requests above")
        return 0

    # ---- real run ----
    if service_factory is None:
        service_factory = lambda: build_service(load_credentials(pkg["channel"]))  # noqa: E731
    service = service_factory()
    used = [0, 0]
    notes = []

    def spend(method):
        used[1 if method in UPLOAD_BUCKET else 0] += QUOTA[method]

    cid, title = confirm_channel(service, ch, pkg["channel"])
    spend("channels.list")
    log(f"signed in as {title!r} ({cid}), matches channel.yaml")

    def save():
        rec["package"] = pkg["dir"].name
        rec["updated"] = dt.datetime.now(dt.timezone.utc).isoformat(timespec="seconds")
        state[pkg["key"]] = rec
        common.write_state(state)

    if rec.get("video_id"):
        log(f"already uploaded as {rec['video_id']}; skipping videos.insert")
    else:
        body = video_body(pkg)
        log(f"videos.insert: {pkg['video'].name} ({pkg['video'].stat().st_size / 1e6:.0f} MB), private")
        req = service.videos().insert(part="snippet,status", body=body,
                                      notifySubscribers=bool(pkg["settings"].get("notify_subscribers", True)),
                                      media_body=media(pkg["video"], "video/mp4", resumable=True))
        resp = resumable_upload(req, log=log, sleep=sleep)
        spend("videos.insert")
        rec["video_id"] = resp["id"]
        rec["channel_id"] = cid
        save()
        got = (resp.get("status") or {}).get("privacyStatus")
        if got != "private":
            notes.append(f"videos.insert answered privacyStatus {got!r}, not private: check Studio NOW")
        log(f"  video id {resp['id']} recorded in {common.state_file()}")
    vid = rec["video_id"]

    try:
        if not rec.get("thumbnail"):
            mime = "image/png" if pkg["thumbnail"].suffix == ".png" else "image/jpeg"
            service.thumbnails().set(videoId=vid, media_body=media(pkg["thumbnail"], mime)).execute()
            spend("thumbnails.set")
            rec["thumbnail"] = True
            save()
            log("thumbnails.set: done")
        rec.setdefault("captions", [])
        for c in pkg["settings"].get("captions") or []:
            lang = str(c["language"])
            if lang in rec["captions"]:
                continue
            service.captions().insert(part="snippet", body={"snippet": {"videoId": vid, "language": lang,
                                                                        "name": caption_name(c), "isDraft": False}},
                                      media_body=media(pkg["dir"] / c["file"], "application/octet-stream")).execute()
            spend("captions.insert")
            rec["captions"].append(lang)
            save()
            log(f"captions.insert: {c['file']} done")
        rec.setdefault("playlists", [])
        wanted = [p for p in (pkg["settings"].get("playlists") or []) if p not in rec["playlists"]]
        if wanted:
            found, pages = list_playlists(service)
            used[0] += pages * QUOTA["playlists.list"]
            for name in wanted:
                if name not in found:
                    notes.append(f"playlist {name!r} does not exist on the channel; create it in Studio and rerun")
                    continue
                service.playlistItems().insert(part="snippet", body={"snippet": {
                    "playlistId": found[name], "resourceId": {"kind": "youtube#video", "videoId": vid}}}).execute()
                spend("playlistItems.insert")
                rec["playlists"].append(name)
                save()
                log(f"playlistItems.insert: added to {name!r}")
    finally:
        write_log(pkg, ch, rec, used, notes)
        log(quota_line(*used))
    for n in notes:
        log("note: " + n)
    log(f"done: https://youtu.be/{vid} (private). Log: {pkg['dir'] / 'upload-log.md'}")
    return 0


def cmd_whoami(args):
    service = build_service(load_credentials(args.channel))
    cid, title = authenticated_channel(service)
    print(f"{args.channel}: token belongs to {title!r} ({cid}); quota used: 1 unit")
    return 0


def cmd_categories(args):
    service = build_service(load_credentials(args.channel))
    resp = service.videoCategories().list(part="snippet", regionCode=args.region).execute()
    for it in resp.get("items") or []:
        ok = "assignable" if it["snippet"].get("assignable") else "not assignable"
        mark = "" if CATEGORY_IDS.get(it["snippet"]["title"]) == it["id"] else "   <- differs from CATEGORY_IDS"
        print(f"{it['id']:>3}  {it['snippet']['title']} ({ok}){mark}")
    print("quota used: 1 unit")
    return 0


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="cmd", required=True)
    a = sub.add_parser("auth", help="sign in once per channel and save tokens/<chN>.json")
    a.add_argument("--channel", required=True)
    a.add_argument("--no-browser", action="store_true", help="print the sign-in URL instead of opening a browser")
    u = sub.add_parser("upload", help="upload one package (always private)")
    u.add_argument("package")
    u.add_argument("--dry-run", action="store_true", help="validate and print the exact requests; no network")
    w = sub.add_parser("whoami", help="show which channel a saved token belongs to")
    w.add_argument("--channel", required=True)
    c = sub.add_parser("categories", help="list live video categories to check CATEGORY_IDS")
    c.add_argument("--channel", required=True)
    c.add_argument("--region", default="IN")
    args = ap.parse_args(argv)
    try:
        return {"auth": cmd_auth, "upload": cmd_upload, "whoami": cmd_whoami, "categories": cmd_categories}[args.cmd](args)
    except Refused as e:
        print(f"REFUSED: {e}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    sys.exit(main())
