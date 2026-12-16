# youtube-automation

> **This repository is PUBLIC.** Never commit API keys, OAuth client files (`client_secret*.json`),
> tokens (`tokens/`), `.env` files, phone numbers, AdSense ids or anything else private. Keys are read
> only from environment variables; tokens and client files live in git-ignored paths or outside the
> repo. Renders, packages and narration audio are git-ignored too. Run `git status` before every commit.

The production pipeline of a small faceless YouTube studio: four channels (more later), each video
researched from primary sources, narrated with Sarvam AI text-to-speech, drawn by a local renderer,
packaged to a fixed spec, preflighted, and uploaded **private** through the official YouTube Data API.
Making a video public or scheduling it stays a human step in YouTube Studio.

Read `docs/brief.md` first, then `docs/publishing.md` (the upload rules this code enforces).

## Pipeline

```
channels/chN/episodes/epNNN/
  factpack.md, script.md, narration.txt, storyboard.json, publish.md, assets/, data/, experiment/
        |
        |  voice    pipeline/voice/tts_sarvam.py      (SARVAM_API_KEY)
        v
  audio/narration.wav + .timings.json                                  [git-ignored]
        |
        |  render   pipeline/video/render.js + thumbnail.js  (Node, Chromium, ffmpeg)
        v
  render/epNNN.mp4 + .srt, render/thumbnail.jpg                        [git-ignored]
        |
        |  package  pipeline/package/make_package.py -> preflight.py
        v
packages/chN/<YYYY-MM-DD-slug>/                                         [git-ignored]
  video.mp4  thumbnail.jpg  title.txt  description.txt  tags.txt
  captions.<lang>.srt  settings.yaml  sources.md  preflight.txt
        |
        |  upload   pipeline/upload/youtube_upload.py  (YouTube Data API v3, OAuth per channel)
        v
YouTube: PRIVATE video + thumbnail + captions + playlists; upload-log.md in the package
        |
        v
Human, in Studio (publishing.md (b), sitting 2): review, then schedule once release_approved_by is set
```

## Layout

| Path | What |
|---|---|
| `run.py` | One command per episode, all four steps |
| `pipeline/voice/` | Sarvam TTS script and its offline mock test (`docs/voice.md`) |
| `pipeline/video/` | Storyboard JSON to MP4 + SRT renderer, thumbnail maker, examples, channel test storyboards (`docs/video.md`) |
| `pipeline/package/` | `make_package.py` (upload package per `docs/publishing.md` (c)) and `preflight.py` (extracted verbatim from publishing.md) |
| `pipeline/upload/` | `youtube_upload.py` (`docs/upload.md`) |
| `channels/chN/` | `channel.yaml`, `brand/` (theme, fonts, logos, thumbnail mock-ups), `topics.md`, `episodes/epNNN/` |
| `channels/channels.json` | All ten channel concepts |
| `docs/` | Brief, policy rulebook, research reports (`docs/research/`), niche decision, engineering reports, agent task specs (`docs/agents/`) |
| `tests/` | pytest suite (Google API and Sarvam mocked) |

Differences from the studio's working folders: `03-channels/chN/ep001` became
`channels/chN/episodes/ep001`; `02-engineering/` became `pipeline/`; `00-brief`, `01-strategy` and the
engineering reports moved to `docs/`. The docs still mention the old `/home/claude/studio/...` paths.
Packages live in `packages/chN/<video-id>/` instead of `03-channels/<slug>/videos/<video-id>/`.

## One-time setup

1. **Tools.** Python 3.9+, ffmpeg and ffprobe, Node 18+.
   ```bash
   pip install -r requirements.txt
   (cd pipeline/video && npm ci && npx playwright install chromium)
   ```
2. **Sarvam key.** Type it into the shell so it is not stored in a file or in history:
   ```bash
   read -s SARVAM_API_KEY && export SARVAM_API_KEY
   ```
3. **Google Cloud project** (once, in the owner's Google account, at console.cloud.google.com):
   create a project; *APIs & Services > Library*: enable **YouTube Data API v3**; *OAuth consent
   screen*: external, add the owner's Google account as a test user; *Credentials > Create
   credentials > OAuth client ID > Desktop app*; download the JSON and keep it **outside this repo**.
   ```bash
   export YT_CLIENT_SECRETS=$HOME/secrets/client_secret_youtube.json
   ```
4. **Each channel**: the owner creates and verifies it (publishing.md (a)), then fills in
   `channel_id`, `channel_handle` and `channel_url` in `channels/chN/channel.yaml` (phone and AdSense
   fields take labels and dates only, never numbers or ids). Then authorise it, picking **that channel**
   on Google's account screen:
   ```bash
   python3 pipeline/upload/youtube_upload.py auth --channel ch4
   ```
   This writes `tokens/ch4.json` (git-ignored, mode 600). If the picked channel's id does not match
   `channel.yaml`, the token is not saved. Uploads are refused until `channel_id` is filled in and
   matches the signed-in channel.
5. **Audit note.** Projects created after 28 July 2020 used to be locked to private uploads until
   they passed a YouTube API compliance audit. Google lifted that on 2 November 2026; an audit is now
   needed only for more than the default quota (10,000 units a day; 100 uploads a day). We upload
   private regardless. While the consent screen is in "Testing", refresh tokens expire after 7 days,
   so re-run `auth` weekly or set the consent screen to production. Details and links: `docs/upload.md`.

## Daily use

```bash
python3 run.py ch4 ep001 --dry-run                 # everything local, no network, no upload
python3 run.py ch4 ep001                           # voice, render, package, upload (private)
python3 run.py ch4 ep001 --steps package,upload    # after a re-render
```

- Every step is skippable (`--steps`) and safe to rerun: paid narration is not regenerated when it is
  current, renders are reused when nothing changed, the package re-encode is skipped when the render is
  unchanged, and an episode already uploaded is never uploaded again (its video id is kept in
  `state/uploads.json` and the package's `upload-log.md`; a rerun only finishes missing steps).
- The uploader refuses to run when `preflight.txt` has any FAIL line, when the description still has a
  `[... link ...]` placeholder, or when the channel check fails. Don't edit the checks to get past
  them. Fix the package.
- After upload, follow `docs/publishing.md` (b), sitting 2: check the private video in Studio, set the
  fields the API cannot (end screen, comments, cards), and schedule only once `release_approved_by`
  is filled in.
- Quota: one upload with one caption track costs 451 units of the 10,000 daily general quota plus 1
  of the 100 daily uploads. Each run prints its cost.

## Tests

```bash
python3 -m pytest
```

`tests/test_make_package.py` builds real packages from a generated 40-second clip;
`tests/test_youtube_upload.py` mocks the Google client; `tests/test_voice_mock.py` runs the Sarvam
script against a local stand-in server.
