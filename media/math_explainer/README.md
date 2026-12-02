# Disaster Sentinel — 3D + maths explainer series

A 3Blue1Brown-style series that follows one reading from the river to the AI, built with
[ManimGX](https://github.com/academa-labs/manimgx) (Manim CE API, Rust/wgpu renderer) and narrated
with the open-source [Kokoro](https://github.com/hexgrad/kokoro) TTS (`am_michael`, Apache-2.0).

| Part | Topic | Status |
|------|-------|--------|
| 1 | How a machine feels the world: sensors → ESP32 (analog/ADC, ultrasonic, I²C, SPI) | done |
| 2 | How a machine notices something is wrong: baseline (Welford), z-score, sigmoid, 3-layer vote, priority packet | done |
| 3 | How 29 bytes cross the mountains: wavelength, dB, path loss, chirps, dechirp + FFT gain, airtime, CRC-16 | done |
| 4 | How a forest of questions makes a decision: features, Gini, trees, bootstrap, voting, importances (real flood model) | done |
| 5 | How a network learns to see the future: neurons, recurrence, GRU gates, real hidden states (PCA), forecast, training | done |

The node series opens the other three nodes the way Part 1 opens the flood node. Every number comes from that node's firmware.

| Episode | Topic | Status |
|---------|-------|--------|
| `node_fire` | FIR3: Planck/Wien and the IR flame sensor, MQ-2 tin-dioxide gas sensing, BME280 oversampling + IIR, vote, packet | done |
| `node_landslide` | SLD2: factor of safety + pore water, MEMS accelerometer, 3D tilt (atan2), 6 bytes ÷ 4096, smoothing, capacitive soil probe, pressure, vote, packet | done |
| `node_pollution` | POL4: MQ-135, 0–500 scale and AQI bands, GP2Y1010 light scattering and pulse timing, shared SPI (chip select), RGB565 screen, two-layer vote, packet | done |

`nodes_common.py` holds the 3D sensor models and packet helpers shared by the node episodes.

The software series explains the hub and the dashboard (`soft_common.py` holds the architecture diagram and terminal/screenshot helpers):

| Episode | Topic | Status |
|---------|-------|--------|
| `software_a` | Architecture map, what a Jetson is, Linux processes and device files, IP/ports/TCP/HTTP, SSH (Diffie–Hellman, tunnel), SPI register talk with the SX1278, struct.unpack + CRC → JSON, the listener pipeline | done |
| `software_b` | Flask routes and the API, inside `/api/telemetry` (window, scaling, RF, GRU, hard limits), browser polling, a real dashboard tour, alarms (GPIO, transistor, relay, SIM800L AT commands), hands-on commands, reliability | done |

Screenshots in `software/shots/` were captured from `web/server.py` running drills, with place names replaced by generic labels.

## Layout

- `common.py`: palette, captions, the narrated `line()` helper, and drawing helpers (waveforms, chips, bit cells, meshes).
- `kokoro_voice.py` + `tts_worker.py`: a manimgx voice backed by a local Kokoro worker. It returns word timings, so
  animations start on their bracketed words: `self.line("… [the trigger pin] …", anim)`.
- `part1/s0N_*.py`: one scene per chapter. Each starts and ends on black, so they cut together cleanly.
- `render_part.sh partN`: renders every scene at 1080p60, then `assemble.py` joins them, merges subtitles and mixes a
  quiet synthesised ambient pad that ducks under the voice.
- `SCRIPT_PARTN.md`: the narration, generated from the scenes with `make_script.py partN`.
- `check_margins.py`: scans rendered video for anything within 4% of the frame edge (covers 3D scenes too); `render_part.sh` runs it.
- `draft_part.sh partN`: fast 480p drafts of every scene.

## Setup (macOS)

```bash
pip3 install --user uv
uv venv --python 3.13 .venv && uv pip install --python .venv/bin/python manimgx numpy scipy imageio-ffmpeg pillow
uv venv --python 3.12 .venv-tts && uv pip install --python .venv-tts/bin/python "kokoro>=0.9" soundfile pip \
  "en_core_web_sm @ https://github.com/explosion/spacy-models/releases/download/en_core_web_sm-3.8.0/en_core_web_sm-3.8.0-py3-none-any.whl"
```

## Render

```bash
./render_part.sh part1                # → out/part1.mp4 and out/part1.srt
.venv/bin/manimgx render part1/s05_ultrasonic.py Ultrasonic -r 854x480 --fps 30 -o drafts/s05.mp4   # quick draft of one scene
```

Narration is cached in `part1/voice/` (keyed by the text), so only edited lines are re-spoken.
Set `CAPTIONS = False` in `common.py` for a version without burned-in captions (the `.srt` is always written).
