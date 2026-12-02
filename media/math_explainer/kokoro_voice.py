"""A manimgx voice backed by the local Kokoro TTS worker (open-source, Apache-2.0).

manimgx caches each line in voice/ beside the scene, so a line is synthesised only once.
"""
from __future__ import annotations

import json
import pathlib
import subprocess
import tempfile

import manimgx as m
from manimgx.audio.sound import Word

HERE = pathlib.Path(__file__).resolve().parent
_worker: subprocess.Popen | None = None


def _get_worker() -> subprocess.Popen:
    global _worker
    if _worker is None or _worker.poll() is not None:
        _worker = subprocess.Popen(
            [str(HERE / ".venv-tts/bin/python"), "-I", str(HERE / "tts_worker.py")],
            stdin=subprocess.PIPE, stdout=subprocess.PIPE, stderr=subprocess.DEVNULL,
            text=True, bufsize=1,
        )
        while True:  # wait for the model to load
            line = _worker.stdout.readline()
            if not line:
                raise RuntimeError("Kokoro worker failed to start")
            if line.startswith("{") and json.loads(line).get("ready"):
                break
    return _worker


def kokoro(voice: str = "am_michael", speed: float = 0.95):
    def speak(text: str) -> m.Speech:
        w = _get_worker()
        out = pathlib.Path(tempfile.mkdtemp()) / "line.wav"
        w.stdin.write(json.dumps({"text": text, "out": str(out), "voice": voice, "speed": speed}) + "\n")
        w.stdin.flush()
        while True:
            line = w.stdout.readline()
            if not line:
                raise RuntimeError("Kokoro worker died")
            if line.startswith("{"):
                res = json.loads(line)
                break
        words = [Word(t, s, e) for t, s, e in res["words"]]
        return m.Speech(out.read_bytes(), text=text, words=words)

    return speak
