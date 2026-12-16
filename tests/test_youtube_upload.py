"""youtube_upload.py with the Google API mocked: no network, no real credentials."""
import json
import os
import pathlib
import stat
import time
from types import SimpleNamespace
from unittest import mock

import pytest
import yaml

from pipeline import common
from pipeline.upload import youtube_upload as yu

SETTINGS = {
    "package_version": 1, "channel_slug": "ch9", "channel_handle": "@testhandle", "video_id": "2027-01-05-test",
    "format": "long", "language": "en", "audience_made_for_kids": False, "age_restricted": False,
    "paid_promotion": False, "altered_content": False, "altered_content_reason": "Drawn diagrams only.",
    "allow_automatic_chapters": True, "license": "standard", "allow_embedding": True, "notify_subscribers": True,
    "shorts_remixing": "default", "category": "Science & Technology", "comments": "on", "comment_moderation": "basic",
    "show_like_count": True, "playlists": ["How it works", "Missing list"],
    "captions": [{"file": "captions.en.srt", "language": "en"}],
    "end_screen": {"length_seconds": 20, "elements": []}, "cards": [], "visibility_initial": "private",
    "schedule": {"date": "2027-01-05", "time": "18:30", "timezone": "Asia/Kolkata"}, "release_approved_by": "",
}


@pytest.fixture
def pkg(repo):
    d = common.PACKAGES / "ch9" / "2027-01-05-test"
    d.mkdir(parents=True)
    (d / "video.mp4").write_bytes(b"\x00" * 4096)
    (d / "thumbnail.jpg").write_bytes(b"\xff\xd8\xff" + b"\x00" * 100)
    (d / "title.txt").write_text("A title\n", encoding="utf-8")
    (d / "description.txt").write_text("Desc\n0:00 a\n", encoding="utf-8")
    (d / "tags.txt").write_text("a, b c\n", encoding="utf-8")
    (d / "captions.en.srt").write_text("1\n00:00:00,000 --> 00:00:01,000\nHi\n", encoding="utf-8")
    (d / "settings.yaml").write_text(yaml.safe_dump(SETTINGS, allow_unicode=True), encoding="utf-8")
    (d / ".package.json").write_text(json.dumps({"channel": "ch9", "episode": "ep001"}), encoding="utf-8")
    time.sleep(0.01)
    (d / "preflight.txt").write_text("PASS  title length 7 (limit 100)\nPASS  description has no < or >\n", encoding="utf-8")
    return d


def fake_service(channel_id="UC_test_channel_id", playlists=None, insert_chunks=None):
    s = mock.MagicMock(name="youtube")
    s.channels.return_value.list.return_value.execute.return_value = {
        "items": [{"id": channel_id, "snippet": {"title": "Test Channel"}}]}
    s.playlists.return_value.list.return_value.execute.return_value = {
        "items": [{"id": "PL1", "snippet": {"title": t}} for t in (playlists or ["How it works"])]}
    req = mock.MagicMock(name="insert_request")
    req.next_chunk.side_effect = insert_chunks or [
        (SimpleNamespace(progress=lambda: 0.5), None),
        (None, {"id": "VID123", "status": {"privacyStatus": "private"}}),
    ]
    s.videos.return_value.insert.return_value = req
    return s


def upload(pkg_dir, dry=False, service=None, logs=None):
    args = SimpleNamespace(package=str(pkg_dir), dry_run=dry)
    out = logs if logs is not None else []
    return yu.cmd_upload(args, service_factory=(lambda: service) if service else None,
                         log=out.append, sleep=lambda s: None), out


# ---- dry run -------------------------------------------------------------------------------------

def test_dry_run_prints_requests_without_network(pkg):
    with mock.patch.object(yu, "build_service", side_effect=AssertionError("network!")):
        rc, out = upload(pkg, dry=True)
    text = "\n".join(out)
    assert rc == 0, text
    assert "videos.insert" in text and "thumbnails.set" in text and "captions.insert" in text
    assert "playlistItems.insert" in text
    assert '"privacyStatus": "private"' in text and '"containsSyntheticMedia": false' in text
    assert '"categoryId": "28"' in text and '"defaultAudioLanguage": "en"' in text
    assert '"selfDeclaredMadeForKids": false' in text
    # 1 channels.list + 50 thumbnail + 400 caption + 1 playlists.list + 2 x 50 playlistItems
    assert "quota: 552 units from the general bucket" in text and "+ 1 from the Video Uploads bucket" in text
    assert "\\u0000" not in text and "bytes" in text   # sizes, not file contents


def test_dry_run_refuses_on_preflight_fail(pkg):
    (pkg / "preflight.txt").write_text("PASS  a\nFAIL  title length 120 (limit 100)\n", encoding="utf-8")
    rc, out = upload(pkg, dry=True)
    assert rc == 1 and "FAIL  title length 120" in "\n".join(out)


def test_real_run_refuses_on_preflight_fail_before_any_call(pkg):
    (pkg / "preflight.txt").write_text("FAIL  x\n", encoding="utf-8")
    svc = fake_service()
    with pytest.raises(yu.Refused, match="FAIL"):
        upload(pkg, service=svc)
    svc.videos.assert_not_called()
    svc.channels.assert_not_called()


def test_stale_preflight_is_refused(pkg):
    later = time.time() + 100
    os.utime(pkg / "title.txt", (later, later))
    rc, out = upload(pkg, dry=True)
    assert rc == 1 and "older than the package files" in "\n".join(out)


def test_placeholder_and_bad_settings_are_refused(pkg):
    (pkg / "description.txt").write_text("Code: [CODE LINK: add before upload]\n", encoding="utf-8")
    s = dict(SETTINGS, visibility_initial="public", age_restricted=True)
    (pkg / "settings.yaml").write_text(yaml.safe_dump(s), encoding="utf-8")
    os.utime(pkg / "preflight.txt")
    rc, out = upload(pkg, dry=True)
    text = "\n".join(out)
    assert rc == 1
    assert "placeholder" in text and "visibility_initial must be private" in text and "age_restricted" in text


def test_empty_channel_id_is_refused(pkg, repo):
    y = repo["channels"] / "ch9" / "channel.yaml"
    y.write_text(y.read_text().replace('channel_id: "UC_test_channel_id"', 'channel_id: ""'))
    svc = fake_service()
    with pytest.raises(yu.Refused, match="channel_id is empty"):
        upload(pkg, service=svc)
    svc.videos.assert_not_called()


# ---- real run, mocked --------------------------------------------------------------------------

def test_wrong_channel_is_refused_before_upload(pkg):
    svc = fake_service(channel_id="UC_someone_else")
    with pytest.raises(yu.Refused, match="not ch9's channel_id"):
        upload(pkg, service=svc)
    svc.videos.return_value.insert.assert_not_called()


def test_full_upload_then_rerun_does_not_upload_twice(pkg):
    svc = fake_service()
    rc, out = upload(pkg, service=svc)
    assert rc == 0, out
    kw = svc.videos.return_value.insert.call_args.kwargs
    assert kw["part"] == "snippet,status" and kw["notifySubscribers"] is True
    assert kw["body"]["status"]["privacyStatus"] == "private"
    assert kw["body"]["status"]["containsSyntheticMedia"] is False
    assert kw["body"]["status"]["selfDeclaredMadeForKids"] is False
    assert kw["body"]["snippet"]["categoryId"] == "28"
    assert kw["body"]["snippet"]["defaultLanguage"] == "en" and kw["body"]["snippet"]["tags"] == ["a", "b c"]
    assert kw["media_body"].resumable()
    svc.thumbnails.return_value.set.assert_called_once()
    assert svc.thumbnails.return_value.set.call_args.kwargs["videoId"] == "VID123"
    cap = svc.captions.return_value.insert.call_args.kwargs
    assert cap["body"]["snippet"] == {"videoId": "VID123", "language": "en", "name": "Narration (en)", "isDraft": False}
    pli = svc.playlistItems.return_value.insert.call_args.kwargs
    assert pli["body"]["snippet"]["playlistId"] == "PL1"
    assert svc.playlistItems.return_value.insert.call_count == 1        # "Missing list" does not exist

    state = common.read_state()["ch9/ep001"]
    assert state["video_id"] == "VID123" and state["thumbnail"] and state["captions"] == ["en"]
    log = (pkg / "upload-log.md").read_text(encoding="utf-8")
    assert "https://youtu.be/VID123" in log and "private" in log and "Missing list" in log
    assert "quota: 502 units from the general bucket" in "\n".join(out)   # 1 + 50 + 400 + 1 + 50

    svc2 = fake_service()
    rc, out = upload(pkg, service=svc2)
    assert rc == 0
    svc2.videos.return_value.insert.assert_not_called()
    svc2.thumbnails.return_value.set.assert_not_called()
    svc2.captions.return_value.insert.assert_not_called()
    assert "already uploaded as VID123" in "\n".join(out)


def test_resume_finishes_missing_steps_only(pkg):
    common.write_state({"ch9/ep001": {"video_id": "VIDOLD", "thumbnail": True, "captions": []}})
    svc = fake_service()
    rc, _ = upload(pkg, service=svc)
    assert rc == 0
    svc.videos.return_value.insert.assert_not_called()
    svc.thumbnails.return_value.set.assert_not_called()
    assert svc.captions.return_value.insert.call_args.kwargs["body"]["snippet"]["videoId"] == "VIDOLD"


def test_resumable_upload_retries_transient_errors(pkg):
    from googleapiclient.errors import HttpError
    err = HttpError(SimpleNamespace(status=503, reason="busy"), b"{}")
    svc = fake_service(insert_chunks=[err, ConnectionError("reset"), (None, {"id": "VIDR", "status": {"privacyStatus": "private"}})])
    rc, out = upload(pkg, service=svc)
    assert rc == 0 and common.read_state()["ch9/ep001"]["video_id"] == "VIDR"
    assert sum("retrying" in l for l in out) == 2


def test_non_retriable_error_is_raised(pkg):
    from googleapiclient.errors import HttpError
    err = HttpError(SimpleNamespace(status=403, reason="quotaExceeded"), b"{}")
    svc = fake_service(insert_chunks=[err])
    with pytest.raises(HttpError):
        upload(pkg, service=svc)
    assert "ch9/ep001" not in common.read_state()


# ---- auth and secrets ----------------------------------------------------------------------------

class FakeCreds:
    def to_json(self):
        return json.dumps({"token": "t", "refresh_token": "r"})


def test_auth_saves_token_only_for_the_right_channel(repo, tmp_path, monkeypatch):
    secrets = tmp_path / "outside" / "client_secret_test.json"
    secrets.parent.mkdir()
    secrets.write_text("{}")
    monkeypatch.setenv("YT_CLIENT_SECRETS", str(secrets))
    flow = mock.MagicMock()
    flow.return_value.run_local_server.return_value = FakeCreds()
    args = SimpleNamespace(channel="ch9", no_browser=True)

    rc = yu.cmd_auth(args, flow_factory=flow, service_factory=lambda c: fake_service(channel_id="UC_other"))
    assert rc == 1 and not (common.TOKENS / "ch9.json").exists()

    rc = yu.cmd_auth(args, flow_factory=flow, service_factory=lambda c: fake_service())
    tp = common.TOKENS / "ch9.json"
    assert rc == 0 and tp.exists()
    assert stat.S_IMODE(tp.stat().st_mode) == 0o600
    assert flow.call_args.args[1] == yu.SCOPES


def test_client_secrets_inside_repo_must_be_gitignored(monkeypatch, tmp_path):
    bad = common.REPO / "my-oauth.json"
    monkeypatch.setenv("YT_CLIENT_SECRETS", str(bad))
    bad.write_text("{}")
    try:
        with pytest.raises(yu.Refused, match="inside the public repository"):
            yu.client_secrets_path()
    finally:
        bad.unlink()
    monkeypatch.delenv("YT_CLIENT_SECRETS")
    with pytest.raises(yu.Refused, match="YT_CLIENT_SECRETS is not set"):
        yu.client_secrets_path()


def test_category_mapping():
    assert yu.category_id("Education") == "27"
    assert yu.category_id("Science & Technology") == "28"
    assert yu.category_id("28") == "28"
    assert yu.category_id("Nope") is None
