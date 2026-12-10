---
name: pptx-design-extractor
description: "Use this skill whenever the user wants to extract design specifications from a .pptx/.potx template, build a reusable design system from a deck, generate new slides that match the styling of specific source slides (e.g., 'make a slide like slide 3 of the template'), audit a presentation for brand adherence against a template, or produce a DESIGN.md file from a PowerPoint template. Trigger on phrases like 'extract design from this template', 'build a design pack', 'use the styling from slide N', 'check this deck against the brand', 'brand adherence', 'design tokens from pptx', 'style guide from pptx', 'turn this pptx into a DESIGN.md', and any request that involves capturing reusable design info from a .pptx/.potx so it can be applied to other slides or handed off to a coding agent. This skill is distinct from the general pptx skill — it focuses on design extraction and brand validation, while the pptx skill handles general slide creation and editing. Use both together when the workflow is 'extract design from template → generate new slides matching it'."
---

# PPTX Design Extractor

Extract a complete design system from a `.pptx` or `.potx` template — colors, fonts, type styles, layouts, assets, and per-slide design records — then use it to generate new slides that match the template or audit existing decks for brand adherence. Also produces a `DESIGN.md` file conforming to [Google's DESIGN.md spec](https://github.com/google-labs-code/design.md) so the extracted system composes with the broader DESIGN.md tooling ecosystem.

## Environment Notes

- **Do NOT use `sys.path.insert`** — skill modules (`extract_design`, `_ooxml`, `emit_design_md`, `check_adherence`, `export_tokens`) are already on the path.
- **Do NOT use `pip install`** — `python-pptx` and all dependencies are pre-installed in the sandbox.
- **Brand kits output to `~/.quickwork/brand_kits/`** — use this as the default output directory for extracted packs.
- **Save files to `artifacts/`** — paths are relative to the workspace root (same CWD as `run_python`). **NEVER construct absolute paths** — no `/home/...`, no `/tmp/...`, no `WORKSPACE_DIR + '...'`, no paths containing session IDs.
- **File tools use the same paths** — `file_read('artifacts/file.pptx')` resolves relative paths to the session workspace, same as `run_python`.
- **ALWAYS use the `extract_brand_kit` tool** for extraction — do NOT use `run_python` with extraction scripts. The tool runs outside the sandbox with access to LibreOffice (for slide preview rendering) and Bedrock (for LLM validation). Using `run_python` will fail with sandbox permission errors and produce no previews. Attached files and files in workspace folders ARE in allowed paths.

### File Path Convention

When the skill instructions say to read a doc file, use `file_read` with the `skills/` prefix path:
- `SCHEMAS.md` → `file_read('skills/pptx-design-extractor/references/SCHEMAS.md')`
- `EXTRACTION.md` → `file_read('skills/pptx-design-extractor/references/EXTRACTION.md')`
- `ADHERENCE.md` → `file_read('skills/pptx-design-extractor/references/ADHERENCE.md')`
- `SLIDE_MAPPING.md` → `file_read('skills/pptx-design-extractor/references/SLIDE_MAPPING.md')`
- `DESIGN_MD.md` → `file_read('skills/pptx-design-extractor/references/DESIGN_MD.md')`

### Available Libraries

**Python:** python-pptx, lxml, pillow

### Using from `run_python`

```python
from extract_design import build_pack
from pathlib import Path

result = build_pack(Path("path/to/template.pptx"), Path("output/pack_dir"))
```

### Using the `extract_brand_kit` tool (preferred)

```
extract_brand_kit(pptx_path="/path/to/template.pptx")
```

---

## Using Admin-Published Templates (Enterprise Users)

If `admin_brand_kit_list` tool is available, you have access to admin-published brand kit templates shared across your organization.

**Before extracting a new template**, check if a similar one already exists:

1. Call `admin_brand_kit_list()` to see all available brand kits
2. Review the returned `brand_kits[].templates` list for matching templates (by name, kind, or description)
3. If a matching template exists, use `admin_brand_kit_download(artifact_arn, brand_name)` to download it locally instead of re-extracting
4. Downloaded templates land at `~/.quickwork/brand_kits/system_brands/<brand_name>/`

This avoids duplicate extractions and ensures consistency with admin-curated templates.

**Note:** If `admin_brand_kit_list` is not available, skip this section — the user is either using social login or the feature is disabled.

---

## Architecture

The skill has two phases that should not be mixed:

1. **Pre-processing (run once per template):** `extract_design.py` reads a `.pptx`/`.potx` and produces a self-contained `template_design_pack/` directory.
2. **Runtime (every other invocation):** Read the pack to generate new slides, address specific source slides by index/ID/purpose, or run brand adherence checks. **Never re-parse the source `.pptx`/`.potx` for design info if a valid pack exists.**

Check `manifest.json`'s `source_sha256` to verify the pack matches the current source file before reusing it.

## Quick reference

| Task | Command |
|---|---|
| Build a design pack from a template | `python3 scripts/extract_design.py <template.pptx> <out-dir>` |
| Build without slide previews (faster) | `... extract_design.py ... --no-render` |
| Audit a deck against a pack | `python3 scripts/check_adherence.py <pack-dir> <deck.pptx> --out report.json` |
| Audit a deck against an external DESIGN.md | `python3 scripts/check_adherence.py --against-design-md <DESIGN.md> <deck.pptx>` |
| Re-emit DESIGN.md from an existing pack | `python3 scripts/emit_design_md.py <pack-dir>` |
| Export tokens to DTCG / Tailwind v3 / v4 | `python3 scripts/export_tokens.py <pack-dir> --format <dtcg\|json-tailwind\|css-tailwind>` |

## Pack layout

```
template_design_pack/
├── manifest.json          # source hash, version, extraction gaps
├── design_spec.json       # theme, tokens, text styles, observed colors/fonts, layouts, master chrome, chart styles, bullet styles, icon catalog, design guidance, semantic colors, rounded, spacing, elevation, components
├── DESIGN.md              # DESIGN.md-spec output — portable handoff to AI coding agents
├── slide_index.json       # slide # → record + purpose lookup
├── asset_index.json       # asset classification: background, logo, icon, decorative, content
├── style_guide.md         # human-readable summary
├── slides/
│   └── slide_NNN.json     # per-slide design records (includes corner radii, shadows, line-height, letter-spacing on each item)
├── assets/                # all images from ppt/media/, original names
└── previews/              # rasterized PNG of each slide (if soffice available)
```

For the field-by-field schema, read [`references/SCHEMAS.md`](references/SCHEMAS.md). For the DESIGN.md output specifically (token mapping, prose-section templating, lint compatibility), read [`references/DESIGN_MD.md`](references/DESIGN_MD.md).

## Workflow: extract a design pack

```bash
python3 scripts/extract_design.py path/to/template.pptx ./design_pack
```

What it does:

1. Parses `ppt/theme/theme1.xml` for the 12 theme colors and the font scheme
2. Walks every slide with `python-pptx`, recording shapes, runs, fills, geometry, chart styles
3. Copies every file from `ppt/media/` into `assets/`; classifies SVG icons
4. Extracts master chrome (header bar, content area background, logo, footer)
5. Extracts bullet/list styles from layout placeholders
6. Renders each slide to PNG via LibreOffice headless + pdftoppm
7. Synthesizes brand tokens (primary/accent/dark/light/neutral + heading/body fonts) using occurrence counts and HSL classification
8. Aggregates chart styles (types, color sequences), icon catalog, and design guidance from instructional slides
9. Classifies each slide's purpose (`title_slide`, `section_divider`, `content_bullets`, `content_grid`, `content_flow`, `content_icons`, `data_chart`, `data_table`, `image_focus`, `closing`, `instructional`, `quote`, `comparison`, `other`)
10. Writes `manifest.json` with a SHA-256 hash of the source `.pptx`/`.potx`

**Handling instructional slides:** Many corporate templates include instructional slides at the beginning (slides explaining how to use the template, font guidance, accessibility rules, etc.). These are NOT representative of the visual system and should be excluded from token synthesis. The extractor marks slides as `instructional` when their text contains guidance keywords ("follow these steps", "how to use", "this template"). In `slide_index.json`, check the `purpose` field — instructional slides are tagged and excluded from `by_purpose` counts for design token synthesis.

**Placeholder inheritance:** Templates often define all styling at the layout/master level via `defRPr` (default run properties) rather than directly on slide runs. The extractor resolves this inheritance chain: slide run → paragraph defRPr → layout placeholder defRPr → master placeholder defRPr → theme defaults. Without this resolution, 90%+ of text styling would appear as `null`.

For details on what's extracted and how, read [`references/EXTRACTION.md`](references/EXTRACTION.md).

## Workflow: address specific slides at runtime

When the user says **"make a new slide like slide 3 of the template"** or **"use the styling from slides 2, 5, and 7"**, do this:

1. Read `slide_index.json` — it gives you slide_id, purpose, layout_name, and a style_fingerprint summary for every slide, in one cheap read
2. Read the specific `slides/slide_NNN.json` records the user pointed to
3. Use each record's `content_inventory`, `background`, `style_fingerprint`, and `reusability_hints` to compose the new slide(s)
4. **Don't re-open the original `.pptx`/`.potx`** for design info — everything you need is in the pack

For composition recipes (cloning a slide, mixing styling from multiple slides, mass content replacement), read [`references/SLIDE_MAPPING.md`](references/SLIDE_MAPPING.md).

## Workflow: brand adherence check

```bash
python3 scripts/check_adherence.py ./design_pack new_deck.pptx --out report.json
```

Produces a JSON report with three levels of feedback:

1. **Deck-level summary** — overall score (0–1.0), total violation counts
2. **Category summary** — per-category scores and actionable feedback strings for: `color`, `font`, `type_scale`, `contrast`
3. **Per-slide report** — each slide gets a score, per-category breakdown, violation details, and `fix_actions` (concise strings the fixing agent can directly act on)

Report structure:
```json
{
  "summary": {"score": 0.85, "critical": 2, "warning": 1, "violations_total": 3},
  "category_summary": {
    "color": {"score": 0.7, "feedback": "3 off-palette colors found: #00B050... Replace with..."},
    "font": {"score": 1.0, "feedback": "All checks passed."}
  },
  "per_slide": [
    {"slide": 3, "score": 0.8, "categories": {"color": 0.6, "font": 1.0, ...},
     "fix_actions": ["[critical] color: Replace with approved brand color (found #00B050 at shape fill)"]}
  ]
}
```

A clean deck scores 1.0; each critical violation deducts 0.1 from the deck score.

**Fixing workflow:** After running adherence check, read `per_slide` → find slides with `score < 1.0` → use `fix_actions` to know exactly what to change. Use `color_replace` in an edit patch to swap off-palette colors, or `set_font_name` to fix fonts.

For tuning rules and severity, read [`references/ADHERENCE.md`](references/ADHERENCE.md).

## Composing with the `pptx` skill

This skill is a companion to the standard `pptx` skill, not a replacement.

- **Use this skill** to extract design info from a template, address source slides by number/ID, and check brand adherence
- **Use the `pptx` skill** for the actual slide-writing operation (cloning template slides, filling content, saving the file)

A typical multi-skill workflow:

1. *This skill:* `extract_design.py` → `design_pack/` (includes source `.pptx`/`.potx` template)
2. *This skill:* Read `slide_index.json` → `by_purpose` to find which template slides to clone for each content type
3. *`pptx` skill:* Clone template slides via `apply_edit_patch` with `clone_slides`, replace text/data in placeholders
4. *This skill:* `check_adherence.py` against the design pack — confirm the new deck stays on-brand

The source `.pptx`/`.potx` template in the design pack is the clone source. Chrome (logo, header, footer, backgrounds) is inherited automatically — no manual reconstruction needed.

## Dependencies

- `python-pptx` (for OOXML parsing) — preinstalled
- `soffice` + `pdftoppm` (for preview rendering) — preinstalled; if missing, run with `--no-render` and previews are simply skipped

## Known limitations and roadmap

**v2.1 (current implementation):**

- Theme + slide extraction, per-slide records, asset extraction, preview rendering
- Token synthesis: primary/accent/dark/light/neutral + heading/body fonts (with HSL-based classification)
- Semantic color pairs (`on-*`, `*-container`), `rounded`, `spacing`, `elevation`, extended text styles, `components_v2`
- `DESIGN.md` output conforming to <https://github.com/google-labs-code/design.md>
- Adherence checking with WCAG AA contrast detection
- Audit against either an extracted pack or an external `DESIGN.md` file
- Token export to DTCG / Tailwind v3 / Tailwind v4
- Per-shape OOXML parsing: corner radii, drop shadows, line spacing, letter spacing
- Placeholder inheritance resolution: run → paragraph `defRPr` → layout placeholder → master placeholder → theme
- Background inheritance: slide → layout → master (handles `bgRef` + `schemeClr` + `gradFill`)
- Gradient background extraction (linear angle + color stops with positions)
- Chart style extraction: chart type, series colors, scheme refs per chart and aggregated
- Bullet/list style extraction from layout placeholders (char, font, margin, indent per level)
- Design guidance aggregation from instructional/styleguide slides (categorized: typography, color, photography, icons, charts, layout)
- Icon catalog: SVG icons paired with text labels from icon grid slides
- Instructional slide detection and exclusion from token synthesis
- Layout-name purpose classification hints ("Section Header" → section_divider, "Thank You" → closing, etc.)
- Theme fallbacks: `dk1` for null text color, `lt1`/`dk2`/`lt2` for null color tokens, minor_latin for null fonts
- Contrast-validated `on_*` colors (rejects pairings below 3:1, falls back to contrast-based pick)
- Monospace font exclusion from heading/body token selection
- Font filename normalization (strips .ttf/.otf suffixes from typeface names)

**Known imperfections:**

- Chart axis fonts and gridline colors are not extracted (chart type, series colors, and scheme refs are)
- SmartArt-specific styling is not extracted
- Embedded fonts are not extracted or licensed
- Picture fills are skipped (solid and gradient fills are extracted)
- Animation and transitions are not extracted
- Spacing-scale clustering is deterministic but coarse on templates with few content slides

See `extraction_gaps` in `manifest.json` for per-template specifics.

**v3 candidates:**

- LLM-assisted prose review for the `## Overview` and `## Do's and Don'ts` sections
- Logo placement + clear-space rules in adherence checking
- Chart axis/gridline styling
