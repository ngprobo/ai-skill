"""bie_quick.py — Book Illustration Engine, Quick edition (no FAL/Gemini/Anthropic keys).
Parse manuscript (.docx/.pdf/.md/.txt) with 'Illustration:' markers → briefs → character bible → locked prompts
→ (agent calls Quick generate_image / remove_background) → manifest (resumable) → upscale + proof sheet.
    exec(open(f"{SKILL_DIR}/scripts/bie_quick.py").read())
"""
import os, re, json, hashlib
from pathlib import Path

def parse_manuscript(path):
    p = str(path); ext = p.lower().rsplit(".", 1)[-1]
    if ext == "docx":
        import docx; text = "\n".join(par.text for par in docx.Document(p).paragraphs)
    elif ext == "pdf":
        import pdfplumber
        with pdfplumber.open(p) as pdf: text = "\n".join((pg.extract_text() or "") for pg in pdf.pages)
    else: text = open(p, encoding="utf8").read()
    return text

def extract_briefs(text, marker=r"(?:Illustration|Ilustrasi)\s*:"):
    lines = text.splitlines(); out = []
    for i, ln in enumerate(lines):
        m = re.search(marker + r"\s*(.+)", ln, re.I)
        if not m: continue
        brief = m.group(1).strip()
        ctx = " ".join(l.strip() for l in lines[max(0, i - 3):i] if l.strip() and not re.search(marker, l, re.I))[-400:]
        kind = "icon_grid" if re.search(r"\b(icons?|grid|set of)\b", brief, re.I) else "xref" if re.search(r"\bsame (style|scene) as\b", brief, re.I) else "hero"
        out.append({"id": f"IL{len(out)+1:02d}", "line": i + 1, "brief": brief, "context": ctx, "kind": kind})
    return out

def init_book(work, title, style, characters, seed=None, aspect=(1024, 1024), negative="text, letters, watermark, signature, frame, border, extra limbs, deformed hands, photorealistic, photo"):
    """characters: {"Fox": "a slender red fox with a white-tipped tail, amber eyes, green scarf"} (fixed description = identity lock)."""
    work = Path(work); work.mkdir(parents=True, exist_ok=True)
    seed = seed if seed is not None else int(hashlib.sha1(title.encode()).hexdigest()[:6], 16)
    bible = {"title": title, "style": style, "characters": characters, "seed": seed, "aspect": list(aspect), "negative": negative}
    (work / "bible.json").write_text(json.dumps(bible, indent=1)); return bible

def scene_prompt(bible, brief, max_len=500):
    chars = [f"{n}: {d}" for n, d in bible["characters"].items() if re.search(rf"\b{re.escape(n)}\b", brief["brief"] + " " + brief["context"], re.I)]
    p = f"{brief['brief']}. " + (" ".join(chars) + ". " if chars else "") + f"Style: {bible['style']}. Single scene, no text."
    return p[:max_len], [c.split(":")[0] for c in chars]

def plan(work, briefs):
    work = Path(work); bible = json.loads((work / "bible.json").read_text())
    man_p = work / "manifest.json"; man = json.loads(man_p.read_text()) if man_p.exists() else {}
    for b in briefs:
        if b["kind"] != "hero": man.setdefault(b["id"], {**b, "status": "skipped", "reason": f"{b['kind']} not supported yet"}); continue
        pr, chars = scene_prompt(bible, b)
        man.setdefault(b["id"], {**b, "prompt": pr, "characters": chars, "seed": bible["seed"], "status": "planned", "attempts": 0})
    man_p.write_text(json.dumps(man, indent=1)); return man

def record(work, sid, **kw):
    work = Path(work); man_p = work / "manifest.json"; man = json.loads(man_p.read_text()); man[sid].update(kw); man_p.write_text(json.dumps(man, indent=1)); return man[sid]

def todo(work):
    man = json.loads((Path(work) / "manifest.json").read_text()); return [k for k, v in man.items() if v["status"] in ("planned", "retry")]

def finish(work, sid, src, scale_to=4096, transparent_src=None):
    """Upscale (Lanczos) to long edge scale_to; keep transparent version if given. Returns final path."""
    from PIL import Image
    work = Path(work); (work / "final").mkdir(exist_ok=True)
    im = Image.open(transparent_src or src).convert("RGBA"); s = scale_to / max(im.size)
    if s > 1: im = im.resize((round(im.width * s), round(im.height * s)), Image.LANCZOS)
    out = work / "final" / f"{sid}.png"; im.save(out); record(work, sid, status="done", final=str(out)); return out

def proof_sheet(work, cols=3, thumb=420):
    from PIL import Image, ImageDraw
    work = Path(work); man = json.loads((work / "manifest.json").read_text()); done = [v for v in man.values() if v.get("final")]
    if not done: return None
    rows = (len(done) + cols - 1) // cols; sheet = Image.new("RGB", (cols * thumb, rows * (thumb + 40)), (245, 245, 245)); d = ImageDraw.Draw(sheet)
    for i, v in enumerate(done):
        im = Image.open(v["final"]).convert("RGBA"); im.thumbnail((thumb - 20, thumb - 20)); bg = Image.new("RGBA", im.size, (255, 255, 255, 255)); bg.alpha_composite(im)
        x, y = (i % cols) * thumb + 10, (i // cols) * (thumb + 40) + 10; sheet.paste(bg.convert("RGB"), (x, y)); d.text((x, y + thumb - 10), f"{v['id']}: {v['brief'][:48]}", fill=(30, 30, 30))
    out = work / "proof_sheet.png"; sheet.save(out); return out
