# Uploading with the YouTube Data API v3

Written 16 December 2026 by the Build Engineer for `pipeline/upload/youtube_upload.py`.
No request has been sent to Google from this machine: the network here cannot reach Google's API hosts.
Every fact below was read on the official Google for Developers pages linked, through a fetch tool
that returns stored copies (retrieval dates 15 to 16 December 2026). Re-check before relying on a number.

## What was confirmed

| Topic | What the docs say | Source |
|---|---|---|
| Upload endpoint | `POST https://youtube.googleapis.com/upload/youtube/v3/videos`; accepted media `video/*`, `application/octet-stream`; maximum file size 256 GiB | [videos.insert](https://developers.google.com/youtube/v3/docs/videos/insert) |
| Request parameters | `part` (required), `notifySubscribers` (default `true`), plus content-owner parameters we do not use | [videos.insert](https://developers.google.com/youtube/v3/docs/videos/insert) |
| `snippet.title` | At most 100 characters, any UTF-8 except `<` and `>` | [videos resource](https://developers.google.com/youtube/v3/docs/videos) |
| `snippet.description` | At most 5,000 characters, no `<` or `>` | [videos resource](https://developers.google.com/youtube/v3/docs/videos) |
| `snippet.tags[]` | 500 characters in total; a tag with a space counts as quoted (+2), separators count; over-long, one-character and duplicate tags are dropped silently | [videos resource](https://developers.google.com/youtube/v3/docs/videos) |
| `snippet.categoryId`, `defaultLanguage`, `defaultAudioLanguage` | Category id; language of title and description; language of the audio track | [videos resource](https://developers.google.com/youtube/v3/docs/videos) |
| `status.privacyStatus` | `public`, `unlisted` or `private`. **Defaults to `public` on insert if omitted**, so the script always sends `private` | [videos resource](https://developers.google.com/youtube/v3/docs/videos) |
| `status.selfDeclaredMadeForKids` | Settable on insert | [videos resource](https://developers.google.com/youtube/v3/docs/videos) |
| `status.containsSyntheticMedia` | **Exists.** Lets the channel owner "disclose that a video contains realistic Altered or Synthetic (A/S) content"; settable on `videos.insert` and `videos.update`; echoed in write responses, not returned by `videos.list`. Added 30 October 2024. The script sets it from `settings.yaml` `altered_content`. The `VideoStatus` schema bundled with google-api-python-client 2.204.1 also lists it | [videos resource](https://developers.google.com/youtube/v3/docs/videos), [revision history](https://developers.google.com/youtube/v3/revision_history) |
| `status.embeddable`, `status.license`, `status.publishAt` | `license` is `youtube` or `creativeCommon`; `publishAt` only with `private` (the script never sets it: scheduling is sitting 2, by a person) | [videos resource](https://developers.google.com/youtube/v3/docs/videos) |
| thumbnails.set | Only `videoId` required; `image/jpeg`, `image/png`, `application/octet-stream`; up to 50 MiB (2 MiB for the Movies category) | [thumbnails.set](https://developers.google.com/youtube/v3/docs/thumbnails/set) |
| captions.insert | `part=snippet`; body needs `snippet.videoId`, `snippet.language`, `snippet.name` (up to 150 bytes), optional `isDraft`; up to 20 MiB; `sync` is deprecated, so the file must carry its own timings | [captions.insert](https://developers.google.com/youtube/v3/docs/captions/insert) |
| playlistItems.insert | Body needs `snippet.playlistId` and `snippet.resourceId` (`kind: youtube#video`, `videoId`) | [playlistItems.insert](https://developers.google.com/youtube/v3/docs/playlistItems/insert) |

## Quota

From [Quota calculator](https://developers.google.com/youtube/v3/determine_quota_cost) and the
[revision history](https://developers.google.com/youtube/v3/revision_history):

| Call | Cost | Bucket |
|---|---|---|
| `videos.insert` | 1 | Its own "Video Uploads" bucket: default 100 uploads a day (and 100 a minute) per project. Since 1 June 2026 `videos.insert` and `search.list` have their own buckets; on 4 December 2025 an upload's cost fell from about 1,600 units to about 100, before the bucket change |
| `channels.list`, `playlists.list`, `videos.list` | 1 | General, 10,000 units a day by default |
| `thumbnails.set` | 50 | General |
| `playlistItems.insert` | 50 | General |
| `captions.insert` | 400 | General |

One upload here costs 1 Video Uploads unit plus 1 + 50 + 400 per caption file (+ 1 + 50 per
playlist) general units: **451 general units** for one caption track and no playlist. Four channels a
day is about 1,800 of the 10,000. Captions are the expensive part. The script prints the cost of each run.

## Unverified projects and the audit: the rule has changed

The task asked for "the rule that uploads from unverified API projects are locked private until an
audit". The current docs say that rule **no longer applies**:

- 28 July 2020: videos uploaded through `videos.insert` from unverified API projects created after
  that date were restricted to private viewing mode; lifting it required a compliance audit.
- **2 November 2026**: "Videos uploaded through the videos.insert method from unverified API projects
  are no longer restricted to private viewing mode." The `status.privacyStatus` entry of the videos
  resource now says uploads from unverified projects "are not restricted to private viewing mode".
  Sources: [revision history](https://developers.google.com/youtube/v3/revision_history),
  [videos resource](https://developers.google.com/youtube/v3/docs/videos).
- Still true: more than the default quota needs an API Compliance Audit (revision history, 1 July 2021),
  through the [YouTube API Services audit and quota extension form](https://support.google.com/youtube/contact/yt_api_form).

For this studio it changes little: every upload goes up private by our own rule, and is made public
or scheduled by a person in Studio after review (publishing.md (b), sitting 2).

Separately: a project whose OAuth consent screen has an external user type and publishing status
"Testing" is "issued a refresh token expiring in 7 days"
([Using OAuth 2.0 to Access Google APIs](https://developers.google.com/identity/protocols/oauth2)).
So either re-run `auth` for each channel weekly, or set the consent screen to "In production"
(Google may then show an "unverified app" warning on sign-in, which the owner can accept for their
own app).

## Not verified

- No live call has been made, so nothing here is tested against the real service. The unit tests
  mock the Google client.
- Category ids in `CATEGORY_IDS` (Education 27, Science & Technology 28, ...) are YouTube's standard
  ids, not read from a page today. Check them once with
  `python3 pipeline/upload/youtube_upload.py categories --channel ch4` (1 unit).
- Whether `captions.insert` accepts an empty `name`: the script sends "Narration (<lang>)".
- The quota cost pages for `thumbnails.set`, `captions.insert` and `playlistItems.insert` themselves
  do not state a cost; the figures come from the quota calculator only.
- Whether YouTube's daily upload limit for a new channel is reached before the API's 100 a day: the
  help pages give no number (publishing.md 3.2).

## What the API cannot do (stays manual in Studio)

Comments on/off and moderation, like-count display, Shorts remixing, automatic chapters, end screens,
cards, age restriction, and scheduling. The script lists them in each `upload-log.md`. It refuses
packages with `age_restricted: true` or `paid_promotion: true`.
