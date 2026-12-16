import json
import os

import yaml

from pipeline import common
from pipeline.package import make_package as mp


def build(repo, *extra):
    return mp.main([str(repo["ep"]), "--publish-date", "2027-01-05", *extra])


# ---- parsing publish.md --------------------------------------------------------------------------

def test_title_option_one_without_markup_or_length_note():
    s = mp.md_sections("## Title options\n\n1. **A Title: Here** (65)\n2. B (1)\n")
    assert mp.parse_title(s) == "A Title: Here"
    s = mp.md_sections("## Title options\n\n1. हिंदी शीर्षक? राज्यवार (65 characters)\n")
    assert mp.parse_title(s) == "हिंदी शीर्षक? राज्यवार"


def test_description_fenced_and_unfenced():
    fenced = mp.md_sections("## Description\n\nnote before\n```\nLine one\n\n0:00 A\n```\n\nnote after\n## Tags\n")
    assert mp.parse_description(fenced) == "Line one\n\n0:00 A\n"
    plain = mp.md_sections("## Description\n\nLine one.\n\nChapters\n0:00 A\n\n(Chapter times are estimates.)\n\n## Tags\n")
    assert mp.parse_description(plain) == "Line one.\n\nChapters\n0:00 A\n"


def test_tags_and_altered_content():
    s = mp.md_sections("## Tags (3)\n\na, b c, d\n\n## Altered or synthetic content question\n\n**Answer: No.** Drawn only.\n")
    assert mp.parse_tags(s) == ["a", "b c", "d"]
    value, reason, note = mp.parse_altered(s)
    assert value is False and note is None and "Drawn only" in reason
    yes = mp.md_sections("## Altered content: answer **Yes**\n\nPhotoreal scenes.\n")
    assert mp.parse_altered(yes)[0] is True
    # unreadable or missing answer -> true (publishing.md: "if in doubt, answer Yes")
    assert mp.parse_altered(mp.md_sections("## Altered\n\nunclear\n"))[0] is True
    assert mp.parse_altered({})[0] is True


def test_footer_added_above_hashtags_only_when_missing():
    d = "Body.\n\n#a #b #c\n"
    assert mp.build_description(d, "Footer.") == "Body.\n\nFooter.\n\n#a #b #c\n"
    assert mp.build_description("Body. Footer.\n", "Footer.") == "Body. Footer.\n"


def test_encode_command_matches_publishing_spec():
    cmd = mp.encode_command("in.mp4", "video.mp4", 30)
    joined = " ".join(cmd)
    for part in ["-c:v libx264 -profile:v high -pix_fmt yuv420p -preset slow",
                 "-b:v 8M -maxrate 12M -bufsize 16M -bf 2 -g 15 -flags +cgop -r 30",
                 "-color_primaries bt709 -color_trc bt709 -colorspace bt709 -color_range tv",
                 "-c:a aac -b:a 384k -ar 48000 -ac 2", "-movflags +faststart -use_editlist 0 video.mp4"]:
        assert part in joined
    assert "-g 12" in " ".join(mp.encode_command("a", "b", 25))


# ---- building a package --------------------------------------------------------------------------

def test_builds_every_file_in_the_spec(repo, capsys):
    assert build(repo) == 0
    pkg = common.PACKAGES / "ch9" / "2027-01-05-test"
    names = {p.name for p in pkg.iterdir()}
    assert {"video.mp4", "thumbnail.jpg", "title.txt", "description.txt", "tags.txt", "captions.en.srt",
            "settings.yaml", "sources.md", "preflight.txt", ".package.json"} <= names
    assert "thumbnail.png" not in names
    assert (pkg / "title.txt").read_text(encoding="utf-8") == "How a Test Video Works, Built From the Spec\n"
    assert (pkg / "tags.txt").read_text(encoding="utf-8") == "test, how it works, rfc 6238\n"
    assert (pkg / "description.txt").read_text(encoding="utf-8").rstrip().endswith("#one #two #three")

    s = yaml.safe_load((pkg / "settings.yaml").read_text(encoding="utf-8"))
    assert s["visibility_initial"] == "private"
    assert s["release_approved_by"] == ""
    assert s["video_id"] == pkg.name == "2027-01-05-test"
    assert s["channel_slug"] == "ch9" and s["channel_handle"] == "@testhandle"
    assert s["altered_content"] is False and "drawn diagram" in s["altered_content_reason"]
    assert s["category"] == "Science & Technology" and s["language"] == "en"
    assert s["playlists"] == ["How it works"]
    assert s["captions"] == [{"file": "captions.en.srt", "language": "en"}]
    assert s["schedule"] == {"date": __import__("datetime").date(2027, 1, 5), "time": "18:30", "timezone": "Asia/Kolkata"}
    assert {"type": "playlist", "name": "How it works"} in s["end_screen"]["elements"]

    pre = (pkg / "preflight.txt").read_text(encoding="utf-8")
    assert "FAIL" not in pre and pre.count("PASS") >= 10

    probe = mp.subprocess.run(["ffprobe", "-v", "error", "-of", "json", "-show_entries",
                               "stream=codec_name,profile,sample_rate,channels", str(pkg / "video.mp4")],
                              capture_output=True, text=True, check=True).stdout
    streams = json.loads(probe)["streams"]
    assert streams[0]["profile"] == "High" and streams[1]["sample_rate"] == "48000" and streams[1]["channels"] == 2

    src = (pkg / "sources.md").read_text(encoding="utf-8")
    assert "https://www.rfc-editor.org/rfc/rfc6238.txt" in src and "Fact pack" in src and "silent" in src


def test_rerun_skips_encode_and_keeps_upload_log(repo):
    assert build(repo) == 0
    pkg = common.PACKAGES / "ch9" / "2027-01-05-test"
    (pkg / "upload-log.md").write_text("kept\n", encoding="utf-8")
    before = (pkg / "video.mp4").stat().st_mtime_ns
    assert mp.main([str(repo["ep"])]) == 0          # no date given: reuses the existing package's date
    assert (pkg / "video.mp4").stat().st_mtime_ns == before
    assert (pkg / "upload-log.md").read_text(encoding="utf-8") == "kept\n"


def test_already_uploaded_episode_is_not_rebuilt(repo, capsys):
    common.write_state({"ch9/ep001": {"video_id": "VID1"}})
    assert build(repo) == 0
    assert "already uploaded as video VID1" in capsys.readouterr().out
    assert not (common.PACKAGES / "ch9").exists()


def test_placeholder_and_preflight_fail_are_reported(repo):
    md = repo["ep"] / "publish.md"
    text = md.read_text(encoding="utf-8")
    text = text.replace("1. **How a Test Video Works, Built From the Spec** (44)", "1. " + "x" * 120)
    text = text.replace("It has chapters and sources.", "Code: [CODE LINK: add before upload]")
    md.write_text(text, encoding="utf-8")
    assert build(repo) == 1
    pkg = common.PACKAGES / "ch9" / "2027-01-05-test"
    pre = (pkg / "preflight.txt").read_text(encoding="utf-8")
    assert "FAIL  title length 120 (limit 100)" in pre
    notes = json.loads((pkg / ".package.json").read_text(encoding="utf-8"))["notes"]
    assert any(n.startswith("BLOCKER") and "CODE LINK" in n for n in notes)


def test_missing_render_is_a_usage_error(repo):
    os.remove(repo["ep"] / "render" / "ep001.mp4")
    assert build(repo) == 2
