# Slide Mapping & Composition

This document explains how to use a design pack at runtime to generate new slides without re-extracting design info.

## The cardinal rule

> If a valid design pack exists, **runtime work reads from the pack only**. It never re-parses the source `.pptx` for design info.

To verify a pack is current:

```python
import json, hashlib
manifest = json.load(open(pack_dir / "manifest.json"))
current_hash = hashlib.sha256(open(source_pptx, "rb").read()).hexdigest()
if current_hash != manifest["source_sha256"]:
    # Pack is stale — re-extract
    ...
```

## Addressing slides

Once a pack is built, slides can be addressed four ways. Read `slide_index.json` first to resolve any of them.

### By index

```python
idx = json.load(open(pack_dir / "slide_index.json"))
target = next(s for s in idx["slides"] if s["index"] == 3)
record = json.load(open(pack_dir / target["record"]))
```

### By slide ID

OOXML slide IDs are stable across edits in PowerPoint, so they survive slide reordering.

```python
target = next(s for s in idx["slides"] if s["slide_id"] == "258")
```

### By purpose

```python
section_dividers = idx["by_purpose"].get("section_divider", [])
```

### By style fingerprint match

```python
ref_idx = 8
ref_fp = idx["slides"][ref_idx - 1]["style_fingerprint_summary"]
matches = [s for s in idx["slides"]
           if set(s["style_fingerprint_summary"]["colors_used"]) >= set(ref_fp["colors_used"])]
```

## Composition recipes

The pack is designed for composition. The **primary approach is template cloning** — clone slides from the source `.pptx` and replace content in placeholders. The per-slide records serve as reference for choosing which slide to clone and understanding available shapes.

### Primary: Clone template slides (preferred)

Use `apply_edit_patch` with `clone_slides` to copy a template slide and fill new content:

```python
from pptx_edit import apply_edit_patch

patch = {
  "clone_slides": [
    {"insert_at": 1, "clone_from": N,  # N = template slide number from by_purpose
     "content": {"Title 1": "New Title", "Content Placeholder 2": "Bullet 1\nBullet 2"}},
  ],
  "structure": {"delete_slides": list(range(1, total_slides + 1))}
}
apply_edit_patch(template_path, patch, 'output.pptx')
```

Chrome (logo, header, footer, background, decorative shapes) is inherited automatically.

### "Generate a new slide like slide N"

1. Look up slide N's `purpose` in `slide_index.json`
2. Clone slide N using `clone_slides` with `clone_from: N`
3. Replace text in the named shapes (use `generate_edit_patch()` to discover shape names)
4. The slide's visual identity (background, chrome, decorative elements) is preserved via cloning

### "Build a new slide using layout from slide 3, palette from slide 8, chart from slide 12"

1. Clone slide 3 as the base (preserves its layout and chrome)
2. If slide 8 has a different color scheme, apply `color_replace` on the cloned slide to swap palette colors
3. For the chart, use `set_chart_from` in the content dict to embed chart data

### "Mass-replace content while preserving styling"

1. Load `slide_index.json` to identify target slides
2. Build a `clone_slides` array — one entry per output slide, cloning from the appropriate template slide
3. Provide new text in each entry's `content` dict — font/color/layout is preserved from the clone source
4. Delete all originals via `delete_slides`

## What's in a slide record

```json
{
  "index": 3,
  "slide_id": "258",
  "layout_ref": { "id": "", "name": "Blank" },
  "purpose": "content_bullets",
  "background": { "kind": "solid", "color": "#F9FAFB", "implicit": true },
  "content_inventory": [
    { "kind": "text", "role": "title", "geometry": {...}, "runs": [...] },
    { "kind": "text", "role": "body",  "geometry": {...}, "runs": [...] }
  ],
  "style_fingerprint": { ... },
  "preview": "previews/slide_003.png"
}
```

Everything you need to recreate the slide's appearance is in this record. No re-parsing needed.

## When to regenerate the pack

The manifest's `source_sha256` lets you detect a stale pack. Regenerate when:

- The source `.pptx` has been modified
- The extractor itself has been upgraded (`schema_version` or `extractor_version` mismatch)
- A new theme has been swapped in

Otherwise, the pack is immutable — treat it like a build artifact.
