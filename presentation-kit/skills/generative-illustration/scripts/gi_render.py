"""gi_render.py — Quick-native render harness for generative illustration (no Node/Playwright/API key).
Every visible value is a pure function of t. Sprites are separate RGBA images animated as whole units.
Usage (run_python_with_write):
    exec(open(f"{SKILL_DIR}/scripts/gi_render.py").read())
    spr = load_sprite("artifacts/poppy.png", strip_white=True)      # AI or hand-made asset, cut out
    def scene(t, canvas):                                           # draw with helpers below
        place(canvas, spr, x=640, y=660, anchor="bottom", scale=ease(t/2), rot=2*math.sin(t))
        text(canvas, "small things, compounding", 80, 80, alpha=ease((t-3)/1))
    render_video(scene, "artifacts/piece.mp4", seconds=8, size=(1280,720), bg=(246,241,232), grain=True)
    still(scene, 5.0, "artifacts/piece_t5.png")
"""
import math, os
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter

def ease(x): x = max(0.0, min(1.0, x)); return 1 - (1 - x) ** 3
def ease_in_out(x): x = max(0.0, min(1.0, x)); return x * x * (3 - 2 * x)

def load_sprite(path, strip_white=False, thresh=245, max_side=None):
    im = Image.open(path).convert("RGBA")
    if strip_white:
        a = np.array(im); m = (a[..., 0] > thresh) & (a[..., 1] > thresh) & (a[..., 2] > thresh); a[m, 3] = 0
        im = Image.fromarray(a)
        bb = im.getbbox(); im = im.crop(bb) if bb else im
    if max_side and max(im.size) > max_side:
        s = max_side / max(im.size); im = im.resize((int(im.width * s), int(im.height * s)), Image.LANCZOS)
    return im

def place(canvas, spr, x, y, anchor="center", scale=1.0, rot=0.0, alpha=1.0, sx=None, sy=None):
    if alpha <= 0 or scale <= 0: return
    w = max(1, int(spr.width * (sx if sx is not None else scale))); h = max(1, int(spr.height * (sy if sy is not None else scale)))
    s = spr.resize((w, h), Image.BICUBIC)
    if rot: s = s.rotate(rot, resample=Image.BICUBIC, expand=True)
    if alpha < 1: s.putalpha(s.getchannel("A").point(lambda v: int(v * alpha)))
    ox, oy = {"center": (s.width // 2, s.height // 2), "bottom": (s.width // 2, s.height), "top": (s.width // 2, 0),
              "left": (0, s.height // 2), "topleft": (0, 0)}[anchor]
    canvas.alpha_composite(s, (int(x - ox), int(y - oy)))

_FONTS = {}
def text(canvas, s, x, y, size=44, color=(40, 30, 30), alpha=1.0, font="DejaVuSans.ttf"):
    if alpha <= 0: return
    key = (font, size)
    if key not in _FONTS:
        try: _FONTS[key] = ImageFont.truetype(font, size)
        except Exception: _FONTS[key] = ImageFont.load_default()
    ImageDraw.Draw(canvas).text((x, y), s, fill=tuple(color) + (int(255 * alpha),), font=_FONTS[key])

def seeded(i): return np.random.default_rng(i)

def _frame(scene, t, size, bg, grain, fps, _g={}):
    W, H = size; c = Image.new("RGBA", (W, H), tuple(bg) + (255,)); scene(t, c)
    arr = np.array(c.convert("RGB")).astype(np.int16)
    if grain:
        if size not in _g: r = np.random.default_rng(7); _g[size] = [(r.random((H, W)) * 24).astype(np.int16) for _ in range(4)]
        arr = arr + (_g[size][int(t * fps) % 4][..., None] // 3 - 4)
    return np.clip(arr, 0, 255).astype(np.uint8)

def still(scene, t, out, size=(1280, 720), bg=(246, 241, 232), grain=True, fps=30):
    Image.fromarray(_frame(scene, t, size, bg, grain, fps)).save(out); return out

def render_video(scene, out, seconds=8, size=(1280, 720), fps=30, bg=(246, 241, 232), grain=True, gif=False):
    import imageio.v3 as iio
    W, H = size; assert W % 2 == 0 and H % 2 == 0, "even dimensions"
    # stream frames (low memory). libx264 fails in the Quick sandbox; mpeg4 works. Re-encode on the Mac with ffmpeg -c:v libx264 if needed.
    n = int(seconds * fps); gif_frames = []
    with iio.imopen(out, "w", plugin="pyav") as f:
        f.init_video_stream("mpeg4", fps=fps)
        for k in range(n):
            fr = _frame(scene, k / fps, size, bg, grain, fps); f.write_frame(fr)
            if gif and k % 2 == 0: gif_frames.append(np.array(Image.fromarray(fr).resize((W // 2, H // 2))))
    if gif: iio.imwrite(out.rsplit(".", 1)[0] + ".gif", np.stack(gif_frames), duration=1000 / (fps / 2), loop=0)
    return out
