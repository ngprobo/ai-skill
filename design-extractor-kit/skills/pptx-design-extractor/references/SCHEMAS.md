# Output Schemas

This document defines the JSON and Markdown shapes the skill produces. Downstream consumers (including future Claude invocations) should rely on these field names being stable.

**Schema version: `1`** — bumped whenever a breaking change lands.

**Companion output:** the pack also emits a `DESIGN.md` file conforming to <https://github.com/google-labs-code/design.md>. See [`DESIGN_MD.md`](DESIGN_MD.md) for the field-by-field mapping between `design_spec.json` and `DESIGN.md`'s YAML front matter and prose sections.

---

## `manifest.json`

Top-level pack metadata. Used to verify a pack is valid for the source `.pptx`.

```json
{
  "schema_version": 1,
  "source_filename": "acme_template.pptx",
  "source_sha256": "8a3f...c2",
  "extracted_at": "2026-05-25T18:45:00Z",
  "extractor_version": "0.1.0",
  "slide_count": 7,
  "extraction_gaps": []
}
```

- `source_sha256` — hash of the original `.pptx`. Phase B compares this before reusing the pack.
- `extraction_gaps` — array of strings describing anything the extractor couldn't fully resolve (e.g., `"slide_4: chart style not parsed"`). Empty array means clean extraction.

---

## `design_spec.json`

Template-wide design specification.

```json
{
  "schema_version": 1,
  "slide_size": { "width_emu": 12192000, "height_emu": 6858000, "aspect_ratio": "16:9" },
  "theme": {
    "name": "Office Theme",
    "colors": {
      "dk1": "#000000",
      "lt1": "#FFFFFF",
      "dk2": "#1F497D",
      "lt2": "#EEECE1",
      "accent1": "#4F81BD",
      "accent2": "#C0504D",
      "accent3": "#9BBB59",
      "accent4": "#8064A2",
      "accent5": "#4BACC6",
      "accent6": "#F79646",
      "hyperlink": "#0000FF",
      "followed_hyperlink": "#800080"
    },
    "fonts": {
      "major_latin": "Calibri",
      "minor_latin": "Calibri",
      "major_ea": "",
      "minor_ea": "",
      "major_cs": "",
      "minor_cs": ""
    }
  },
  "observed_colors": [
    { "hex": "#1E40AF", "occurrences": 4, "uses": ["background", "section_divider"] },
    { "hex": "#F59E0B", "occurrences": 3, "uses": ["accent_text", "logo_shape"] }
  ],
  "observed_fonts": [
    { "name": "Calibri", "occurrences": 47, "weights_seen": [400, 700], "sizes_seen_pt": [18, 20, 24, 32, 48, 54, 60] }
  ],
  "text_styles": {
    "title":        { "font": "Calibri", "size_pt": 32, "bold": true,  "color": "#111827", "alignment": "left" },
    "section_head": { "font": "Calibri", "size_pt": 48, "bold": true,  "color": "#F9FAFB", "alignment": "left" },
    "body":         { "font": "Calibri", "size_pt": 20, "bold": false, "color": "#111827", "alignment": "left" },
    "caption":      { "font": "Calibri", "size_pt": 14, "bold": false, "color": "#6B7280", "alignment": "left" }
  },
  "layouts": [
    {
      "id": "layout_1",
      "name": "Title Slide",
      "placeholders": [
        { "type": "title", "x_emu": 838200, "y_emu": 1825625, "w_emu": 10515600, "h_emu": 1325563 }
      ]
    }
  ],
  "components": {
    "tables":  { "header_fill": "#1E40AF", "header_text_color": "#FFFFFF", "banded": true },
    "lists":   { "bullet_char": "•", "indent_pt": 18 },
    "shapes":  { "default_corner_radius_pt": 0 },
    "charts":  { "color_sequence": ["#1E40AF", "#F59E0B", "#10B981", "#6366F1"] }
  },
  "tokens": {
    "color_primary": "#1E40AF",
    "color_accent":  "#F59E0B",
    "color_dark":    "#111827",
    "color_light":   "#F9FAFB",
    "color_neutral": "#6B7280",
    "font_heading":  "Calibri",
    "font_body":     "Calibri",
    "base_unit_pt":  8
  }
}
```

### v2 additive fields (DESIGN.md alignment)

When the v2 extractor runs, the following fields are populated. v1 packs lack them — that's fine; consumers should treat them as optional.

```json
{
  "semantic_colors": {
    "on_primary": "#FFFFFF",
    "on_accent":  "#111827",
    "on_dark":    "#F9FAFB",
    "on_light":   "#111827",
    "primary_container": "#DBEAFE",
    "accent_container":  "#FEF3C7"
  },
  "text_styles_extended": {
    "h1":      { "font": "Calibri", "size_pt": 48, "weight": 700, "line_height": 1.1, "letter_spacing_em": -0.02 },
    "h2":      { "font": "Calibri", "size_pt": 32, "weight": 700, "line_height": 1.2, "letter_spacing_em": -0.01 },
    "body_md": { "font": "Calibri", "size_pt": 20, "weight": 400, "line_height": 1.5, "letter_spacing_em":  0.0  },
    "body_sm": { "font": "Calibri", "size_pt": 14, "weight": 400, "line_height": 1.4, "letter_spacing_em":  0.0  }
  },
  "rounded": {
    "sm": "4px",
    "md": "8px",
    "lg": "16px",
    "full": "9999px"
  },
  "spacing": {
    "xs":  "4px",
    "sm":  "8px",
    "md":  "16px",
    "lg":  "32px",
    "xl":  "64px"
  },
  "elevation": [
    { "level": 1, "x_pt": 0, "y_pt": 2, "blur_pt": 4,  "color": "#11182733" },
    { "level": 2, "x_pt": 0, "y_pt": 8, "blur_pt": 16, "color": "#11182740" }
  ],
  "components_v2": {
    "cta-primary":       { "background": "#1E40AF", "text_color": "#FFFFFF", "rounded": "8px", "padding": "12px 24px", "typography": "body_md" },
    "cta-primary-hover": { "background": "#1E3A8A", "text_color": "#FFFFFF", "rounded": "8px", "padding": "12px 24px", "typography": "body_md" },
    "stat-block":        { "typography_value": "h1", "typography_label": "body_sm", "text_color": "#111827" }
  }
}
```

---

## `slide_design_record` (one per slide, e.g. `slides/slide_001.json`)

```json
{
  "schema_version": 1,
  "index": 1,
  "slide_id": "256",
  "content_hash": "a1b2c3...",
  "layout_ref": { "id": "layout_7", "name": "Blank" },
  "purpose": "title_slide",
  "background": {
    "kind": "solid",
    "color": "#111827"
  },
  "content_inventory": [
    {
      "kind": "text",
      "role": "title",
      "geometry": { "x_emu": 731520, "y_emu": 2560320, "w_emu": 10058400, "h_emu": 1828800 },
      "text_preview": "Acme Quarterly Review",
      "style_ref": "title",
      "runs": [
        { "font": "Calibri", "size_pt": 54, "bold": true, "color": "#F9FAFB" }
      ]
    },
    {
      "kind": "shape",
      "role": "logo_mark",
      "shape_type": "OVAL",
      "geometry": { "x_emu": 731520, "y_emu": 731520, "w_emu": 640080, "h_emu": 640080 },
      "fill": "#F59E0B"
    }
  ],
  "asset_refs": [],
  "style_fingerprint": {
    "colors_used": ["#111827", "#F9FAFB", "#F59E0B"],
    "fonts_used": ["Calibri"],
    "tokens_used": ["color_dark", "color_light", "color_accent", "font_heading"],
    "has_chart": false,
    "has_table": false,
    "has_image": false
  },
  "preview": "previews/slide_001.png",
  "reusability_hints": {
    "structural": ["background", "logo_mark"],
    "content":   ["title", "subtitle"]
  },
  "overrides_vs_layout": ["custom_background", "custom_title_position"]
}
```

### `background` extended kinds

```json
{"kind": "solid", "color": "#111827"}
{"kind": "gradient", "stops": [{"color": "#1E40AF", "position": 0}, {"color": "#111827", "position": 100}], "angle": 90, "colors": ["#1E40AF", "#111827"]}
{"kind": "image", "asset_filename": "background_003.png"}
{"kind": "default"}
```

### `purpose` enum (heuristic)

- `title_slide`
- `section_divider`
- `agenda`
- `content_bullets`
- `two_column`
- `three_column`
- `quote`
- `image_focus`
- `data_chart`
- `data_table`
- `comparison`
- `closing`
- `other`

### `role` enum on content items

- `title`, `subtitle`, `body`, `caption`, `footer`, `page_number`
- `image`, `logo_mark`, `background`, `decorative`
- `chart`, `table`, `diagram`
- `quote`, `callout`, `stat`

### `table_structure` (on table items in content_inventory)

```json
{
  "rows": 5,
  "cols": 4,
  "has_header_row": true,
  "merged_cells": [[0, 0, 1, 2]],
  "col_widths_emu": [2000000, 3000000, 3000000, 2000000],
  "row_heights_emu": [400000, 350000, 350000, 350000, 350000],
  "cell_patterns": [["header", "header", "header", "header"], ["text", "numeric", "numeric", "text"]]
}
```

- `merged_cells` — optional, only present when merges exist. Each entry: `[row, col, rowSpan, gridSpan]`
- `cell_patterns` — first 5 rows sampled. Values: `"header"`, `"numeric"`, `"text"`, `"empty"`

### `chart_structure` (on chart items in content_inventory)

```json
{
  "chart_type": "bar",
  "series_count": 3,
  "category_count": 5,
  "has_x_axis_title": true,
  "has_y_axis_title": false,
  "legend_position": "bottom",
  "data_shape": "3 series × 5 categories"
}
```

- `chart_type` — normalized: `bar`, `column`, `line`, `pie`, `doughnut`, `scatter`, `area`, `radar`, `combo`, or raw cleaned value
- `legend_position` — `"top"`, `"bottom"`, `"left"`, `"right"`, or `"none"`
- `data_shape` — optional, only present when both series and categories are non-zero

---

## `slide_index.json`

Compact lookup table — read first, then drill into specific `slide_design_record` files.

```json
{
  "schema_version": 1,
  "slides": [
    { "index": 1, "slide_id": "256", "purpose": "title_slide",     "layout_name": "Blank", "record": "slides/slide_001.json", "preview": "previews/slide_001.png" },
    { "index": 2, "slide_id": "257", "purpose": "section_divider", "layout_name": "Blank", "record": "slides/slide_002.json", "preview": "previews/slide_002.png" },
    { "index": 3, "slide_id": "258", "purpose": "content_bullets", "layout_name": "Blank", "record": "slides/slide_003.json", "preview": "previews/slide_003.png" }
  ],
  "by_purpose": {
    "title_slide":     [1],
    "section_divider": [2, 5],
    "content_bullets": [3],
    "two_column":      [4],
    "data_chart":      [6],
    "closing":         [7]
  }
}
```

### `summary` (per-slide, in slide_index.json)

Compact per-slide summary for UI consumption. Avoids needing to fetch individual `slide_NNN.json` files.

```json
{
  "background": {"kind": "gradient", "colors": ["#1E40AF", "#111827"]},
  "objects": {"tables": 1, "charts": 0, "images": 2},
  "colors_used": ["#1E40AF", "#111827", "#F9FAFB"],
  "content_items": [
    {"kind": "text", "role": "title", "preview": "Revenue Summary Q1"},
    {"kind": "table", "rows": 5, "cols": 4, "has_header": true, "style_hint": "banded"},
    {"kind": "image", "filename": "chart_bg.png", "is_svg": false},
    {"kind": "chart", "chart_type": "bar", "series": 3, "categories": 5}
  ]
}
```

- `background` — simplified: `kind` + relevant detail (color, colors, or asset_filename)
- `objects` — count of tables, charts, images on the slide
- `colors_used` — from style fingerprint
- `content_items` — compact list of all items with kind-specific fields

---

## Adherence report

Produced by `check_adherence.py`.

```json
{
  "schema_version": 1,
  "compared_against": "design_spec",
  "target": "new_deck.pptx",
  "summary": { "critical": 1, "warning": 4, "info": 2, "score": 0.78 },
  "violations": [
    {
      "slide": 2,
      "severity": "critical",
      "category": "color",
      "found": "#FF00FF",
      "expected_one_of": ["#1E40AF", "#F59E0B", "#111827", "#F9FAFB", "#6B7280"],
      "where": "shape fill on 'Title Text'",
      "fix_hint": "Replace fill with color_primary (#1E40AF)"
    }
  ]
}
```

Severity rules:

- `critical` — off-palette color, off-set font, missing logo
- `warning` — type-scale drift, sub-pixel layout drift > 0.25"
- `info` — minor stylistic choices (e.g., line spacing differs slightly)
