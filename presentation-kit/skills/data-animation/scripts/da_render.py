"""da_render.py — Quick-native data animation (chart race, line/staircase reveal, count-up, infographic cascade).
Every displayed value is a pure function of frame; values are eased, numbers rounded + formatted; frames streamed to MP4 (mpeg4) + optional GIF.
    exec(open(f"{SKILL_DIR}/scripts/da_render.py").read())
"""
import math, numpy as np
from PIL import Image, ImageDraw, ImageFont
def clamp(x, a=0.0, b=1.0): return max(a, min(b, x))
def ease_out(x): x = clamp(x); return 1 - (1 - x) ** 3
def ease_io(x): x = clamp(x); return x * x * (3 - 2 * x)
def lerp(a, b, t): return a + (b - a) * t
def interp(f, f0, f1, v0, v1, ease=ease_out): return lerp(v0, v1, ease((f - f0) / max(1e-9, f1 - f0)))
def fmt(n, dec=0, unit=""):
    s = f"{n:,.{dec}f}" if dec else f"{round(n):,}"
    return s + unit
_F = {}
def font(size, bold=False):
    k = (size, bold)
    if k not in _F:
        for name in (["DejaVuSans-Bold.ttf"] if bold else ["DejaVuSans.ttf"]):
            try: _F[k] = ImageFont.truetype(name, size); break
            except Exception: _F[k] = ImageFont.load_default()
    return _F[k]
def tw(d, s, f): b = d.textbbox((0, 0), s, font=f); return b[2] - b[0]

def series_at(points, x):
    """points [(x, y)] sorted; linear between known points (data axis, not eased)."""
    if x <= points[0][0]: return points[0][1]
    for (x0, y0), (x1, y1) in zip(points, points[1:]):
        if x <= x1: return lerp(y0, y1, (x - x0) / (x1 - x0))
    return points[-1][1]

def stream(out, n_frames, draw, size=(1280, 720), fps=30, gif=False):
    import imageio.v3 as iio
    W, H = size; g = []
    with iio.imopen(out, "w", plugin="pyav") as f:
        f.init_video_stream("mpeg4", fps=fps)
        for k in range(n_frames):
            im = draw(k); f.write_frame(np.asarray(im.convert("RGB")))
            if gif and k % 2 == 0: g.append(np.asarray(im.convert("RGB").resize((W // 2, H // 2))))
    if gif: iio.imwrite(out.rsplit(".", 1)[0] + ".gif", np.stack(g), duration=1000 / (fps / 2), loop=0)
    return out

def bar_race(frames_data, out, title="", unit="", seconds_per_step=1.5, hold=2.0, top=8, size=(1280, 720), fps=30,
             bg=(247, 244, 238), ink=(28, 28, 30), accent=(204, 51, 39), muted=(170, 170, 175), gif=False):
    """frames_data: list of (label_period, {name: value}). Values interpolate between periods; ranks swap smoothly."""
    W, H = size; spf = int(seconds_per_step * fps); n = spf * (len(frames_data) - 1) + int(hold * fps)
    names = sorted({k for _, d in frames_data for k in d})
    def vals(i): return {k: frames_data[i][1].get(k, 0.0) for k in names}
    def draw(k):
        i = min(len(frames_data) - 2, k // spf); t = ease_io((k - i * spf) / spf) if k < spf * (len(frames_data) - 1) else 1.0
        if k >= spf * (len(frames_data) - 1): i, t = len(frames_data) - 2, 1.0
        a, b = vals(i), vals(i + 1); cur = {m: lerp(a[m], b[m], t) for m in names}
        ra = {m: r for r, m in enumerate(sorted(names, key=lambda m: -a[m]))}; rb = {m: r for r, m in enumerate(sorted(names, key=lambda m: -b[m]))}
        im = Image.new("RGB", (W, H), bg); d = ImageDraw.Draw(im)
        L, R, T, B = int(W * 0.2), int(W * 0.9), int(H * 0.16), int(H * 0.92); bh = (B - T) / top
        mx = max(cur.values()) or 1
        lead = max(names, key=lambda m: cur[m])
        for m in names:
            r = lerp(ra[m], rb[m], t)
            if r > top - 0.01: continue
            y = T + r * bh; w = (R - L) * cur[m] / mx
            col = accent if m == lead else muted
            d.rectangle([L, y + bh * 0.15, L + w, y + bh * 0.85], fill=col)
            d.text((L - 12 - tw(d, m, font(22)), y + bh * 0.3), m, fill=ink, font=font(22))
            d.text((L + w + 10, y + bh * 0.3), fmt(cur[m], 1 if mx < 100 else 0, unit), fill=ink, font=font(22))
        per = frames_data[i + 1][0] if t > 0.5 else frames_data[i][0]
        d.text((W - 40 - tw(d, str(per), font(96, True)), B - 110), str(per), fill=(ink[0], ink[1], ink[2]), font=font(96, True))
        if title: d.text((L, 40), title, fill=ink, font=font(34, True))
        return im
    return stream(out, n, draw, size, fps, gif)

def line_reveal(points, out, title="", unit="", target=None, target_label="target", seconds=8, size=(1280, 720), fps=30,
                bg=(247, 244, 238), ink=(28, 28, 30), accent=(204, 51, 39), muted=(170, 170, 175), x_labels=None, annotations=(), gif=False):
    """points [(i, value)] cumulative series; line draws along x (linear time axis), headline counts with eased value; optional target line."""
    W, H = size; n = int(seconds * fps); xs = [p[0] for p in points]; ymax = max([p[1] for p in points] + ([target] if target else [])) * 1.12
    L, R, T, B = int(W * 0.1), int(W * 0.92), int(H * 0.28), int(H * 0.86)
    X = lambda x: L + (R - L) * (x - xs[0]) / (xs[-1] - xs[0]); Y = lambda y: B - (B - T) * y / ymax
    draw_s = seconds * 0.8
    def draw(k):
        t = k / fps; xt = lerp(xs[0], xs[-1], clamp(t / draw_s)); v = series_at(points, xt)
        im = Image.new("RGB", (W, H), bg); d = ImageDraw.Draw(im)
        if target:
            d.line([(L, Y(target)), (R, Y(target))], fill=muted, width=2)
            d.text((L + 8, Y(target) - 30), f"{target_label} {fmt(target,1,unit)}", fill=muted, font=font(22))
        pts = [(X(x), Y(series_at(points, x))) for x in np.linspace(xs[0], xt, 200)]
        if len(pts) > 1: d.line(pts, fill=accent, width=6, joint="curve")
        d.ellipse([pts[-1][0] - 8, pts[-1][1] - 8, pts[-1][0] + 8, pts[-1][1] + 8], fill=accent)
        if x_labels:
            for x, lab in x_labels:
                if x <= xt + 1e-9: d.text((X(x) - tw(d, lab, font(18)) / 2, B + 12), lab, fill=muted, font=font(18))
        for ax, txt in annotations:
            if xt >= ax: d.text((X(ax) + 10, Y(series_at(points, ax)) - 44), txt, fill=ink, font=font(22, True))
        d.text((L, 40), title, fill=ink, font=font(30, True))
        d.text((L, 86), fmt(v, 2, unit), fill=accent if not target or v < target else accent, font=font(84, True))
        if target and v >= target: d.text((L + tw(d, fmt(v,2,unit), font(84, True)) + 24, 120), f"{v/target*100:.0f}% of {target_label}", fill=ink, font=font(28))
        return im
    return stream(out, n, draw, size, fps, gif)

def counter(value, out, label="", unit="", dec=0, seconds=4, size=(1280, 720), fps=30, bg=(247, 244, 238), ink=(28, 28, 30), accent=(204, 51, 39), gif=False):
    W, H = size; n = int(seconds * fps)
    def draw(k):
        v = interp(k, 0, n * 0.7, 0, value); s = fmt(v, dec, unit); f = font(200, True)
        im = Image.new("RGB", (W, H), bg); d = ImageDraw.Draw(im); box = tw(d, fmt(value, dec, unit), f)
        d.text(((W - box) / 2, H * 0.3), s, fill=accent, font=f)
        d.text(((W - tw(d, label, font(40))) / 2, H * 0.68), label, fill=ink, font=font(40))
        return im
    return stream(out, n, draw, size, fps, gif)

def _fit(d, s, maxw, start):
    z = start
    while z > 20 and tw(d, s, font(z, True)) > maxw: z -= 4
    return z

def _wrap(d, s, f, maxw):
    out, cur = [], ''
    for w in s.split():
        c = (cur + ' ' + w).strip()
        if tw(d, c, f) <= maxw: cur = c
        else: out.append(cur); cur = w
    return out + [cur]

def infographic(items, out, title="", seconds=None, size=(1280, 720), fps=30, bg=(247, 244, 238), ink=(28, 28, 30), accent=(204, 51, 39), muted=(120, 120, 125), gif=False):
    """items: [{"value": 116.2, "unit": "%", "dec": 1, "label": "capacity vs target"}] 3–5 cards; static layout first, revealed tier by tier with stagger."""
    W, H = size; k_ = len(items); seconds = seconds or 2 + 1.2 * k_ + 2; n = int(seconds * fps)
    cw = (W - 160) / k_
    def draw(k):
        t = k / fps; im = Image.new("RGB", (W, H), bg); d = ImageDraw.Draw(im)
        a = ease_out(t / 0.6); d.text((80, 60 + (1 - a) * 20), title, fill=ink, font=font(40, True))
        for i, it in enumerate(items):
            s = 1.0 + i * 1.2; p = ease_out((t - s) / 0.8)
            if p <= 0: continue
            x = 80 + i * cw; y = H * 0.34 + (1 - p) * 30; vs = min(_fit(d, fmt(q["value"], q.get("dec", 0), q.get("unit", "")), cw - 70, 120) for q in items); ls = max(24, min(32, vs // 3))
            v = interp(t, s, s + 1.0, 0, it["value"]); txt = fmt(v, it.get("dec", 0), it.get("unit", ""))
            d.rectangle([x, y - 10, x + 8, y + vs + ls * 3], fill=accent)
            d.text((x + 28, y), txt, fill=ink, font=font(vs, True))
            for j, line in enumerate(_wrap(d, it["label"], font(ls), cw - 60)):
                d.text((x + 28, y + vs + 24 + j * (ls + 8)), line, fill=muted, font=font(ls))
        return im
    return stream(out, n, draw, size, fps, gif)
