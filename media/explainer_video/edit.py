"""Final edit in Blender's sequencer, styled after the reference short:
retro pixel-font readout at the top (clock + status line, like "AGE 21 / DAY 7,848"), small
typewriter captions in the lower middle that type out phrase by phrase exactly as they are spoken,
a ◀◀ rewind, light film grain, and a question card at the end.

    Blender -b --python edit.py -- [--frames DIR] [--pct 100] [--out FILE] [--stills f1,f2,..] [--start N --end N] [--handles DIR]
"""
import bpy, os, sys, json
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from shots import *

HERE = os.path.dirname(os.path.abspath(__file__))
BUILD = os.path.join(HERE, "build")
args = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []


def arg(name, default):
    return args[args.index(name) + 1] if name in args else default


FRAMES = arg("--frames", os.path.join(BUILD, "frames"))
PCT = int(arg("--pct", "100"))
OUT = arg("--out", os.path.join(HERE, "disaster_sentinel_explainer.mp4"))
STILLS = [int(x) for x in arg("--stills", "").split(",") if x]

F_PIXEL = os.path.join(HERE, "assets/fonts/PressStart2P-Regular.ttf")
F_TYPE = os.path.join(HERE, "assets/fonts/VT323-Regular.ttf")
F_UNI = "/Library/Fonts/Arial Unicode.ttf"
WHITE, YELLOW, CREAM = (1, 1, 1, 1), (1.0, 0.84, 0.10, 1), (0.98, 0.94, 0.85, 1)
RED, GREEN, DARK = (0.80, 0.12, 0.10, 0.9), (0.10, 0.55, 0.28, 0.9), (0.04, 0.05, 0.08, 0.75)

bpy.ops.wm.read_factory_settings(use_empty=True)
scn = bpy.context.scene
scn.name = "Edit"
scn.render.resolution_x, scn.render.resolution_y = RES_W, RES_H
scn.render.resolution_percentage = PCT
scn.render.fps = FPS
scn.frame_start, scn.frame_end = 1, FRAME_END
scn.view_settings.view_transform = "Standard"
ed = scn.sequence_editor_create()
STRIPS = ed.strips
fonts = {}


def font(p):
    if p not in fonts:
        fonts[p] = bpy.data.fonts.load(p)
    return fonts[p]


def effect(name, typ, channel, f0, f1, **kw):
    return STRIPS.new_effect(name=name, type=typ, channel=channel, frame_start=int(f0), length=int(f1 - f0 + 1), **kw)


# ------------------------------------------------------------------------------------------------
# picture: 3D frames, rewind built from earlier shots, end-card veil, film grain
# ------------------------------------------------------------------------------------------------
def image_strip(name, frames, channel, at, folder=FRAMES, fmt="f_{:04d}.png"):
    """One single-image strip per frame. Blender 5.2's elements.append() leaves junk in the new
    elements' orig_width/height, which crashes the movie render, so multi-image strips are avoided."""
    out = []
    for i, f in enumerate(frames):
        s = STRIPS.new_image(name=f"{name}{i}", filepath=os.path.join(folder, fmt.format(f)), channel=channel,
                             frame_start=at + i)
        s.frame_final_duration = 1
        out.append(s)
    return out


ra, rb = RANGES["rewind"]
image_strip("pre", list(range(1, ra)), 1, 1)
image_strip("post", list(range(rb + 1, FRAME_END + 1)), 1, rb + 1)
src = list(range(end(REWIND_SRC[1]), start(REWIND_SRC[0]) - 1, -1))
n8 = rb - ra + 1
for i, rew in enumerate(image_strip("rewind", [src[int(i * (len(src) - 1) / (n8 - 1))] for i in range(n8)], 1, ra)):
    cb = rew.modifiers.new("tint", "COLOR_BALANCE")
    cb.color_balance.gain = (0.8, 0.9, 1.2)
    cb.color_balance.lift = (1.0, 1.02, 1.08)
    blur = effect(f"rewind_blur{i}", "GAUSSIAN_BLUR", 2, ra + i, ra + i, input1=rew)
    blur.size_x = blur.size_y = 5

# crossfades: render_handles.py rendered the outgoing camera for a few frames past each cut;
# laid over the new shot with falling opacity they turn every hard cut into a short dissolve
HANDLES = arg("--handles", os.path.join(BUILD, "handles"))
if os.path.isdir(HANDLES):
    hf = sorted(int(n[2:6]) for n in os.listdir(HANDLES) if n.startswith("h_") and n.endswith(".png"))
    runs = []
    for f in hf:
        if runs and f == runs[-1][-1] + 1:
            runs[-1].append(f)
        else:
            runs.append([f])
    for run in runs:
        for i, f in enumerate(run):
            (h,) = image_strip("hx", [f], 2, f, HANDLES, "h_{:04d}.png")
            h.blend_type = "ALPHA_OVER"
            h.blend_alpha = 1.0 - (i + 1) / (len(run) + 1)

veil = effect("veil", "COLOR", 3, start("end"), end("end"))
veil.color = (0.02, 0.02, 0.04)
veil.blend_type = "ALPHA_OVER"
veil.blend_alpha = 0.0
veil.keyframe_insert("blend_alpha", frame=start("end"))
veil.blend_alpha = 0.72
veil.keyframe_insert("blend_alpha", frame=start("end", 0.8))

# film grain: a few noise frames cycled, overlaid softly
gdir = os.path.join(BUILD, "grain")
os.makedirs(gdir, exist_ok=True)
rng = np.random.default_rng(3)
for i in range(1, 7):
    p = os.path.join(gdir, f"g_{i:04d}.png")
    if not os.path.exists(p):
        g = rng.normal(0.5, 0.18, (480, 270)).clip(0, 1).astype(np.float32)
        img = bpy.data.images.new(f"g{i}", 270, 480)
        img.pixels = np.dstack([g, g, g, np.ones_like(g)]).ravel()
        img.filepath_raw = p
        img.file_format = "PNG"
        img.save()
for grain in image_strip("grain", [1 + (f % 6) for f in range(FRAME_END)], 4, 1, gdir, "g_{:04d}.png"):
    grain.blend_type = "OVERLAY"
    grain.blend_alpha = 0.10
    grain.transform.scale_x = RES_W / 270
    grain.transform.scale_y = RES_H / 480


# ------------------------------------------------------------------------------------------------
# text helpers
# ------------------------------------------------------------------------------------------------
def text(body, f0, f1, x, y, size, color=WHITE, fnt=F_TYPE, channel=10, box=None, shadow=True, outline=0.0,
         pop=False, wrap=0.86):
    if f1 < f0 or not body:
        return None
    s = effect(body[:20], "TEXT", channel, f0, f1)
    s.text = body
    s.font = font(fnt)
    s.font_size = size
    s.color = color
    s.location = (x, y)
    s.alignment_x = "CENTER"
    s.anchor_x = "CENTER"
    s.anchor_y = "CENTER"
    s.wrap_width = wrap
    if shadow:
        s.use_shadow = True
        s.shadow_color = (0, 0, 0, 0.85)
        if hasattr(s, "shadow_offset"):
            s.shadow_offset = 0.06
    if outline:
        s.use_outline = True
        s.outline_color = (0, 0, 0, 1)
        s.outline_width = outline
    if box:
        s.use_box = True
        s.box_color = box
        s.box_margin = 0.014
        if hasattr(s, "box_roundness"):
            s.box_roundness = 0.25
    s.blend_type = "ALPHA_OVER"
    if pop:
        for df, k in ((0, 0.5), (4, 1.12), (8, 1.0)):
            s.font_size = size * k
            s.keyframe_insert("font_size", frame=int(f0) + df)
    return s


def typewriter(body, f0, f1, x, y, size, color=CREAM, channel=20, cps=40):
    """Reveal the text a few characters at a time (like the reference captions), then hold."""
    n = len(body)
    reveal = max(4, min(int(n / cps * FPS), (f1 - f0) // 2))
    steps = max(1, min(n, reveal // 2))
    for k in range(steps):
        a = f0 + int(k * reveal / steps)
        b = f0 + int((k + 1) * reveal / steps) - 1 if k < steps - 1 else f1
        cut_at = int(n * (k + 1) / steps)
        shown = body[:cut_at]
        if cut_at < n:  # keep line-wrapping stable: pad with invisible spaces
            shown = shown + " " * 0
        text(shown, a, b, x, y, size, color, F_TYPE, channel)


# ------------------------------------------------------------------------------------------------
# HUD: clock line (pixel font) + status line (typewriter font), like "AGE 21 / DAY 7,848"
# ------------------------------------------------------------------------------------------------
HUD = {
    "hook": ("UTTARAKHAND", "INDIA · MONSOON 2026"),
    "village": ("2:00 AM", "VILLAGE ASLEEP"),
    "fire": ("2:14 AM", "WILDFIRE · NO ALERT"),
    "smoke": ("2:21 AM", "AIR QUALITY: HAZARDOUS"),
    "burst": ("2:30 AM", "CLOUDBURST · 120 MM/HR"),
    "flood": ("2:41 AM", "FLASH FLOOD · WARNING 0 MIN"),
    "slide": ("2:44 AM", "LANDSLIDE · WARNING 0 MIN"),
    "silent": ("2:47 AM", "ALERTS RECEIVED: 0"),
    "rewind": ("<< 2:14 AM", "SAME NIGHT. AGAIN."),
    "nodes": ("2:14 AM", "DISASTER SENTINEL ONLINE"),
    "fir3": ("2:14 AM", "FIR3 · FLAME + SMOKE DETECTED"),
    "pol4": ("2:21 AM", "POL4 · PM2.5 312 · STAY INDOORS"),
    "fld1": ("2:30 AM", "FLD1 · RIVER +1.2 M IN 10 MIN"),
    "sld2": ("2:33 AM", "SLD2 · TILT 0.4 TO 6.8 DEG"),
    "lora": ("2:34 AM", "LORA 433 MHZ · NO INTERNET"),
    "ai": ("2:35 AM", "GRU FORECAST · T+15 T+30 T+60"),
    "alert": ("2:36 AM", "WARNING TIME: 60 MIN"),
    "evac": ("2:50 AM", None),
    "safe": ("3:36 AM", "PEOPLE SAFE: 1,240"),
    "outro": ("DISASTER", "SENTINEL"),
}
for name, (l1, l2) in HUD.items():
    a, b = RANGES[name]
    big = name not in ("outro",)
    fnt1 = F_UNI if "◀" in l1 else F_PIXEL
    text(l1, a, b, 0.5, 0.945, 46 if big else 52, YELLOW if name in ("outro", "rewind") else WHITE, fnt1, 30, outline=0.0)
    if l2:
        text(l2, a, b, 0.5, 0.912, 50, CREAM if name not in ("outro",) else YELLOW, F_TYPE if name != "outro" else F_PIXEL, 31)
# people-safe counter during the evacuation
a, b = RANGES["evac"]
for f in range(a, b + 1, 3):
    u = (f - a) / max(1, b - a)
    v = int(1240 * (1 - (1 - u) ** 2.0))
    text(f"PEOPLE SAFE: {v:,}", f, min(b, f + 2), 0.5, 0.912, 50, CREAM, F_TYPE, 31)

# ------------------------------------------------------------------------------------------------
# titles
# ------------------------------------------------------------------------------------------------
text("WHAT IF THE", start("hook", 0.3), end("hook") - 4, 0.5, 0.66, 52, WHITE, F_PIXEL, 40, pop=True)
text("MOUNTAINS", start("hook", 0.6), end("hook") - 4, 0.5, 0.62, 64, YELLOW, F_PIXEL, 41, pop=True)
text("COULD WARN YOU?", start("hook", 0.9), end("hook") - 4, 0.5, 0.58, 44, WHITE, F_PIXEL, 42, pop=True)
for k in range(4):
    f = ra + k * 30
    text("<< REWIND", f, f + 19, 0.5, 0.5, 64, WHITE, F_PIXEL, 40, outline=0.08)
text("DISASTER SENTINEL", phrase("nodes", 3), end("nodes"), 0.5, 0.68, 44, YELLOW, F_PIXEL, 40, pop=True)
text("FLOOD RISK T+60: 87%", EV["forecast"], end("ai"), 0.5, 0.74, 40, WHITE, F_PIXEL, 40, box=RED, pop=True)
# end card, the reference's question card with our own question
e0, e1 = RANGES["end"]
text("Would you want this", start("end", 0.4), e1, 0.5, 0.60, 92, CREAM, F_TYPE, 40)
text("in your city?", start("end", 0.4), e1, 0.5, 0.565, 92, YELLOW, F_TYPE, 41)
text("[ YES ]", start("end", 1.2), e1, 0.37, 0.50, 60, WHITE, F_TYPE, 42, box=DARK)
text("[ NO ]", start("end", 1.2), e1, 0.63, 0.50, 60, WHITE, F_TYPE, 43, box=DARK)
text("DISASTER SENTINEL", start("end", 1.8), e1, 0.5, 0.42, 34, YELLOW, F_PIXEL, 44)

# ------------------------------------------------------------------------------------------------
# captions: one per spoken phrase, typed out as it is spoken, lower middle
# ------------------------------------------------------------------------------------------------
timing = json.load(open(os.path.join(BUILD, "audio", "vo_timing.json")))
for name, t in timing.items():
    if name in ("hook", "end", "outro"):
        continue  # title cards carry those lines
    phs = t["phrases"]
    for k, ph in enumerate(phs):
        f0 = vo_start(name) + round(ph["t"] * FPS)
        f1 = (vo_start(name) + round(phs[k + 1]["t"] * FPS) - 1) if k + 1 < len(phs) else min(end(name), f0 + round(ph["d"] * FPS) + 12)
        typewriter(ph["text"], f0, f1, 0.5, 0.30, 64, CREAM, 20, cps=30)

# ------------------------------------------------------------------------------------------------
# audio + output
# ------------------------------------------------------------------------------------------------
for i, nm in enumerate(("vo", "sfx")):
    STRIPS.new_sound(name=nm, filepath=os.path.join(BUILD, "audio", nm + ".wav"), channel=60 + i, frame_start=1)

scn.render.use_sequencer = True
if STILLS:
    scn.render.image_settings.file_format = "PNG"
    out = os.path.join(BUILD, "edit_stills")
    os.makedirs(out, exist_ok=True)
    for f in STILLS:
        scn.frame_set(f)
        scn.render.filepath = os.path.join(out, f"e_{f:04d}.png")
        bpy.ops.render.render(write_still=True)
        print("STILL", scn.render.filepath)
else:
    im = scn.render.image_settings
    if hasattr(im, "media_type"):
        im.media_type = "VIDEO"
    im.file_format = "FFMPEG"
    ff = scn.render.ffmpeg
    ff.format = "MPEG4"
    ff.codec = "H264"
    ff.constant_rate_factor = "HIGH"
    ff.ffmpeg_preset = "GOOD"
    ff.audio_codec = "AAC"
    ff.audio_bitrate = 192
    ff.audio_mixrate = 48000
    ff.audio_channels = "STEREO"
    scn.render.filepath = OUT
    scn.frame_start = int(arg("--start", 1))  # --start/--end: render a short test stretch
    scn.frame_end = int(arg("--end", FRAME_END))
    bpy.ops.wm.save_as_mainfile(filepath=os.path.join(BUILD, "edit.blend"), copy=True, relative_remap=False)
    bpy.ops.render.render(animation=True)
    print("MOVIE", OUT)
