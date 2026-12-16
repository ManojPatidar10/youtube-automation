#!/usr/bin/env python3
"""
Offline test of the real (non-dry-run) path of tts_sarvam.py.

It starts a stand-in HTTP server on 127.0.0.1 that imitates the documented
Sarvam response shape, and points the script at it with --api-url. Nothing is
sent to sarvam.ai and the key used is a made-up string. It checks: the header
and JSON body the script sends, retry on 429/503, no retry on 402/403, giving
up after --max-retries, base64 decoding, joining, exact sentence timings, and
that the key never appears in any output.

Run:  python3 test_tts_sarvam_mock.py
"""

import base64
import io
import json
import math
import os
import shutil
import struct
import subprocess
import sys
import tempfile
import threading
import wave
from http.server import BaseHTTPRequestHandler, HTTPServer

HERE = os.path.dirname(os.path.abspath(__file__))
SCRIPT = os.path.join(HERE, "tts_sarvam.py")
FAKE_KEY = "sk_FAKE_test_key_0123456789"
RATE = 22050
STATE = {"mode": "ok", "calls": [], "fail_first": {}}


def tone_wav(seconds):
    frames = int(round(seconds * RATE))
    buf = io.BytesIO()
    with wave.open(buf, "wb") as w:
        w.setnchannels(1)
        w.setsampwidth(2)
        w.setframerate(RATE)
        w.writeframes(b"".join(struct.pack("<h", int(3000 * math.sin(i * 0.06)))
                               for i in range(frames)))
    return buf.getvalue()


def clip_seconds(text):
    return round(0.4 + 0.05 * len(text), 3)      # the mock's own "speaking rate"


class Handler(BaseHTTPRequestHandler):
    def log_message(self, *args):
        pass

    def _send(self, status, doc, headers=None):
        body = json.dumps(doc).encode("utf-8")
        self.send_response(status)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(body)))
        for k, v in (headers or {}).items():
            self.send_header(k, v)
        self.end_headers()
        self.wfile.write(body)

    def do_POST(self):
        req = json.loads(self.rfile.read(int(self.headers["Content-Length"])).decode("utf-8"))
        key = self.headers.get("api-subscription-key")
        STATE["calls"].append({"path": self.path, "key_ok": key == FAKE_KEY, "body": req})
        mode = STATE["mode"]
        if mode == "bad_key":      # echo the key back, to test redaction
            return self._send(403, {"error": {"code": "invalid_api_key_error",
                                              "message": "Unknown key " + str(key)}})
        if mode == "no_credits":
            return self._send(402, {"error": {"code": "insufficient_quota_error",
                                              "message": "No credits available."}})
        if mode == "always_500":
            return self._send(500, {"error": {"code": "internal_server_error", "message": "x"}})
        text = req["text"]
        seen = STATE["fail_first"].get(text, 0)
        STATE["fail_first"][text] = seen + 1
        if mode == "flaky" and seen == 0:
            return self._send(429, {"error": {"code": "rate_limit_exceeded_error",
                                              "message": "slow down"}}, {"Retry-After": "0"})
        if mode == "flaky" and seen == 1:
            return self._send(503, {"error": {"code": "model_overloaded", "message": "busy"}})
        if len(text) > 2500 or req.get("output_audio_codec") != "wav":
            return self._send(400, {"error": {"code": "invalid_request_error", "message": "bad"}})
        audio = base64.b64encode(tone_wav(clip_seconds(text))).decode("ascii")
        self._send(200, {"request_id": "mock_%d" % len(STATE["calls"]), "audios": [audio]})


def run_script(url, out, extra):
    env = dict(os.environ, SARVAM_API_KEY=FAKE_KEY, NO_PROXY="127.0.0.1,localhost",
               no_proxy="127.0.0.1,localhost")
    cmd = [sys.executable, SCRIPT, os.path.join(HERE, "samples", "sample_hi.txt"), "hi-IN",
           "anand_hi_documentary", "--api-url", url, "--out", out, "--rpm", "6000",
           "--backoff-base", "0.02"] + extra
    return subprocess.run(cmd, env=env, stdout=subprocess.PIPE, stderr=subprocess.PIPE,
                          universal_newlines=True)


def reset(mode):
    STATE.update(mode=mode, calls=[], fail_first={})


def main():
    server = HTTPServer(("127.0.0.1", 0), Handler)
    threading.Thread(target=server.serve_forever, daemon=True).start()
    url = "http://127.0.0.1:%d/text-to-speech" % server.server_port
    tmp = tempfile.mkdtemp(prefix="tts_mock_")
    try:
        # 1. Flaky server: every request fails with 429, then 503, then succeeds.
        reset("flaky")
        out = os.path.join(tmp, "flaky")
        p = run_script(url, out, ["--group", "sentence", "--pace", "0.9"])
        assert p.returncode == 0, p.stderr
        t = json.load(open(out + ".timings.json", encoding="utf-8"))
        n = len(t["sentences"])
        assert len(STATE["calls"]) == 3 * n, (len(STATE["calls"]), n)
        assert all(c["key_ok"] and c["path"] == "/text-to-speech" for c in STATE["calls"])
        body = STATE["calls"][-1]["body"]
        assert body["language_code"] == "hi-IN" and body["speaker"] == "anand_hi_documentary"
        assert body["model"] == "bulbul:v4-flash" and body["speech_sample_rate"] == RATE
        assert body["enable_preprocessing"] is True and body["pace"] == 0.9
        assert "pitch" not in body and "loudness" not in body and "temperature" not in body
        assert all(len(c["body"]["text"]) <= 2000 for c in STATE["calls"])
        assert p.stderr.count("retry 1 of 5") == n and p.stderr.count("retry 2 of 5") == n
        for s in t["sentences"]:                      # exact, measured sentence lengths
            assert s["timing"] == "measured"
            assert abs(s["duration"] - clip_seconds(s["text"])) <= 0.001, s
        assert all(t["checks"].values()) and not t["dry_run"]
        assert t["requests"][0]["request_id"].startswith("mock_")
        with wave.open(out + ".wav", "rb") as w:
            assert w.getnframes() == t["audio"]["wav_frames"] and any(w.readframes(4000))
        assert os.path.getsize(out + ".mp3") > 1000
        print("ok 1  retry on 429 and 503, %d sentences measured exactly" % n)

        # 2. Paragraph grouping: one request per paragraph, estimated sentence times.
        reset("ok")
        out = os.path.join(tmp, "para")
        p = run_script(url, out, [])
        assert p.returncode == 0, p.stderr
        t = json.load(open(out + ".timings.json", encoding="utf-8"))
        assert len(STATE["calls"]) == t["totals"]["requests"] == 5
        assert "\n" not in STATE["calls"][0]["body"]["text"]
        for r in t["requests"]:
            assert abs((r["end"] - r["start"]) - (0.4 + 0.05 * r["chars"])) <= 0.002
        assert all(s["timing"] == "estimated" for s in t["sentences"])
        print("ok 2  paragraph grouping, 5 requests")

        # 3. Wrong key: no retry, and the key echoed by the server is redacted.
        reset("bad_key")
        p = run_script(url, os.path.join(tmp, "badkey"), [])
        assert p.returncode == 1 and len(STATE["calls"]) == 1, (p.returncode, p.stderr)
        assert "HTTP 403 invalid_api_key_error" in p.stderr and "[redacted]" in p.stderr
        print("ok 3  403 is not retried, key redacted")

        # 4. Out of credits: no retry.
        reset("no_credits")
        p = run_script(url, os.path.join(tmp, "nocredits"), [])
        assert p.returncode == 1 and len(STATE["calls"]) == 1
        assert "HTTP 402 insufficient_quota_error" in p.stderr
        print("ok 4  402 is not retried")

        # 5. Server keeps failing: gives up after 1 + max-retries attempts.
        reset("always_500")
        p = run_script(url, os.path.join(tmp, "down"), ["--max-retries", "3"])
        assert p.returncode == 1 and len(STATE["calls"]) == 4, len(STATE["calls"])
        assert "failed after 4 attempt(s)" in p.stderr
        assert not os.path.exists(os.path.join(tmp, "down.wav"))
        print("ok 5  gives up after max retries, leaves no output")

        # 6. The key is nowhere in what the script wrote or printed.
        leaks = []
        for root, _, files in os.walk(tmp):
            for name in files:
                with open(os.path.join(root, name), "rb") as fh:
                    if FAKE_KEY.encode() in fh.read():
                        leaks.append(name)
        reset("flaky")
        p = run_script(url, os.path.join(tmp, "again"), ["--group", "pack"])
        assert FAKE_KEY not in p.stdout and FAKE_KEY not in p.stderr and not leaks, leaks
        assert not [d for d in os.listdir(tmp) if d.startswith("tts_parts_")]
        print("ok 6  key not found in any output file, stdout or stderr")
        print("ALL MOCK TESTS PASSED (no request left this machine)")
    finally:
        server.shutdown()
        shutil.rmtree(tmp, ignore_errors=True)


if __name__ == "__main__":
    main()
