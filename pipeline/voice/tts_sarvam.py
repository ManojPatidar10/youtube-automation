#!/usr/bin/env python3
"""
tts_sarvam.py - narrate a script text file with Sarvam AI Bulbul text-to-speech.

Outputs, for an output prefix P (default: the script path without its extension):
    P.wav           one mono 16-bit PCM WAV of the whole narration
    P.mp3           the same audio as MP3
    P.timings.json  start and end time of every sentence, for captions

Usage:
    export SARVAM_API_KEY=...   # the only place the key is ever read from
    python3 tts_sarvam.py SCRIPT.txt hi-IN anand_hi_documentary
    python3 tts_sarvam.py SCRIPT.txt en-IN girish_en_documentary --dry-run

--dry-run makes no network call and needs no key: every sentence becomes silent
audio of a plausible length, so splitting, joining and timing can be tested.

API facts used here (checked 13 Dec 2026, sources in voice.md):
    POST https://api.sarvam.ai/text-to-speech, header "api-subscription-key",
    JSON body {text, language_code, speaker, model, ...}, text up to 2,500
    characters, response {"request_id": ..., "audios": [<base64 audio>]}.
    The response carries no timestamps, so sentence times come from the length
    of the audio that each request returns (see --group).

Needs Python 3.8+ (standard library only) and ffmpeg + ffprobe on PATH.
"""

import argparse
import base64
import binascii
import http.client
import io
import json
import os
import random
import re
import shutil
import subprocess
import sys
import tempfile
import time
import unicodedata
import urllib.error
import urllib.request
import wave

API_URL = "https://api.sarvam.ai/text-to-speech"
API_KEY_ENV = "SARVAM_API_KEY"
API_MAX_CHARS = 2500          # documented REST limit per request
DEFAULT_MAX_CHARS = 2000      # margin: how the API counts characters is not documented
LANGUAGES = ("bn-IN", "en-IN", "gu-IN", "hi-IN", "kn-IN", "ml-IN",
             "mr-IN", "od-IN", "pa-IN", "ta-IN", "te-IN")
SAMPLE_RATES = (8000, 16000, 22050, 24000, 32000, 44100, 48000)
MODELS = ("bulbul:v4-flash", "bulbul:v3")
V3_SPEAKERS = frozenset("""shubh aditya ritu priya neha rahul pooja rohan simran
kavya amit dev ishita shreya ratan varun manan sumit roopa kabir aayan ashutosh
advait anand tanya tarun sunny mani gokul vijay shruti suhani mohit kavitha
rehan soham rupali""".split())

# Sarvam's error guide: retry only 429, 500, 502, 503. 504 is added here as a
# gateway timeout. 400, 402 (no credits), 403 (bad key) and 422 are never retried.
RETRY_STATUS = frozenset({429, 500, 502, 503, 504})
NO_RETRY_CODES = frozenset({"seat_budget_exhausted_error"})  # a 429 that needs a top-up
BACKOFF_CAP = 60.0

# Dry-run simulation only (not a measurement of any Bulbul voice).
DRY_RUN_WPM = 150.0           # assumed narration speed at pace 1.0
DRY_RUN_MIN_SPEECH = 0.5      # seconds
DRY_RUN_TAIL = 0.25           # seconds of pause simulated after each sentence

ABBREVIATIONS = frozenset("""mr mrs ms dr prof sr jr st vs fig approx rs inc ltd
co mt gen col lt sgt capt govt dept est vol pp ch""".split())
HINDI_ABBREVIATIONS = frozenset(["डॉ", "डा", "प्रो", "पं", "श्री", "श्रीमती",
                                 "कु", "स्व", "रु", "क्र", "सं", "ई", "ई.पू"])
_SENT_END = re.compile(r"([.!?।॥…]+)([\"'”’»)\]]*)(\s+|$)")
_DOTTED = re.compile(r"(?:[A-Za-z]\.)+[A-Za-z]")      # e.g  i.e  U.S  a.m
_OPENERS = "\"'“‘([«"


class Fatal(Exception):
    """An error that stops the run; the message is safe to print."""


# --------------------------------------------------------------------------
# Text: paragraphs -> sentences -> requests
# --------------------------------------------------------------------------

def load_paragraphs(path):
    """Blank lines separate paragraphs; single line breaks count as spaces."""
    with open(path, "r", encoding="utf-8-sig") as fh:
        text = fh.read()
    text = unicodedata.normalize("NFC", text).replace("\r\n", "\n").replace("\r", "\n")
    paragraphs = []
    for block in re.split(r"\n\s*\n", text):
        flat = " ".join(block.split())
        if flat:
            paragraphs.append(flat)
    return paragraphs


def _is_boundary(paragraph, match, sentence_start):
    """Decide whether a run of end punctuation really ends a sentence."""
    mark = match.group(1)
    nxt = paragraph[match.end()] if match.end() < len(paragraph) else ""
    if any(c in "।॥" for c in mark):
        return True
    if nxt.islower():          # "e.g. one idea", "wait... and then", '"Why?" she asked'
        return False
    if any(c in "!?" for c in mark):
        return True
    if mark != ".":                         # an ellipsis before a new sentence
        return True
    so_far = paragraph[sentence_start:match.start()].strip()
    if so_far.isdigit() and len(so_far) <= 3:         # list numbering: "1. First"
        return False
    token = so_far.split()[-1].lstrip(_OPENERS) if so_far.split() else ""
    low = token.lower()
    if low in ABBREVIATIONS or token in HINDI_ABBREVIATIONS:
        return False
    if low == "no" and nxt.isdigit():                 # "draft no. 3"
        return False
    if _DOTTED.fullmatch(token):                      # "U.S. policy"
        return False
    if len(token) == 1 and token.isascii() and token.isupper():   # initials
        return False
    return True


def split_sentences(paragraph):
    """Split on . ! ? and the Hindi danda, keeping closing quotes attached."""
    out, start = [], 0
    for m in _SENT_END.finditer(paragraph):
        if m.end() < len(paragraph) and not _is_boundary(paragraph, m, start):
            continue
        piece = paragraph[start:m.end(2)].strip()
        if piece:
            out.append(piece)
        start = m.end()
    tail = paragraph[start:].strip()
    if tail:
        out.append(tail)
    return out


def _greedy(units, limit):
    """Join units with spaces into pieces of at most `limit` characters."""
    out, cur = [], ""
    for unit in units:
        cand = cur + " " + unit if cur else unit
        if len(cand) <= limit:
            cur = cand
        else:
            if cur:
                out.append(cur)
            cur = unit
    if cur:
        out.append(cur)
    return out


def split_long_sentence(sentence, limit):
    """A sentence over the limit is cut at clause marks, then words, then hard."""
    if len(sentence) <= limit:
        return [sentence]
    words = []
    for clause in re.split(r"(?<=[,;:—–])\s+", sentence):
        if len(clause) <= limit:
            words.append(clause)
            continue
        for word in clause.split(" "):
            while len(word) > limit:
                words.append(word[:limit])
                word = word[limit:]
            if word:
                words.append(word)
    return _greedy(words, limit)


def build_sentences(paragraphs, limit):
    """Return [{"index", "paragraph", "text"}] in reading order."""
    sentences = []
    for p_index, paragraph in enumerate(paragraphs):
        for sent in split_sentences(paragraph):
            for piece in split_long_sentence(sent, limit):
                sentences.append({"index": len(sentences), "paragraph": p_index,
                                  "text": piece})
    return sentences


def request_text(sents):
    """Text sent for one request: a space between sentences, a line break
    between paragraphs (Sarvam's guide: a line break gives a paragraph pause)."""
    parts = []
    for i, s in enumerate(sents):
        if i:
            parts.append("\n" if s["paragraph"] != sents[i - 1]["paragraph"] else " ")
        parts.append(s["text"])
    return "".join(parts)


def build_requests(sentences, group, limit):
    """Group sentences into requests, each at most `limit` characters.

    sentence   one sentence per request (sentence times are measured exactly)
    paragraph  one paragraph per request; a paragraph over the limit is split
               between sentences
    pack       as many whole paragraphs as fit under the limit per request
    """
    groups = []
    if group == "sentence":
        groups = [[s] for s in sentences]
    else:
        by_par = {}
        for s in sentences:
            by_par.setdefault(s["paragraph"], []).append(s)
        cur = []
        for par in by_par.values():
            if group == "pack" and cur and len(request_text(cur + par)) <= limit:
                cur = cur + par
                continue
            if cur:
                groups.append(cur)
                cur = []
            for s in par:
                if cur and len(request_text(cur + [s])) > limit:
                    groups.append(cur)
                    cur = []
                cur.append(s)
            if group == "paragraph":
                groups.append(cur)
                cur = []
        if cur:
            groups.append(cur)
    requests = []
    for i, sents in enumerate(groups):
        text = request_text(sents)
        if len(text) > limit:
            raise Fatal("internal error: request %d is %d characters, over the limit %d"
                        % (i, len(text), limit))
        requests.append({"index": i, "sentences": sents, "text": text})
    return requests


# --------------------------------------------------------------------------
# Audio helpers (ffmpeg does all decoding, joining and encoding)
# --------------------------------------------------------------------------

def run(cmd):
    proc = subprocess.run(cmd, stdout=subprocess.PIPE, stderr=subprocess.PIPE)
    if proc.returncode != 0:
        err = proc.stderr.decode("utf-8", "replace").strip()[-600:]
        raise Fatal("%s failed: %s" % (cmd[0], err))
    return proc.stdout


def silent_wav_bytes(frames, rate):
    buf = io.BytesIO()
    with wave.open(buf, "wb") as w:
        w.setnchannels(1)
        w.setsampwidth(2)
        w.setframerate(rate)
        w.writeframes(b"\x00\x00" * frames)
    return buf.getvalue()


def wav_frames(path):
    with wave.open(path, "rb") as w:
        return w.getnframes()


def to_pcm_part(raw_bytes, out_path, rate):
    """Decode whatever the API returned into mono 16-bit PCM at `rate`."""
    raw_path = out_path + ".raw"
    with open(raw_path, "wb") as fh:
        fh.write(raw_bytes)
    run(["ffmpeg", "-v", "error", "-y", "-i", raw_path, "-ac", "1", "-ar", str(rate),
         "-c:a", "pcm_s16le", "-map_metadata", "-1", "-bitexact", "-f", "wav", out_path])
    os.remove(raw_path)
    return wav_frames(out_path)


def concat_wav(part_paths, out_wav, workdir):
    list_path = os.path.join(workdir, "concat.txt")
    with open(list_path, "w", encoding="utf-8") as fh:
        for p in part_paths:
            fh.write("file '%s'\n" % os.path.basename(p))
    run(["ffmpeg", "-v", "error", "-y", "-f", "concat", "-safe", "0", "-i", list_path,
         "-c:a", "pcm_s16le", "-map_metadata", "-1", "-bitexact", "-f", "wav", out_wav])


def encode_mp3(wav_path, mp3_path, bitrate):
    run(["ffmpeg", "-v", "error", "-y", "-i", wav_path, "-c:a", "libmp3lame",
         "-b:a", bitrate, "-map_metadata", "-1", mp3_path])


def probe_seconds(path):
    out = run(["ffprobe", "-v", "error", "-show_entries", "format=duration",
               "-of", "default=noprint_wrappers=1:nokey=1", path])
    return float(out.decode().strip())


# --------------------------------------------------------------------------
# Synthesis: the real API call, and the dry-run stand-in
# --------------------------------------------------------------------------

class SarvamClient:
    def __init__(self, args, api_key):
        self.args = args
        self._key = api_key
        self._last_start = 0.0
        self._min_interval = 60.0 / args.rpm

    def _clean(self, text):
        """Make sure the key can never reach the terminal, even if echoed back."""
        return str(text).replace(self._key, "[redacted]")

    def _payload(self, text):
        a = self.args
        body = {"text": text, "language_code": a.language_code, "speaker": a.voice,
                "model": a.model, "speech_sample_rate": a.sample_rate,
                "output_audio_codec": "wav",
                "enable_preprocessing": not a.no_preprocessing}
        for name in ("pace", "pitch", "loudness", "temperature"):
            if getattr(a, name) is not None:
                body[name] = getattr(a, name)
        return json.dumps(body, ensure_ascii=False).encode("utf-8")

    def _wait_turn(self):
        gap = self._min_interval - (time.monotonic() - self._last_start)
        if gap > 0:
            time.sleep(gap)
        self._last_start = time.monotonic()

    def synthesize(self, text, label):
        """Return (list of audio byte strings, request_id). Retries with backoff."""
        a = self.args
        data = self._payload(text)
        attempt = 0
        while True:
            self._wait_turn()
            retry_after = None
            try:
                req = urllib.request.Request(a.api_url, data=data, method="POST", headers={
                    "api-subscription-key": self._key,
                    "Content-Type": "application/json",
                    "Accept": "application/json",
                    "User-Agent": "tts_sarvam.py",
                })
                with urllib.request.urlopen(req, timeout=a.timeout) as resp:
                    doc = json.loads(resp.read().decode("utf-8"))
                audios = doc.get("audios") if isinstance(doc, dict) else None
                if not audios or not all(isinstance(x, str) and x for x in audios):
                    raise ValueError("response has no audio")
                return [base64.b64decode(x) for x in audios], doc.get("request_id")
            except urllib.error.HTTPError as exc:
                status = exc.code
                code, message = _error_fields(exc.read())
                problem = "HTTP %d %s: %s" % (status, code, message)
                retry = status in RETRY_STATUS and code not in NO_RETRY_CODES
                try:
                    retry_after = float(exc.headers.get("Retry-After", ""))
                except (AttributeError, TypeError, ValueError):
                    retry_after = None
            except (urllib.error.URLError, OSError, http.client.HTTPException) as exc:
                problem, retry = "network error: %s" % getattr(exc, "reason", exc), True
            except (ValueError, binascii.Error) as exc:
                problem, retry = "bad response: %s" % exc, True
            problem = self._clean(problem)
            if not retry or attempt >= a.max_retries:
                raise Fatal("%s failed after %d attempt(s): %s" % (label, attempt + 1, problem))
            delay = min(BACKOFF_CAP, a.backoff_base * (2 ** attempt)) * (1 + random.random() / 4)
            if retry_after is not None:
                delay = max(delay, min(retry_after, 2 * BACKOFF_CAP))
            attempt += 1
            print("  %s: %s; retry %d of %d in %.1f s"
                  % (label, problem, attempt, a.max_retries, delay), file=sys.stderr)
            time.sleep(delay)


def _error_fields(body):
    """Sarvam errors look like {"error": {"message", "code"}}; be lenient."""
    try:
        doc = json.loads(body.decode("utf-8", "replace"))
        err = doc.get("error", doc) if isinstance(doc, dict) else {}
        if not isinstance(err, dict):
            err = {"message": str(err)}
        return str(err.get("code", "")), str(err.get("message", ""))[:300]
    except ValueError:
        return "", body.decode("utf-8", "replace")[:300]


def simulated_frames(sentence_text, rate, pace):
    words = len(sentence_text.split())
    speech = max(DRY_RUN_MIN_SPEECH, words * 60.0 / (DRY_RUN_WPM * pace))
    return int(round((speech + DRY_RUN_TAIL) * rate))


# --------------------------------------------------------------------------
# Timing
# --------------------------------------------------------------------------

def allot(total_frames, weights):
    """Split total_frames into len(weights) whole-frame spans, by weight."""
    whole = float(sum(weights)) or 1.0
    spans, done, acc = [], 0, 0.0
    for i, w in enumerate(weights):
        acc += w
        edge = total_frames if i == len(weights) - 1 else int(round(total_frames * acc / whole))
        edge = max(edge, done)
        spans.append((done, edge))
        done = edge
    return spans


def seconds(frames, rate):
    return round(frames / float(rate), 3)


# --------------------------------------------------------------------------
# Main
# --------------------------------------------------------------------------

def parse_args(argv):
    p = argparse.ArgumentParser(
        description="Narrate a text file with Sarvam AI Bulbul TTS: one WAV, one MP3 "
                    "and a JSON file of per-sentence timings.",
        epilog="The API key is read only from the %s environment variable." % API_KEY_ENV)
    p.add_argument("script", help="UTF-8 text file; blank lines separate paragraphs")
    p.add_argument("language_code", help="one of: " + ", ".join(LANGUAGES))
    p.add_argument("voice", help="speaker, e.g. anand_hi_documentary (bulbul:v4-flash) "
                                 "or mani (bulbul:v3); case-sensitive")
    p.add_argument("--out", metavar="PREFIX",
                   help="output prefix (default: the script path without extension)")
    p.add_argument("--model", choices=MODELS,
                   help="default: bulbul:v4-flash if the voice has an underscore, else bulbul:v3")
    p.add_argument("--group", choices=("sentence", "paragraph", "pack"), default="paragraph",
                   help="what one request contains (default: paragraph). 'sentence' gives "
                        "exactly measured sentence times; in the other two, times inside a "
                        "request are estimated from character counts")
    p.add_argument("--max-chars", type=int, default=DEFAULT_MAX_CHARS,
                   help="most characters per request (default %d, API limit %d)"
                        % (DEFAULT_MAX_CHARS, API_MAX_CHARS))
    p.add_argument("--sample-rate", type=int, choices=SAMPLE_RATES, default=22050,
                   help="Hz (default 22050, the API default)")
    p.add_argument("--pace", type=float, help="0.5 to 2.0 (API default 1.0)")
    p.add_argument("--pitch", type=float, help="-0.5 to 0.5 (API default 0.0)")
    p.add_argument("--loudness", type=float, help="0.1 to 2.5 (API default 1.0)")
    p.add_argument("--temperature", type=float, help="0.01 to 1.0 (API default 0.6)")
    p.add_argument("--no-preprocessing", action="store_true",
                   help="send enable_preprocessing=false (this script sends true by default)")
    p.add_argument("--sentence-gap-ms", type=int, default=200,
                   help="silence between two requests in the same paragraph (default 200)")
    p.add_argument("--paragraph-gap-ms", type=int, default=500,
                   help="silence between two requests in different paragraphs (default 500)")
    p.add_argument("--mp3-bitrate", default="128k", help="default 128k")
    p.add_argument("--rpm", type=float, default=120.0,
                   help="most requests per minute (default 120; pay-as-you-go limit is 150)")
    p.add_argument("--max-retries", type=int, default=5, help="default 5")
    p.add_argument("--backoff-base", type=float, default=1.0,
                   help="first retry delay in seconds, doubling up to 60 (default 1.0)")
    p.add_argument("--timeout", type=float, default=120.0,
                   help="seconds to wait for one response (default 120)")
    p.add_argument("--api-url", default=API_URL, help="default %s" % API_URL)
    p.add_argument("--dry-run", action="store_true",
                   help="no network call and no key: silent audio of a plausible length")
    p.add_argument("--keep-parts", action="store_true",
                   help="keep the per-request WAV files in PREFIX.parts/")
    a = p.parse_args(argv)

    if a.language_code not in LANGUAGES:
        p.error("language_code must be one of: " + ", ".join(LANGUAGES))
    if not 1 <= a.max_chars <= API_MAX_CHARS:
        p.error("--max-chars must be between 1 and %d" % API_MAX_CHARS)
    for name, lo, hi in (("pace", 0.5, 2.0), ("pitch", -0.5, 0.5),
                         ("loudness", 0.1, 2.5), ("temperature", 0.01, 1.0)):
        value = getattr(a, name)
        if value is not None and not lo <= value <= hi:
            p.error("--%s must be between %s and %s" % (name, lo, hi))
    if a.rpm <= 0 or a.max_retries < 0 or a.sentence_gap_ms < 0 or a.paragraph_gap_ms < 0:
        p.error("--rpm must be positive; retries and gaps cannot be negative")
    if a.model is None:
        a.model = "bulbul:v4-flash" if "_" in a.voice else "bulbul:v3"
    if a.out is None:
        a.out = os.path.splitext(a.script)[0]
    return a


def warn(message):
    print("warning: " + message, file=sys.stderr)


def main(argv=None):
    a = parse_args(argv)
    for tool in ("ffmpeg", "ffprobe"):
        if not shutil.which(tool):
            raise Fatal("%s not found on PATH" % tool)
    if a.model == "bulbul:v3" and a.voice not in V3_SPEAKERS:
        warn("'%s' is not one of the 37 bulbul:v3 speakers known on 13 Dec 2026" % a.voice)
    if a.model == "bulbul:v4-flash" and "_" in a.voice:
        tag = a.voice.split("_")[1]
        if a.language_code[:2] not in tag:
            warn("voice '%s' is tagged '%s' but language_code is %s"
                 % (a.voice, tag, a.language_code))

    client = None
    if not a.dry_run:
        key = os.environ.get(API_KEY_ENV, "").strip()
        if not key:
            raise Fatal("set the %s environment variable (or use --dry-run)" % API_KEY_ENV)
        if a.api_url != API_URL:
            warn("sending the API key to a non-default URL: %s" % a.api_url)
        client = SarvamClient(a, key)

    paragraphs = load_paragraphs(a.script)
    sentences = build_sentences(paragraphs, a.max_chars)
    if not sentences:
        raise Fatal("no text found in %s" % a.script)
    requests = build_requests(sentences, a.group, a.max_chars)
    chars_sent = sum(len(r["text"]) for r in requests)
    rate = a.sample_rate
    pace = a.pace if a.pace is not None else 1.0
    print("%s: %d paragraphs, %d sentences, %d requests (group=%s, longest %d chars), "
          "%d characters to send%s"
          % (os.path.basename(a.script), len(paragraphs), len(sentences), len(requests),
             a.group, max(len(r["text"]) for r in requests), chars_sent,
             " [DRY RUN: silence, no network]" if a.dry_run else ""))

    out_dir = os.path.dirname(os.path.abspath(a.out))
    os.makedirs(out_dir, exist_ok=True)
    wav_path, mp3_path, json_path = a.out + ".wav", a.out + ".mp3", a.out + ".timings.json"
    workdir = tempfile.mkdtemp(prefix="tts_parts_", dir=out_dir)
    try:
        parts, cursor, gap_frames_total = [], 0, 0
        request_rows, simulated_edges, estimated_edges = [], [], []
        for r in requests:
            label = "request %d/%d" % (r["index"] + 1, len(requests))
            if a.dry_run:
                sims = [simulated_frames(s["text"], rate, pace) for s in r["sentences"]]
                blobs, request_id = [silent_wav_bytes(sum(sims), rate)], None
            else:
                blobs, request_id = client.synthesize(r["text"], label)
                print("  %s: %d chars ok" % (label, len(r["text"])))
            frames = 0
            for b_index, blob in enumerate(blobs):
                part = os.path.join(workdir, "part_%05d_%02d.wav" % (r["index"], b_index))
                frames += to_pcm_part(blob, part, rate)
                parts.append(part)
            if frames <= 0:
                raise Fatal("%s returned empty audio" % label)

            spans = allot(frames, [len(s["text"]) for s in r["sentences"]])
            source = "measured" if len(r["sentences"]) == 1 else "estimated"
            for s, (lo, hi) in zip(r["sentences"], spans):
                s.update(request=r["index"], timing=source,
                         start_frame=cursor + lo, end_frame=cursor + hi)
            if a.dry_run:
                edge = 0
                for sim, (lo, hi) in zip(sims, spans):
                    edge += sim
                    simulated_edges.append(edge)
                    estimated_edges.append(hi)
            request_rows.append({"index": r["index"], "chars": len(r["text"]),
                                 "sentences": [s["index"] for s in r["sentences"]],
                                 "start": seconds(cursor, rate),
                                 "end": seconds(cursor + frames, rate),
                                 "request_id": request_id})
            cursor += frames

            if r["index"] + 1 < len(requests):
                nxt = requests[r["index"] + 1]["sentences"][0]
                new_par = nxt["paragraph"] != r["sentences"][-1]["paragraph"]
                gap_ms = a.paragraph_gap_ms if new_par else a.sentence_gap_ms
                gap = int(round(gap_ms * rate / 1000.0))
                if gap:
                    part = os.path.join(workdir, "part_%05d_gap.wav" % r["index"])
                    with open(part, "wb") as fh:
                        fh.write(silent_wav_bytes(gap, rate))
                    parts.append(part)
                    cursor += gap
                    gap_frames_total += gap

        concat_wav(parts, wav_path, workdir)
        encode_mp3(wav_path, mp3_path, a.mp3_bitrate)

        # ---- checks: the timings must add up, or the run fails ----
        total = wav_frames(wav_path)
        spoken = sum(s["end_frame"] - s["start_frame"] for s in sentences)
        ordered = all(s["start_frame"] <= s["end_frame"] for s in sentences) and all(
            sentences[i]["end_frame"] <= sentences[i + 1]["start_frame"]
            for i in range(len(sentences) - 1))
        mp3_seconds = probe_seconds(mp3_path)
        checks = {
            "wav_frames_equal_sum_of_parts": total == cursor,
            "sentences_in_order_without_overlap": ordered,
            "sentence_time_plus_gaps_equals_total": spoken + gap_frames_total == total,
            "first_sentence_starts_at_zero": sentences[0]["start_frame"] == 0,
            "last_sentence_ends_at_total": sentences[-1]["end_frame"] == total,
            "mp3_within_0.3s_of_wav": abs(mp3_seconds - total / float(rate)) <= 0.3,
        }
        if a.keep_parts:
            keep = a.out + ".parts"
            shutil.rmtree(keep, ignore_errors=True)
            shutil.move(workdir, keep)
    finally:
        shutil.rmtree(workdir, ignore_errors=True)

    result = {
        "schema": "tts_sarvam.timings/1",
        "script": os.path.basename(a.script),
        "language_code": a.language_code,
        "voice": a.voice,
        "model": a.model,
        "dry_run": a.dry_run,
        "settings": {"group": a.group, "max_chars": a.max_chars, "sample_rate": rate,
                     "pace": a.pace, "pitch": a.pitch, "loudness": a.loudness,
                     "temperature": a.temperature,
                     "enable_preprocessing": not a.no_preprocessing,
                     "sentence_gap_ms": a.sentence_gap_ms,
                     "paragraph_gap_ms": a.paragraph_gap_ms},
        "audio": {"wav": os.path.basename(wav_path), "mp3": os.path.basename(mp3_path),
                  "duration": seconds(total, rate), "wav_frames": total,
                  "mp3_duration": round(mp3_seconds, 3)},
        "totals": {"paragraphs": len(paragraphs), "sentences": len(sentences),
                   "requests": len(requests), "characters_sent": chars_sent,
                   "words": sum(len(s["text"].split()) for s in sentences),
                   "sentence_seconds": seconds(spoken, rate),
                   "gap_seconds": seconds(gap_frames_total, rate)},
        "checks": checks,
        "timing_note": "Times are seconds from the start of the WAV. 'measured' = the "
                       "sentence had its own request, so its length is exact. 'estimated' = "
                       "it shared a request and got a share of that audio by character count.",
        "requests": request_rows,
        "sentences": [{"index": s["index"], "paragraph": s["paragraph"],
                       "request": s["request"], "text": s["text"],
                       "chars": len(s["text"]),
                       "start": seconds(s["start_frame"], rate),
                       "end": seconds(s["end_frame"], rate),
                       "duration": seconds(s["end_frame"] - s["start_frame"], rate),
                       "start_frame": s["start_frame"], "end_frame": s["end_frame"],
                       "timing": s["timing"]} for s in sentences],
    }
    if a.dry_run:
        worst = max(abs(x - y) for x, y in zip(simulated_edges, estimated_edges))
        result["dry_run_simulation"] = {
            "assumed_words_per_minute": DRY_RUN_WPM, "pace": pace,
            "pause_after_sentence_s": DRY_RUN_TAIL,
            "worst_estimated_vs_simulated_sentence_end_s": seconds(worst, rate),
            "note": "Silence only. Lengths are simulated, not measured from any voice."}
    with open(json_path, "w", encoding="utf-8") as fh:
        json.dump(result, fh, ensure_ascii=False, indent=2)
        fh.write("\n")

    print("wav:     %s  (%.3f s, %d Hz mono 16-bit)" % (wav_path, total / float(rate), rate))
    print("mp3:     %s  (%.3f s, %s)" % (mp3_path, mp3_seconds, a.mp3_bitrate))
    print("timings: %s  (%d sentences, %d measured, %d estimated)"
          % (json_path, len(sentences),
             sum(s["timing"] == "measured" for s in sentences),
             sum(s["timing"] == "estimated" for s in sentences)))
    failed = [name for name, ok in checks.items() if not ok]
    if failed:
        raise Fatal("timing checks failed: " + ", ".join(failed))
    print("checks:  all %d passed" % len(checks))
    return 0


if __name__ == "__main__":
    try:
        sys.exit(main())
    except Fatal as exc:
        print("error: %s" % exc, file=sys.stderr)
        sys.exit(1)
    except KeyboardInterrupt:
        print("interrupted", file=sys.stderr)
        sys.exit(130)
