# How these explainer videos are made: the complete playbook

This file records everything used to make the Disaster Sentinel explainer videos: the tools, setup, visual style,
narration rules, scene code patterns, render and QA steps, publishing, the mistakes we hit and how they were fixed,
and the preferences given along the way. It is written so a **new chat** (or a new person) can make more videos in
exactly the same style without re-discovering anything.

---

## 0. Quick start for a new chat

Paste something like this into a new chat, from the repo root:

```text
Read media/math_explainer/VIDEO_PLAYBOOK.md first and follow it exactly.
Make a new episode called <name> about <topic>, in the same style as the existing series
(same voice am_michael, same look, same pipeline, same QA). Target length <N> minutes.
Pull every number from the real code in this repo. Ask me questions first if anything is unclear.
```

Then the work follows section 9 (the workflow) step by step.

---

## 1. What has been made with this pipeline

All videos are 1920×1080 at 60 fps with English narration, burned-in captions and a separate `.srt`.
They are published on the GitHub release
[`tutorial-videos-v1`](https://github.com/OmPravesh/disaster-sentinel-sih2026/releases/tag/tutorial-videos-v1)
and linked from the main `README.md` ("Tutorial Videos" section) and from `media/math_explainer/README.md`.

| Folder | Title | Length | Scenes |
|---|---|---|---|
| `part1` | How a machine feels the world (sensors → ESP32: analog/ADC, ultrasonic, I²C, SPI) | 15:08 | 8 |
| `part2` | How a machine notices something is wrong (baseline/Welford, z-score, sigmoid, 3-layer vote, packet) | 10:17 | 7 |
| `part3` | How 29 bytes cross the mountains (wavelength, dB, path loss, chirps, FFT gain, airtime, CRC-16) | 11:34 | 8 |
| `part4` | How a forest of questions makes a decision (random forest on the real flood model) | 7:38 | 7 |
| `part5` | How a network learns to see the future (neuron, RNN, GRU gates, real hidden states, forecast, training) | 8:53 | 9 |
| `node_fire` | Fire node FIR3 (IR flame sensor, MQ-2, BME280, vote, packet) | 9:46 | 7 |
| `node_landslide` | Landslide node SLD2 (factor of safety, MEMS accelerometer, 3D tilt, soil probe, pressure) | 13:52 | 9 |
| `node_pollution` | Pollution node POL4 (MQ-135, AQI bands, GP2Y1010 dust sensor, shared SPI, TFT screen) | 8:54 | 7 |
| `software_a` | The software, part A: from radio waves to a web server (architecture, Jetson, Linux, IP/HTTP, SSH, SPI radio, decoding) | 13:47 | 9 |
| `software_b` | The software, part B: from the server to your screen (Flask API, AI per packet, browser polling, dashboard tour, alarms, hands-on, reliability) | 10:46 | 9 |

A separate 2-minute Blender 3D overview lives in `media/explainer_video/` (different pipeline, not covered here).

---

## 2. Tools (all free / open source)

| Tool | Version used | What it does here | Licence |
|---|---|---|---|
| [ManimGX](https://github.com/academa-labs/manimgx) | 0.1.1 | The animation engine. Manim Community API, Rust/wgpu renderer, real 3D, built-in `say()` that syncs animations to spoken words and writes `.srt` | open source |
| [Kokoro TTS](https://github.com/hexgrad/kokoro) (`hexgrad/Kokoro-82M`) | kokoro 0.9.4, misaki 0.9.4 | Narration voice **`am_michael`** at speed **0.95**, with per-word timestamps | Apache-2.0 |
| espeak-ng (via `espeakng-loader`, `phonemizer-fork`) | bundled | Kokoro's fallback phonemiser | GPL (runtime only) |
| spaCy `en_core_web_sm` 3.8.0 | | Kokoro/misaki English tokenising | MIT |
| ffmpeg (from `imageio-ffmpeg`) | macOS arm64 build | Concat, mixing, loudness checks, phone copies, contact sheets. Symlinked as `tools/ffmpeg` | LGPL/GPL |
| numpy, scipy, pillow | | Maths for scenes, the synthesised music pad, audio filters | BSD |
| PyTorch + scikit-learn (project's own models) | | Pulling **real** numbers from the trained GRU / random forest (e.g. `part5/gru_data.json`) | BSD |
| faster-whisper `small.en` (+ soundfile, scipy) | | QA: transcribe every narration line back and compare with the script | MIT |
| Headless Chrome over CDP (`websockets` lib) | | Real dashboard screenshots for the software episodes | |
| `uv` | | Creating the two virtual environments | MIT/Apache |
| Python | 3.13 (`.venv`), 3.12 (`.venv-tts`) | Kokoro needs ≤3.12, manimgx runs on 3.13 | |

No paid services, no cloud TTS, no stock footage, no third-party music (the background pad is synthesised in code).

---

## 3. Setup on a Mac (from `media/math_explainer/`)

```bash
pip3 install --user uv
uv venv --python 3.13 .venv && uv pip install --python .venv/bin/python manimgx numpy scipy imageio-ffmpeg pillow
uv venv --python 3.12 .venv-tts && uv pip install --python .venv-tts/bin/python "kokoro>=0.9" soundfile pip \
  "en_core_web_sm @ https://github.com/explosion/spacy-models/releases/download/en_core_web_sm-3.8.0/en_core_web_sm-3.8.0-py3-none-any.whl"
mkdir -p tools && ln -sf "$(.venv/bin/python -c 'import imageio_ffmpeg;print(imageio_ffmpeg.get_ffmpeg_exe())')" tools/ffmpeg
```

The first narrated render downloads Kokoro's weights and the `am_michael` voice from Hugging Face (cached in
`~/.cache/huggingface`).

For QA, a throw-away environment (keep it in a temp/scratch folder, it is not part of the repo):

```bash
uv venv --python 3.12 whisper_env && uv pip install --python whisper_env/bin/python faster-whisper soundfile scipy numpy
```

---

## 4. Folder layout

```text
media/math_explainer/
  common.py          palette, fonts, label/mono/serif, Narrated mixin (line, pin, caption, clear_all),
                     3D + drawing helpers (billboard, face_camera, grid_mesh, colormap, box3d, chip2d,
                     bit_cells, step_wave, wave_from_edges, zigzag, ground_symbol, section_title)
  kokoro_voice.py    manimgx Voice backed by a persistent Kokoro worker process
  tts_worker.py      runs in .venv-tts: text → WAV + word timings; PRON dict for hard words
  nodes_common.py    3D sensor models (flame_module, mq_module, mpu_module, cap_probe, soil_probe,
                     tft_module, dust_module), node_scene_setup, tag2, legend, end_card, crc16,
                     packet_cells, packet_braces; reuses Part 1's ESP32/BME/LoRa 3D models
  soft_common.py     software episodes: jetson_3d, laptop_3d, terminal(), shot() (screenshots),
                     box(), flow_arrow(), chip(), architecture() (the system map)
  <episode>/s01_*.py … s09_*.py   one scene per file, one Scene class per file
  <episode>/voice/   cached narration (keyed by text) — git-ignored
  software/shots/    real dashboard screenshots (PNG)
  render_part.sh     1080p60 render of every scene → margin check → assemble
  draft_part.sh      fast 480p30 drafts of every scene
  assemble.py        concat + merged .srt + synthesised ambient pad ducked under the voice
  check_margins.py   flags anything within N% of the frame edge (works on 3D too)
  make_script.py     writes SCRIPT_<EPISODE>.md from all self.line() calls
  SCRIPT_*.md        narration scripts (committed)
  renders/ drafts/ out/ tools/ .venv*/ */voice/   git-ignored
```

`.gitignore` in this folder: `.venv/ .venv-tts/ tools/ renders/ drafts/ out/ test/ voicetest/ */voice/ *.log __pycache__/`.
Rendered videos never go into git (GitHub rejects files over 100 MB and the repo would balloon); they go on a release.

---

## 5. The look (style guide)

Style reference: 3Blue1Brown-like. Dark background, thin bright lines, serif maths, a few saturated accents,
live numeric readouts, 3D wireframes and diorama models, word-synced captions.

**Palette** (in `common.py`, never invent new colours):

| Name | Hex | Use |
|---|---|---|
| `BG` | `#0b0e13` | background (also what `check_margins.py` compares against) |
| `INK` | `#ECEFF4` | main text |
| `DIM` | `#8a93a3` | secondary text, notes |
| `FAINT` | `#3a414d` | grid lines, inactive outlines |
| `BLUE` `#58C4DD`, `YELLOW` `#F4D35E`, `GREEN` `#83C167`, `RED` `#FC6255`, `ORANGE` `#FF9F43`, `TEAL` `#5CD0B3`, `PURPLE` `#B189F5`, `PINK` `#F28DB2` | | accents |
| `PCB` `#1d5a3c`, `CHIP` `#22262e`, `GOLD` `#d9b45a` | | hardware models |

**One colour per concept, kept across the whole series:** analog = green, digital = orange, I²C = blue,
SPI = purple, LoRa = red. Software episodes add network/IP = blue, SSH = green, HTTP/API = orange, JSON = yellow.
Node colours: FLD1 blue, SLD2 orange, FIR3 red, POL4 purple.

**Text:**
- `label(s, size, color)`: normal text (default font).
- `mono(s, size, color)`: code, terminal, numbers in boxes (Menlo, `/System/Library/Fonts/Menlo.ttc`).
- `serif(s, size)` / `m.MathTex(...)`: titles and maths (LaTeX look).
- Typical sizes: title 30–60, body 22–28, notes 17–20. Captions 21 px, colour `#c3c9d4`, max ~78 characters a line,
  two lines balanced, `to_edge(DOWN, buff=0.42)`.

**Recurring pieces:**
- Each episode opens with a 3D **cold open** (terrain/diorama or a 3D model, slow ambient camera rotation), then a
  title card from `section_title("THE SOFTWARE · PART A", "From radio waves to a web server", color=...)`.
- Ends with a **summary** (the whole journey as a row/snake of boxes) and an `end_card(title_sub, next_line, color)`.
- Every scene starts on black and ends on black (`self.clear_all(0.8); self.wait(0.3)`), so scenes cut together cleanly.

---

## 6. Narration

**Voice:** Kokoro `am_michael`, speed `0.95` (set once in `common.py`: `VOICE = kokoro("am_michael", 0.95)`).
Chosen to match a reference MP3 of a deep, calm, male documentary narrator. Clear pronunciation was the main goal.

**How sync works.** Write lines with `self.line(script, *animations)`. Put square brackets around the words each
animation belongs to. manimgx's `say()` starts each animation when its bracketed words start, and stretches it to
last as long as the words (or its own run time if longer). Brackets are not spoken.

```python
self.line(
    "A web server is just [a program that waits for requests, and answers them.] Ours is written with [Flask,] a small Python library.",
    m.FadeIn(idea, shift=0.15 * m.DOWN),   # plays during "a program that waits … answers them."
    m.FadeIn(code, shift=0.15 * m.UP),     # plays during "Flask,"
)
```

Rules:
- **Number of bracketed spans must equal the number of animations**, or manimgx raises
  `ValueError: N bracketed spans for M animations`. Use `m.AnimationGroup(...)` to play several things in one span,
  `m.Wait(0.1)` as a placeholder animation, and `[]` (empty brackets) to start something at an exact spot.
- Without any brackets, all animations play across the whole line.
- `self.line()` also draws the caption (pinned, so it works in 3D scenes) and adds a 0.25 s pause after.
- Narration is cached per exact text in `<episode>/voice/`; editing a line re-speaks only that line.

**Writing for TTS (and for beginners):**
- Short sentences, commas where you want a breath. Talk to the viewer ("Let's…", "Watch…").
- Spell out acronyms letter by letter where needed: "A P I", "S S H", "J S O N", "H T M L", "G R U", "I P".
  ("LoRa", "Flask", "Jetson" read fine.)
- Say numbers the way you want them heard: "five thousand", "one nine two dot one six eight dot one dot fifty",
  "four oh four". Digits on screen, words in the script when they matter.
- Don't read code character by character; describe it and show it.
- Hard names: add Kokoro phonemes in `tts_worker.py`'s `PRON` dict, e.g. `{"Kumaon": "kʊmˈWn"}` (inline
  `[word](/phonemes/)` markup). Test with a one-line script before rendering.
- **No real place names** in narration or on screen (no Uttarakhand, Kumaon, Himalayas, town names). Use general
  settings: "In the mountains…", "In a pine forest…", "In an industrial town…". Applies to screenshots too.
- Be honest: if the code doesn't do something (e.g. the GRU runs on the CPU, the SOS button is a drill only),
  the narration says so.

---

## 7. Scene code patterns

**2D scene template:**

```python
"""Software B · Scene 2 — what a web server is: Flask routes, pages vs API, GET vs POST."""   # docstring → SCRIPT_*.md heading
import sys, pathlib
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1]))
from soft_common import *          # or: from common import *  /  from nodes_common import *


class Flask(Narrated, m.Scene):    # first class in the file = the one render_part.sh renders
    def construct(self):
        self.setup_look()
        title = label("a web server = a program that waits for requests", 28, INK).move_to([0, 2.7, 0])
        self.line("A web server is just [a program that waits for requests.]", m.FadeIn(title))
        self.clear_all(0.7)        # beat change: wipe and start the next idea
        ...
        self.wait(0.4)
        self.clear_all(0.8)
        self.wait(0.3)             # end on black
```

**3D scene template:**

```python
class ColdOpen(Narrated, m.ThreeDScene):
    def construct(self):
        self.setup_look()
        self.set_camera_orientation(phi=62 * m.DEGREES, theta=-112 * m.DEGREES, zoom=0.72)
        self.camera.frame_center = np.array([0, 0.6, 0.6])      # optional re-centre
        self.add(model)
        self.begin_ambient_camera_rotation(rate=-0.01)          # slow drift
        title = serif("Disaster Sentinel", 54).to_edge(m.UP, buff=0.5)
        self.pin(title)                                         # 2D overlay that ignores the camera
        ...
        self.stop_ambient_camera_rotation()
```

3D helpers and tricks:
- `box3d(dims, color, center, metallic, roughness)` → `m.Prism`; `sphere()`, `cyl()` in `nodes_common.py`; combine in `m.Group`.
- Terrain: build a height grid, `grid_mesh(points, colormap(heights, [...stops]))`; add dark "skirts" for a diorama look.
  Animate water with a `ValueTracker` + updater that rewrites mesh points and alpha.
- Labels in 3D: `self.pin(mob)` for fixed overlays; `billboard(scene, mob, anchor)` for a label that stays at a 3D
  point but always faces the camera (`tag2()` makes a two-line billboard tag).
- Rotating a part with a readout: `m.Rotate(body, angle, axis=K, about_point=ORIGIN)` played alongside
  `tracker.animate.set_value(...)`. (A `become`-based updater rotation did not render.)
- Typical camera: phi 56–70°, theta −80 to −150°, zoom 0.6–1.1. Node scenes use `node_scene_setup(scene, zoom)`.

**Useful animations** (most used first): `FadeIn` (with `shift=0.1–0.15 * direction`), `AnimationGroup`,
`Create`, `Write`, `LaggedStart(..., lag_ratio=0.15–0.3)`, `Indicate(color=YELLOW, scale_factor=1.06–1.25)`,
`GrowArrow`, `GrowFromCenter`, `Transform`, `ShowPassingFlash(path.copy().set_stroke(width=7, color=YELLOW), time_width=0.6)`,
`Flash`, `Circumscribe`, `MoveAlongPath`, `ValueTracker` + `DecimalNumber` for live readouts.

**Layout rules that kept things clean:**
- Work in the default frame (about ±7.1 × ±4.0 units). Keep content inside x ±6.3, y from −2.9 (captions below) to +3.3.
- Place by coordinates (`move_to([x, y, 0])`, `aligned_edge=LEFT`) rather than chains of `next_to` when a slide is busy.
- Tables: build rows as `VGroup`s and place columns at fixed x positions (see `software_b/s02_flask.py`).
- Long lines: split into two `label`s instead of shrinking the font.
- Show the structure up front (e.g. all 7 step boxes), then light each one up as it is explained.

**Data accuracy:** every number on screen must come from the repo's real firmware, Jetson code, config or trained
models (e.g. Part 4 used the real random forest; Part 5 ran the real GRU and saved values to `part5/gru_data.json`).
Use one running example through an episode (Part 1: echo 25,000 µs → 473.2 cm; Part 5: river level 5.38 m → scaled 0.27).

---

## 8. Episode structure that worked

1. **Cold open (3D):** a vivid real-world moment (river rising at night / a spark in pine needles / a slope after rain),
   the hook question, then the title card.
2. **Map:** where this piece sits in the whole system (node map, or the software architecture diagram with the
   relevant parts bright and the rest at opacity 0.22).
3. **Concept scenes (4–6):** one idea per scene, from first principles, each with real numbers from the code.
   Build intuition first (picture, analogy), then the formula, then the real value.
4. **Decide / put together:** how the pieces combine (the vote, the packet, the pipeline).
5. **Summary + end card:** the whole journey in one picture, and a pointer to the next episode.

Length: 8–15 minutes, 7–9 scenes, each scene 60–120 s. Split a big topic into parts (software was 2 × ~12 min).

---

## 9. Workflow for a new episode (step by step)

1. **Ask questions first** when scope is open (what to cover, length, which options, screenshots or not).
2. **Read the real code** for the topic and write down every number you will use.
3. **Plan scenes**: docstring line per scene = the outline.
4. **Write scenes** `<episode>/s01_*.py …`, reusing helpers from `common.py` / `nodes_common.py` / `soft_common.py`.
5. **Draft at 480p** and look at frames (not just "it rendered"):
   ```bash
   ./draft_part.sh <episode>
   .venv/bin/manimgx render <episode>/s03_x.py ClassName -r 854x480 --fps 30 -o drafts/s03.mp4   # one scene
   tools/ffmpeg -v error -y -i drafts/<episode>/s03.mp4 -vf "fps=1/4,scale=480:-1,tile=4x4" -frames:v 1 sheet.jpg   # contact sheet
   ```
   Check: overlaps, text off-frame, labels on top of shapes, animation hitting the right words, 3D readable.
6. **Fix and re-draft** until clean.
7. **Render final 1080p60 + margin check + assemble:**
   ```bash
   ./render_part.sh <episode> > renders_<episode>.log 2>&1      # → out/<episode>.mp4 + out/<episode>.srt
   .venv/bin/python check_margins.py renders/<episode>/s0?.mp4 --margin 0.04   # must say OK for every scene
   ```
   Re-render a single scene, then re-assemble:
   ```bash
   .venv/bin/manimgx render <episode>/s06_x.py ClassName -r 1920x1080 --fps 60 -o renders/<episode>/s06.mp4
   .venv/bin/python assemble.py <episode>
   ```
8. **Loudness:** target about −15 to −16 LUFS integrated.
   ```bash
   tools/ffmpeg -hide_banner -i out/<episode>.mp4 -af ebur128 -f null - 2>&1 | grep "I:" | tail -1
   ```
9. **Speech QA with Whisper** (section 11) and fix any line Whisper mishears (re-word it, it re-speaks automatically).
10. **Full contact sheet** of the finished video to eyeball every scene:
    ```bash
    tools/ffmpeg -v error -y -i out/<episode>.mp4 -vf "fps=1/25,scale=480:-1,tile=4x6" -frames:v 1 sheet.jpg
    ```
11. **Script file:** `.venv/bin/python make_script.py <episode>` → `SCRIPT_<EPISODE>.md`.
12. **Phone copy** (under 30 MB so it can be sent to a phone; 720p30 two-pass):
    ```bash
    n=<episode>
    d=$(tools/ffmpeg -i out/$n.mp4 2>&1 | grep Duration | awk '{print $2}' | tr -d , | awk -F: '{print $1*3600+$2*60+$3}')
    vb=$(python3 -c "print(int(27.5*8*1024/$d - 64))")
    tools/ffmpeg -v error -y -i out/$n.mp4 -vf scale=1280:720 -r 30 -c:v libx264 -preset slow -b:v ${vb}k -pass 1 -passlogfile /tmp/p_$n -an -f mp4 /dev/null
    tools/ffmpeg -v error -y -i out/$n.mp4 -vf scale=1280:720 -r 30 -c:v libx264 -preset slow -b:v ${vb}k -pass 2 -passlogfile /tmp/p_$n -c:a aac -b:a 64k -movflags +faststart out/${n}_phone.mp4
    ```
13. **Update** `media/math_explainer/README.md` (series table) and publish (section 13).

---

## 10. What `assemble.py` does

1. Concatenates `renders/<episode>/s*.mp4` once with a re-encode (`-r 60 -fps_mode cfr`, x264 `-preset slow -crf 16`), so
   every scene boundary is clean.
2. Merges each scene's `.srt` (written by manimgx) with the right time offsets → `out/<episode>.srt`.
3. Synthesises a soft ambient pad (Am–F–C–G, 12 s per chord, detuned sines, slow "breathing", low-pass, small stereo room).
   No third-party music.
4. Mixes: voice +8 dB, pad −12 dB with **sidechain ducking** under the voice (threshold 0.05, ratio 4, attack 40 ms,
   release 600 ms), limiter at 0.89, AAC 192k, `+faststart`. Result ≈ −15.4 LUFS.

---

## 11. Speech QA script (Whisper)

Transcribes every cached line in `<episode>/voice/` and lists the worst matches. Lines that score badly are usually
numbers said ambiguously or acronyms; re-word them.

```python
# qa.py  — usage: whisper_env/bin/python -I qa.py media/math_explainer/<episode>/voice
import sys, glob, json, re, numpy as np, soundfile as sf
from scipy.signal import resample_poly
from faster_whisper import WhisperModel
m = WhisperModel("small.en", device="cpu", compute_type="int8")
num = {"zero":"0","one":"1","two":"2","three":"3","four":"4","five":"5","six":"6","seven":"7","eight":"8","nine":"9","ten":"10","twelve":"12"}
def norm(s):
    s = s.lower().replace("-", " ")
    s = re.sub(r"(\d),(\d)", r"\1\2", s)
    w = re.sub(r"[^a-z0-9. ]", " ", s).replace(". ", " ").split()
    return [num.get(x.strip("."), x.strip(".")) for x in w]
def wer(a, b):
    d = np.arange(len(b) + 1)
    for i, x in enumerate(a, 1):
        p = d.copy(); d[0] = i
        for j, y in enumerate(b, 1): d[j] = min(p[j] + 1, d[j-1] + 1, p[j-1] + (x != y))
    return d[-1] / max(1, len(a))
rows = []
for jf in sorted(glob.glob(sys.argv[1] + "/*.json")):
    meta = json.load(open(jf)); a, sr = sf.read(jf[:-5] + ".wav")
    a = resample_poly(a, 2, 3).astype(np.float32) if sr == 24000 else a.astype(np.float32)
    hyp = " ".join(s.text for s in m.transcribe(a, beam_size=5)[0])
    rows.append((wer(norm(meta["text"]), norm(hyp)), meta["text"], hyp))
rows.sort(reverse=True)
print("lines:", len(rows), " mean WER:", round(float(np.mean([r[0] for r in rows])), 3))
for w, t, h in rows[:10]:
    print(f"\n[{w:.2f}] SCRIPT: {t}\n       HEARD : {h.strip()}")
```

A mean WER around 0.02–0.05 was normal; the remaining "errors" were digits vs words.

---

## 12. Real screenshots (software episodes)

The dashboard screenshots in `software/shots/` were captured from the real app, not mocked:

1. Run the dashboard locally: `.venv/bin/python web/server.py --port 5077` (repo root `.venv`;
   `.claude/launch.json` has a `sentinel-web` entry for this).
2. Put it in a state worth showing with the drill API: `curl -X POST http://localhost:5077/api/simulate/forest_fire`
   (also `flash_flood`, `landslide_collapse`, `toxic_smog`, `all_clear`).
3. Drive headless Chrome over the DevTools protocol (Python `websockets`): window 1600×1000, device scale 1.5,
   navigate to each page, wait for charts, `Page.captureScreenshot`.
4. Before each capture, run a small JavaScript "scrub" that replaces place names in the page text with generic labels
   (e.g. "River bank", "Hill slope", "Pine forest") and a "check" script that reports any place name still visible.
   Pages whose map tiles print town names (the 2D map) were left out.
5. In scenes, show them with `shot("overview_forest_fire", width=8.4)` from `soft_common.py` (ImageMobject + frame).

---

## 13. Publishing

- Code, scenes, scripts and screenshots are committed; `out/`, `renders/`, voice caches and venvs are ignored.
- Rendered videos + `.srt` go on a **GitHub release** (2 GB per file limit, keeps the repo small). The release
  `tutorial-videos-v1` was created through the GitHub REST API (`POST /repos/{owner}/{repo}/releases`, then upload each
  file to `https://uploads.github.com/repos/{owner}/{repo}/releases/{id}/assets?name=<file>` with
  `Content-Type: video/mp4` or `application/x-subrip`). With the `gh` CLI it is simply
  `gh release upload tutorial-videos-v1 out/<episode>.mp4 out/<episode>.srt`.
- Download links have the form
  `https://github.com/OmPravesh/disaster-sentinel-sih2026/releases/download/tutorial-videos-v1/<file>`.
  Add a row to the "Tutorial Videos" table in the root `README.md` and to the series table in
  `media/math_explainer/README.md`, then check every link resolves (or that each asset's size on the release matches the local file).
- Work happens on a branch, then a pull request into `main` (that's how PR #7 went in).
- Commit messages end with the `Co-Authored-By` line the tool asks for.

---

## 14. Problems we hit, and the fix (read before writing scenes)

| Problem | Fix |
|---|---|
| `ValueError: N bracketed spans for M animations` | Count spans vs animations; group with `AnimationGroup`, pad with `m.Wait(0.1)`, or add/remove brackets. |
| Text near or past the frame edge | Run `check_margins.py --margin 0.04` on every scene; move/split text. Captions sit at `buff=0.42` by design. |
| `Indicate`/`Circumscribe` on mobjects not yet on screen breaks the layout | Only indicate things already added; `say()` adds new mobjects at line start. |
| Indicating a **filled** rectangle hides its contents (it is re-added on top) | Indicate the label inside, or the whole group, not the filled rect. |
| Overlay text in a 3D scene drawn in perspective | `self.pin(mob)` it (fixed in frame), or use `billboard()` for labels attached to 3D points. |
| 3D rotation via a `become` updater didn't render | Use `m.Rotate(body, angle, axis=..., about_point=...)` alongside the `ValueTracker` animation. |
| Pale colours / unreadable 3D (landslide slope, lean invisible) | Darker palette, steeper geometry, better camera angle (theta −148°), bigger model, `Transform` instead of conflicting rotate+shift. |
| Overlapping labels, crossed arrows in summary rows | Snake layout for many boxes; stagger labels with a `lift` dict; fixed coordinates. |
| Comb fingers not interleaving, field lines drawn as tiny circles, labels inside narrow bands | Redraw with explicit geometry; put band labels outside with leader lines. |
| `Text.set_width` AttributeError | Don't call it; choose a font size or `scale_to_fit_width`. |
| `NameError: mod` inside an rf-string with LaTeX | Escape braces in f-strings: `rf"... \mathrm{{mod}} ..."`. |
| Empty string line collapsed in a terminal box | Use a comment line (`# …`) instead of `""`. |
| Placeholder code like `x if False else y` left in scenes | Never write placeholders; write the final expression. |
| Whisper mishears a line ("of PI4GET") | Re-word the narration (spell acronyms, say numbers clearly). |
| Files over ~30 MB won't send to a phone | Make the 720p two-pass `_phone.mp4` copy. |
| Scratch/temp folders get wiped between days | Keep anything you need again (like `qa.py`) in this playbook or the repo; recreate temp envs. |
| `git push` failed with HTTP 408 | Retry with `git -c http.postBuffer=524288000 push …`. |
| Kokoro mispronounces a name | Add it to `PRON` in `tts_worker.py` with Kokoro phonemes and test a single line first. |
| A non-English voiceover (Bhojpuri) was tried and dropped | Kokoro has no Bhojpuri; Kokoro Hindi voices (`hm_omega`, `hm_psi`, `hf_alpha`, `lang_code="h"`) and SYSPIN's Bhojpuri VITS (Coqui TTS) both work but word timings, captions and translation review would all need extra work. |

---

## 15. Preferences and decisions to keep

- Beginner-friendly, intuitive, "explain from the basics", but deep and accurate to the real project code.
- 3D + maths visualisation; 16:9 1080p; same voice (`am_michael`) and same look in every episode.
- Narration synced to animation word by word; clear pronunciation.
- **All text inside the frame** (margin check must pass).
- **No real place names** anywhere in videos or screenshots. Exception: the real-data series (`data1`–`data4`), which is about real records from real places.
- Follow "the same flow as Part 1" for new episodes (cold open → map → concepts → decide → summary).
- For big topics, ask questions first, then split into parts (~12–15 min each).
- Use real screenshots of the dashboard when showing software.
- Be honest about limitations in the code rather than glossing over them.
- Deliver: 1080p `out/<episode>.mp4`, `.srt`, `SCRIPT_<EPISODE>.md`, and a `_phone.mp4` copy; publish on the release and
  link from the READMEs when asked.

---

## 16. Checklist before calling an episode done

- [ ] Every number on screen traced to repo code/config/model
- [ ] Drafts reviewed as contact sheets; no overlaps, no unreadable 3D
- [ ] `check_margins.py --margin 0.04` OK for every scene
- [ ] Span count = animation count everywhere (render didn't error)
- [ ] Whisper QA run; bad lines re-worded
- [ ] Loudness ≈ −15 to −16 LUFS
- [ ] No place names (narration, on-screen text, screenshots)
- [ ] `SCRIPT_<EPISODE>.md` regenerated; README tables updated
- [ ] Phone copy made (if needed); videos uploaded to the release; links checked
