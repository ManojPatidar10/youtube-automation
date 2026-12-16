# Publishing: channel setup, upload runbook and upload package

Author: Publishing Engineer. Date: 13 December 2026. Nothing was uploaded and YouTube Studio was not opened.

## 1. Headline findings

1. **One phone number can verify only 2 channels per year.** A 10-channel portfolio needs at least 5 phone numbers, or a staggered launch. Without phone verification a channel cannot use custom thumbnails or upload videos longer than 15 minutes. ([Verify your YouTube account][verify])
2. **One Google Account can manage up to 100 channels**, so one account is enough for the whole portfolio. ([Switch between channels][switch])
3. **"Add additional channels to your account" is listed as an advanced feature**, alongside chapters and clickable description links. Advanced features come from channel history or from the owner's ID or video verification. The page does not explain the channel item further, so the owner should expect an identity check early. ([Feature access][features])
4. **YouTube publishes no number for the daily upload limit.** It only says a limit exists, varies by country and channel history, and resets after 24 hours. ([Common uploading errors][errors])
5. **One AdSense for YouTube account pays all channels.** Only one account per payee name is allowed; a duplicate is not approved and monetisation is turned off for that channel. ([Set up AdSense for YouTube][adsense-setup])
6. **A policy problem on one channel can reach all of them.** Demonetisation or termination "may apply to all of your existing channels, any new channels that you create". ([Channel monetisation policies][monpol])
7. **The thumbnail spec has changed.** The help page now recommends 3840 x 2160, JPG or PNG, up to 50 MB. The older 1280 x 720 and 2 MB figures no longer appear on it. ([Custom thumbnails][thumb])
8. **The YouTube Partner Program page confirms a change on 1 February 2027 but gives no numbers.** It says updates take effect that day and updated terms must be accepted in Studio by 31 January 2027. The doubling of thresholds reported by vidIQ is not on the page. ([YPP overview][ypp])

## 2. How this was checked

- Every fact below links to the official page it came from. Pages are on support.google.com unless marked.
- Pages were read through a fetch tool that returns a summary with short quotes, taken from stored copies retrieved between 3 October and 13 December 2026. Direct download of support.google.com was blocked here, so I could not compare the quotes against the raw pages. Text in quotation marks is as the tool returned it.
- The live YouTube Studio screens were not inspected. Button names come from the help pages and may lag the real interface.
- "Team default" means my recommendation, not a YouTube rule.

## 3. Facts the plan rests on

### 3.1 Many channels under one Google Account

| Fact | Source |
|---|---|
| "You can manage up to 100 channels from one Google Account." Only one channel is active at a time. | [Switch between channels][switch] |
| A personal channel uses the Google Account's name and can only be managed by that person. | [Create a channel][create] |
| A channel "with a business or other name" creates a new Brand Account, can carry a different name, and can have several owners and managers. | [Create a channel][create] |
| Each Brand Account holds one channel: "If the Brand Account already has a channel, you can't create a new one." | [Create a channel][create] |
| To switch on a computer: profile picture, then "Switch account", then pick the channel. The name and icon at top right show the active channel. | [Switch between channels][switch] |
| If a channel is missing from the list, switch at studio.youtube.com. | [Switch between channels][switch] |
| Brand Accounts are listed at myaccount.google.com/brandaccounts. | [Check for a Brand Account][brandcheck] |
| Brand Account roles are "not recommended"; YouTube says to use channel permissions for giving other people access. Brand Account channels "must first migrate to channel permissions". | [Brand Account roles][brandroles], [Channel permissions][perms] |
| Channel permission roles: Owner, Manager, Editor, Editor (Limited), Subtitle Editor, Viewer, Viewer (Limited). Managers and Editors can upload and publish. An invitation expires after 30 days. | [Channel permissions][perms] |
| Deleting the primary owner's Google Account deletes the linked channel. | [Migrate to channel permissions][migrate] |
| A channel can be moved between Brand Accounts by its primary owner, but channel permissions must be switched off and invited users removed first. | [Move a channel][move] |

### 3.2 What a new channel can and cannot do

| Tier | How to get it | What it unlocks | Source |
|---|---|---|---|
| Standard | Create the channel, with no active Community Guidelines strike | Upload videos and Shorts (lower daily limit), create playlists, Posts tab | [Feature access][features] |
| Intermediate | Verify a phone number by text or voice call | Videos longer than 15 minutes, custom thumbnails, live streaming, podcasts, copyright claim appeals | [Feature access][features], [Verify][verify] |
| Advanced | Enough channel history, or the primary owner's ID or video verification | Higher daily limits, chapters, clickable links in descriptions, pinned comments, A/B testing of titles and thumbnails, applying for monetisation, "Add additional channels to your account" | [Feature access][features], [Advanced features][advanced] |

Other verified limits:

- Phone numbers: "a phone number can only be associated with 2 channels per year." ([Verify][verify]) "If you've already verified 2 channels with 1 phone number, you must verify a different phone number." ([Advanced features][advanced])
- On a Brand Account channel, owners and managers can phone-verify. ([Phone verification][phonefeatures])
- ID or video verification: "Only primary channel owners can verify their identity". The birthdate on the ID must match the Google Account. Review usually takes about 24 hours. It "isn't available to all creators". ([Advanced features][advanced])
- Losing advanced features: strikes and similar problems can restrict access, with an email notice. Active, compliant channels "can usually rebuild sufficient channel history within 2 months." ([Advanced features][advanced])
- Without verification, uploads are capped at 15 minutes. With it, the maximum is "256 GB or 12 hours, whichever is less." ([Longer videos][long])
- Daily upload limit: "There's a limit to how many videos a channel can upload each day across desktop, mobile, and YouTube API." No number is given. "Limits may vary by country/region or channel history." ([Upload videos][upload], [Common uploading errors][errors])
- 2-Step Verification: the Partner Program checklist says "Make sure 2-Step Verification is turned on for your Google Account." ([YPP overview][ypp]) YouTube recommends a passkey and recovery phone and email. ([Secure your channel][secure])

### 3.3 AdSense for YouTube with several channels

| Fact | Source |
|---|---|
| "You can also monetize more than one YouTube channel using the same AdSense for YouTube account." | [Set up AdSense for YouTube][adsense-setup] |
| "Only one AdSense or AdSense for YouTube account under the same payee name is allowed." Duplicates are not approved and monetisation is turned off for the associated channel. | [AdSense for YouTube][adsense-yt], [Set up][adsense-setup] |
| An existing AdSense account can be used: sign in with the Google Account that owns it. | [Set up][adsense-setup] |
| Linking starts in each channel's Studio: Earn tab, then Start on the "Sign-up for AdSense for YouTube" card. Approval of a new account "can take up to several days". | [Set up][adsense-setup] |
| The linked account can be changed only once every 32 days. | [Change linked account][adsense-change] |
| YouTube earnings sit in their own payments account with their own threshold, separate from website AdSense. | [AdSense for YouTube][adsense-yt] |
| Thresholds in USD: tax info 0, identity and address verification 10, payment method 10, payment 100. | [Revenue thresholds][thresholds] |
| Tax info is required from every creator regardless of location. | [How to get paid][getpaid] |
| Address PIN: a 6-digit code posted after identity is verified, usually 3 to 4 weeks. It must be entered within 4 months or the channel is demonetised. Three wrong entries also demonetise it. | [PIN verification][pin] |
| AdSense allows one account per publisher. A separately registered organisation may hold its own account. | [More than one AdSense account][adsense-multi] |
| Joining the Partner Program also needs advanced features, 2-Step Verification and no active strikes. | [YPP overview][ypp] |

### 3.4 File specifications

**Video** ([Recommended encoding][encoding], [Resolution][resolution], [Supported formats][formats])

| Setting | Official recommendation | Team default |
|---|---|---|
| Container | MP4, moov atom at the front (fast start), no edit lists | Same |
| Video codec | H.264, progressive, High Profile, 2 consecutive B-frames, closed GOP of half the frame rate, CABAC, variable bitrate, 4:2:0 | Same |
| Frame rate | Same as the source. Common: 24, 25, 30, 48, 50, 60 | 30 |
| Resolution | 16:9. 1080p is 1920 x 1080; 1440p is 2560 x 1440; 2160p is 3840 x 2160 | 1920 x 1080 |
| Video bitrate, SDR | 1080p: 8 Mbps (12 at 48 to 60 fps). 1440p: 16 (24). 2160p: 35 to 45 (53 to 68). 720p: 5 (7.5) | 8 Mbps |
| Audio codec | AAC-LC, Opus or Eclipsa Audio; stereo or stereo plus 5.1; 48 kHz | AAC-LC stereo 48 kHz |
| Audio bitrate | Mono 128 kbps, stereo 384 kbps, 5.1 512 kbps | 384 kbps |
| Colour | BT.709 for SDR | BT.709 |
| Padding | "avoid adding padding or black bars directly to your video" | None |
| Size and length | 256 GB or 12 hours, whichever is less ([Longer videos][long]) | Well under |

- Audio files alone (MP3, WAV) cannot be uploaded as a video. ([Supported formats][formats])
- YouTube's steps for uploading a Short describe it as a file "Up to 3 minutes" with "a square or vertical aspect ratio". Long-form videos should stay 16:9 so they are not taken for Shorts. ([Upload Shorts][shorts])

**Thumbnail** ([Custom thumbnails][thumb])

| Setting | Value |
|---|---|
| Resolution | 3840 x 2160 recommended for videos (2160 x 3840 for Shorts); minimum width 640 pixels |
| Aspect ratio | 16:9 for videos, 9:16 for Shorts |
| Format | JPG or PNG |
| Maximum file size | 50 MB on desktop |
| Requirements | Phone-verified channel. A daily custom-thumbnail limit exists; no number is given |
| Policy | Must follow Community Guidelines. A violation can bring a strike; repeat violations can remove custom thumbnails for 30 days |

**Captions** ([Supported caption files][capformats], [Add captions][capadd])

- Recommended for beginners: SubRip (.srt) or SubViewer (.sbv). Also accepted: .vtt, .ttml, .dfxp, .sami, .scc and others.
- For .srt: "Only basic versions of these files are supported. No style info (markup) is recognized. The file must be in plain UTF-8."
- Timing line format: `00:00:00,599 --> 00:00:04,160`.
- Automatic captions exist for English, Hindi, Bengali, Tamil, Telugu, Marathi, Gujarati, Kannada, Malayalam and Punjabi, but YouTube says to "add professional captions first" and to review automatic ones. ([Automatic captions][autocap])

---

## (a) One-time setup checklist: things only the owner can do

These need the owner's phone, ID, face, address or bank details, or (B1) create something permanent in the owner's account. No agent should attempt them.

### Once, for the Google Account

| # | Action | Why | Source |
|---|---|---|---|
| A1 | Choose the one Google Account that will own every channel. Check that its birthdate is correct. | ID verification fails if the ID and account birthdates differ. Deleting this account deletes its channels. | [Advanced features][advanced], [Migrate][migrate] |
| A2 | Turn on 2-Step Verification, ideally with a passkey. Add a recovery phone and email. | Required for the Partner Program, and this account is the single point of failure for the portfolio. | [YPP overview][ypp], [Secure your channel][secure] |
| A3 | Gather phone numbers: one per two channels launched within a year (10 channels need 5). Label them SIM-A, SIM-B and so on. | "a phone number can only be associated with 2 channels per year." | [Verify][verify] |
| A4 | Decide who the AdSense payee is (the owner personally, or a registered organisation) and whether an AdSense account already exists under that name. | One account per payee name. A duplicate turns monetisation off. | [Set up][adsense-setup], [More than one account][adsense-multi] |

### For each channel

| # | Action | Where | Source |
|---|---|---|---|
| B1 | Create the channel "with a business or other name" so it gets its own Brand Account, name and handle. The team supplies the name, handle and profile picture. | youtube.com, channel list, "Create a new channel" | [Create a channel][create] |
| B2 | Phone-verify the channel with a code sent by text or voice call. Record which SIM label was used and the date. | Studio, Settings, Channel, Feature eligibility, Intermediate features, "Verify phone number" (or youtube.com/verify) | [Advanced features][advanced], [Verify][verify] |
| B3 | Request advanced features by ID or video verification, if Studio offers it. If not offered, the channel must build history first. | Studio, Settings, Channel, Feature eligibility, Advanced features, "Access features" | [Advanced features][advanced] |
| B4 | When the channel becomes eligible: link the single AdSense for YouTube account. Choose the existing account; never create a second. | Studio, Earn, Start on the AdSense for YouTube card | [Set up][adsense-setup] |

If B1 is refused for the second or later channel, complete B3 on the first channel and try again. The feature table lists adding channels as an advanced feature. ([Feature access][features])

### Once, for payments (only when the first channel qualifies)

| # | Action | Detail | Source |
|---|---|---|---|
| C1 | Check the payee name and address in AdSense for YouTube | The PIN letter goes to this address | [How to get paid][getpaid] |
| C2 | Submit tax information | Required from all creators; threshold is 0 USD | [Revenue thresholds][thresholds] |
| C3 | Verify identity when asked | Triggered at 10 USD of earnings | [Revenue thresholds][thresholds] |
| C4 | Enter the posted PIN | Arrives in 3 to 4 weeks; 4-month deadline; 3 wrong tries demonetise the channel | [PIN verification][pin] |
| C5 | Add a payment method | Available at 10 USD; paid out from 100 USD | [Revenue thresholds][thresholds] |
| C6 | Accept the updated Partner Program terms by 31 January 2027, for any channel already in the programme | Needed "to continue fully monetizing" | [YPP overview][ypp] |

### Setup the team can do in the owner's browser (not owner-only)

| # | Action | Where | Source |
|---|---|---|---|
| D1 | Set the channel audience: "No, set this channel as not made for kids" for every channel except a kids' channel | Studio, Settings, Channel, Advanced settings, Audience | [Audience][audience] |
| D2 | Set upload defaults: visibility Private, category, language, description footer, comment setting | Studio, Settings, Upload defaults | [Upload defaults][defaults] |
| D3 | Create the playlists named in the channel file | Studio, Create, New playlist. Title limit 150 characters, description 5,000 | [Playlists][playlists] |
| D4 | Record the channel name, handle, channel URL, SIM label, verification date and feature tier in the channel file | Section (c) | |

Upload defaults apply only to browser uploads, which is how this team uploads. ([Upload defaults][defaults])

---

## (b) Upload runbook

The upload happens in two sittings. First upload and save as Private. Then, after processing and checks have finished and the release is approved, schedule it.

**Why two sittings:** YouTube recommends "waiting for checks to complete before making a video public" ([Monetising uploads][monupload]). A private video can still be reviewed for ad suitability and copyright ([Privacy settings][privacy]). Scheduling only works from Private ([Schedule][schedule]). It also lets a second agent review the real watch page before anyone else sees it.

### Stop rules

Stop, change nothing, and report to the owner if any of these happen:

- The channel name or handle at top right does not match the package.
- Studio asks for a password, phone code, ID or any identity step.
- "Daily upload limit reached" appears. Wait 24 hours; the limit counts across desktop, mobile and API, so no other route helps. ([Common uploading errors][errors])
- Checks reports a copyright issue, or any policy warning appears.
- A field named in this runbook is missing or worded very differently.

Never touch Settings, Permissions, Earn, or any delete control during an upload sitting.

### Sitting 1: upload and save as Private

| Step | Screen and field | Limit or rule | Team default | Why |
|---|---|---|---|---|
| 1 | Run the preflight in section (c) | | All checks pass | Catches every hard limit before the browser opens |
| 2 | Switch channel: profile picture, "Switch account" | One active channel at a time ([Switch][switch]) | Confirm name and handle match `settings.yaml` | Uploading to the wrong channel is the costliest mistake |
| 3 | Studio: Create, "Upload videos", select `video.mp4` | Up to 15 files at once ([Upload][upload]) | One file per upload | Keeps one package matched to one video |
| 4 | Details: Title | 100 characters; no `<` or `>` ([Upload][upload], [API reference][api]) | Paste `title.txt` | |
| 5 | Details: Description | 5,000 characters; no `<` or `>` ([Upload][upload], [API reference][api]) | Paste `description.txt` | Holds chapters, sources and hashtags |
| 6 | Details: Thumbnail | See 3.4; needs phone verification ([Thumbnail][thumb]) | Upload `thumbnail.jpg` | Never accept an auto-generated frame |
| 7 | Details: Playlist | Playlists must already exist ([Playlists][playlists]) | Tick the names listed in `settings.yaml` | |
| 8 | Details: Audience | Required for every video. Options: "Yes, it's 'Made for Kids'" or "No, it's not 'Made for Kids'" ([Audience][audience]) | "No" unless the video is genuinely for children | Must be answered truthfully. "Made for Kids" removes comments, personalised ads, cards, end screens, the notification bell and save-to-playlist. A wrong answer risks legal and platform consequences |
| 9 | Details: Age restriction | ([Upload][upload]) | No restriction | Content is general-audience explainers. Flag any exception in `settings.yaml` |
| 10 | Related video | Shorts only ([Upload][upload]) | Skip for long-form | |
| 11 | Click "Show more" | | | Remaining Details fields are hidden until then |
| 12 | Branded content (paid promotion) | Tick only for a paid placement, sponsorship or endorsement ([Paid promotion][paid]) | Not ticked | No sponsors |
| 13 | Altered content (the disclosure page calls it "AI use" under "Attributes") | Required when AI-made or altered content "seems realistic". Options: Yes or No ([Upload][upload], [AI disclosure][ai]) | Use the value in `settings.yaml`. See the decision rule below | Honest answer is mandatory. Repeated non-disclosure can bring a forced label, removal or Partner Program suspension |
| 14 | Automatic chapters: "Allow automatic chapters" | On by default; manual chapters override it ([Chapters][chapters]) | Leave ticked | Fallback while a channel lacks advanced features |
| 15 | Featured places | Can be opted out ([Upload][upload]) | Leave as is | No effect on our content |
| 16 | Tags | 500 characters in total by the API's counting ([API reference][api]). The help page gives no limit and says tags "play a minimal role" ([Tags][tags]) | Paste `tags.txt` | Mainly for common misspellings |
| 17 | Language and caption certification | Sets the original language of the video, title and description ([Language][lang]) | Narration language. Certification: leave unset | Needed for correct captions. Certification relates to US FCC caption rules ([Caption certification][capcert]) |
| 18 | Recording date and location | ([Upload][upload]) | Leave blank | Nothing was filmed |
| 19 | License and distribution | Standard YouTube License is the default; the other choice is Creative Commons, which lets others reuse the work ([License][license]) | Standard licence; embedding allowed; notify subscribers ticked | Creative Commons would give away reuse rights |
| 20 | Shorts remixing | "Allow others to create Shorts using the audio of your video" ([Upload][upload]) | Leave at default. Restrict if any third-party licensed audio is in the video | A licence bought by us may not cover reuse by others |
| 21 | Category | For Education, extra optional fields appear ([Upload][upload]) | Value in `settings.yaml` | |
| 22 | Comments and ratings | On, Pause or Off. Moderation: None, Basic, Strict, Hold all ([Comments][comments]) | On, Basic, like count shown | Comments stay open while obvious abuse is held |
| 23 | Monetization and Ad suitability | Only shown to Partner Program channels ([Upload][upload]) | Skip until the channel is in the programme | |
| 24 | Video elements: Subtitles | Upload file, "With timing" ([Add captions][capadd]) | Upload `captions.<lang>.srt` | Our script is the exact transcript, so captions can be exact |
| 25 | Video elements: End screen | Video at least 25 seconds. Covers the last 5 to 20 seconds. Up to 4 elements at 16:9. Not on kids' videos. Link elements need the Partner Program ([End screens][endscreen]) | 20 seconds: one Video ("best for viewer"), one Subscribe, one Playlist | Editors must leave the last 20 seconds clear for it |
| 26 | Video elements: Cards | Up to 5. Types: video, playlist, channel, link. Not on kids' videos. Link cards need the Partner Program ([Cards][cards]) | Only those listed in `settings.yaml`; usually none | Add one only where an earlier video is mentioned |
| 27 | Checks | Copyright check runs in the background; results are not final ([Upload][upload]) | Wait and read the result. Any issue: stop | |
| 28 | Visibility | Private, Unlisted, Public, or Schedule. Closing the window early saves as Private ([Upload][upload]) | **Private**, then Save | Nothing goes public in sitting 1 |
| 29 | Copy the video link from the dialog into `upload-log.md` | | | The next sitting and the reviewers need it |

**Altered content decision rule.** YouTube requires a "Yes" when the video does any of these: makes a real person appear to say or do something they did not; alters footage of a real event or place; generates a realistic scene that did not occur; or uses AI-made music as its main focus. No disclosure is needed for non-realistic content such as a fully animated video, or for AI help with scripts, outlines, titles, thumbnails, infographics and captions. ([AI disclosure][ai])

- The producer of each video sets `altered_content` and writes the reason in `settings.yaml`. The uploader does not decide.
- The page does not say whether a generic text-to-speech narrator, such as a Sarvam voice, needs disclosure. It only exempts "cloning one's own voice". This is listed in section (d).
- Team default while that is open: if in doubt, answer Yes. "Disclosing AI content alone won't limit a video's audience or impact its eligibility to earn money." ([AI disclosure][ai])
- My reading of the rule: photorealistic AI images of historical or mythological scenes are a realistic scene that did not occur, so answer Yes.

### Sitting 2: review and schedule

| Step | Action | Rule | Source |
|---|---|---|---|
| 1 | Switch to the channel and open the video from Content | Same check as sitting 1, step 2 | [Switch][switch] |
| 2 | Confirm processing has finished in HD | "Higher qualities such as 4K or HD may take more time to process." | [Upload][upload] |
| 3 | Confirm Checks shows no issue | Any issue: stop | [Monetising uploads][monupload] |
| 4 | Play the private video. Check title, thumbnail, captions, chapters, end screen | Chapters need advanced features and no active strike, so they may not show on a new channel | [Chapters][chapters] |
| 5 | Confirm `release_approved_by` is filled in `settings.yaml` | Empty means do not schedule | Team rule |
| 6 | Visibility, Schedule: set the date, time and time zone from `settings.yaml`, then Schedule | The video stays private until that time. A strike blocks scheduled publishing | [Schedule][schedule] |
| 7 | Record the scheduled time in `upload-log.md` | The public date shown on the watch page follows Pacific Time, so it can differ from IST | [Schedule][schedule] |

### Pacing

- Team default: at most one new video per channel per day until the channel has advanced features. YouTube gives no number, and advanced features bring "higher daily upload limits". ([Advanced features][advanced])
- Each video needs a unique description: "Be sure that each video has a unique description." ([Description tips][desc])

---

## (c) Upload package spec

One folder per video. Suggested location: `/home/claude/studio/03-channels/<channel-slug>/videos/<video-id>/`, where `<video-id>` is `YYYY-MM-DD-short-slug` using the planned publish date. The file names inside the folder are fixed.

### Required files

| File | Content | Hard rules |
|---|---|---|
| `video.mp4` | Final video | Spec in 3.4. Long-form is 16:9. Last 20 seconds left clear for the end screen |
| `thumbnail.jpg` or `thumbnail.png` | Custom thumbnail | 3840 x 2160, 16:9, at most 50 MB. Exactly one of the two |
| `title.txt` | Title, one line | At most 100 characters. No `<` or `>` |
| `description.txt` | Full description, ready to paste | At most 5,000 characters. No `<` or `>`. Layout below |
| `tags.txt` | Tags on one line, comma-separated | At most 500 characters, counted as: each tag, plus 2 if it contains a space, plus 1 between tags |
| `captions.<lang>.srt` | Captions in the narration language, for example `captions.hi.srt`. The TTS tool's `*.timings.json` is the natural source | SubRip, plain UTF-8, no markup, timed to the final video, not just to the narration file |
| `settings.yaml` | Every choice field | Template below. No field left blank |
| `sources.md` | Every factual claim in the video with its link, plus the origin and licence of every image, clip, font, sound and music track | Required by brief rules 1 and 3. Also supports the altered-content answer |
| `preflight.txt` | Output of the preflight script | No FAIL lines (the script exits with code 0) |
| `upload-log.md` | Written by the uploader: date, channel, video link, visibility, scheduled time, anything unusual | Created in sitting 1 |

Optional: extra caption languages as `captions.<lang>.srt`; `pinned-comment.txt` (pinning is an advanced feature, see [Feature access][features]).

### Layout of `description.txt`

1. Two or three lines saying what the video covers, with its 1 or 2 main keywords. Viewers see these lines first. ([Description tips][desc])
2. Chapters: at least three lines, each a timestamp then a title. The first must be `00:00`, in ascending order, each chapter at least 10 seconds. ([Chapters][chapters])
3. Sources: the main links from `sources.md`. Links are not clickable until the channel has advanced features. ([Feature access][features])
4. The channel's standard footer.
5. Exactly three hashtags on the last line, with no spaces inside a hashtag. Up to three show by the title. More than 60 and YouTube ignores all of them. ([Hashtags][hashtags])

### `settings.yaml` template

```yaml
package_version: 1
channel_slug: india-explained         # folder name of the channel
channel_handle: "@handle"             # must match what Studio shows after switching
video_id: 2027-01-05-example-slug     # same as the folder name
format: long                          # long | short
language: hi                          # narration, title and description language
audience_made_for_kids: false         # true only for content made for children
age_restricted: false
paid_promotion: false
altered_content: false                # true | false, decided by the producer
altered_content_reason: "Diagrams and motion graphics only. No realistic AI scenes. Narration is a stock text-to-speech voice."
allow_automatic_chapters: true
license: standard                     # standard | creative_commons
allow_embedding: true
notify_subscribers: true
shorts_remixing: default              # default | restricted
category: Education                   # exact name from the Studio dropdown
comments: on                          # on | pause | off
comment_moderation: basic             # none | basic | strict | hold_all
show_like_count: true
playlists:
  - "Exact playlist name"
captions:
  - file: captions.hi.srt
    language: hi
end_screen:
  length_seconds: 20
  elements:
    - {type: video, choice: best_for_viewer}
    - {type: subscribe}
    - {type: playlist, name: "Exact playlist name"}
cards: []                             # up to 5: {type: video, target: <link>, at: "MM:SS", teaser: "", message: ""}
visibility_initial: private           # always private
schedule:
  date: 2027-01-05
  time: "18:30"
  timezone: Asia/Kolkata
release_approved_by: ""               # name and date; empty means do not schedule
```

### Channel file

Each channel folder holds `channel.yaml`, filled in during setup: `channel_slug`, `channel_name`, `channel_handle`, `channel_url`, `language`, `default_category`, `audience_made_for_kids`, `playlists` (exact names), `description_footer`, `phone_verified_on`, `phone_label` (for example SIM-A; never the number itself), `feature_tier` (standard, intermediate or advanced), `adsense_linked_on`.

### Encoding command

This is my mapping of YouTube's recommended settings to ffmpeg, not a YouTube-published command.

```bash
ffmpeg -i master.mov \
  -c:v libx264 -profile:v high -pix_fmt yuv420p -preset slow \
  -b:v 8M -maxrate 12M -bufsize 16M -bf 2 -g 15 -flags +cgop -r 30 \
  -color_primaries bt709 -color_trc bt709 -colorspace bt709 -color_range tv \
  -c:a aac -b:a 384k -ar 48000 -ac 2 \
  -movflags +faststart -use_editlist 0 video.mp4
```

- Tested here on 13 December 2026 with ffmpeg 6.1.1 on a 6-second synthetic clip. The output read back as H.264 High, 4:2:0, progressive, 30 fps, BT.709, AAC-LC 48 kHz stereo, moov before mdat, a keyframe every 15 frames, and no edit list.
- `-g` is half the frame rate. Change it if the frame rate changes.
- With `-use_editlist 0` the test file's video stream started 0.067 seconds (2 frames) after the audio. Without that flag ffmpeg writes an edit list, which YouTube says to avoid. The Video Engineer should pick one and check sync by eye.
- Not tested against YouTube's own processing, because nothing has been uploaded.

### Preflight script

Run as `python3 preflight.py <video-folder> > <video-folder>/preflight.txt`. Tested here on a sample package; it needs `ffprobe`. It checks limits from sections 3.4 and (b) only, not content quality.

```python
#!/usr/bin/env python3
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
```

### Flags for particular niches

| Niche | Flag | Source |
|---|---|---|
| 14 Kids' learning | Must be set "Made for Kids": no comments, personalised ads, cards, end screens, notification bell or save-to-playlist. The runbook defaults for those fields do not apply | [Audience][audience] |
| 16 Ambient and study music | AI-generated music that is the main focus must be disclosed. Audio alone cannot be uploaded; it needs a video | [AI disclosure][ai], [Supported formats][formats] |
| 6 History, 13 Mythology | Photorealistic AI scenes need a "Yes" on altered content | [AI disclosure][ai] |

---

## (d) Not verified

| # | Open item | What I found |
|---|---|---|
| 1 | The actual daily upload limit for a new, phone-verified or advanced channel | No official page gives a number |
| 2 | What "Add additional channels to your account" means, and whether a Google Account can create a second channel before it has advanced features | Listed as an advanced feature with no explanation ([Feature access][features]) |
| 3 | Whether one ID or video verification covers every channel the owner holds, or must be repeated per channel | The page does not say ([Advanced features][advanced]) |
| 4 | Whether "2 channels per year" per phone number is a calendar year or a rolling 12 months | Not stated ([Verify][verify]) |
| 5 | Any limit on how many channels can be created per day or week | Nothing found |
| 6 | Whether Studio itself blocks access without 2-Step Verification | Official pages only list it as a Partner Program requirement. A 2021 press report says monetising creators need it for Studio; I saw only the [headline][9to5] and did not open it |
| 7 | Whether a generic text-to-speech narrator needs the altered-content "Yes" | The page is silent; it mentions labels for "non-music AI-generated audio" and exempts only "cloning one's own voice" ([AI disclosure][ai]) |
| 8 | The current label of the disclosure field in Studio | The upload page says "Altered content"; the disclosure page says "AI use" under "Attributes" |
| 9 | Whether operating Studio with a browser agent conflicts with the YouTube Terms of Service clause on automated access | The [Terms page][tos] refused to load here. The owner or lead should read "Permissions and Restrictions" before the first agent-driven upload |
| 10 | The reported doubling of Partner Program thresholds on 1 February 2027 | The official page confirms updates on that date and gives no numbers ([YPP overview][ypp]) |
| 11 | Exact option wording for age restriction, caption certification, Shorts remixing and the category list; the default comment moderation level | Help pages name the fields but not all options |
| 12 | Scheduling time increments, and what subscribers are told at the scheduled time | Not stated ([Schedule][schedule]) |
| 13 | The daily custom-thumbnail limit; maximum videos per playlist | No numbers given |
| 14 | Whether an end screen must include a video or playlist element | The page read did not say ([End screens][endscreen]) |
| 15 | India-specific payout details: payment methods offered, rupee thresholds, bank or tax documents | Not on the pages read |
| 16 | How long Google keeps ID or video verification data | Two reads of the same page gave different periods, so I rely on neither ([Advanced features][advanced]) |
| 17 | The final output format of the narration audio | Not my research. The TTS tool in progress beside this file (`tts_sarvam.py`, seen 13 December) writes mono 16-bit WAV at 22,050 Hz plus sentence timings. The encode step resamples to 48 kHz stereo regardless |
| 18 | Word-for-word accuracy of quotes, and the live Studio interface | See section 2 |
| 19 | The ffmpeg command and the 2-frame offset, against YouTube's real processing | Tested locally only |

## Sources

[create]: https://support.google.com/youtube/answer/1646861?hl=en
[switch]: https://support.google.com/youtube/answer/3046356?hl=en
[brandcheck]: https://support.google.com/youtube/answer/7286468?hl=en
[brandroles]: https://support.google.com/youtube/answer/4628007?hl=en
[migrate]: https://support.google.com/youtube/answer/9367690?hl=en
[perms]: https://support.google.com/youtube/answer/9481328?hl=en
[move]: https://support.google.com/youtube/answer/3056283?hl=en
[verify]: https://support.google.com/youtube/answer/171664?hl=en
[phonefeatures]: https://support.google.com/youtube/answer/9722880?hl=en
[features]: https://support.google.com/youtube/answer/9890437?hl=en
[advanced]: https://support.google.com/youtube/answer/9891124?hl=en
[long]: https://support.google.com/youtube/answer/71673?hl=en-IN
[errors]: https://support.google.com/youtube/answer/10383400?hl=en
[secure]: https://support.google.com/youtube/answer/9701986?hl=en
[ypp]: https://support.google.com/youtube/answer/72851?hl=en
[monpol]: https://support.google.com/youtube/answer/1311392?hl=en-in
[upload]: https://support.google.com/youtube/answer/57407?hl=en
[thumb]: https://support.google.com/youtube/answer/72431?hl=en
[playlists]: https://support.google.com/youtube/answer/10232933?hl=en
[audience]: https://support.google.com/youtube/answer/9527654?hl=en
[ai]: https://support.google.com/youtube/answer/14328491?hl=en
[tags]: https://support.google.com/youtube/answer/146402?hl=en
[api]: https://developers.google.com/youtube/v3/docs/videos
[hashtags]: https://support.google.com/youtube/answer/6390658?hl=en
[desc]: https://support.google.com/youtube/answer/12948449?hl=en
[lang]: https://support.google.com/youtube/answer/6304325?hl=en
[capformats]: https://support.google.com/youtube/answer/2734698?hl=en
[capadd]: https://support.google.com/youtube/answer/2734796?hl=en
[autocap]: https://support.google.com/youtube/answer/6373554?hl=en
[capcert]: https://support.google.com/youtube/answer/2789511?hl=en
[license]: https://support.google.com/youtube/answer/2797468?hl=en
[comments]: https://support.google.com/youtube/answer/9483359?hl=en
[paid]: https://support.google.com/youtube/answer/154235?hl=en-GB
[chapters]: https://support.google.com/youtube/answer/9884579?hl=en
[endscreen]: https://support.google.com/youtube/answer/6388789?hl=en
[cards]: https://support.google.com/youtube/answer/6140493?hl=en
[privacy]: https://support.google.com/youtube/answer/157177?hl=en
[schedule]: https://support.google.com/youtube/answer/1270709?hl=en
[defaults]: https://support.google.com/youtube/answer/2660027?hl=en
[monupload]: https://support.google.com/youtube/answer/7561938?hl=en
[encoding]: https://support.google.com/youtube/answer/1722171?hl=en
[resolution]: https://support.google.com/youtube/answer/6375112?hl=en
[formats]: https://support.google.com/youtube/troubleshooter/2888402?hl=en
[shorts]: https://support.google.com/youtube/answer/12779649?hl=en
[adsense-setup]: https://support.google.com/youtube/answer/9914702?hl=en
[adsense-yt]: https://support.google.com/youtube/answer/11602441?hl=en
[adsense-change]: https://support.google.com/youtube/answer/7367146?hl=en
[adsense-multi]: https://support.google.com/adsense/answer/9729?hl=en
[getpaid]: https://support.google.com/youtube/answer/14732067?hl=en
[thresholds]: https://support.google.com/youtube/answer/14727140?hl=en-IN
[pin]: https://support.google.com/youtube/answer/14727844?hl=en
[tos]: https://www.youtube.com/t/terms
[9to5]: https://9to5google.com/2021/08/24/youtube-2-step-verification-requirement/

Full list of pages read (all official unless marked):

- Channels and access: [create], [switch], [brandcheck], [brandroles], [migrate], [perms], [move]
- Verification and features: [verify], [phonefeatures], [features], [advanced], [long], [errors], [secure]
- Upload flow: [upload], [thumb], [playlists], [audience], [ai], [tags], [api] (Google for Developers), [hashtags], [desc], [lang], [capformats], [capadd], [autocap], [capcert], [license], [comments], [paid], [chapters], [endscreen], [cards], [privacy], [schedule], [defaults], [monupload]
- File specs: [encoding], [resolution], [formats], [shorts]
- Money and policy: [adsense-setup], [adsense-yt], [adsense-change], [adsense-multi], [getpaid], [thresholds], [pin], [ypp], [monpol]
- Could not open: [tos]. Headline only, third party: [9to5]
