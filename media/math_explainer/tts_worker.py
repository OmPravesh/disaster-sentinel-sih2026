"""Kokoro text-to-speech worker (runs in .venv-tts, Python 3.12).

Reads one JSON job per line on stdin: {"text": ..., "out": "path.wav", "voice": ..., "speed": ...}
Writes the WAV (24 kHz mono) and answers one JSON line: {"words": [[text, start, end], ...]}
"""
import json
import re
import sys
import warnings

warnings.filterwarnings("ignore")
import numpy as np
import soundfile as sf
from kokoro import KPipeline

SR = 24000
pipe = KPipeline(lang_code="a")

# words Kokoro mispronounces → Kokoro phonemes (inline "[word](/phonemes/)" markup keeps one token per word)
PRON = {"Kumaon": "kʊmˈWn", "Uttarakhand": "ʊtəɹˈɑkʌnd", "Almora": "ɑlmˈɔɹə", "Himalayas": "hˌɪməlˈAəz",
        # real-data series: instruments, scientists and gauge towns
        "VIIRS": "vˈɪɹz", "TIROS": "tˈIɹOs", "Wien": "vˈin", "MODIS": "mˈOdɪs", "FIRMS": "fˈɜɹmz",
        "Chamoli": "ʧˈʌmOli", "Rudraprayag": "ɹˌʊdɹəpɹəjˈɑɡ", "Karnaprayag": "kˌɑɹnəpɹəjˈɑɡ", "Lambagarh": "lˈʌmbəɡɑɹ",
        "Koteshwar": "kOtˈɛʃwəɹ", "Ukhimath": "ˈʊkimˌʌt", "Rishikesh": "ɹˈɪʃikˌAʃ", "Mandakini": "mʌndˈɑkini",
        "Bhagirathi": "bʌɡiɹˈʌti", "Kedarnath": "kˈAdəɹnɑt", "Garhwal": "ɡˈʌɹwɑl", "Nainital": "nˌInitˈɑl"}


def with_pron(text):
    def sub(mt):
        w, tail = mt.group(1), mt.group(2)
        return f"[{w}](/{PRON[w]}/){tail}" if w in PRON else mt.group(0)
    return re.sub(r"\b([A-Za-z]+)\b([,.;:!?]?)", sub, text)
print(json.dumps({"ready": True}), flush=True)

for line in sys.stdin:
    job = json.loads(line)
    text = job["text"]
    chunks, toks, offset = [], [], 0.0
    for r in pipe(with_pron(text), voice=job.get("voice", "am_michael"), speed=job.get("speed", 0.95)):
        audio = r.audio.numpy()
        for t in r.tokens or []:
            s = None if t.start_ts is None else t.start_ts + offset
            e = None if t.end_ts is None else t.end_ts + offset
            toks.append((t.text, t.whitespace, s, e))
        chunks.append(audio)
        offset += len(audio) / SR
    tail = np.zeros(int(0.12 * SR), dtype=np.float32)
    sf.write(job["out"], np.concatenate(chunks + [tail]), SR)

    # group tokens into whitespace-separated words, matching text.split()
    words, cur, cs, ce = [], "", None, None
    for txt, ws, s, e in toks:
        cur += txt
        if s is not None and cs is None:
            cs = s
        if e is not None:
            ce = e
        if ws:
            words.append([cur, cs, ce])
            cur, cs, ce = "", None, None
    if cur:
        words.append([cur, cs, ce])
    target = re.findall(r"\S+", text)
    ok = len(words) == len(target) and all(w[1] is not None and w[2] is not None for w in words)
    out = [[t, w[1], w[2]] for t, w in zip(target, words)] if ok else []
    print(json.dumps({"words": out, "n_tok_words": len(words), "n_text_words": len(target)}), flush=True)
