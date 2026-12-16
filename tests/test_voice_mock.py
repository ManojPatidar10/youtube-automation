"""Runs pipeline/voice/test_tts_sarvam_mock.py (offline stand-in server; no request leaves the machine)."""
import pathlib
import subprocess
import sys

VOICE = pathlib.Path(__file__).resolve().parents[1] / "pipeline" / "voice"


def test_tts_sarvam_offline_mock():
    r = subprocess.run([sys.executable, str(VOICE / "test_tts_sarvam_mock.py")], capture_output=True, text=True,
                       timeout=600, cwd=VOICE)
    assert r.returncode == 0, r.stdout + r.stderr
    assert "ALL MOCK TESTS PASSED" in r.stdout
