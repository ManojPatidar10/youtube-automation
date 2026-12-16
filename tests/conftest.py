import json
import pathlib
import subprocess
import sys

import pytest

REPO = pathlib.Path(__file__).resolve().parents[1]
sys.path.insert(0, str(REPO))

from pipeline import common  # noqa: E402

CHANNEL_YAML = """\
channel_slug: ch9
channel_name: "Test Channel"
channel_id: "UC_test_channel_id"
channel_handle: "@testhandle"
channel_url: ""
phone_verified_on: ""
phone_label: ""
feature_tier: standard
adsense_linked_on: ""
language: en
default_category: "Science & Technology"
audience_made_for_kids: false
playlists: ["How it works"]
description_footer: "Narration is an AI voice (test)."
default_publish_time: "18:30"
timezone: Asia/Kolkata
"""

PUBLISH_MD = """\
# ch9 ep001 publish sheet

## Title options (all under 70 characters)

1. **How a Test Video Works, Built From the Spec** (44)
2. Another title (13)

## Description

```
What this video covers, in two lines.
It has chapters and sources.

Chapters
0:00 The question
0:15 The answer
0:30 Sources

Sources
- RFC 6238: https://www.rfc-editor.org/rfc/rfc6238.txt

Narration is an AI voice (test).

#one #two #three
```

## Tags (3)

test, how it works, rfc 6238

## Altered or synthetic content question

**Answer: No.** Every picture is a drawn diagram. The narration is a stock voice.
"""


def ffmpeg(*args):
    subprocess.run(["ffmpeg", "-y", "-v", "error", *args], check=True)


@pytest.fixture(scope="session")
def media(tmp_path_factory):
    """A 40 s render (H.264 + silent AAC), its SRT and a 1280x720 thumbnail, made once."""
    d = tmp_path_factory.mktemp("media")
    ffmpeg("-f", "lavfi", "-i", "testsrc2=size=320x180:rate=30", "-f", "lavfi", "-i", "anullsrc=r=48000:cl=stereo",
           "-t", "40", "-c:v", "libx264", "-pix_fmt", "yuv420p", "-c:a", "aac", "-shortest", str(d / "ep001.mp4"))
    ffmpeg("-f", "lavfi", "-i", "color=c=0x0A0E0F:size=1280x720", "-frames:v", "1", str(d / "thumbnail.jpg"))
    (d / "ep001.srt").write_text("1\n00:00:00,150 --> 00:00:04,874\nHello there.\n\n2\n00:00:05,000 --> 00:00:09,000\n"
                                 "Second cue.\n", encoding="utf-8")
    return d


@pytest.fixture
def repo(tmp_path, monkeypatch, media):
    """A throwaway channels/ + packages/ + state/ + tokens/ tree, with common's paths pointed at it."""
    channels = tmp_path / "channels"
    ep = channels / "ch9" / "episodes" / "ep001"
    (ep / "render").mkdir(parents=True)
    (channels / "ch9" / "channel.yaml").write_text(CHANNEL_YAML, encoding="utf-8")
    (ep / "publish.md").write_text(PUBLISH_MD, encoding="utf-8")
    (ep / "factpack.md").write_text("# Fact pack\n\n## Claims\n1. Claim with https://example.org/source\n", encoding="utf-8")
    (ep / "storyboard.json").write_text(json.dumps({"meta": {"slug": "ch9-ep001-test", "fps": 30, "lang": "en"},
                                                    "scenes": [{"type": "title", "duration": 40}]}), encoding="utf-8")
    for name in ("ep001.mp4", "ep001.srt", "thumbnail.jpg"):
        (ep / "render" / name).write_bytes((media / name).read_bytes())
    monkeypatch.setattr(common, "CHANNELS", channels)
    monkeypatch.setattr(common, "PACKAGES", tmp_path / "packages")
    monkeypatch.setattr(common, "STATE", tmp_path / "state")
    monkeypatch.setattr(common, "TOKENS", tmp_path / "tokens")
    return {"root": tmp_path, "channels": channels, "ep": ep}
