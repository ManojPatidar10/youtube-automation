"""Small helpers shared by the pipeline scripts: repository paths and YAML loading.

Layout (see README.md):
    channels/<chN>/channel.yaml
    channels/<chN>/episodes/<epNNN>/            storyboard.json, publish.md, factpack.md, ...
    channels/<chN>/episodes/<epNNN>/render/     render output (git-ignored)
    packages/<chN>/<video-id>/                  upload packages (git-ignored)
    tokens/<chN>.json                           OAuth tokens (git-ignored, never committed)
    state/uploads.json                          which episode became which video id (git-ignored)
"""
import json
import os
import pathlib
import re

import yaml

REPO = pathlib.Path(__file__).resolve().parents[1]
CHANNELS = pathlib.Path(os.environ.get("STUDIO_CHANNELS") or REPO / "channels")
PACKAGES = pathlib.Path(os.environ.get("STUDIO_PACKAGES") or REPO / "packages")
TOKENS = pathlib.Path(os.environ.get("YT_TOKENS_DIR") or REPO / "tokens")
STATE = pathlib.Path(os.environ.get("STUDIO_STATE") or REPO / "state")

CHANNEL_RE = re.compile(r"^ch\d+$")
EPISODE_RE = re.compile(r"^ep\d{3,}$")


def load_yaml(path):
    with open(path, encoding="utf-8") as f:
        return yaml.safe_load(f) or {}


def channel_dir(channel):
    if not CHANNEL_RE.match(channel):
        raise SystemExit(f"channel must look like ch4, got {channel!r}")
    return CHANNELS / channel


def episode_dir(channel, episode):
    if not EPISODE_RE.match(episode):
        raise SystemExit(f"episode must look like ep001, got {episode!r}")
    return channel_dir(channel) / "episodes" / episode


def load_channel(channel):
    path = channel_dir(channel) / "channel.yaml"
    if not path.exists():
        raise SystemExit(f"{path} not found")
    data = load_yaml(path)
    data.setdefault("channel_slug", channel)
    return data


# ---- upload state: one record per channel/episode, so an episode is never uploaded twice ----

def state_file():
    return STATE / "uploads.json"


def read_state():
    f = state_file()
    if not f.exists():
        return {}
    return json.loads(f.read_text(encoding="utf-8"))


def write_state(state):
    f = state_file()
    f.parent.mkdir(parents=True, exist_ok=True)
    tmp = f.with_suffix(".tmp")
    tmp.write_text(json.dumps(state, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    tmp.replace(f)
