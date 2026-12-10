# Extraction Reference

This document explains exactly what `extract_design.py` pulls out of a `.pptx` and how.

## Pipeline overview

```
.pptx  ──┬──> theme XML        ──> theme colors + theme fonts
         ├──> python-pptx       ──> slides, shapes, runs
         ├──> ppt/media/*       ──> assets/
         └──> LibreOffice + pdftoppm  ──> previews/
                ↓
        per-slide design records  ──> slides/slide_NNN.json
                ↓
        token + style synthesis   ──> design_spec.json
                ↓
        index + manifest          ──> slide_index.json, manifest.json
```

## Theme parsing

The theme is read directly from `ppt/theme/theme1.xml` (the first theme XML in the ZIP). python-pptx exposes some of this but not all of it cleanly, and templates often have multiple theme XMLs of which only the first is canonical.

Theme produces:

- **12 color slots**: `dk1`, `lt1`, `dk2`, `lt2`, `accent1`–`accent6`, `hyperlink`, `followed_hyperlink`
- **Font scheme**: `major_latin`, `minor_latin`, `major_ea`, `minor_ea`, `major_cs`, `minor_cs`

`<a:sysClr>` elements like `dk1`/`lt1` use `lastClr` for the resolved value (typically `000000`/`FFFFFF`).

## Per-shape extraction

For every shape on every slide:

| Shape kind | What we record |
|---|---|
| text     | runs (font, size_pt, bold, italic, color), text preview, geometry, inferred role |
| shape    | shape_type, geometry, fill color (resolved through theme refs) |
| image    | geometry, asset filename, reference to `assets/` |
| chart    | geometry (chart styling extraction is best-effort) |
| table    | geometry (table styling extraction is best-effort) |
| group    | walked transparently |

## Color resolution

Colors in OOXML can be specified four ways:

- `<a:srgbClr val="1E40AF"/>` — direct hex
- `<a:schemeClr val="accent1"/>` — reference into theme
- `<a:sysClr val="windowText" lastClr="000000"/>` — system color with resolved fallback
- prstClr — preset color name (rare in templates)

`_ooxml.color_from_fill_xml()` and `_shape_fill_hex()` handle the first three. Theme refs are resolved against the parsed theme so the output is always a concrete `#RRGGBB` when possible.

## Role inference

For every text shape we guess a `role` so downstream tooling can talk about "title style" vs "body style":

- `size_pt >= 36` and bold → `title`
- `size_pt >= 28` → `subtitle`
- `y > 0.85 * slide_height` and `size_pt <= 14` → `footer`
- `size_pt <= 12` → `caption`
- else → `body`

The heuristic is intentionally simple — it's deterministic and good enough for token synthesis.

## Purpose classification

For each slide we assign a `purpose` (`title_slide`, `section_divider`, `content_bullets`, `two_column`, `data_chart`, `data_table`, `image_focus`, `closing`, `other`) based on:

1. Hard signals first: has chart → `data_chart`; has table → `data_table`
2. First slide → `title_slide`
3. Last slide with "thank" in the text → `closing`
4. Big text + no body bullets → `section_divider`
5. ≥2 body text boxes spread >3in apart horizontally → `two_column`
6. Has body bullets → `content_bullets`
7. else → `other`

The classifier is in `extract_design._classify_purpose`. Override it for your own corpus if you need different categories.

## Token synthesis

We aggregate all observed colors and fonts across slides, count occurrences, then derive a 5-color + 2-font token set:

1. Sort colors by occurrence
2. Assign `color_dark` = first color with luminance < 0.20 (regardless of saturation — `#111827` is technically slightly blue but is structurally a dark)
3. Assign `color_light` = first color with luminance > 0.90
4. From the remainder:
   - `color_neutral` = first **desaturated** color with mid luminance
   - `color_primary` = first **saturated** color in mid luminance
   - `color_accent` = next saturated color (skipping the one chosen for primary)
5. `font_heading` = theme major font, `font_body` = theme minor font; fall back to most-observed font if theme has no value

"Saturated" means HSL saturation ≥ 0.20.

## Asset extraction

Every file under `ppt/media/` in the source ZIP is copied verbatim to `assets/`. No transformations, no renames — the original filename is preserved so cross-references from slide XML still work.

## Preview rendering

```
soffice --headless --convert-to pdf <input.pptx>  →  <stem>.pdf
pdftoppm -png -r 120 <stem>.pdf <out>/slide       →  slide-1.png, slide-2.png, ...
```

We then rename to `slide_001.png`, `slide_002.png`, … for stable lookup.

If `soffice` or `pdftoppm` are unavailable, preview rendering is skipped and `manifest.json` records an extraction gap. The pack is still usable for token/style work.

## Known limitations (v1)

- Master/layout placeholders are recorded but inheritance back into slides is not fully resolved (placeholder text styles on slides that *use* placeholders may not be detected, since the sample templates use blank layouts with explicit shapes)
- Chart internal styling (axis fonts, gridline colors) is not parsed
- Gradient and picture fills are skipped (only solid fills are extracted)
- Embedded fonts are not extracted or licensed
- Animation, transition, and SmartArt-specific styling are not extracted
- Custom XML parts are ignored
