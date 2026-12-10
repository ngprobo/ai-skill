"""extract_design.py — main pre-processing entry point.

Usage:
    python3 extract_design.py <path-to.pptx|.potx> <output-pack-dir>

Produces:
    <output-pack-dir>/
        manifest.json
        design_spec.json
        slide_index.json
        slides/slide_NNN.json
        assets/*.{png,jpg,...}
        previews/slide_NNN.png   (if LibreOffice available)
        style_guide.md

Dependencies for preview rendering:
    - LibreOffice (soffice) - required for PPTX to PDF conversion
    - pdftoppm (Poppler) OR pypdfium2 - for PDF to PNG rendering
      (pypdfium2 is bundled; pdftoppm is preferred if available)

If LibreOffice is not installed, extraction still succeeds but without
slide previews. LLM validation will use text-only hints in this case.
"""
from __future__ import annotations

import argparse
import base64
import json
import shutil
import subprocess
import sys
import zipfile
from collections import Counter, defaultdict
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

from pptx import Presentation
from pptx.enum.shapes import MSO_SHAPE_TYPE
from pptx.util import Emu

sys.path.insert(0, str(Path(__file__).resolve().parent))
# Clear cached emit_template_meta to avoid collision with docx-design-extractor's version
sys.modules.pop("emit_template_meta", None)
from emit_template_meta import write_template_meta
from logo_restructure import restructure_logos
from _ooxml import (
    EMU_PER_PT,
    color_from_fill_xml,
    content_hash,
    contrast_ratio,
    emu_to_inches,
    extract_corner_radius_pt,
    extract_outer_shadow,
    extract_paragraph_spacing,
    extract_run_letter_spacing_em,
    hsl,
    normalize_hex,
    pick_on_color,
    read_theme_from_pptx,
    resolve_placeholder_style,
    resolve_slide_background,
    sha256_of_file,
    tint,
    wcag_grade,
)

EXTRACTOR_VERSION = "0.2.0"
SCHEMA_VERSION = 2

# ---------------------------------------------------------------------------
# Per-shape introspection
# ---------------------------------------------------------------------------

def _shape_geometry(shape: Any) -> dict[str, Any]:
    try:
        return {
            "x_emu": int(shape.left) if shape.left is not None else None,
            "y_emu": int(shape.top) if shape.top is not None else None,
            "w_emu": int(shape.width) if shape.width is not None else None,
            "h_emu": int(shape.height) if shape.height is not None else None,
        }
    except Exception:
        return {"x_emu": None, "y_emu": None, "w_emu": None, "h_emu": None}


def _shape_fill_hex(shape: Any, theme_colors: dict[str, str | None]) -> str | None:
    """Best-effort extraction of solid fill color from a shape, resolving theme refs."""
    try:
        fill = shape.fill
        if fill.type is None:
            return None
        if fill.type == 1:  # MSO_FILL.SOLID
            fc = fill.fore_color
            try:
                rgb = fc.rgb
                if rgb is not None:
                    return normalize_hex(str(rgb))
            except Exception:
                pass
            # Try theme-color path
            try:
                from pptx.dml.color import MSO_THEME_COLOR
                idx = fc.theme_color
                # Map MSO_THEME_COLOR enum to our theme keys
                theme_color_map = {
                    1: "lt1", 2: "dk1", 3: "lt2", 4: "dk2",
                    5: "accent1", 6: "accent2", 7: "accent3",
                    8: "accent4", 9: "accent5", 10: "accent6",
                    11: "hyperlink", 12: "followed_hyperlink",
                    13: "dk1", 14: "lt1", 15: "dk2", 16: "lt2",
                }
                key = theme_color_map.get(int(idx))
                if key:
                    return theme_colors.get(key)
            except Exception:
                pass
    except Exception:
        pass
    return None


def _text_runs(shape: Any, theme_colors: dict[str, str | None],
               inherited_style: Any = None) -> list[dict[str, Any]]:
    runs: list[dict[str, Any]] = []
    if not shape.has_text_frame:
        return runs
    for para in shape.text_frame.paragraphs:
        para_spacing = extract_paragraph_spacing(para)
        for run in para.runs:
            color_hex = None
            try:
                rgb = run.font.color.rgb
                if rgb is not None:
                    color_hex = normalize_hex(str(rgb))
            except Exception:
                pass
            if color_hex is None:
                try:
                    from pptx.dml.color import MSO_THEME_COLOR
                    idx = run.font.color.theme_color
                    if idx is not None:
                        theme_color_map = {
                            1: "lt1", 2: "dk1", 3: "lt2", 4: "dk2",
                            5: "accent1", 6: "accent2", 7: "accent3",
                            8: "accent4", 9: "accent5", 10: "accent6",
                        }
                        key = theme_color_map.get(int(idx))
                        if key:
                            color_hex = theme_colors.get(key)
                except Exception:
                    pass
            size_pt = None
            try:
                if run.font.size is not None:
                    size_pt = run.font.size.pt
            except Exception:
                pass
            font_name = run.font.name
            if font_name and font_name.lower().endswith((".ttf", ".otf")):
                font_name = font_name.rsplit(".", 1)[0].replace("_", " ").replace("-", " ")
            bold_val = bool(run.font.bold) if run.font.bold is not None else None
            italic_val = bool(run.font.italic) if run.font.italic is not None else None

            # Fill nulls from inherited placeholder style
            if inherited_style is not None:
                if font_name is None:
                    font_name = inherited_style.font
                if size_pt is None:
                    size_pt = inherited_style.size_pt
                if bold_val is None:
                    bold_val = inherited_style.bold
                if italic_val is None:
                    italic_val = inherited_style.italic
                if color_hex is None:
                    color_hex = inherited_style.color

            # OOXML default: unspecified text color resolves to dk1
            font_from_fallback = False
            color_from_fallback = False
            if color_hex is None:
                color_hex = theme_colors.get("dk1")
                color_from_fallback = True
            # OOXML default: unspecified font resolves to theme minor (body) font
            if font_name is None:
                font_name = theme_colors.get("__minor_font__")
                font_from_fallback = True

            ls_em = extract_run_letter_spacing_em(run)
            run_record = {
                "text": run.text,
                "font": font_name,
                "size_pt": size_pt,
                "bold": bold_val,
                "italic": italic_val,
                "color": color_hex,
                "_font_fallback": font_from_fallback,
                "_color_fallback": color_from_fallback,
            }
            if ls_em is not None:
                run_record["letter_spacing_em"] = ls_em
            if para_spacing.get("line_height") is not None:
                run_record["line_height"] = para_spacing["line_height"]
            elif para_spacing.get("line_height_pt") is not None:
                run_record["line_height_pt"] = para_spacing["line_height_pt"]
            runs.append(run_record)
    return runs


def _shape_kind(shape: Any) -> str:
    if shape.has_chart:
        return "chart"
    if shape.has_table:
        return "table"
    if shape.shape_type == MSO_SHAPE_TYPE.PICTURE:
        return "image"
    if shape.shape_type == MSO_SHAPE_TYPE.GROUP:
        return "group"
    if shape.has_text_frame and shape.text_frame.text.strip():
        return "text"
    return "shape"


# ---------------------------------------------------------------------------
# Table style extraction
# ---------------------------------------------------------------------------

_A_NS = "http://schemas.openxmlformats.org/drawingml/2006/main"


def _resolve_cell_color(el: Any, theme_colors: dict[str, str | None]) -> str | None:
    """Extract a color from a solidFill child (srgbClr or schemeClr)."""
    if el is None:
        return None
    solid = el.find(f"{{{_A_NS}}}solidFill")
    if solid is None:
        return None
    srgb = solid.find(f"{{{_A_NS}}}srgbClr")
    if srgb is not None:
        return normalize_hex(srgb.get("val", ""))
    scheme = solid.find(f"{{{_A_NS}}}schemeClr")
    if scheme is not None:
        val = scheme.get("val", "")
        scheme_map = {"bg1": "lt1", "tx1": "dk1", "bg2": "lt2", "tx2": "dk2"}
        key = scheme_map.get(val, val)
        return theme_colors.get(key)
    return None


def _extract_border(line_el: Any, theme_colors: dict[str, str | None]) -> dict[str, Any] | None:
    """Extract border info from a:lnT/lnB/lnL/lnR element."""
    if line_el is None:
        return None
    no_fill = line_el.find(f"{{{_A_NS}}}noFill")
    if no_fill is not None:
        return None
    width_emu = line_el.get("w")
    if not width_emu:
        return None
    width_pt = round(int(width_emu) / EMU_PER_PT, 2)
    color = _resolve_cell_color(line_el, theme_colors)
    dash_el = line_el.find(f"{{{_A_NS}}}prstDash")
    dash = dash_el.get("val", "solid") if dash_el is not None else "solid"
    border: dict[str, Any] = {"width_pt": width_pt}
    if color:
        border["color"] = color
    if dash != "solid":
        border["dash"] = dash
    return border


def _extract_cell_borders(tc_pr: Any, theme_colors: dict[str, str | None]) -> dict[str, Any]:
    """Extract all four borders from a tcPr element."""
    if tc_pr is None:
        return {}
    borders: dict[str, Any] = {}
    for side, tag in [("top", "lnT"), ("bottom", "lnB"), ("left", "lnL"), ("right", "lnR")]:
        line_el = tc_pr.find(f"{{{_A_NS}}}{tag}")
        b = _extract_border(line_el, theme_colors)
        if b:
            borders[side] = b
    return borders


def _extract_cell_fill(tc_pr: Any, theme_colors: dict[str, str | None]) -> str | None:
    """Extract solid fill from a tcPr element."""
    if tc_pr is None:
        return None
    return _resolve_cell_color(tc_pr, theme_colors)


def _extract_cell_margins(tc_pr: Any) -> dict[str, float] | None:
    """Extract cell margins from tcPr attributes (marL/marR/marT/marB in EMU)."""
    if tc_pr is None:
        return None
    margins: dict[str, float] = {}
    for attr, key in [("marL", "left"), ("marR", "right"), ("marT", "top"), ("marB", "bottom")]:
        val = tc_pr.get(attr)
        if val:
            margins[key] = round(int(val) / EMU_PER_PT, 1)
    return margins if margins else None


def _extract_table_style(shape: Any, theme_colors: dict[str, str | None]) -> dict[str, Any]:
    """Extract comprehensive table styling from a shape with has_table=True."""
    tbl = shape.table
    result: dict[str, Any] = {}

    # Table-level properties
    result["dimensions"] = {"rows": len(tbl.rows), "cols": len(tbl.columns)}
    result["banding"] = {
        "first_row": bool(tbl.first_row),
        "last_row": bool(tbl.last_row),
        "first_col": bool(tbl.first_col),
        "last_col": bool(tbl.last_col),
        "horz_banding": bool(tbl.horz_banding),
        "vert_banding": bool(tbl.vert_banding),
    }

    # Table style ID from XML
    tbl_el = shape._element.find(f".//{{{_A_NS}}}tbl")
    if tbl_el is not None:
        tbl_pr = tbl_el.find(f"{{{_A_NS}}}tblPr")
        if tbl_pr is not None:
            style_id_el = tbl_pr.find(f"{{{_A_NS}}}tableStyleId")
            if style_id_el is not None and style_id_el.text:
                result["style_id"] = style_id_el.text

    # Column widths and row heights
    result["col_widths_emu"] = [int(col.width) for col in tbl.columns]
    result["row_heights_emu"] = [int(row.height) for row in tbl.rows]

    # Sample cell styling: header row and first body row
    header_style = _sample_row_style(tbl, 0, theme_colors)
    if header_style:
        result["header_row_style"] = header_style

    if len(tbl.rows) > 1:
        body_style = _sample_row_style(tbl, 1, theme_colors)
        if body_style:
            result["body_row_style"] = body_style

    # Check for alternating row fills (sample rows 1 and 2)
    if len(tbl.rows) > 2:
        row2_style = _sample_row_style(tbl, 2, theme_colors)
        if row2_style and row2_style.get("fill") != result.get("body_row_style", {}).get("fill"):
            result["alt_row_style"] = row2_style

    return result


def _extract_table_structure(shape: Any, theme_colors: dict[str, str | None]) -> dict[str, Any]:
    """Extract structural layout info from a table: merged cells, cell patterns."""
    tbl = shape.table
    rows = len(tbl.rows)
    cols = len(tbl.columns)

    result: dict[str, Any] = {
        "rows": rows,
        "cols": cols,
        "has_header_row": bool(tbl.first_row),
        "col_widths_emu": [int(col.width) for col in tbl.columns],
        "row_heights_emu": [int(row.height) for row in tbl.rows],
    }

    # Merged cells
    merged: list[list[int]] = []
    tbl_el = shape._element.find(f".//{{{_A_NS}}}tbl")
    if tbl_el is not None:
        tr_els = tbl_el.findall(f"{{{_A_NS}}}tr")
        for r_idx, tr in enumerate(tr_els):
            tc_els = tr.findall(f"{{{_A_NS}}}tc")
            for c_idx, tc in enumerate(tc_els):
                grid_span = tc.get("gridSpan")
                row_span = tc.get("rowSpan")
                gs = int(grid_span) if grid_span else 1
                rs = int(row_span) if row_span else 1
                if gs > 1 or rs > 1:
                    merged.append([r_idx, c_idx, rs, gs])
    if merged:
        result["merged_cells"] = merged

    # Cell content patterns
    import re
    _NUMERIC_RE = re.compile(r'^[\s$€£¥%\d,.\-+()]+$')
    patterns: list[list[str]] = []
    for r_idx in range(min(rows, 5)):  # sample first 5 rows
        row_pattern: list[str] = []
        for c_idx in range(cols):
            try:
                cell = tbl.cell(r_idx, c_idx)
                text = cell.text_frame.text.strip()
                if not text:
                    row_pattern.append("empty")
                elif r_idx == 0 and tbl.first_row:
                    row_pattern.append("header")
                elif _NUMERIC_RE.match(text):
                    row_pattern.append("numeric")
                else:
                    row_pattern.append("text")
            except Exception:
                row_pattern.append("empty")
        patterns.append(row_pattern)
    result["cell_patterns"] = patterns

    return result


def _sample_row_style(tbl: Any, row_idx: int, theme_colors: dict[str, str | None]) -> dict[str, Any]:
    """Sample the styling of the first non-empty cell in a given row."""
    # Find the first cell with text content for accurate text style sampling
    cell = None
    col_idx_used = 0
    for ci in range(len(tbl.columns)):
        try:
            candidate = tbl.cell(row_idx, ci)
            if candidate.text_frame.text.strip():
                cell = candidate
                col_idx_used = ci
                break
        except Exception:
            continue
    if cell is None:
        try:
            cell = tbl.cell(row_idx, 0)
        except Exception:
            return {}

    style: dict[str, Any] = {}

    # Cell fill, borders, margins, vertical alignment from XML
    tbl_el = tbl._tbl
    rows = tbl_el.findall(f"{{{_A_NS}}}tr")
    if row_idx < len(rows):
        cells = rows[row_idx].findall(f"{{{_A_NS}}}tc")
        if col_idx_used < len(cells):
            tc_pr = cells[col_idx_used].find(f"{{{_A_NS}}}tcPr")
            fill = _extract_cell_fill(tc_pr, theme_colors)
            if fill:
                style["fill"] = fill
            borders = _extract_cell_borders(tc_pr, theme_colors)
            if borders:
                style["borders"] = borders
            margins = _extract_cell_margins(tc_pr)
            if margins:
                style["margins_pt"] = margins
            if tc_pr is not None:
                anchor = tc_pr.get("anchor")
                if anchor:
                    style["vertical_align"] = anchor  # "t", "ctr", "b"

    # Text styling from first run
    for para in cell.text_frame.paragraphs:
        for run in para.runs:
            f = run.font
            text_style: dict[str, Any] = {}
            if f.name:
                text_style["font"] = f.name
            if f.size:
                text_style["size_pt"] = f.size.pt
            if f.bold is not None:
                text_style["bold"] = bool(f.bold)
            # Color: try python-pptx first, then resolve from XML schemeClr
            try:
                if f.color and f.color.type:
                    text_style["color"] = normalize_hex(str(f.color.rgb))
            except Exception:
                pass
            if not text_style.get("color"):
                try:
                    from pptx.dml.color import MSO_THEME_COLOR
                    idx = f.color.theme_color
                    if idx is not None:
                        tc_map = {1: "lt1", 2: "dk1", 3: "lt2", 4: "dk2",
                                  5: "accent1", 6: "accent2", 7: "accent3",
                                  8: "accent4", 9: "accent5", 10: "accent6"}
                        key = tc_map.get(int(idx))
                        if key:
                            text_style["color"] = theme_colors.get(key)
                except Exception:
                    pass
            if not text_style.get("color"):
                # Fallback: resolve from rPr XML solidFill directly
                rpr = run._r.find(f"{{{_A_NS}}}rPr")
                if rpr is not None:
                    xml_color = _resolve_cell_color(rpr, theme_colors)
                    if xml_color:
                        text_style["color"] = xml_color
            if not text_style.get("color"):
                # Final fallback: table text inherits dk1 from theme
                text_style["color"] = theme_colors.get("dk1")
            # Capitalization (cap attribute: "all", "small", "none")
            rpr = run._r.find(f"{{{_A_NS}}}rPr")
            if rpr is not None:
                cap = rpr.get("cap")
                if cap and cap != "none":
                    text_style["cap"] = cap  # "all" = ALL CAPS, "small" = small caps
                # Letter spacing (spc attribute in hundredths of a point)
                spc = rpr.get("spc")
                if spc:
                    try:
                        text_style["letter_spacing_pt"] = round(int(spc) / 100, 2)
                    except (ValueError, TypeError):
                        pass
            if text_style:
                style["text"] = text_style
            break
        break

    return style


def _classify_role(kind: str, runs: list[dict[str, Any]], geometry: dict[str, Any],
                   slide_h_emu: int) -> str:
    """Best-effort role classification for a single content item."""
    if kind == "chart":
        return "chart"
    if kind == "table":
        return "table"
    if kind == "image":
        return "image"
    if kind == "text" and runs:
        max_size = max((r.get("size_pt") or 0) for r in runs)
        any_bold = any(r.get("bold") for r in runs)
        y = geometry.get("y_emu") or 0
        # rough heuristics
        if max_size >= 36 and any_bold:
            return "title"
        if max_size >= 28:
            return "subtitle"
        if y > slide_h_emu * 0.85 and max_size <= 14:
            return "footer"
        if max_size <= 12:
            return "caption"
        return "body"
    return "decorative"


# ---------------------------------------------------------------------------
# Chart style extraction
# ---------------------------------------------------------------------------

def _extract_chart_style(chart: Any, theme_colors: dict[str, str | None]) -> dict[str, Any]:
    """Extract chart type, series colors, and style properties from a chart object."""
    import lxml.etree as ET
    import re

    chart_type_raw = str(chart.chart_type)
    # Clean up enum repr: "COLUMN_CLUSTERED (51)" → "column_clustered"
    chart_type = re.sub(r'\s*\(.*\)', '', chart_type_raw).lower()

    result: dict[str, Any] = {"chart_type": chart_type}

    # Series colors
    series_colors: list[dict[str, Any]] = []
    for i, series in enumerate(chart.series):
        entry: dict[str, Any] = {"index": i}
        if series.name:
            entry["name"] = series.name
        series_colors.append(entry)
    result["series_count"] = len(series_colors)

    # Extract colors from chart XML (scheme and explicit)
    try:
        chart_xml = ET.tostring(chart._chartSpace, pretty_print=False).decode()
        srgb_colors = list(dict.fromkeys(
            re.findall(r'<a:srgbClr val="([A-Fa-f0-9]{6})"', chart_xml)))
        scheme_colors = list(dict.fromkeys(
            re.findall(r'<a:schemeClr val="([^"]+)"', chart_xml)))

        # Resolve scheme colors to hex
        scheme_map = {"bg1": "lt1", "tx1": "dk1", "bg2": "lt2", "tx2": "dk2"}
        resolved: list[str] = []
        for sc in scheme_colors:
            key = scheme_map.get(sc, sc)
            hex_val = theme_colors.get(key)
            if hex_val and hex_val not in resolved:
                resolved.append(hex_val)

        # Combine: explicit srgb first, then resolved scheme
        all_colors = []
        for c in srgb_colors:
            h = f"#{c.upper()}" if not c.startswith("#") else c.upper()
            if h not in all_colors:
                all_colors.append(h)
        for c in resolved:
            if c not in all_colors:
                all_colors.append(c)

        result["colors"] = all_colors[:8]
        result["scheme_refs"] = scheme_colors[:8]
    except Exception:
        pass

    return result


def _extract_chart_structure(chart: Any) -> dict[str, Any]:
    """Extract structural layout info from a chart: axes, legend, data shape."""
    import re

    chart_type_raw = str(chart.chart_type)
    chart_type = re.sub(r'\s*\(.*\)', '', chart_type_raw).lower()

    # Normalize chart type to simple enum
    type_map = {
        "column_clustered": "column", "column_stacked": "column",
        "bar_clustered": "bar", "bar_stacked": "bar",
        "line": "line", "line_markers": "line",
        "pie": "pie", "pie_exploded": "pie",
        "doughnut": "doughnut", "doughnut_exploded": "doughnut",
        "scatter": "scatter", "scatter_lines": "scatter",
        "area": "area", "area_stacked": "area",
        "radar": "radar", "radar_filled": "radar",
    }
    simple_type = type_map.get(chart_type, chart_type)

    series_count = len(chart.series)

    # Category count from the first plot
    category_count = 0
    try:
        plots = chart.plots
        if plots and len(plots) > 0:
            category_count = len(plots[0].categories)
    except Exception:
        pass

    # Axis titles
    has_x_axis_title = False
    has_y_axis_title = False
    try:
        if chart.category_axis and chart.category_axis.has_title:
            has_x_axis_title = True
    except Exception:
        pass
    try:
        if chart.value_axis and chart.value_axis.has_title:
            has_y_axis_title = True
    except Exception:
        pass

    # Legend position
    legend_position = "none"
    try:
        if chart.has_legend:
            pos_raw = str(chart.legend.position)
            pos_map = {"2": "bottom", "3": "left", "4": "right",
                       "1": "top", "-1": "right"}
            legend_position = pos_map.get(
                re.sub(r'\s*\(.*\)', '', pos_raw), "right")
    except Exception:
        pass

    result: dict[str, Any] = {
        "chart_type": simple_type,
        "series_count": series_count,
        "category_count": category_count,
        "has_x_axis_title": has_x_axis_title,
        "has_y_axis_title": has_y_axis_title,
        "legend_position": legend_position,
    }

    if series_count and category_count:
        result["data_shape"] = f"{series_count} series × {category_count} categories"

    return result


# ---------------------------------------------------------------------------
# Slide-level extraction
# ---------------------------------------------------------------------------

def _slide_background(slide: Any, theme_colors: dict[str, str | None]) -> dict[str, Any]:
    """Detect a slide background. python-pptx's background API is limited, so
    we also look at the slide XML and at any full-bleed rectangle behind everything."""
    # First try the explicit slide background property
    try:
        bg = slide.background
        fill = bg.fill
        if fill.type == 1:
            try:
                rgb = fill.fore_color.rgb
                if rgb is not None:
                    return {"kind": "solid", "color": normalize_hex(str(rgb))}
            except Exception:
                pass
    except Exception:
        pass

    # Fallback: look at the very first shape if it's a slide-sized rectangle
    try:
        sw = slide.part.package.presentation_part.presentation.slide_width
        sh = slide.part.package.presentation_part.presentation.slide_height
        for shape in slide.shapes:
            geom = _shape_geometry(shape)
            if (geom["x_emu"] == 0 and geom["y_emu"] == 0
                    and geom["w_emu"] == sw and geom["h_emu"] == sh):
                color = _shape_fill_hex(shape, theme_colors)
                if color:
                    return {"kind": "solid", "color": color, "implicit": True}
                break
    except Exception:
        pass
    return {"kind": "default"}


def _is_slide_hidden(slide: Any) -> bool:
    """Check if a slide is hidden (show='0' in the XML)."""
    try:
        # slide._element is the <p:sld> element which has the show attribute
        show = slide._element.get('show')
        return show == '0'
    except Exception:
        return False


_INSTRUCTIONAL_KEYWORDS = [
    "follow these steps", "how to use", "this template", "editing the master",
    "font guidance", "accessibility guidelines", "copyright for confidential",
    "caveats", "creating partner marketing", "icons, logos, diagrams",
    "slide master view", "not intended for global events",
    "contents of this template", "slidesgo", "freepik", "you'll find in this",
    "alternative resources", "proper credits", "instructions for use",
]


def _is_instructional_slide(content_inventory: list[dict[str, Any]]) -> bool:
    """Detect instructional/guidance slides that explain how to use the template."""
    all_text = " ".join(
        r.get("text", "") for c in content_inventory for r in c.get("runs", [])
    ).lower()
    if not all_text:
        return False
    matches = sum(1 for kw in _INSTRUCTIONAL_KEYWORDS if kw in all_text)
    return matches >= 2


# Explicit layout name patterns - trust these directly (checked early)
_EXPLICIT_LAYOUT_MAP = {
    "thank you": "closing",
    "closing slide": "closing",
    "agenda slide": "section_divider",
    "section slide": "section_divider",
    "section header": "section_divider",
    "title layout": "title_slide",
    "quote gradient": "quote",
    "quote": "quote",
    "full screen photo": "image_focus",
    "customer logo": "image_focus",
}

# Fallback layout name patterns - only used when no body content
_FALLBACK_LAYOUT_MAP = {
    "title slide": "title_slide",
    "title side": "title_slide",
    "title only": "title_slide",
    "title and content": "title_slide",
    "title and bulleted": "title_slide",
    "title, content": "title_slide",
    "section": "section_divider",
    "divider": "section_divider",
    "comparison": "comparison",
    "two content": "content_grid",
}


def _explicit_purpose_from_layout(layout_name: str) -> str | None:
    """Get purpose from explicit layout names (high confidence, check early)."""
    name_lower = layout_name.lower()
    for pattern, purpose in _EXPLICIT_LAYOUT_MAP.items():
        if pattern in name_lower:
            return purpose
    return None


def _fallback_purpose_from_layout(layout_name: str) -> str | None:
    """Get purpose from layout name as fallback (lower confidence)."""
    name_lower = layout_name.lower()
    for pattern, purpose in _FALLBACK_LAYOUT_MAP.items():
        if pattern in name_lower:
            return purpose
    return None


# Closing slide indicators - phrases that appear prominently on closing slides
_CLOSING_TITLE_PATTERNS = [
    "thank you",       # "Thank You"
    "thanks",          # "Thanks"
    "any questions",   # "Any Questions?"
    "questions?",      # "Questions?"
    "q&a",             # "Q&A"
    "q & a",
    "contact us",      # "Contact Us"
    "get in touch",
    "the end",
]


def _is_closing_slide(content_inventory: list[dict[str, Any]], layout_name: str) -> bool:
    """Detect closing/thank-you slides by content patterns (layout checked separately)."""
    # Check for closing patterns in title role
    for item in content_inventory:
        if item.get("role") == "title":
            title_text = " ".join(r.get("text", "") for r in item.get("runs", [])).lower()
            for pattern in _CLOSING_TITLE_PATTERNS:
                if pattern in title_text:
                    return True

    # Check for large closing text (30pt+) - covers centered non-title text
    for item in content_inventory:
        if item.get("kind") == "text":
            for run in item.get("runs", []):
                size = run.get("size_pt") or 0
                if size >= 30:
                    text = (run.get("text") or "").lower()
                    for pattern in _CLOSING_TITLE_PATTERNS:
                        if pattern in text:
                            return True

    return False


# Section/agenda slide indicators
_SECTION_TITLE_PATTERNS = [
    "agenda",
    "contents",
    "table of contents",
    "overview",
    "outline",
    "topics",
]


def _is_section_or_agenda(content_inventory: list[dict[str, Any]], layout_name: str) -> bool:
    """Detect section dividers including agenda/TOC slides."""
    layout_lower = layout_name.lower()

    # Layout name patterns
    if any(p in layout_lower for p in ["section", "divider", "agenda", "contents"]):
        return True

    # Check for agenda keywords in title
    for item in content_inventory:
        if item.get("role") == "title":
            title_text = " ".join(r.get("text", "") for r in item.get("runs", [])).lower()
            for pattern in _SECTION_TITLE_PATTERNS:
                if pattern in title_text:
                    return True

    return False


def _count_position_clusters(positions: list[int], threshold: int = 914_400) -> int:
    """Count distinct position clusters (threshold ~1 inch in EMUs)."""
    if not positions:
        return 0
    sorted_pos = sorted(positions)
    clusters = 1
    prev = sorted_pos[0]
    for pos in sorted_pos[1:]:
        if pos - prev > threshold:
            clusters += 1
        prev = pos
    return clusters


def _is_icon_slide(content_inventory: list[dict[str, Any]], layout_name: str) -> bool:
    """Detect icon-based layouts by keyword matching."""
    layout_lower = layout_name.lower()
    if "icon" in layout_lower:
        return True

    # Check title text for "icon" keyword
    for item in content_inventory:
        if item.get("role") == "title":
            title_text = " ".join(r.get("text", "") for r in item.get("runs", [])).lower()
            if "icon" in title_text:
                return True

    # Check body text for "icon" keyword (but not caption - too many false positives)
    for item in content_inventory:
        if item.get("role") == "body":
            text = " ".join(r.get("text", "") for r in item.get("runs", [])).lower()
            # Normalize common text extraction artifacts
            text = text.replace("i cons", "icons").replace("i con", "icon")
            if "icon" in text:
                return True

    return False


def _classify_content_layout(body_texts: list[dict[str, Any]]) -> str:
    """Classify content layout based on spatial arrangement of body text items."""
    if len(body_texts) <= 1:
        return "content_bullets"

    xs = [c["geometry"].get("x_emu", 0) for c in body_texts]
    ys = [c["geometry"].get("y_emu", 0) for c in body_texts]

    x_clusters = _count_position_clusters(xs)
    y_clusters = _count_position_clusters(ys)

    # Grid: 2+ columns AND 2+ rows
    if x_clusters >= 2 and y_clusters >= 2:
        return "content_grid"

    # Flow: items arranged in a line (horizontal or vertical)
    if x_clusters >= 2 or y_clusters >= 2:
        return "content_flow"

    return "content_bullets"


def _classify_purpose(content_inventory: list[dict[str, Any]], index: int, total: int,
                      layout_name: str = "") -> str:
    """Rule-based purpose classification with layout-name hints."""
    # 1. Instructional slides first (template usage guides)
    if _is_instructional_slide(content_inventory):
        return "instructional"

    kinds = [c["kind"] for c in content_inventory]
    text_items = [c for c in content_inventory if c["kind"] == "text"]
    content_roles = {"body", "subtitle", "caption"}
    content_texts = [c for c in text_items if c.get("role") in content_roles]
    body_texts = [c for c in text_items if c.get("role") == "body"]
    has_chart = "chart" in kinds
    has_table = "table" in kinds
    has_image = "image" in kinds

    # 2. Data-heavy slides (chart, table)
    if has_chart:
        return "data_chart"
    if has_table:
        return "data_table"

    # 3. First slide is always title_slide
    if index == 1:
        return "title_slide"

    # 4. Explicit layout names (high confidence - trust directly)
    explicit_purpose = _explicit_purpose_from_layout(layout_name)
    if explicit_purpose:
        return explicit_purpose

    # 5. Content-based classification
    if content_texts:
        # Check for closing slide patterns in content
        if _is_closing_slide(content_inventory, layout_name):
            return "closing"
        # Check for icon-based layout
        if _is_icon_slide(content_inventory, layout_name):
            return "content_icons"
        # If no body text (only subtitle/caption), check fallback layout hint
        if not body_texts:
            fallback_purpose = _fallback_purpose_from_layout(layout_name)
            if fallback_purpose:
                return fallback_purpose
        # Classify by spatial layout
        return _classify_content_layout(body_texts)

    # 6. Closing slide without body text (just big "Thank You")
    if _is_closing_slide(content_inventory, layout_name):
        return "closing"

    # 7. Image-focused (minimal other content)
    if has_image and len([c for c in content_inventory if c["kind"] != "shape"]) <= 3:
        return "image_focus"

    # 8. Fallback layout hint (only for slides without body content)
    fallback_purpose = _fallback_purpose_from_layout(layout_name)
    if fallback_purpose:
        return fallback_purpose

    # 9. Section divider: big text (40pt+), no body
    big_texts = [c for c in text_items
                 if any((r.get("size_pt") or 0) >= 40 for r in c.get("runs", []))]
    if big_texts:
        return "section_divider"

    return "other"


def _walk_slide(slide: Any, slide_idx: int, total: int, theme_colors: dict[str, str | None],
                slide_h_emu: int) -> tuple[dict[str, Any], list[str]]:
    """Walk one slide and produce a slide_design_record dict + a list of asset
    rel-paths inside the pptx (for the caller to extract)."""
    inventory: list[dict[str, Any]] = []
    asset_rids: list[str] = []
    text_summary_parts: list[str] = []
    shape_names: list[str] = []

    for shape in slide.shapes:
        shape_names.append(shape.name)
        kind = _shape_kind(shape)
        geom = _shape_geometry(shape)
        # Resolve inherited style for placeholder shapes
        inherited_style = None
        try:
            if shape.placeholder_format is not None:
                inherited_style = resolve_placeholder_style(shape, theme_colors)
        except Exception:
            pass
        runs = _text_runs(shape, theme_colors, inherited_style) if shape.has_text_frame else []
        role = _classify_role(kind, runs, geom, slide_h_emu)
        item: dict[str, Any] = {
            "kind": kind,
            "role": role,
            "shape_name": shape.name,
            "geometry": geom,
        }
        # v2: corner radius + shadow apply to any non-text-only shape
        # (a rounded rectangle that contains text still has the geometry)
        if kind in ("shape", "text"):
            radius_pt = extract_corner_radius_pt(shape)
            if radius_pt is not None and radius_pt > 0:
                item["corner_radius_pt"] = radius_pt
            shadow = extract_outer_shadow(shape, theme_colors)
            if shadow:
                item["shadow"] = shadow
            # If this is a text-bearing shape that also has a fill, record it
            if kind == "text":
                fill = _shape_fill_hex(shape, theme_colors)
                if fill:
                    item["fill"] = fill
        if kind == "chart":
            try:
                item["chart_style"] = _extract_chart_style(shape.chart, theme_colors)
            except Exception:
                pass
            try:
                item["chart_structure"] = _extract_chart_structure(shape.chart)
            except Exception:
                pass
        elif kind == "table":
            try:
                item["table_style"] = _extract_table_style(shape, theme_colors)
            except Exception:
                pass
            try:
                item["table_structure"] = _extract_table_structure(shape, theme_colors)
            except Exception:
                pass
        elif kind == "text":
            preview = " ".join(r["text"] for r in runs).strip()
            item["text_preview"] = preview[:120]
            item["runs"] = runs
            text_summary_parts.append(preview)
        elif kind == "shape":
            fill = _shape_fill_hex(shape, theme_colors)
            if fill:
                item["fill"] = fill
            try:
                item["shape_type"] = str(shape.shape_type)
            except Exception:
                pass
        elif kind == "image":
            try:
                # Resolve the actual media filename from the relationship target
                media_filename = None
                svg_filename = None
                blip = shape._element.find(
                    './/{http://schemas.openxmlformats.org/drawingml/2006/main}blip')
                if blip is not None:
                    embed_id = blip.get(
                        '{http://schemas.openxmlformats.org/officeDocument/2006/relationships}embed')
                    if embed_id:
                        rel = slide.part.rels[embed_id]
                        media_filename = Path(str(rel.target_partname)).name
                # Check for SVG extension (Office 2016+ SVG icons)
                svg_blip = shape._element.find(
                    './/{http://schemas.microsoft.com/office/drawing/2016/SVG/main}svgBlip')
                if svg_blip is not None:
                    svg_embed = svg_blip.get(
                        '{http://schemas.openxmlformats.org/officeDocument/2006/relationships}embed')
                    if svg_embed:
                        try:
                            svg_rel = slide.part.rels[svg_embed]
                            svg_filename = Path(str(svg_rel.target_partname)).name
                        except Exception:
                            pass
                if svg_filename:
                    item["asset_filename"] = svg_filename
                    item["is_svg_icon"] = True
                    asset_rids.append(svg_filename)
                elif media_filename:
                    item["asset_filename"] = media_filename
                    asset_rids.append(media_filename)
                else:
                    media_filename = shape.image.filename or f"image_{slide_idx}_{len(inventory)}"
                    item["asset_filename"] = media_filename
                    asset_rids.append(media_filename)
            except Exception:
                pass
        inventory.append(item)

    bg = resolve_slide_background(slide, theme_colors)
    # Flatten gradient stops to color list for summary consumption
    if bg.get("kind") == "gradient" and bg.get("stops"):
        bg["colors"] = [s["color"] for s in bg["stops"] if s.get("color")]

    # Style fingerprint
    colors_used: set[str] = set()
    fonts_used: set[str] = set()
    for item in inventory:
        if item.get("fill"):
            colors_used.add(item["fill"])
        for run in item.get("runs", []):
            if run.get("color"):
                colors_used.add(run["color"])
            if run.get("font"):
                fonts_used.add(run["font"])
    if bg.get("color"):
        colors_used.add(bg["color"])

    layout_name = ""
    try:
        layout_name = slide.slide_layout.name or ""
    except Exception:
        pass

    record = {
        "schema_version": SCHEMA_VERSION,
        "index": slide_idx,
        "slide_id": str(slide.slide_id),
        "shape_names": shape_names,
        "content_hash": content_hash(" | ".join(text_summary_parts)),
        "layout_ref": {"id": "", "name": layout_name},
        "background": bg,
        "content_inventory": inventory,
        "asset_refs": asset_rids,
        "style_fingerprint": {
            "colors_used": sorted(colors_used),
            "fonts_used": sorted(fonts_used),
            "has_chart": any(i["kind"] == "chart" for i in inventory),
            "has_table": any(i["kind"] == "table" for i in inventory),
            "has_image": any(i["kind"] == "image" for i in inventory),
        },
        "preview": f"previews/slide_{slide_idx:03d}.png",
    }
    record["purpose"] = _classify_purpose(inventory, slide_idx, total, layout_name)
    return record, asset_rids


# ---------------------------------------------------------------------------
# Asset extraction
# ---------------------------------------------------------------------------

def extract_assets(pptx_path: Path, out_dir: Path) -> list[dict[str, Any]]:
    """Copy all images from ppt/media/ in the pptx ZIP to out_dir."""
    out_dir.mkdir(parents=True, exist_ok=True)
    extracted: list[dict[str, Any]] = []
    with zipfile.ZipFile(pptx_path) as z:
        for name in z.namelist():
            if name.startswith("ppt/media/"):
                filename = Path(name).name
                target = out_dir / filename
                with z.open(name) as src, open(target, "wb") as dst:
                    shutil.copyfileobj(src, dst)
                extracted.append({
                    "filename": filename,
                    "source_path": name,
                    "size_bytes": target.stat().st_size,
                })
    return extracted


# ---------------------------------------------------------------------------
# Asset classification
# ---------------------------------------------------------------------------

_BG_AREA_THRESHOLD = 0.80    # covers >80% of slide area → background
_LOGO_AREA_THRESHOLD = 0.15  # <15% of slide area
_LOGO_MIN_RECURRENCE = 3     # same image in same position on 3+ slides
_LOGO_POSITION_TOLERANCE_EMU = 200000  # ~0.22 inches position tolerance


def classify_assets(slide_records: list[dict[str, Any]],
                    slide_w_emu: int, slide_h_emu: int,
                    prs: Any = None) -> dict[str, dict[str, Any]]:
    """Classify extracted assets into categories based on geometry and recurrence.

    Categories: background, logo, icon, decorative, content
    """
    slide_area = slide_w_emu * slide_h_emu
    if slide_area == 0:
        return {}

    # Collect all image placements: filename → list of (slide_idx, geometry)
    svg_icons: set[str] = set()
    placements: defaultdict[str, list[dict[str, Any]]] = defaultdict(list)
    for rec in slide_records:
        slide_idx = rec["index"]
        items = rec.get("content_inventory", [])
        for i, item in enumerate(items):
            if item.get("kind") != "image":
                continue
            fn = item.get("asset_filename")
            if not fn:
                continue
            if item.get("is_svg_icon"):
                svg_icons.add(fn)
            geom = item.get("geometry", {})
            placements[fn].append({
                "slide_idx": slide_idx,
                "geom": geom,
                "z_order": i,
                "total_items": len(items),
                "source": "slide",
            })

    # Scan layouts and master for images (logos and backgrounds placed at template level)
    if prs is not None:
        _scan_layouts_and_master(prs, placements, slide_area)

    result: dict[str, dict[str, Any]] = {}
    for filename, places in placements.items():
        # SVG files from svgBlip are always icons
        if filename in svg_icons:
            category = "icon"
        else:
            category = _classify_single_asset(places, slide_area)
        result[filename] = {
            "category": category,
            "occurrences": len(places),
            "slides": [p["slide_idx"] for p in places if p.get("source") == "slide"],
            "on_layouts": category == "logo" and any(p.get("source") == "layout" for p in places),
        }

    return result


def _scan_layouts_and_master(prs: Any, placements: defaultdict, slide_area: int) -> None:
    """Scan slide layouts and slide master for image shapes (logos, backgrounds)."""
    seen_masters: set[int] = set()
    for layout in prs.slide_layouts:
        _scan_container_shapes(layout, placements, "layout")
        try:
            master = layout.slide_master
            master_id = id(master)
            if master_id not in seen_masters:
                seen_masters.add(master_id)
                _scan_container_shapes(master, placements, "master")
        except Exception:
            pass


def _scan_container_shapes(container: Any, placements: defaultdict, source: str) -> None:
    """Extract image shape info from a layout or master."""
    for shape in container.shapes:
        if shape.shape_type != MSO_SHAPE_TYPE.PICTURE:
            continue
        try:
            media_filename = None
            # Check standard blip
            blip = shape._element.find(
                './/{http://schemas.openxmlformats.org/drawingml/2006/main}blip')
            if blip is not None:
                embed_id = blip.get(
                    '{http://schemas.openxmlformats.org/officeDocument/2006/relationships}embed')
                if embed_id:
                    rel = container.part.rels[embed_id]
                    media_filename = Path(str(rel.target_partname)).name
            # Check SVG blip (Office 2016+ icons)
            if not media_filename:
                svg_blip = shape._element.find(
                    './/{http://schemas.microsoft.com/office/drawing/2016/SVG/main}svgBlip')
                if svg_blip is not None:
                    svg_embed = svg_blip.get(
                        '{http://schemas.openxmlformats.org/officeDocument/2006/relationships}embed')
                    if svg_embed:
                        rel = container.part.rels[svg_embed]
                        media_filename = Path(str(rel.target_partname)).name
            if not media_filename:
                continue
            geom = {
                "x_emu": int(shape.left) if shape.left is not None else None,
                "y_emu": int(shape.top) if shape.top is not None else None,
                "w_emu": int(shape.width) if shape.width is not None else None,
                "h_emu": int(shape.height) if shape.height is not None else None,
            }
            placements[media_filename].append({
                "slide_idx": None,
                "geom": geom,
                "z_order": 0,
                "total_items": 1,
                "source": source,
            })
        except Exception:
            pass


def _classify_single_asset(places: list[dict[str, Any]], slide_area: int) -> str:
    """Classify one asset based on its placement geometry and recurrence."""
    # Compute area fraction for each placement
    area_fractions = []
    for p in places:
        g = p["geom"]
        w = g.get("w_emu") or 0
        h = g.get("h_emu") or 0
        area_fractions.append((w * h) / slide_area if slide_area else 0)

    max_area = max(area_fractions) if area_fractions else 0
    median_area = sorted(area_fractions)[len(area_fractions) // 2] if area_fractions else 0

    # Background: large area and at z-index 0 (behind everything)
    if max_area >= _BG_AREA_THRESHOLD:
        at_back = any(p["z_order"] == 0 for p in places)
        if at_back or max_area >= 0.95:
            return "background"

    # Logo: small, recurring in consistent position
    if median_area <= _LOGO_AREA_THRESHOLD and len(places) >= _LOGO_MIN_RECURRENCE:
        if _has_consistent_position(places):
            return "logo"

    # Icon: small and roughly square, but not recurring enough for logo
    if median_area <= 0.05:
        avg_aspect = _avg_aspect_ratio(places)
        if 0.6 <= avg_aspect <= 1.67:
            return "icon"

    # Decorative: thin/wide strips (aspect ratio > 5:1) or very small non-square
    if median_area <= 0.10:
        avg_aspect = _avg_aspect_ratio(places)
        if avg_aspect > 5.0 or avg_aspect < 0.2:
            return "decorative"

    return "content"


def _has_consistent_position(places: list[dict[str, Any]]) -> bool:
    """Check if an asset appears in approximately the same position across slides."""
    if len(places) < 2:
        return False
    positions = [(p["geom"].get("x_emu") or 0, p["geom"].get("y_emu") or 0) for p in places]
    ref_x, ref_y = positions[0]
    consistent = sum(
        1 for x, y in positions
        if abs(x - ref_x) <= _LOGO_POSITION_TOLERANCE_EMU
        and abs(y - ref_y) <= _LOGO_POSITION_TOLERANCE_EMU
    )
    return consistent >= len(places) * 0.7


def _avg_aspect_ratio(places: list[dict[str, Any]]) -> float:
    """Average width/height ratio across placements."""
    ratios = []
    for p in places:
        w = p["geom"].get("w_emu") or 0
        h = p["geom"].get("h_emu") or 1
        if w > 0 and h > 0:
            ratios.append(w / h)
    return sum(ratios) / len(ratios) if ratios else 1.0


# ---------------------------------------------------------------------------
# Preview rendering
# ---------------------------------------------------------------------------

def _has_libreoffice() -> bool:
    """Check if LibreOffice is available."""
    return shutil.which("soffice") is not None or shutil.which("libreoffice") is not None


def _has_pdftoppm() -> bool:
    """Check if pdftoppm (Poppler) is available."""
    return shutil.which("pdftoppm") is not None


def _render_pdf_with_pdftoppm(pdf_path: Path, out_dir: Path) -> list[str]:
    """Render PDF pages to PNG using pdftoppm (Poppler)."""
    try:
        subprocess.run(
            ["pdftoppm", "-png", "-r", "120", str(pdf_path),
             str(out_dir / "slide")],
            check=True, capture_output=True, timeout=120,
        )
    except (subprocess.SubprocessError, FileNotFoundError, OSError) as e:
        print(f"  [warn] pdftoppm failed: {e}", file=sys.stderr)
        return []
    # pdftoppm names files slide-1.png, slide-2.png ... — rename to slide_001.png
    pngs = sorted(out_dir.glob("slide-*.png"))
    renamed = []
    for p in pngs:
        try:
            n = int(p.stem.split("-")[-1])
            new = out_dir / f"slide_{n:03d}.png"
            p.replace(new)
            renamed.append(new.name)
        except (ValueError, OSError):
            continue
    return renamed


def _render_pdf_with_pypdfium2(pdf_path: Path, out_dir: Path) -> list[str]:
    """Render PDF pages to PNG using pypdfium2 (fallback when Poppler unavailable)."""
    try:
        from aws_quick_work.qw_core.pdf import render_pages, get_page_count
    except ImportError:
        print("  [warn] pypdfium2 not available for PDF rendering", file=sys.stderr)
        return []

    try:
        # Render one page at a time to preserve correct page numbering even if some fail.
        # render_pages can skip failed pages, which shifts indices. By requesting each
        # page individually, we can name files by the actual page number.
        page_count = get_page_count(str(pdf_path))
        renamed = []
        for page_num in range(1, min(page_count, 100) + 1):
            try:
                # scale=1.67 at 96 DPI base ≈ 160 DPI (close to pdftoppm's 120 but sharper)
                images, _ = render_pages(str(pdf_path), pages=[page_num], scale=1.67, max_pages=1)
                if images:
                    out_path = out_dir / f"slide_{page_num:03d}.png"
                    out_path.write_bytes(images[0])
                    renamed.append(out_path.name)
            except (OSError, RuntimeError, ValueError):
                # Skip this page but continue with correct numbering
                continue
        return renamed
    except (ImportError, OSError, RuntimeError, ValueError) as e:
        print(f"  [warn] pypdfium2 rendering failed: {e}", file=sys.stderr)
        return []


def render_previews(pptx_path: Path, out_dir: Path) -> list[str]:
    """Use LibreOffice to convert pptx -> pdf, then render pdf -> pngs.

    PDF rendering fallback chain:
    1. pdftoppm (Poppler) - if available
    2. pypdfium2 - bundled Python package fallback
    """
    # Check LibreOffice availability first
    if not _has_libreoffice():
        print("  [warn] LibreOffice not found - slide previews will be skipped", file=sys.stderr)
        print("  [hint] Install LibreOffice for full preview support: https://www.libreoffice.org/download/", file=sys.stderr)
        return []

    out_dir.mkdir(parents=True, exist_ok=True)
    work = out_dir.parent / "_preview_work"
    work.mkdir(exist_ok=True)
    pdf_target = work / (pptx_path.stem + ".pdf")

    # Convert PPTX to PDF using LibreOffice
    try:
        soffice = shutil.which("soffice") or shutil.which("libreoffice")
        if soffice is None:
            raise FileNotFoundError("LibreOffice (soffice/libreoffice) not found in PATH")
        subprocess.run(
            [soffice, "--headless", "--convert-to", "pdf",
             "--outdir", str(work), str(pptx_path)],
            check=True, capture_output=True, timeout=180,
        )
    except (subprocess.SubprocessError, FileNotFoundError, OSError) as e:
        print(f"  [warn] LibreOffice conversion failed: {e}", file=sys.stderr)
        if "Operation not permitted" in str(e) or "Sandbox" in str(e):
            print("  [hint] Running in sandbox - use extract_brand_kit tool instead of run_python for full functionality", file=sys.stderr)
        shutil.rmtree(work, ignore_errors=True)
        return []

    if not pdf_target.exists():
        shutil.rmtree(work, ignore_errors=True)
        return []

    # Render PDF to PNGs - try pdftoppm first, fall back to pypdfium2
    if _has_pdftoppm():
        renamed = _render_pdf_with_pdftoppm(pdf_target, out_dir)
    else:
        print("  [info] pdftoppm not found, using pypdfium2 for PDF rendering", file=sys.stderr)
        renamed = _render_pdf_with_pypdfium2(pdf_target, out_dir)

    shutil.rmtree(work, ignore_errors=True)
    return renamed


# ---------------------------------------------------------------------------
# Style synthesis (tokens + observed colors/fonts)
# ---------------------------------------------------------------------------

def synthesize_tokens_and_observations(slides: list[dict[str, Any]],
                                       theme: dict[str, Any]) -> dict[str, Any]:
    color_counter: Counter[str] = Counter()
    font_counter: Counter[str] = Counter()
    font_sizes: defaultdict[str, set[float]] = defaultdict(set)
    font_weights: defaultdict[str, set[int]] = defaultdict(set)

    explicit_font_counter: Counter[str] = Counter()
    for rec in slides:
        for item in rec["content_inventory"]:
            if item.get("fill"):
                color_counter[item["fill"]] += 1
            for run in item.get("runs", []):
                if run.get("color") and not run.get("_color_fallback"):
                    color_counter[run["color"]] += 1
                if run.get("font"):
                    font_counter[run["font"]] += 1
                    if not run.get("_font_fallback"):
                        explicit_font_counter[run["font"]] += 1
                    if run.get("size_pt"):
                        font_sizes[run["font"]].add(round(run["size_pt"], 1))
                    font_weights[run["font"]].add(700 if run.get("bold") else 400)
        if rec.get("background", {}).get("color"):
            color_counter[rec["background"]["color"]] += 1

    observed_colors = [
        {"hex": c, "occurrences": n}
        for c, n in color_counter.most_common()
    ]
    observed_fonts = [
        {
            "name": f,
            "occurrences": n,
            "weights_seen": sorted(font_weights[f]),
            "sizes_seen_pt": sorted(font_sizes[f]),
        }
        for f, n in font_counter.most_common()
    ]

    # Token synthesis: use luminance + saturation to assign roles.
    # Saturated colors -> primary/accent. Desaturated -> dark/light/neutral.
    def _hsl(hex_color: str) -> tuple[float, float, float]:
        h = hex_color.lstrip("#")
        r, g, b = int(h[0:2], 16) / 255, int(h[2:4], 16) / 255, int(h[4:6], 16) / 255
        mx, mn = max(r, g, b), min(r, g, b)
        L = (mx + mn) / 2
        if mx == mn:
            return (0.0, 0.0, L)
        d = mx - mn
        S = d / (2 - mx - mn) if L > 0.5 else d / (mx + mn)
        if mx == r:
            H = ((g - b) / d + (6 if g < b else 0)) / 6
        elif mx == g:
            H = ((b - r) / d + 2) / 6
        else:
            H = ((r - g) / d + 4) / 6
        return (H, S, L)

    SAT_THRESHOLD = 0.20  # below this is considered a neutral/grey

    ranked: list[str] = [str(c["hex"]) for c in observed_colors]

    # Dark and light first — luminance based, ignoring saturation (some dark
    # 'neutrals' like #111827 have a slight blue tint).
    color_dark = next((c for c in ranked if _hsl(c)[2] < 0.20), None)
    color_light = next((c for c in ranked if _hsl(c)[2] > 0.90), None)

    used = {color_dark, color_light}
    remaining = [c for c in ranked if c not in used]
    saturated = [c for c in remaining if _hsl(c)[1] >= SAT_THRESHOLD]
    desaturated = [c for c in remaining if _hsl(c)[1] < SAT_THRESHOLD]

    color_neutral = next((c for c in desaturated
                          if 0.3 <= _hsl(c)[2] <= 0.75), None)
    # primary: most-occurring saturated color in the mid-luminance range
    color_primary = next((c for c in saturated
                          if 0.15 <= _hsl(c)[2] <= 0.65), None)
    color_accent = next((c for c in saturated
                         if c != color_primary
                         and 0.35 <= _hsl(c)[2] <= 0.85), None)
    # Final fallbacks
    if color_primary is None:
        color_primary = next((c for c in remaining), None)

    # Theme color fallbacks when observation-based synthesis yields null
    theme_colors = theme.get("colors", {})
    if color_light is None:
        lt1 = theme_colors.get("lt1")
        if lt1:
            color_light = normalize_hex(lt1)
    if color_neutral is None:
        for key in ("dk2", "lt2"):
            val = theme_colors.get(key)
            if val:
                color_neutral = normalize_hex(val)
                break
    if color_dark is None:
        dk1 = theme_colors.get("dk1")
        if dk1:
            color_dark = normalize_hex(dk1)

    # Fonts: use explicitly-set fonts (not theme fallbacks) to determine the real brand fonts.
    theme_major = theme["fonts"].get("major_latin") or ""
    theme_minor = theme["fonts"].get("minor_latin") or ""
    # Rank by explicit usage (fonts the template author deliberately set)
    explicit_names = [f for f, _ in explicit_font_counter.most_common()]
    all_names = [f["name"] for f in observed_fonts if f.get("name")]
    top_explicit = explicit_names[0] if explicit_names else None

    _MONO_HINTS = ("mono", "courier", "consolas", "menlo", "fira code", "source code",
                   "jetbrains", "lucida console", "cascadia")

    def _is_mono(name: str) -> bool:
        return any(h in name.lower() for h in _MONO_HINTS)

    # Heading: prefer theme major if explicitly used; otherwise top explicit non-mono font
    if theme_major and theme_major in explicit_names and not _is_mono(theme_major):
        font_heading = theme_major
    elif top_explicit and not _is_mono(top_explicit):
        font_heading = top_explicit
    else:
        non_mono = [f for f in explicit_names if not _is_mono(f)]
        font_heading = non_mono[0] if non_mono else (theme_major or (all_names[0] if all_names else None))

    # Body: prefer theme minor if explicitly used; otherwise next non-mono font
    non_mono_explicit = [f for f in explicit_names if not _is_mono(f) and f != font_heading]
    if theme_minor and theme_minor in explicit_names and not _is_mono(theme_minor):
        font_body = theme_minor
    elif non_mono_explicit:
        font_body = non_mono_explicit[0]
    else:
        font_body = font_heading or theme_minor

    tokens = {
        "color_primary": color_primary,
        "color_accent": color_accent,
        "color_dark": color_dark,
        "color_light": color_light,
        "color_neutral": color_neutral,
        "font_heading": font_heading,
        "font_body": font_body,
        "base_unit_pt": 8,
    }
    return {
        "observed_colors": observed_colors,
        "observed_fonts": observed_fonts,
        "tokens": tokens,
    }


def synthesize_text_styles(slides: list[dict[str, Any]]) -> dict[str, dict[str, Any]]:
    """Aggregate text styles by role. Pick the most common (font, size, bold, color)
    for each role observed."""
    per_role: defaultdict[str, Counter] = defaultdict(Counter)
    for rec in slides:
        for item in rec["content_inventory"]:
            if item["kind"] != "text":
                continue
            role = item.get("role", "body")
            for run in item.get("runs", []):
                key = (run.get("font"), run.get("size_pt"),
                       bool(run.get("bold")), run.get("color"))
                if any(k for k in key):
                    per_role[role][key] += 1
    styles: dict[str, dict[str, Any]] = {}
    for role, counter in per_role.items():
        (font, size_pt, bold, color), _ = counter.most_common(1)[0]
        styles[role] = {
            "font": font, "size_pt": size_pt, "bold": bold, "color": color,
        }
    return styles


# ---------------------------------------------------------------------------
# v2 synthesis: semantic colors, rounded scale, spacing scale, elevation,
# components, extended text styles
# ---------------------------------------------------------------------------

def synthesize_semantic_colors(slides: list[dict[str, Any]],
                               tokens: dict[str, Any]) -> dict[str, str]:
    """Pick on-* colors by finding the most common text color used on each
    token-colored fill, and generate *-container colors as tints of the token."""
    # text_color_on_fill[fill_hex] = Counter[text_color_hex]
    text_on_fill: defaultdict[str, Counter] = defaultdict(Counter)
    for rec in slides:
        bg_color = rec.get("background", {}).get("color")
        for item in rec["content_inventory"]:
            container_color = item.get("fill") or bg_color
            if not container_color:
                continue
            for run in item.get("runs", []):
                if run.get("color"):
                    text_on_fill[container_color][run["color"]] += 1

    out: dict[str, str] = {}
    role_to_key = {
        "color_primary": "on_primary",
        "color_accent":  "on_accent",
        "color_dark":    "on_dark",
        "color_light":   "on_light",
        "color_neutral": "on_neutral",
    }
    for token_key, on_key in role_to_key.items():
        bg = tokens.get(token_key)
        if not bg:
            continue
        # Prefer an observed pairing that passes minimum contrast (3:1);
        # fall back to whichever of light/dark wins by contrast
        candidates = [c for c in (tokens.get("color_light"), tokens.get("color_dark")) if c]
        observed = text_on_fill.get(bg)
        if observed:
            for best, _ in observed.most_common(5):
                if contrast_ratio(best, bg) >= 3.0:
                    out[on_key] = best
                    break
            else:
                picked = pick_on_color(bg, candidates)
                if picked:
                    out[on_key] = picked
        else:
            picked = pick_on_color(bg, candidates)
            if picked:
                out[on_key] = picked

    # *-container: lighter tints (factor 0.85) of primary and accent
    for token_key, container_key in (("color_primary", "primary_container"),
                                     ("color_accent", "accent_container")):
        base = tokens.get(token_key)
        if base:
            out[container_key] = tint(base, 0.85)

    return out


def synthesize_rounded_scale(slides: list[dict[str, Any]]) -> dict[str, str]:
    """Cluster observed corner radii into sm/md/lg + full when warranted."""
    radii: list[float] = []
    saw_full_pill = False
    for rec in slides:
        for item in rec["content_inventory"]:
            r = item.get("corner_radius_pt")
            if r is not None:
                radii.append(r)
                geom = item.get("geometry") or {}
                w, h = geom.get("w_emu") or 0, geom.get("h_emu") or 0
                if w and h:
                    smaller_pt = min(w, h) / EMU_PER_PT
                    if r >= smaller_pt * 0.45:
                        saw_full_pill = True

    out: dict[str, str] = {}
    if not radii:
        # No rounded shapes observed → emit sharp default
        out["sm"] = "0px"
        return out

    radii_sorted = sorted(radii)
    n = len(radii_sorted)
    median = radii_sorted[n // 2]
    if n >= 3:
        p25 = radii_sorted[n // 4]
        p75 = radii_sorted[(3 * n) // 4]
        if abs(p25 - p75) < 1.0:
            # All cluster around one value
            out["md"] = f"{round(median)}px"
        else:
            out["sm"] = f"{round(p25)}px"
            out["md"] = f"{round(median)}px"
            out["lg"] = f"{round(p75)}px"
    else:
        out["md"] = f"{round(median)}px"

    if saw_full_pill:
        out["full"] = "9999px"
    return out


def synthesize_spacing_scale(slides: list[dict[str, Any]],
                             slide_w_emu: int, slide_h_emu: int) -> dict[str, str]:
    """Infer a spacing scale by clustering the smallest gaps between adjacent
    content items across slides. Returns a 5-step (xs/sm/md/lg/xl) scale in px,
    assuming 1pt = 1.333px."""
    gaps_pt: list[float] = []
    for rec in slides:
        # Geometry for items that have it
        items = [it for it in rec["content_inventory"]
                 if it.get("geometry", {}).get("x_emu") is not None
                 and it.get("kind") != "shape"]
        # Sort by Y, then look at vertical gaps
        items_y = sorted(items, key=lambda it: it["geometry"].get("y_emu") or 0)
        for a, b in zip(items_y, items_y[1:]):
            a_bottom = (a["geometry"]["y_emu"] or 0) + (a["geometry"].get("h_emu") or 0)
            b_top = b["geometry"]["y_emu"] or 0
            gap_emu = b_top - a_bottom
            if 0 < gap_emu < slide_h_emu * 0.5:  # ignore huge gaps (whitespace between sections)
                gaps_pt.append(round(gap_emu / EMU_PER_PT, 1))
        # Horizontal gaps between items in the same horizontal band
        items_by_x = sorted(items, key=lambda it: it["geometry"].get("x_emu") or 0)
        for a, b in zip(items_by_x, items_by_x[1:]):
            a_right = (a["geometry"]["x_emu"] or 0) + (a["geometry"].get("w_emu") or 0)
            b_left = b["geometry"]["x_emu"] or 0
            gap_emu = b_left - a_right
            if 0 < gap_emu < slide_w_emu * 0.4:
                gaps_pt.append(round(gap_emu / EMU_PER_PT, 1))

    def pt_to_px(pt: float) -> str:
        return f"{int(round(pt * 1.333))}px"

    if not gaps_pt:
        return {"md": "16px"}

    gaps_sorted = sorted(gaps_pt)
    n = len(gaps_sorted)
    # Round each to the nearest 4pt to absorb noise, then take percentiles
    snapped = sorted(round(g / 4) * 4 for g in gaps_sorted)
    unique = sorted(set(snapped))
    out: dict[str, str] = {}
    if len(unique) >= 5:
        idxs = [0, n // 5, 2 * n // 5, 3 * n // 5, 4 * n // 5]
        keys = ["xs", "sm", "md", "lg", "xl"]
        for k, i in zip(keys, idxs):
            out[k] = pt_to_px(snapped[i])
    elif len(unique) >= 3:
        out["sm"] = pt_to_px(unique[0])
        out["md"] = pt_to_px(unique[len(unique) // 2])
        out["lg"] = pt_to_px(unique[-1])
    else:
        out["md"] = pt_to_px(unique[0])
    return out


def synthesize_elevation(slides: list[dict[str, Any]]) -> list[dict[str, Any]]:
    """Aggregate distinct shadow profiles into elevation levels, sorted by blur."""
    seen: dict[tuple, dict[str, Any]] = {}
    for rec in slides:
        for item in rec["content_inventory"]:
            sh = item.get("shadow")
            if not sh:
                continue
            # Round to coarse buckets so we collapse near-duplicates
            key = (round(sh["blur_pt"]), round(sh["y_pt"]), sh["color"])
            if key not in seen:
                seen[key] = dict(sh)
    levels = sorted(seen.values(), key=lambda s: s["blur_pt"])
    return [{"level": i + 1, **lv} for i, lv in enumerate(levels)]


def synthesize_extended_text_styles(slides: list[dict[str, Any]]) -> dict[str, dict[str, Any]]:
    """Build h1/h2/h3/body-md/body-sm/label-caps with weight, line-height, letter-spacing."""
    per_role: defaultdict[str, list] = defaultdict(list)
    for rec in slides:
        for item in rec["content_inventory"]:
            if item["kind"] != "text":
                continue
            role = item.get("role", "body")
            for run in item.get("runs", []):
                per_role[role].append(run)

    def _most_common(values: list) -> Any:
        c = Counter([v for v in values if v is not None])
        return c.most_common(1)[0][0] if c else None

    def _from_runs(runs: list) -> dict[str, Any] | None:
        if not runs:
            return None
        return {
            "font_family": _most_common([r.get("font") for r in runs]),
            "font_size_pt": _most_common([r.get("size_pt") for r in runs]),
            "font_weight": 700 if _most_common([r.get("bold") for r in runs]) else 400,
            "line_height": _most_common([r.get("line_height") for r in runs]),
            "letter_spacing_em": _most_common([r.get("letter_spacing_em") for r in runs]),
            "color": _most_common([r.get("color") for r in runs]),
        }

    # Title-role runs ordered by size → h1, h2, h3
    title_runs = per_role.get("title", [])
    title_sizes = sorted({r.get("size_pt") for r in title_runs if r.get("size_pt")}, reverse=True)

    out: dict[str, dict[str, Any]] = {}
    for hkey, sz in zip(("h1", "h2", "h3"), title_sizes[:3]):
        runs_at_size = [r for r in title_runs if r.get("size_pt") == sz]
        style = _from_runs(runs_at_size)
        if style:
            out[hkey] = {k: v for k, v in style.items() if v is not None}

    subtitle_style = _from_runs(per_role.get("subtitle", []))
    if subtitle_style and "h2" not in out:
        out["h2"] = {k: v for k, v in subtitle_style.items() if v is not None}

    body_style = _from_runs(per_role.get("body", []))
    if body_style:
        out["body_md"] = {k: v for k, v in body_style.items() if v is not None}

    cap_style = _from_runs(per_role.get("caption", []))
    if cap_style:
        out["body_sm"] = {k: v for k, v in cap_style.items() if v is not None}

    # label-caps: any text that is all uppercase in observed runs
    caps_candidates = []
    for runs in per_role.values():
        for r in runs:
            t = r.get("text", "") or ""
            if len(t) >= 3 and t.isupper():
                caps_candidates.append(r)
    if caps_candidates:
        cap_style = _from_runs(caps_candidates)
        if cap_style:
            out["label_caps"] = {k: v for k, v in cap_style.items() if v is not None}

    return out


def synthesize_components(slides: list[dict[str, Any]],
                          tokens: dict[str, Any],
                          semantic: dict[str, str],
                          rounded_scale: dict[str, str] | None = None) -> dict[str, dict[str, Any]]:
    """Find recurring shape+text pairs across slides and emit them as named components."""
    rounded_scale = rounded_scale or {}

    def _nearest_rounded_slot(radius_pt: float | None) -> str:
        if not radius_pt or not rounded_scale:
            return "0"
        # Parse the rounded slot values to pt (1pt = 1.333px → pt = px / 1.333)
        slots = []
        for k, v in rounded_scale.items():
            if isinstance(v, str) and v.endswith("px"):
                try:
                    slot_px = float(v[:-2])
                    slot_pt = slot_px / 1.333
                    slots.append((k, slot_pt))
                except ValueError:
                    continue
        if not slots:
            return "0"
        slots.sort(key=lambda kv: abs(kv[1] - radius_pt))
        return slots[0][0]
    # Match shapes that have a fill AND lie near (overlap with) a text item;
    # cluster by (fill, text_color, text_size_band, rounded?, geometry_size_band).
    clusters: defaultdict[tuple, list] = defaultdict(list)

    def _size_band_emu(v: int | None) -> int:
        return round((v or 0) / 100_000)

    for rec in slides:
        for item in rec["content_inventory"]:
            # We're looking for "container" elements: shapes OR text-bearing
            # shapes that have a fill (e.g., rounded-rect buttons with text inside)
            if not item.get("fill"):
                continue
            geom = item.get("geometry") or {}
            # Slide-sized rectangles are backgrounds, not components — skip
            w = geom.get("w_emu") or 0
            h = geom.get("h_emu") or 0
            if w * h > 0 and w > 10_000_000 and h > 5_000_000:
                continue

            text_color = None
            text_size = None

            if item["kind"] == "text" and item.get("runs"):
                # Text lives inside this same shape (CTA button pattern)
                text_color = item["runs"][0].get("color")
                text_size = item["runs"][0].get("size_pt")
            elif item["kind"] == "shape":
                # Find a text item that visually sits inside this shape
                for other in rec["content_inventory"]:
                    if other is item or other["kind"] != "text":
                        continue
                    og = other.get("geometry") or {}
                    if (og.get("x_emu") is not None and geom.get("x_emu") is not None
                            and og["x_emu"] >= geom["x_emu"]
                            and og["x_emu"] + (og.get("w_emu") or 0) <= geom["x_emu"] + (geom.get("w_emu") or 1)
                            and og["y_emu"] >= geom["y_emu"]
                            and og["y_emu"] + (og.get("h_emu") or 0) <= geom["y_emu"] + (geom.get("h_emu") or 1)):
                        if other.get("runs"):
                            text_color = other["runs"][0].get("color")
                            text_size = other["runs"][0].get("size_pt")
                        break
            else:
                continue

            key = (
                item["fill"],
                text_color,
                round((text_size or 0) / 4) * 4 if text_size else None,
                bool(item.get("corner_radius_pt")),
                _size_band_emu(geom.get("w_emu")),
                _size_band_emu(geom.get("h_emu")),
            )
            clusters[key].append(item)

    out: dict[str, dict[str, Any]] = {}
    primary = tokens.get("color_primary")
    accent = tokens.get("color_accent")
    neutral = tokens.get("color_neutral")
    light = tokens.get("color_light")

    name_counter = 0
    for key, items in clusters.items():
        if len(items) < 2:
            continue  # need recurrence to count as a component
        fill, text_color, text_size_band, rounded, _, _ = key
        # Name it
        if fill == primary:
            name = "cta-primary"
        elif fill == accent:
            name = "cta-accent"
        elif fill == neutral or fill == light:
            name = "card"
        else:
            name_counter += 1
            name = f"component-{name_counter}"

        # If this name already exists, suffix it
        base_name = name
        suffix = 2
        while name in out:
            name = f"{base_name}-{suffix}"
            suffix += 1

        # Use the radius observed on at least one instance to pick a rounded slot
        observed_radii = [it.get("corner_radius_pt") for it in items
                          if it.get("corner_radius_pt") is not None]
        rounded_slot = "0"
        if observed_radii:
            rounded_slot = _nearest_rounded_slot(
                sum(observed_radii) / len(observed_radii)
            )

        comp: dict[str, Any] = {
            "background": fill,
            "rounded": rounded_slot,
            "instances": len(items),
        }
        if text_color:
            comp["text_color"] = text_color
        comp["padding"] = "12px 24px"  # observed padding extraction is unreliable; ship a sane default
        out[name] = comp

    return out


def _aggregate_table_styles(slides: list[dict[str, Any]]) -> dict[str, Any]:
    """Aggregate table styling across all slides into a component summary."""
    all_styles: list[dict[str, Any]] = []
    for rec in slides:
        for item in rec.get("content_inventory", []):
            if item.get("kind") == "table" and item.get("table_style"):
                all_styles.append(item["table_style"])

    if not all_styles:
        return {}

    # Pick the most common pattern as the canonical table style
    # Use the first table with a header style as representative
    canonical = all_styles[0]
    for ts in all_styles:
        if ts.get("header_row_style"):
            canonical = ts
            break

    result: dict[str, Any] = {
        "count": len(all_styles),
        "canonical": canonical,
    }

    # Collect all observed style IDs
    style_ids = [ts["style_id"] for ts in all_styles if ts.get("style_id")]
    if style_ids:
        result["style_ids"] = list(set(style_ids))

    return result


def _extract_list_styles(prs: Any) -> dict[str, Any]:
    """Extract bullet/list style definitions from slide layouts.

    Returns level definitions (character, font, margins, indent) from the
    first layout that defines bullet styles.
    """
    import lxml.etree as ET
    import re

    ns_a = "http://schemas.openxmlformats.org/drawingml/2006/main"

    for layout in prs.slide_layouts:
        layout_xml = ET.tostring(layout._element, pretty_print=False).decode()
        if "buChar" not in layout_xml and "buAutoNum" not in layout_xml:
            continue

        # Find the placeholder with bullet definitions
        for ph in layout.placeholders:
            ph_xml = ET.tostring(ph._element, pretty_print=False).decode()
            if "buChar" not in ph_xml and "buAutoNum" not in ph_xml:
                continue

            levels: list[dict[str, Any]] = []
            lvl_matches = re.findall(
                r'<a:lvl(\d)pPr([^>]*)>(.*?)</a:lvl\dpPr>',
                ph_xml, re.DOTALL)

            for lvl_num, attrs, content in lvl_matches:
                level: dict[str, Any] = {"level": int(lvl_num)}

                char = re.findall(r'buChar char="([^"]+)"', content)
                if char:
                    level["bullet_char"] = char[0]
                font = re.findall(r'buFont typeface="([^"]+)"', content)
                if font:
                    level["bullet_font"] = font[0]

                marL = re.findall(r'marL="(\d+)"', attrs)
                if marL:
                    level["margin_left_emu"] = int(marL[0])
                indent = re.findall(r'indent="(-?\d+)"', attrs)
                if indent:
                    level["indent_emu"] = int(indent[0])

                sz_pct = re.findall(r'buSzPct val="(\d+)"', content)
                if sz_pct:
                    level["bullet_size_pct"] = int(sz_pct[0]) / 1000

                clr = re.findall(r'srgbClr val="([A-Fa-f0-9]{6})"', content)
                if clr:
                    level["bullet_color"] = f"#{clr[0]}"

                levels.append(level)

            if levels:
                return {
                    "source_layout": layout.name,
                    "levels": levels,
                }

    return {}


def _build_icon_catalog(slides: list[dict[str, Any]]) -> list[dict[str, Any]]:
    """Build a catalog of SVG icons paired with their text labels.

    Only includes icons from "icon grid" slides (5+ SVGs on the same slide)
    to filter out decorative/data-viz SVGs. Pairs each icon with the nearest
    text label below it.
    """
    # First pass: count SVG icons per slide to find icon grid slides
    svg_per_slide: dict[int, int] = {}
    for rec in slides:
        items = rec.get("content_inventory", [])
        count = sum(1 for it in items if it.get("is_svg_icon"))
        if count >= 5:
            svg_per_slide[rec["index"]] = count

    if not svg_per_slide:
        return []

    icons: dict[str, dict[str, Any]] = {}

    for rec in slides:
        if rec["index"] not in svg_per_slide:
            continue
        items = rec.get("content_inventory", [])
        svg_items = [it for it in items if it.get("is_svg_icon") and it.get("asset_filename")]
        text_items = [it for it in items if it.get("kind") == "text" and it.get("text_preview")]

        for svg in svg_items:
            fn = svg["asset_filename"]
            if fn in icons:
                continue
            sg = svg.get("geometry", {})
            sx = sg.get("x_emu") or 0
            sy = sg.get("y_emu") or 0
            sw = sg.get("w_emu") or 0
            sh = sg.get("h_emu") or 0
            icon_cx = sx + sw // 2
            icon_bottom = sy + sh

            # Find the closest text item below this icon (within 1.5x icon height)
            best_label = None
            best_dist = float("inf")
            for txt in text_items:
                tg = txt.get("geometry", {})
                tx = tg.get("x_emu") or 0
                ty = tg.get("y_emu") or 0
                tw = tg.get("w_emu") or 0
                text_cx = tx + tw // 2
                if ty >= icon_bottom and (ty - icon_bottom) < sh * 2:
                    h_dist = abs(text_cx - icon_cx)
                    v_dist = ty - icon_bottom
                    if h_dist < sw * 1.5:
                        dist = h_dist + v_dist
                        if dist < best_dist:
                            best_dist = dist
                            best_label = txt.get("text_preview", "").strip()

            if best_label:
                icons[fn] = {
                    "filename": fn,
                    "label": best_label,
                    "slide": rec["index"],
                }

    return sorted(icons.values(), key=lambda x: x.get("label", ""))


# ---------------------------------------------------------------------------
# Design guidance extraction (from instructional/styleguide slides)
# ---------------------------------------------------------------------------

_GUIDANCE_CATEGORIES = {
    "photography": ["photograph", "photo", "imagery", "visual narrative"],
    "icons": ["icon", "icon usage", "decorative use"],
    "charts": ["chart", "flat graphics", "3d effects", "data viz", "organization chart"],
    "typography": ["typeface", "font", "type family", "headline", "body text", "system backup"],
    "color": ["color", "palette", "accent", "balance", "midnight blue", "canvas"],
    "layout": ["grid", "positioning", "sizing", "alignment", "guides"],
    "general": [],
}


def _categorize_guidance(text: str) -> str:
    text_lower = text.lower()
    for cat, keywords in _GUIDANCE_CATEGORIES.items():
        if cat == "general":
            continue
        if any(kw in text_lower for kw in keywords):
            return cat
    return "general"


# ---------------------------------------------------------------------------
# Language-based guidance detection patterns
# ---------------------------------------------------------------------------
# Rules are text-based guidance that a human wrote into the template.
# We detect them using language patterns (no LLM needed):
# 1. Prescriptive phrases: "must be", "should include", "always"
# 2. Imperative verbs at sentence start: "Lead with...", "Use only..."
# 3. Conditional guidance: "If you...", "When you...", "Before you..."

_IMPERATIVE_VERBS = frozenset([
    "lead", "start", "begin", "open", "use", "include", "make", "write",
    "ensure", "verify", "check", "confirm", "review", "approve", "update",
    "keep", "maintain", "follow", "apply", "add", "avoid", "limit",
    "focus", "highlight", "emphasize", "reference", "cite", "mention",
    "describe", "explain", "specify", "provide", "consider", "think",
    "remember", "note", "try", "aim", "strive", "select", "choose",
])

_PRESCRIPTIVE_PHRASES = [
    " must ", " should ", "needs to", "has to", "have to",
    "always ", "never ", "ensure that", "make sure", "be sure to",
    "it is important", "it is essential", "it is critical",
    "is required", "is recommended", "is expected", "is preferred",
    "first,", "second,", "third,", "finally,", "lastly,",
    "before you", "after you", "when you", "if you",
    "do not ", "don't ", "avoid ", "refrain from",
    "the goal is", "the purpose is", "the intent is",
    "for best results", "for clarity", "for consistency",
    "best for", "best when", "only for", "only when",
]


def _has_guidance_language(text: str) -> bool:
    """Detect if text contains human-written guidance using language patterns."""
    text_lower = text.lower()

    # Check for prescriptive phrases
    if any(phrase in text_lower for phrase in _PRESCRIPTIVE_PHRASES):
        return True

    # Check for imperative verb at sentence start
    words = text_lower.split()
    if words:
        first_word = words[0].strip("0123456789.)-:\"'")
        if first_word in _IMPERATIVE_VERBS:
            return True

    return False


def _extract_design_guidance(slides: list[dict[str, Any]]) -> list[dict[str, Any]]:
    """Extract text-based design guidance from ALL slides.

    Scans every slide (including hidden) for guidance text using:
    1. Category keywords (photography, typography, color, icons, etc.)
    2. Language patterns (imperative verbs, prescriptive phrases)

    Does NOT rely on slide purpose classification - scans all text directly.

    Filters out:
    - Operational instructions (font installation, IT support)
    - Placeholder text (lorem ipsum, "goes here")
    - Icon grid slides (captured separately)
    - Very short or very long text
    """
    # Skip patterns - operational/placeholder content
    _SKIP_KEYWORDS = [
        "it support", "download the font", "right-click",
        "read & delete before using", "lorem ipsum",
        "placeholder text", "click to add", "insert text here",
    ]

    # Placeholder markers to skip
    _PLACEHOLDER_MARKERS = [
        "goes here", "placeholder text", "lorem ipsum",
        "chart title", "add title", "add text", "click to add",
        "type here", "enter text", "sample text",
    ]

    guidance: list[dict[str, Any]] = []
    seen_texts: set[str] = set()

    for rec in slides:
        items = rec.get("content_inventory", [])
        slide_idx = rec.get("index", 0)

        # Skip icon grid slides (already captured in icon_catalog)
        svg_count = sum(1 for it in items if it.get("is_svg_icon"))
        if svg_count >= 5:
            continue

        # Collect all text from the slide
        slide_texts: list[tuple[str, str]] = []  # (text, role)
        for item in items:
            if item.get("kind") != "text":
                continue
            role = item.get("role", "")
            runs = item.get("runs", [])
            text = " ".join(r.get("text", "") for r in runs).strip()
            if text and len(text) >= 15:
                slide_texts.append((text, role))

        # Check each text block for guidance patterns
        for text, role in slide_texts:
            text_lower = text.lower()

            # Skip footer unless it's substantial guidance
            if role == "footer" and len(text) < 50:
                continue

            # Skip operational/placeholder content
            if any(skip in text_lower for skip in _SKIP_KEYWORDS):
                continue
            if any(m in text_lower for m in _PLACEHOLDER_MARKERS):
                continue

            # Check for guidance patterns:
            # 1. Category keywords
            has_category = any(
                kw in text_lower
                for kws in _GUIDANCE_CATEGORIES.values()
                for kw in kws if kw
            )

            # 2. Language patterns (imperative verbs, prescriptive phrases)
            has_language = _has_guidance_language(text)

            if not (has_category or has_language):
                continue

            # Deduplicate by first 80 chars
            dedup_key = text[:80].lower()
            if dedup_key in seen_texts:
                continue
            seen_texts.add(dedup_key)

            # Categorize and add
            category = _categorize_guidance(text)
            guidance.append({
                "category": category,
                "title": None,  # Could extract from slide title if needed
                "text": text[:500],
                "slide": slide_idx,
            })

    return guidance


def _extract_design_guidance_legacy(slides: list[dict[str, Any]]) -> list[dict[str, Any]]:
    """DEAD CODE - kept for reference only. Do not call.

    This older approach relied on slide purpose classification, which missed
    guidance on slides not classified as "instructional". The implementation
    was gutted but the structure is retained for reference. Use
    _extract_design_guidance() instead.
    """
    # NOTE: This function intentionally returns [] - the code that built
    # guidance entries was removed. See git history for original implementation.
    _SKIP_KEYWORDS = ["it support", "download the font", "right-click",
                      "read & delete before using"]

    guidance: list[dict[str, Any]] = []
    seen_texts: set[str] = set()

    for rec in slides:
        purpose = rec.get("purpose", "")
        items = rec.get("content_inventory", [])

        svg_count = sum(1 for it in items if it.get("is_svg_icon"))
        if svg_count >= 5:
            continue

        slide_texts: list[str] = []
        for item in items:
            if item.get("kind") != "text":
                continue
            if item.get("role") == "footer":
                continue
            runs = item.get("runs", [])
            text = " ".join(r.get("text", "") for r in runs).strip()
            if text:
                slide_texts.append(text)

        full_text = " ".join(slide_texts).lower()

        if any(kw in full_text for kw in _SKIP_KEYWORDS):
            continue

        has_guidance = (
            purpose == "instructional"
            or any(kw in full_text for kws in _GUIDANCE_CATEGORIES.values()
                   for kw in kws if kw)
            or _has_guidance_language(" ".join(slide_texts))
        )
        if not has_guidance:
            continue

        _PLACEHOLDER_MARKERS = ["goes here", "placeholder text", "lorem ipsum",
                                "chart title"]
        title_parts = []
        body_parts = []
        caption_parts = []
        for item in items:
            if item.get("kind") != "text":
                continue
            role = item.get("role", "")
            runs = item.get("runs", [])
            text = " ".join(r.get("text", "") for r in runs).strip()
            if not text or len(text) < 10:
                continue
            if any(m in text.lower() for m in _PLACEHOLDER_MARKERS):
                continue
            if role == "caption":
                caption_parts.append(text)
            elif role in ("title", "subtitle"):
                title_parts.append(text)
            elif role == "body":
                body_parts.append(text)
            elif role == "footer" and len(text) > 40:
                body_parts.append(text)

        substantive_captions = [c for c in caption_parts if len(c) > 30]
        short_captions = [c for c in caption_parts if len(c) <= 30]

        if not body_parts and substantive_captions:
            body_parts = substantive_captions
            caption_parts = short_captions
        elif substantive_captions:
            body_parts.extend(substantive_captions)
            caption_parts = short_captions

    return guidance


def _aggregate_chart_styles(slides: list[dict[str, Any]]) -> dict[str, Any]:
    """Aggregate chart styles across all slides into a component summary."""
    chart_types: list[str] = []
    all_colors: list[str] = []
    all_scheme_refs: list[str] = []

    for rec in slides:
        for item in rec.get("content_inventory", []):
            cs = item.get("chart_style")
            if not cs:
                continue
            ct = cs.get("chart_type")
            if ct and ct not in chart_types:
                chart_types.append(ct)
            for c in cs.get("colors", []):
                if c not in all_colors:
                    all_colors.append(c)
            for s in cs.get("scheme_refs", []):
                if s not in all_scheme_refs:
                    all_scheme_refs.append(s)

    if not chart_types:
        return {"color_sequence": []}

    return {
        "chart_types": chart_types,
        "color_sequence": all_colors[:8],
        "scheme_refs": all_scheme_refs[:8],
    }


def synthesize_v2_block(slides: list[dict[str, Any]], tokens: dict[str, Any],
                        slide_w_emu: int, slide_h_emu: int) -> dict[str, Any]:
    """Assemble all v2 additive fields."""
    semantic = synthesize_semantic_colors(slides, tokens)
    rounded = synthesize_rounded_scale(slides)
    spacing = synthesize_spacing_scale(slides, slide_w_emu, slide_h_emu)
    elevation = synthesize_elevation(slides)
    extended_text = synthesize_extended_text_styles(slides)
    components = synthesize_components(slides, tokens, semantic, rounded)
    return {
        "semantic_colors": semantic,
        "text_styles_extended": extended_text,
        "rounded": rounded,
        "spacing": spacing,
        "elevation": elevation,
        "components_v2": components,
    }


# ---------------------------------------------------------------------------
# Master chrome extraction
# ---------------------------------------------------------------------------

def extract_master_chrome(prs: Any, theme_colors: dict[str, str | None],
                          slide_w_emu: int, slide_h_emu: int) -> dict[str, Any]:
    """Extract recurring decorative elements from the slide master.

    Captures the header bar, content background, logo, description text,
    slide number, and footer for documentation in the style guide.
    """
    master = prs.slide_masters[0]
    shapes = list(master.shapes)

    header_height_emu = 0
    content_bg_color: str | None = None
    header_bg_color: str | None = None
    logo: dict[str, Any] | None = None
    header_text: list[dict[str, Any]] = []
    footer_text: list[dict[str, Any]] = []

    # Find the large content-area rectangle (largest shape that doesn't start at y=0)
    for shape in shapes:
        if shape.shape_type == MSO_SHAPE_TYPE.AUTO_SHAPE:
            geom = _shape_geometry(shape)
            w = geom.get("w_emu") or 0
            h = geom.get("h_emu") or 0
            y = geom.get("y_emu") or 0
            if w >= slide_w_emu * 0.9 and h >= slide_h_emu * 0.7 and y > 0:
                header_height_emu = y
                content_bg_color = _shape_fill_hex(shape, theme_colors)
                break

    if not header_height_emu:
        header_height_emu = 0

    # Determine header background color. The master background reference usually
    # resolves to lt1 or dk1. Check the bgRef schemeClr.
    bg_el = master.background._element
    _ns = {'a': 'http://schemas.openxmlformats.org/drawingml/2006/main',
            'p': 'http://schemas.openxmlformats.org/presentationml/2006/main'}
    bg_ref = bg_el.find('.//p:bgRef', _ns)
    if bg_ref is not None:
        scheme_clr = bg_ref.find('a:schemeClr', _ns)
        if scheme_clr is not None:
            val = scheme_clr.get('val', '')
            scheme_to_theme = {
                'bg1': 'lt1', 'bg2': 'lt2', 'tx1': 'dk1', 'tx2': 'dk2',
                'dk1': 'dk1', 'lt1': 'lt1', 'dk2': 'dk2', 'lt2': 'lt2',
                'accent1': 'accent1', 'accent2': 'accent2',
                'accent3': 'accent3', 'accent4': 'accent4',
                'accent5': 'accent5', 'accent6': 'accent6',
            }
            theme_key = scheme_to_theme.get(val)
            if theme_key:
                header_bg_color = theme_colors.get(theme_key)

    # Classify shapes by zone
    for shape in shapes:
        geom = _shape_geometry(shape)
        y = geom.get("y_emu") or 0
        h = geom.get("h_emu") or 0

        # Logo (picture in header area)
        if shape.shape_type == MSO_SHAPE_TYPE.PICTURE and y < header_height_emu:
            try:
                blip = shape._element.find(
                    './/{http://schemas.openxmlformats.org/drawingml/2006/main}blip')
                if blip is not None:
                    embed_id = blip.get(
                        '{http://schemas.openxmlformats.org/officeDocument/2006/relationships}embed')
                    rel = master.part.rels[embed_id]
                    media_filename = Path(str(rel.target_partname)).name
                    logo = {
                        "asset_filename": media_filename,
                        "x_inches": round(emu_to_inches(geom["x_emu"] or 0) or 0.0, 2),
                        "y_inches": round(emu_to_inches(geom["y_emu"] or 0) or 0.0, 2),
                        "w_inches": round(emu_to_inches(geom["w_emu"] or 0) or 0.0, 2),
                        "h_inches": round(emu_to_inches(geom["h_emu"] or 0) or 0.0, 2),
                    }
            except Exception:
                pass
            continue

        # Text shapes
        if shape.has_text_frame:
            text = shape.text_frame.text.strip() if shape.text_frame else ""
            if not text:
                continue
            entry = {
                "text": text,
                "x_inches": round(emu_to_inches(geom["x_emu"] or 0) or 0.0, 2),
                "y_inches": round(emu_to_inches(geom["y_emu"] or 0) or 0.0, 2),
                "w_inches": round(emu_to_inches(geom["w_emu"] or 0) or 0.0, 2),
                "h_inches": round(emu_to_inches(geom["h_emu"] or 0) or 0.0, 2),
            }
            # Font info from first run
            try:
                para = shape.text_frame.paragraphs[0]
                if para.runs:
                    run = para.runs[0]
                    if run.font.name:
                        entry["font"] = run.font.name
                    if run.font.size:
                        entry["size_pt"] = round(run.font.size.pt, 1)
                    if run.font.color and run.font.color.rgb:
                        entry["color"] = normalize_hex(str(run.font.color.rgb))
            except Exception:
                pass

            if header_height_emu and y < header_height_emu:
                if "‹#›" in text or "‹#›" in text:
                    entry["role"] = "slide_number"
                else:
                    entry["role"] = "description"
                header_text.append(entry)
            elif y > slide_h_emu * 0.9:
                entry["role"] = "footer"
                footer_text.append(entry)

    # Deduplicate (some masters have identical shapes repeated)
    def _dedup(items: list[dict]) -> list[dict]:
        seen: set[tuple] = set()
        out = []
        for item in items:
            key = (item.get("text"), item.get("x_inches"), item.get("y_inches"))
            if key not in seen:
                seen.add(key)
                out.append(item)
        return out

    header_text = _dedup(header_text)
    footer_text = _dedup(footer_text)

    result: dict[str, Any] = {}

    if header_height_emu:
        result["header"] = {
            "height_inches": round(emu_to_inches(header_height_emu) or 0.0, 2),
            "background_color": header_bg_color,
            "items": header_text,
        }
        if logo:
            result["header"]["logo"] = logo

    if content_bg_color:
        result["content_area"] = {
            "y_inches": round(emu_to_inches(header_height_emu) or 0.0, 2),
            "background_color": content_bg_color,
        }

    if footer_text:
        result["footer"] = {
            "items": footer_text,
        }

    return result


# ---------------------------------------------------------------------------
# Layout extraction
# ---------------------------------------------------------------------------

def extract_layouts(prs: Any) -> list[dict[str, Any]]:
    layouts = []
    for i, layout in enumerate(prs.slide_layouts, start=1):
        phs = []
        for ph in layout.placeholders:
            geom = _shape_geometry(ph)
            try:
                ph_type = str(ph.placeholder_format.type)
            except Exception:
                ph_type = "unknown"
            phs.append({"type": ph_type, **geom})
        layouts.append({
            "id": f"layout_{i}",
            "name": layout.name or f"Layout {i}",
            "placeholders": phs,
        })
    return layouts


# ---------------------------------------------------------------------------
# Style guide markdown
# ---------------------------------------------------------------------------

def render_style_guide(design_spec: dict[str, Any], slide_index: dict[str, Any]) -> str:
    t = design_spec["tokens"]
    lines = ["# Style Guide", "", "_Generated by pptx-design-extractor._", ""]
    lines.append("## Brand tokens")
    lines.append("")
    lines.append("| Token | Value |")
    lines.append("|---|---|")
    for k, v in t.items():
        lines.append(f"| `{k}` | `{v}` |")
    lines.append("")
    lines.append("## Theme colors")
    lines.append("")
    lines.append("| Slot | Hex |")
    lines.append("|---|---|")
    for k, v in design_spec["theme"]["colors"].items():
        lines.append(f"| `{k}` | `{v}` |")
    lines.append("")
    lines.append("## Theme fonts")
    lines.append("")
    for k, v in design_spec["theme"]["fonts"].items():
        if v:
            lines.append(f"- **{k}**: {v}")
    lines.append("")
    lines.append("## Text styles (observed)")
    lines.append("")
    lines.append("| Role | Font | Size | Bold | Color |")
    lines.append("|---|---|---|---|---|")
    for role, s in design_spec["text_styles"].items():
        lines.append(f"| {role} | {s.get('font')} | {s.get('size_pt')} | {s.get('bold')} | {s.get('color')} |")
    lines.append("")
    # Master chrome section
    chrome = design_spec.get("master_chrome", {})
    if chrome:
        lines.append("## Master chrome (inherited slide decorations)")
        lines.append("")
        if "header" in chrome:
            hdr = chrome["header"]
            lines.append(f"**Header bar**: height {hdr['height_inches']}in, "
                         f"background `{hdr.get('background_color', 'N/A')}`")
            if "logo" in hdr:
                lg = hdr["logo"]
                lines.append(f"  - Logo: `{lg['asset_filename']}` at "
                             f"({lg['x_inches']}, {lg['y_inches']}) "
                             f"size {lg['w_inches']}x{lg['h_inches']}in")
            for item in hdr.get("items", []):
                lines.append(f"  - {item.get('role', 'text')}: \"{item['text']}\" "
                             f"at ({item['x_inches']}, {item['y_inches']})")
        if "content_area" in chrome:
            ca = chrome["content_area"]
            lines.append(f"**Content area**: starts at y={ca['y_inches']}in, "
                         f"background `{ca['background_color']}`")
        if "footer" in chrome:
            for item in chrome["footer"].get("items", []):
                lines.append(f"**Footer**: \"{item['text']}\" "
                             f"at ({item['x_inches']}, {item['y_inches']})")
        lines.append("")

    # Chart styles
    charts = design_spec.get("components", {}).get("charts", {})
    if charts.get("chart_types"):
        lines.append("## Chart styles")
        lines.append("")
        lines.append(f"**Types used**: {', '.join(charts['chart_types'])}")
        if charts.get("color_sequence"):
            lines.append(f"**Color sequence**: {', '.join(f'`{c}`' for c in charts['color_sequence'])}")
        if charts.get("scheme_refs"):
            lines.append(f"**Scheme refs**: {', '.join(charts['scheme_refs'])}")
        lines.append("")

    # Table styles
    tables = design_spec.get("components", {}).get("tables", {})
    if tables.get("canonical"):
        lines.append("## Table styles")
        lines.append("")
        canonical = tables["canonical"]
        lines.append(f"**Tables found**: {tables.get('count', 1)}")
        if tables.get("style_ids"):
            lines.append(f"**Style IDs**: {', '.join(f'`{s}`' for s in tables['style_ids'])}")
        banding = canonical.get("banding", {})
        banding_flags = [k for k, v in banding.items() if v]
        if banding_flags:
            lines.append(f"**Banding**: {', '.join(banding_flags)}")
        header = canonical.get("header_row_style", {})
        if header:
            parts = []
            if header.get("fill"):
                parts.append(f"fill `{header['fill']}`")
            text = header.get("text", {})
            if text.get("bold"):
                parts.append("bold")
            if text.get("size_pt"):
                parts.append(f"{text['size_pt']}pt")
            if text.get("color"):
                parts.append(f"color `{text['color']}`")
            if text.get("font"):
                parts.append(f"font \"{text['font']}\"")
            if text.get("cap"):
                parts.append(f"cap={text['cap']}")
            if text.get("letter_spacing_pt"):
                parts.append(f"spacing={text['letter_spacing_pt']}pt")
            if parts:
                lines.append(f"**Header row**: {', '.join(parts)}")
            if header.get("vertical_align"):
                lines.append(f"**Header vertical align**: {header['vertical_align']}")
            hborders = header.get("borders", {})
            if hborders:
                border_parts = []
                for side, b in hborders.items():
                    w = b.get("width_pt", "")
                    c = b.get("color", "")
                    border_parts.append(f"{side}: {w}pt {f'`{c}`' if c else ''}")
                lines.append(f"**Header borders**: {'; '.join(border_parts)}")
        body = canonical.get("body_row_style", {})
        if body:
            parts = []
            if body.get("fill"):
                parts.append(f"fill `{body['fill']}`")
            text = body.get("text", {})
            if text.get("size_pt"):
                parts.append(f"{text['size_pt']}pt")
            if text.get("color"):
                parts.append(f"color `{text['color']}`")
            if text.get("font"):
                parts.append(f"font \"{text['font']}\"")
            if text.get("cap"):
                parts.append(f"cap={text['cap']}")
            if text.get("letter_spacing_pt"):
                parts.append(f"spacing={text['letter_spacing_pt']}pt")
            if parts:
                lines.append(f"**Body row**: {', '.join(parts)}")
            bborders = body.get("borders", {})
            if bborders:
                border_parts = []
                for side, b in bborders.items():
                    w = b.get("width_pt", "")
                    c = b.get("color", "")
                    border_parts.append(f"{side}: {w}pt {f'`{c}`' if c else ''}")
                lines.append(f"**Body borders**: {'; '.join(border_parts)}")
        alt = canonical.get("alt_row_style", {})
        if alt and alt.get("fill"):
            lines.append(f"**Alternate row fill**: `{alt['fill']}`")
        margins = header.get("margins_pt") or body.get("margins_pt")
        if margins:
            lines.append(f"**Cell padding**: L={margins.get('left', 0):.1f}pt "
                         f"R={margins.get('right', 0):.1f}pt "
                         f"T={margins.get('top', 0):.1f}pt "
                         f"B={margins.get('bottom', 0):.1f}pt")
        lines.append("")

    # List/bullet styles
    lists = design_spec.get("components", {}).get("lists", {})
    if lists.get("levels"):
        lines.append("## Bullet styles")
        lines.append("")
        lines.append(f"Source layout: \"{lists['source_layout']}\"")
        lines.append("")
        lines.append("| Level | Char | Font | Margin | Indent |")
        lines.append("|---|---|---|---|---|")
        for lvl in lists["levels"]:
            char = lvl.get("bullet_char", "")
            font = lvl.get("bullet_font", "(inherited)")
            margin = f"{lvl['margin_left_emu'] / 914400:.2f}in" if "margin_left_emu" in lvl else ""
            indent = f"{lvl['indent_emu'] / 914400:.2f}in" if "indent_emu" in lvl else ""
            lines.append(f"| {lvl['level']} | {char} | {font} | {margin} | {indent} |")
        lines.append("")

    # Icon catalog
    icons = design_spec.get("icon_catalog", [])
    if icons:
        lines.append("## Icon catalog")
        lines.append("")
        lines.append(f"{len(icons)} SVG icons available in `assets/`:")
        lines.append("")
        lines.append("| File | Label |")
        lines.append("|---|---|")
        for ic in icons:
            label = ic.get("label") or "(unlabeled)"
            lines.append(f"| `{ic['filename']}` | {label} |")
        lines.append("")

    # Design guidance
    guidance = design_spec.get("design_guidance", [])
    if guidance:
        lines.append("## Design guidance")
        lines.append("")
        by_cat: dict[str, list] = {}
        for g in guidance:
            cat = g.get("category", "general")
            by_cat.setdefault(cat, []).append(g)
        for cat, items in by_cat.items():
            lines.append(f"### {cat.title()}")
            for item in items:
                title = item.get("title")
                if title:
                    lines.append(f"- **{title}**: {item['text'][:200]}")
                else:
                    lines.append(f"- {item['text'][:200]}")
            lines.append("")

    lines.append("## Slide inventory")
    lines.append("")
    lines.append("| # | Purpose | Layout | Preview |")
    lines.append("|---|---|---|---|")
    for s in slide_index["slides"]:
        lines.append(f"| {s['index']} | {s['purpose']} | {s['layout_name']} | `{s['preview']}` |")
    lines.append("")
    return "\n".join(lines)


# ---------------------------------------------------------------------------
# Slide summary helper
# ---------------------------------------------------------------------------

def _build_slide_summary(rec: dict[str, Any]) -> dict[str, Any]:
    """Build a compact summary for slide_index.json UI consumption."""
    inventory = rec.get("content_inventory", [])
    bg = rec.get("background", {"kind": "default"})

    # Simplify background for summary
    bg_summary: dict[str, Any] = {"kind": bg.get("kind", "default")}
    if bg.get("kind") == "solid":
        bg_summary["color"] = bg.get("color")
    elif bg.get("kind") == "gradient":
        bg_summary["colors"] = bg.get("colors", [s.get("color") for s in bg.get("stops", [])])
    elif bg.get("kind") == "image":
        bg_summary["asset_filename"] = bg.get("asset_filename")

    # Object counts
    tables = sum(1 for i in inventory if i.get("kind") == "table")
    charts = sum(1 for i in inventory if i.get("kind") == "chart")
    images = sum(1 for i in inventory if i.get("kind") == "image")

    # Content items (compact per-item summaries)
    content_items: list[dict[str, Any]] = []
    for item in inventory:
        kind = item.get("kind")
        if kind == "text":
            role = item.get("role", "body")
            preview = item.get("text_preview", "")[:60]
            if preview:
                content_items.append({"kind": "text", "role": role, "preview": preview})
        elif kind == "table":
            struct = item.get("table_structure", {})
            style = item.get("table_style", {})
            entry: dict[str, Any] = {
                "kind": "table",
                "rows": struct.get("rows", style.get("dimensions", {}).get("rows", 0)),
                "cols": struct.get("cols", style.get("dimensions", {}).get("cols", 0)),
                "has_header": struct.get("has_header_row", bool(style.get("banding", {}).get("first_row"))),
            }
            if style.get("banding", {}).get("horz_banding"):
                entry["style_hint"] = "banded"
            content_items.append(entry)
        elif kind == "chart":
            struct = item.get("chart_structure", {})
            style = item.get("chart_style", {})
            entry = {
                "kind": "chart",
                "chart_type": struct.get("chart_type", style.get("chart_type", "unknown")),
                "series": struct.get("series_count", style.get("series_count", 0)),
                "categories": struct.get("category_count", 0),
            }
            content_items.append(entry)
        elif kind == "image":
            content_items.append({
                "kind": "image",
                "filename": item.get("asset_filename", ""),
                "is_svg": item.get("is_svg_icon", False),
            })

    # Detect image-based visual backgrounds: OOXML bg is plain solid but
    # large images at low z-order act as the visual background
    if bg.get("kind") == "solid" and images > 0:
        for idx, item in enumerate(inventory):
            if item.get("kind") != "image":
                continue
            geom = item.get("geometry", {})
            w = geom.get("w_emu", 0)
            h = geom.get("h_emu", 0)
            # If an image is in the first 3 z-order positions and covers >40% of slide area
            # (estimated as 18288000 x 10287000 for widescreen), flag it
            if idx < 3 and w * h > 0.40 * 18288000 * 10287000:
                bg_summary["has_image_bg"] = True
                break

    return {
        "background": bg_summary,
        "objects": {"tables": tables, "charts": charts, "images": images},
        "colors_used": rec.get("style_fingerprint", {}).get("colors_used", []),
        "content_items": content_items,
    }


# ---------------------------------------------------------------------------
# LLM-based classification validation
# ---------------------------------------------------------------------------

VALID_PURPOSES = [
    "title_slide",
    "section_divider",
    "content_bullets",
    "content_flow",
    "content_grid",
    "content_icons",
    "data_chart",
    "data_table",
    "image_focus",
    "closing",
    "instructional",
    "quote",
    "comparison",
    "other",
]

VALIDATION_PROMPT = """You are reviewing slide classifications for a PowerPoint template.

For each slide you have:
1. A rendered IMAGE (ground truth — judge primarily from this)
2. A text hint with the current label, layout, prominent text, and objects

Valid purposes:
- title_slide: Cover/title slides (company name, presentation title)
- section_divider: Section breaks, chapter openers, agenda/contents slides, slides with large section numbers (01, 02, etc.)
- content_bullets: Standard content with bullet points
- content_flow: Items in linear arrangement (timelines, process steps)
- content_grid: 2D grid layouts (2x2 features, team members, icon grids with text around them, two-column layouts)
- content_icons: Icon-driven layouts where repeated icon+label pairs ARE the structure (e.g., 4 icons in a row each with a caption below). NOT for slides that merely contain some icons.
- data_chart: Chart visualizations (bar, pie, line, donut) — even if built from shapes
- data_table: Slides where a data table is the primary content
- image_focus: Image-dominant slides (full-bleed photo, product showcase)
- closing: End slides (thank you, Q&A, contact)
- instructional: Template usage guides
- quote: Single prominent quotation with attribution
- comparison: Side-by-side comparison of options (vs., pros/cons, before/after)
- other: Doesn't fit any category

Key classification rules:
- A slide with a large standalone number (01-99) + placeholder text = section_divider (numbered section opener)
- content_icons is ONLY for slides where icons ARE the repeating structural element. A grid with icons in the center is content_grid, not content_icons.
- Charts built from shapes (bars, segments with percentages) = data_chart

Hints for this batch:
{slides_text}

For each slide needing correction, output: slide_number|correct_purpose|brief_reason
If all correct, output: ALL_CORRECT"""

# Admin-mode extension: adds when_to_use (always) and rule validation (when rules exist)
ADMIN_PROMPT_EXTENSION_BASE = """

---
ADDITIONAL TASK (Admin Mode):

**when_to_use**: Based on the template's overall design and slide content you've seen, write ONE short sentence describing when to use this template.
Examples: "Use for quarterly business reviews and executive presentations." or "Use for product launch announcements."

After the classification corrections section, add:
---
WHEN_TO_USE: <your one-sentence description>
---"""

ADMIN_PROMPT_EXTENSION_WITH_RULES = """

---
ADDITIONAL TASKS (Admin Mode):

1. **when_to_use**: Based on the template's overall design and slide content you've seen, write ONE short sentence describing when to use this template.
   Examples: "Use for quarterly business reviews and executive presentations." or "Use for product launch announcements."

2. **rules**: Review these extracted guidance texts and identify which are REAL template rules vs false positives.
   A real rule is explicit guidance written BY the template author FOR people using the template.

   Extracted guidance:
   {guidance_texts}

   For each rule that is a FALSE POSITIVE (not real guidance), output: REMOVE_RULE|rule_index|reason
   For rules that should be RECATEGORIZED, output: RECATEGORIZE|rule_index|new_category (content or visual)

After the classification corrections section, add:
---
WHEN_TO_USE: <your one-sentence description>
RULE_CHANGES:
<corrections or "NONE">
---"""


def _build_slide_hint(rec: dict[str, Any]) -> str:
    """Build a rich text hint for a slide: label, layout, big text, objects, body text.

    Unlike the old version which filtered out short tokens (<=2 chars), this version
    preserves large text regardless of length — a "01" at 48pt is highly diagnostic
    for section dividers, while a "01" at 12pt in body text is noise. The size threshold
    (>=24pt) captures titles and section markers while excluding fine print.
    """
    idx = rec["index"]
    purpose = rec["purpose"]
    layout = rec.get("layout_ref", {}).get("name", "")

    # Separate big text (>=24pt) from body text
    big_texts: list[str] = []
    body_texts: list[str] = []

    for item in rec.get("content_inventory", []):
        if item.get("kind") != "text":
            continue
        for run in item.get("runs", []):
            t = run.get("text", "").strip()
            if not t:
                continue
            size = run.get("size_pt") or 0
            if size >= 24:
                big_texts.append(f"{t}@{int(size)}pt")
            elif len(t) > 2:
                body_texts.append(t)

    # Count objects by kind
    kinds: dict[str, int] = {}
    for item in rec.get("content_inventory", []):
        k = item.get("kind", "unknown")
        kinds[k] = kinds.get(k, 0) + 1

    # Build output parts
    parts = [f"{idx}. [{purpose}]"]

    if layout:
        parts.append(f'layout="{layout}"')

    if big_texts:
        parts.append(f"big_text=[{', '.join(big_texts[:4])}]")

    obj_info = []
    if kinds.get("chart", 0) > 0:
        obj_info.append(f"charts={kinds['chart']}")
    if kinds.get("table", 0) > 0:
        obj_info.append(f"tables={kinds['table']}")
    if kinds.get("image", 0) > 0:
        obj_info.append(f"images={kinds['image']}")
    if kinds.get("shape", 0) > 0:
        obj_info.append(f"shapes={kinds['shape']}")
    if obj_info:
        parts.append(f"({', '.join(obj_info)})")

    body_preview = " | ".join(body_texts[:4])[:60]
    if body_preview:
        parts.append(f'"{body_preview}"')

    return " ".join(parts)


def _build_slide_text_for_validation(slide_records: list[dict[str, Any]]) -> str:
    """Build a text summary of all slides for LLM validation."""
    return "\n".join(_build_slide_hint(rec) for rec in slide_records)


def _compute_slide_signature(rec: dict[str, Any]) -> tuple[str, bool]:
    """Compute a structural signature for grouping similar slides.

    Returns (signature, has_section_number_pattern) where:
    - signature: string for grouping structurally identical slides
    - has_section_number_pattern: True if slide has a single large number (01-99)
      at >=40pt with placeholder body text (typical section divider pattern)
    """
    import re  # Import at call time to handle corrupted module state
    section_num_re = re.compile(r"^0?[1-9]\d?$")  # Matches "01", "1", "02", ..., "99"

    layout = rec.get("layout_ref", {}).get("name", "")

    # Extract big text pattern (normalize numbers to NN)
    big_pattern = []
    section_numbers = []
    for item in rec.get("content_inventory", []):
        if item.get("kind") != "text":
            continue
        for run in item.get("runs", []):
            t = run.get("text", "").strip()
            size = run.get("size_pt") or 0
            if size >= 24 and t:
                # Check for section number pattern (01-99 at large size)
                if size >= 40 and section_num_re.match(t):
                    section_numbers.append(t)
                # Normalize for signature
                if t.isdigit() or (len(t) == 2 and t[0] == "0" and t[1].isdigit()):
                    normalized = f"NN@{int(size)}pt"
                else:
                    normalized = f"{len(t)}ch@{int(size)}pt"
                big_pattern.append(normalized)

    # Count shapes
    shape_count = sum(1 for item in rec.get("content_inventory", []) if item.get("kind") == "shape")

    # Body text pattern (placeholder vs. real)
    body_texts = []
    for item in rec.get("content_inventory", []):
        if item.get("kind") != "text":
            continue
        for run in item.get("runs", []):
            t = run.get("text", "").strip().lower()
            size = run.get("size_pt") or 0
            if size < 40 and t and len(t) > 2:
                body_texts.append(t)

    # Check if body is mostly placeholders
    placeholder_keywords = {"add your", "your title", "your words", "keyword", "lorem"}
    placeholder_count = sum(1 for t in body_texts if any(kw in t for kw in placeholder_keywords))
    is_placeholder = len(body_texts) == 0 or placeholder_count >= len(body_texts) * 0.7

    # Section number pattern: exactly one big number + placeholder body
    has_section_pattern = len(section_numbers) == 1 and is_placeholder

    sig = f"{layout}|{','.join(sorted(big_pattern))}|shapes={shape_count}|placeholder={is_placeholder}"
    return sig, has_section_pattern


def _enforce_group_consistency(
    slide_records: list[dict[str, Any]],
    corrections: dict[int, str],
) -> dict[int, str]:
    """Enforce consistent labels for structurally identical slides.

    Groups slides by structural signature. For each group:
    1. Skip if any slide has a content-specific label (data_chart, data_table, quote, etc.)
       — these depend on actual content, not just structure.
    2. If any slide was labeled section_divider AND the group has section-number
       pattern (single large 01-99 + placeholders), apply section_divider to all.
    3. Otherwise, skip (don't force majority voting on non-section groups).

    Returns updated corrections dict with additional consistency fixes.
    """
    # Labels that depend on actual slide content, not structural similarity
    CONTENT_SPECIFIC_LABELS = {
        "data_chart", "data_table", "quote", "image_focus", "closing", "instructional"
    }

    # Compute signatures and group slides
    groups: dict[str, list[tuple[int, bool]]] = {}  # sig -> [(idx, has_section_pattern), ...]
    for rec in slide_records:
        sig, has_section_pattern = _compute_slide_signature(rec)
        idx = rec["index"]
        if sig not in groups:
            groups[sig] = []
        groups[sig].append((idx, has_section_pattern))

    updated = dict(corrections)

    for sig, members in groups.items():
        if len(members) < 2:
            continue

        indices = [idx for idx, _ in members]
        any_has_section_pattern = any(has_pat for _, has_pat in members)

        # Get current labels (after LLM corrections)
        labels = []
        for rec in slide_records:
            if rec["index"] in indices:
                label = corrections.get(rec["index"], rec["purpose"])
                labels.append((rec["index"], label))

        # Skip groups with content-specific labels — these shouldn't be homogenized
        if any(label in CONTENT_SPECIFIC_LABELS for _, label in labels):
            continue

        # Count labels
        label_counts: dict[str, int] = {}
        for _, label in labels:
            label_counts[label] = label_counts.get(label, 0) + 1

        # Only enforce consistency for section-number groups
        if not any_has_section_pattern:
            continue

        # Section-number slides where LLM labeled ANY as section_divider
        if "section_divider" in label_counts:
            target_label = "section_divider"
        else:
            # No section_divider label found — don't override
            continue

        # Apply target label to all slides in group if inconsistent
        for idx, current_label in labels:
            if current_label != target_label:
                updated[idx] = target_label
                reason = "section-number pattern" if any_has_section_pattern else "majority vote"
                print(f"  [consistency] slide {idx}: {current_label} -> {target_label} "
                      f"({reason}, group of {len(indices)} slides)")

    return updated


def _encode_slide_image(png_path: Path, max_dim: int = 768) -> tuple[str, str] | None:
    """Downscale a slide preview PNG and return (media_type, base64_data).

    Downscaling to ~max_dim on the long edge cuts image tokens roughly in half
    versus the full 120-DPI render while staying legible for classification.
    Returns None if the file is missing or cannot be encoded. Falls back to the
    raw PNG bytes if Pillow is unavailable.
    """
    if not png_path.exists():
        return None
    try:
        from io import BytesIO

        from PIL import Image

        with Image.open(png_path) as im:
            rgb = im.convert("RGB")
            rgb.thumbnail((max_dim, max_dim))
            buf = BytesIO()
            rgb.save(buf, format="JPEG", quality=85)
            return "image/jpeg", base64.b64encode(buf.getvalue()).decode("ascii")
    except Exception as e:
        print(f"  [warn] image encode failed for {png_path.name}: {type(e).__name__}: {e}",
              file=sys.stderr)
        try:
            return "image/png", base64.b64encode(png_path.read_bytes()).decode("ascii")
        except Exception:
            return None


def _parse_admin_response(text: str) -> dict[str, Any]:
    """Parse admin mode response to extract when_to_use and rule changes."""
    result: dict[str, Any] = {
        "when_to_use": None,
        "rule_removals": [],
        "rule_recats": [],
    }

    # Extract when_to_use - find line containing "WHEN_TO_USE" then get next non-empty line
    lines = text.split("\n")
    for i, line in enumerate(lines):
        if "WHEN_TO_USE" in line.upper():
            # If same line has content after colon, use it
            if ":" in line:
                after_colon = line.split(":", 1)[1].strip()
                if after_colon:
                    result["when_to_use"] = after_colon
                    break
            # Otherwise grab next non-empty, non-header line
            for j in range(i + 1, len(lines)):
                next_line = lines[j].strip()
                if next_line and not next_line.startswith("#") and not next_line.startswith("*"):
                    result["when_to_use"] = next_line
                    break
            break

    # Extract rule changes
    in_rule_section = False
    for line in text.split("\n"):
        if "RULE_CHANGES:" in line:
            in_rule_section = True
            continue
        if in_rule_section:
            if line.strip() == "---" or line.strip() == "NONE":
                break
            if line.startswith("REMOVE_RULE|"):
                parts = line.split("|")
                if len(parts) >= 2:
                    try:
                        result["rule_removals"].append(int(parts[1]))
                    except ValueError:
                        pass
            elif line.startswith("RECATEGORIZE|"):
                parts = line.split("|")
                if len(parts) >= 3:
                    try:
                        result["rule_recats"].append({
                            "index": int(parts[1]),
                            "category": parts[2].strip(),
                        })
                    except ValueError:
                        pass

    return result


def _parse_corrections(text: str) -> dict[int, str]:
    """Parse ``slide_num|purpose|reason`` lines into {index: purpose}."""
    corrections: dict[int, str] = {}
    for line in text.strip().split("\n"):
        line = line.strip()
        if not line or "|" not in line:
            continue
        parts = line.split("|")
        if len(parts) >= 2:
            try:
                slide_num = int(parts[0].strip())
            except ValueError:
                continue
            new_purpose = parts[1].strip()
            if new_purpose in VALID_PURPOSES:
                corrections[slide_num] = new_purpose
    return corrections


def validate_classifications_with_llm(
    slide_records: list[dict[str, Any]],
    previews_dir: Path | None = None,
    model_id: str = "us.anthropic.claude-haiku-4-5-20251001-v1:0",
    batch_size: int = 15,
    admin_mode: bool = False,
    design_guidance: list[dict[str, Any]] | None = None,
) -> tuple[dict[int, str], bool, dict[str, Any] | None]:
    """
    LLM validation for slide classifications using rendered images.

    Processes slides in batches, sending each batch's images plus text hints to
    Haiku for classification review. Cross-slide consistency is enforced by
    post-processing (_enforce_group_consistency), not by the LLM.

    When admin_mode=True, also extracts when_to_use and validates rules.

    Returns tuple of (corrections dict, success bool, admin_data or None).
    admin_data contains {'when_to_use': str, 'rule_removals': list, 'rule_recats': list}
    """
    try:
        from aws_quick_work.qw_core.clients.bedrock_runtime import get_bedrock_runtime_client
        from aws_quick_work.qw_core.clients.dataplane_headers import DataPlaneContext
        from aws_quick_work.qw_core.metrics.sources import BedrockCallSource
    except ImportError as ie:
        print(f"  [warn] Bedrock client import failed: {ie}, skipping LLM validation", file=sys.stderr)
        if "Sandbox" in str(ie) or "not allowed" in str(ie):
            print("  [hint] Running in sandbox - use extract_brand_kit tool instead of run_python for full functionality", file=sys.stderr)
        return {}, False, None

    try:
        client = get_bedrock_runtime_client(
            source=BedrockCallSource.SYSTEM,
            context=DataPlaneContext.USER_FOREGROUND,
        )
    except Exception as e:
        print(f"  [warn] LLM validation client init failed: {type(e).__name__}: {e}", file=sys.stderr)
        return {}, False, None

    corrections: dict[int, str] = {}
    admin_data: dict[str, Any] | None = None
    ran_any = False
    image_count = 0

    # Build admin extension if needed
    admin_extension = ""
    if admin_mode:
        if design_guidance:
            guidance_texts = "\n".join(
                f"{i}. [{g.get('category', 'content')}] {g.get('text', '')[:200]}"
                for i, g in enumerate(design_guidance)
            )
            admin_extension = ADMIN_PROMPT_EXTENSION_WITH_RULES.format(guidance_texts=guidance_texts)
        else:
            # No rules to validate, but still ask for when_to_use
            admin_extension = ADMIN_PROMPT_EXTENSION_BASE

    for start in range(0, len(slide_records), batch_size):
        batch = slide_records[start:start + batch_size]
        hints = "\n".join(_build_slide_hint(rec) for rec in batch)
        prompt_text = VALIDATION_PROMPT.format(slides_text=hints)

        # Add admin extension only to first batch (when_to_use and rules are template-wide)
        if start == 0 and admin_extension:
            prompt_text += admin_extension

        content: list[dict[str, Any]] = [{"type": "text", "text": prompt_text}]

        for rec in batch:
            img = None
            if previews_dir is not None:
                img = _encode_slide_image(previews_dir / f"slide_{rec['index']:03d}.png")
            if img:
                image_count += 1
                content.append({"type": "text", "text": f"Image for slide {rec['index']}:"})
                content.append({
                    "type": "image",
                    "source": {"type": "base64", "media_type": img[0], "data": img[1]},
                })

        try:
            response = client.invoke_model(
                modelId=model_id,
                body=json.dumps({
                    "anthropic_version": "bedrock-2023-05-31",
                    "max_tokens": 1500 if admin_mode else 1000,
                    "messages": [{"role": "user", "content": content}],
                }),
            )
            result = json.loads(response["body"].read())
            text = result["content"][0]["text"].strip()
            ran_any = True

            # Parse admin data from first batch response
            if start == 0 and admin_mode:
                admin_data = _parse_admin_response(text)

            # Parse classification corrections (works for both modes)
            if "ALL_CORRECT" not in text.split("---")[0]:
                corrections.update(_parse_corrections(text.split("---")[0]))
        except Exception as e:
            print(f"  [warn] LLM validation batch {start // batch_size + 1} failed: "
                  f"{type(e).__name__}: {e}", file=sys.stderr)

    if ran_any:
        print(f"  [validate] reviewed {len(slide_records)} slides ({image_count} with images), "
              f"{len(corrections)} corrections")
        if admin_data:
            print(f"  [validate] admin mode: when_to_use={'yes' if admin_data.get('when_to_use') else 'no'}, "
                  f"rule_changes={len(admin_data.get('rule_removals', [])) + len(admin_data.get('rule_recats', []))}")
    return corrections, ran_any, admin_data


def apply_classification_corrections(
    slide_records: list[dict[str, Any]],
    corrections: dict[int, str],
) -> int:
    """Apply corrections to slide records. Returns number of corrections applied."""
    count = 0
    for rec in slide_records:
        idx = rec["index"]
        if idx in corrections:
            old = rec["purpose"]
            new = corrections[idx]
            rec["purpose"] = new
            print(f"  [validate] slide {idx}: {old} -> {new}")
            count += 1
    return count


# ---------------------------------------------------------------------------
# Driver
# ---------------------------------------------------------------------------

def build_pack(pptx_path: Path, out_dir: Path, *, render: bool = True, validate: bool = True, admin_mode: bool = False) -> dict[str, Any]:
    out_dir.mkdir(parents=True, exist_ok=True)
    (out_dir / "slides").mkdir(exist_ok=True)
    (out_dir / "assets").mkdir(exist_ok=True)
    (out_dir / "previews").mkdir(exist_ok=True)

    extraction_gaps: list[str] = []

    # 1. Theme
    theme = read_theme_from_pptx(pptx_path)
    theme_colors = {k: v for k, v in theme["colors"].items() if v}
    # Inject font names so run-level resolution can fall back to theme fonts
    theme_colors["__major_font__"] = theme["fonts"].get("major_latin")
    theme_colors["__minor_font__"] = theme["fonts"].get("minor_latin")

    # 2. Open with python-pptx
    prs = Presentation(str(pptx_path))
    slide_w_emu = int(prs.slide_width or 0)
    slide_h_emu = int(prs.slide_height or 0)

    # Aspect ratio guess
    ratio = slide_w_emu / slide_h_emu if slide_h_emu else 0
    if abs(ratio - 16/9) < 0.02:
        aspect = "16:9"
    elif abs(ratio - 4/3) < 0.02:
        aspect = "4:3"
    elif abs(ratio - 16/10) < 0.02:
        aspect = "16:10"
    else:
        aspect = f"{ratio:.3f}:1"

    # 3. Layouts (from master) + master chrome
    layouts = extract_layouts(prs)
    master_chrome = extract_master_chrome(prs, theme_colors, slide_w_emu, slide_h_emu)

    # 4. Slides - process ALL slides but track visibility
    # Hidden slides often contain template instructions/guidance
    slide_records: list[dict[str, Any]] = []
    all_slide_records: list[dict[str, Any]] = []  # Including hidden, for guidance extraction

    total_visible = sum(1 for slide in prs.slides if not _is_slide_hidden(slide))
    visible_idx = 0

    for original_idx, slide in enumerate(prs.slides, start=1):
        is_hidden = _is_slide_hidden(slide)

        if not is_hidden:
            visible_idx += 1
            display_idx = visible_idx
        else:
            display_idx = original_idx  # Use original index for hidden slides

        try:
            rec, _assets = _walk_slide(slide, display_idx, total_visible, theme_colors, slide_h_emu)
            rec["is_hidden"] = is_hidden
            rec["original_index"] = original_idx

            all_slide_records.append(rec)
            if not is_hidden:
                slide_records.append(rec)
        except Exception as e:
            extraction_gaps.append(f"slide_{original_idx}: walk failed: {e}")

    # 4a. Previews (rendered early so LLM validation can judge from the images).
    # The PNGs come from LibreOffice -> pdftoppm/pypdfium2 straight off the source
    # pptx, so they are independent of the rule extractor above.
    previews: list[str] = []
    if render:
        previews = render_previews(pptx_path, out_dir / "previews")
        if not previews:
            extraction_gaps.append("preview rendering failed or unavailable")

    # 4b. Extract design guidance early (needed for admin mode validation)
    design_guidance = _extract_design_guidance(all_slide_records)

    # 4c. LLM validation of classifications (optional but default on)
    llm_validated = False
    validation_mode = "none"  # "none", "text_only", or "with_images"
    validation_corrections = []
    admin_data: dict[str, Any] | None = None
    if validate and slide_records:
        has_preview_images = bool(previews)
        validation_mode_label = "with images" if has_preview_images else "text-only (no previews)"
        print(f"  [validate] Running LLM classification validation ({validation_mode_label})...")
        corrections, llm_validated, admin_data = validate_classifications_with_llm(
            slide_records,
            previews_dir=(out_dir / "previews") if previews else None,
            admin_mode=admin_mode,
            design_guidance=design_guidance if admin_mode else None,
        )
        if llm_validated:
            validation_mode = "with_images" if has_preview_images else "text_only"
            # Enforce consistency for structurally identical slides
            corrections = _enforce_group_consistency(slide_records, corrections)
            if corrections:
                count = apply_classification_corrections(slide_records, corrections)
                validation_corrections = [{"slide": k, "new_purpose": v} for k, v in corrections.items()]
                print(f"  [validate] Corrected {count} slide classifications")
            else:
                print("  [validate] All classifications confirmed")
        else:
            print("  [validate] LLM validation skipped or failed")

    # 5. Assets
    assets = extract_assets(pptx_path, out_dir / "assets")

    # 5b. Asset classification
    asset_classification = classify_assets(slide_records, slide_w_emu, slide_h_emu, prs)

    # 6. Tokens + observed colors/fonts + text styles
    synth = synthesize_tokens_and_observations(slide_records, theme)
    text_styles = synthesize_text_styles(slide_records)

    # 6b. v2 synthesis: semantic colors, rounded, spacing, elevation, components
    v2 = synthesize_v2_block(slide_records, synth["tokens"], slide_w_emu, slide_h_emu)

    # 6c. Aggregate table styles across all slides
    table_component = _aggregate_table_styles(slide_records)

    # 6c2. Extract list/bullet styles from layouts
    list_component = _extract_list_styles(prs)

    # 6d. Build icon catalog (SVG icons with labels)
    icon_catalog = _build_icon_catalog(slide_records)

    # 6e. Aggregate chart styles
    chart_component = _aggregate_chart_styles(slide_records)

    # (design_guidance was extracted earlier at step 4b for admin mode validation)
    # (Previews were rendered earlier at step 4a so LLM validation could use them.)

    # 6f. Apply admin mode rule filtering if available
    if admin_data:
        # Recategorize first (while original indices are still valid)
        for recat in admin_data.get("rule_recats", []):
            idx = recat.get("index", -1)
            if 0 <= idx < len(design_guidance):
                design_guidance[idx]["category"] = recat.get("category", design_guidance[idx].get("category"))
        # Then remove (indices reference original list positions)
        if admin_data.get("rule_removals"):
            removal_set = set(admin_data["rule_removals"])
            design_guidance = [g for i, g in enumerate(design_guidance) if i not in removal_set]

    # 8. design_spec.json
    design_spec = {
        "schema_version": SCHEMA_VERSION,
        "slide_size": {
            "width_emu": slide_w_emu,
            "height_emu": slide_h_emu,
            "aspect_ratio": aspect,
        },
        "theme": theme,
        "observed_colors": synth["observed_colors"],
        "observed_fonts": synth["observed_fonts"],
        "text_styles": text_styles,
        "layouts": layouts,
        "master_chrome": master_chrome,
        "components": {
            "tables": table_component,
            "lists": list_component,
            "shapes": {},
            "charts": chart_component,
        },
        "tokens": synth["tokens"],
        "icon_catalog": icon_catalog,
        "design_guidance": design_guidance,
        "when_to_use": admin_data.get("when_to_use") if admin_data else None,
        # v2 additive fields
        "semantic_colors": v2["semantic_colors"],
        "text_styles_extended": v2["text_styles_extended"],
        "rounded": v2["rounded"],
        "spacing": v2["spacing"],
        "elevation": v2["elevation"],
        "components_v2": v2["components_v2"],
    }

    # 9. slide_index.json
    by_purpose: defaultdict[str, list[int]] = defaultdict(list)
    for rec in slide_records:
        by_purpose[rec["purpose"]].append(rec["index"])

    # Detect template-wide background style
    slide_summaries = [_build_slide_summary(rec) for rec in slide_records]
    image_bg_count = sum(1 for s in slide_summaries if s["background"].get("has_image_bg"))
    if image_bg_count >= len(slide_records) * 0.5:
        background_style = "image_based"
    elif any(s["background"].get("kind") == "gradient" for s in slide_summaries):
        background_style = "gradient"
    else:
        background_style = "solid"

    slide_index = {
        "schema_version": SCHEMA_VERSION,
        "background_style": background_style,
        "llm_validated": llm_validated,
        "validation_mode": validation_mode,  # "none", "text_only", or "with_images"
        "validation_corrections": validation_corrections,
        "slides": [
            {
                "index": rec["index"],
                "slide_id": rec["slide_id"],
                "purpose": rec["purpose"],
                "layout_name": rec["layout_ref"]["name"],
                "record": f"slides/slide_{rec['index']:03d}.json",
                "preview": rec["preview"],
                "style_fingerprint_summary": {
                    "colors_used": rec["style_fingerprint"]["colors_used"],
                    "fonts_used": rec["style_fingerprint"]["fonts_used"],
                },
                "summary": summary,
            }
            for rec, summary in zip(slide_records, slide_summaries)
        ],
        "by_purpose": dict(by_purpose),
    }

    # 10. Per-slide records (strip internal markers before writing)
    for rec in slide_records:
        for item in rec.get("content_inventory", []):
            for run in item.get("runs", []):
                run.pop("_font_fallback", None)
                run.pop("_color_fallback", None)
        path = out_dir / "slides" / f"slide_{rec['index']:03d}.json"
        with open(path, "w", encoding="utf-8") as f:
            json.dump(rec, f, indent=2)

    # 11. Manifest
    manifest = {
        "schema_version": SCHEMA_VERSION,
        "source_filename": pptx_path.name,
        "source_path": str(pptx_path.absolute()),
        "source_sha256": sha256_of_file(pptx_path),
        "extracted_at": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
        "extractor_version": EXTRACTOR_VERSION,
        "slide_count": len(slide_records),
        "asset_count": len(assets),
        "preview_count": len(previews),
        "extraction_gaps": extraction_gaps,
    }

    # 12. Write top-level files
    with open(out_dir / "design_spec.json", "w", encoding="utf-8") as f:
        json.dump(design_spec, f, indent=2)
    with open(out_dir / "slide_index.json", "w", encoding="utf-8") as f:
        json.dump(slide_index, f, indent=2)
    with open(out_dir / "manifest.json", "w", encoding="utf-8") as f:
        json.dump(manifest, f, indent=2)
    with open(out_dir / "style_guide.md", "w", encoding="utf-8") as f:
        f.write(render_style_guide(design_spec, slide_index))

    # 12b. asset_index.json
    if asset_classification:
        by_category: defaultdict[str, list[str]] = defaultdict(list)
        for fn, info in asset_classification.items():
            by_category[info["category"]].append(fn)
        asset_index = {
            "schema_version": SCHEMA_VERSION,
            "total_assets": len(assets),
            "classified": len(asset_classification),
            "by_category": {cat: sorted(fns) for cat, fns in sorted(by_category.items())},
            "assets": {
                fn: {**info, "size_bytes": next(
                    (a["size_bytes"] for a in assets if a["filename"] == fn), None
                )}
                for fn, info in sorted(asset_classification.items())
            },
        }
        with open(out_dir / "asset_index.json", "w", encoding="utf-8") as f:
            json.dump(asset_index, f, indent=2)

    # 13. DESIGN.md (companion output, conforming to Google's DESIGN.md spec)
    try:
        from emit_design_md import render_design_md
        md = render_design_md(design_spec, slide_index, extraction_gaps)
        with open(out_dir / "DESIGN.md", "w", encoding="utf-8") as f:
            f.write(md)
    except Exception as e:
        extraction_gaps.append(f"DESIGN.md emission failed: {e}")
        manifest["extraction_gaps"] = extraction_gaps
        with open(out_dir / "manifest.json", "w", encoding="utf-8") as f:
            json.dump(manifest, f, indent=2)

    # 14. Restructure logos into logos/ folder
    logos_meta = []
    if asset_classification:
        try:
            asset_index_data = {
                "assets": {
                    fn: info for fn, info in asset_classification.items()
                },
                "by_category": {cat: sorted(fns) for cat, fns in by_category.items()},
            }
            logos_meta = restructure_logos(asset_index_data, out_dir / "assets", out_dir)
        except Exception as e:
            extraction_gaps.append(f"Logo restructure failed: {e}")

    # 15. template_meta.json (unified format) - admin mode only
    if admin_mode:
        try:
            write_template_meta(design_spec, slide_index, manifest, out_dir, logos_meta)
        except Exception as e:
            extraction_gaps.append(f"template_meta.json emission failed: {e}")

    # 16. Preserve source file (admin mode only)
    # Admin extractions keep the original pptx/potx for re-extraction and audit trail
    if admin_mode:
        try:
            source_dir = out_dir / "source"
            source_dir.mkdir(exist_ok=True)
            shutil.copy2(pptx_path, source_dir / pptx_path.name)
        except (OSError, shutil.SameFileError) as e:
            extraction_gaps.append(f"source file preservation failed: {e}")

    return manifest


def main() -> int:
    p = argparse.ArgumentParser(description="Extract a design pack from a .pptx/.potx template.")
    p.add_argument("pptx", help="Path to source .pptx or .potx")
    p.add_argument("out", help="Output directory for the design pack")
    p.add_argument("--no-render", action="store_true",
                   help="Skip slide preview rendering (faster, no soffice required)")
    args = p.parse_args()

    pptx_path = Path(args.pptx).resolve()
    out_dir = Path(args.out).resolve()
    if not pptx_path.exists():
        print(f"error: {pptx_path} does not exist", file=sys.stderr)
        return 2
    manifest = build_pack(pptx_path, out_dir, render=not args.no_render)
    print(f"pack written: {out_dir}")
    print(f"  slides: {manifest['slide_count']}")
    print(f"  assets: {manifest['asset_count']}")
    print(f"  previews: {manifest['preview_count']}")
    if manifest["extraction_gaps"]:
        print(f"  gaps: {len(manifest['extraction_gaps'])}")
        for g in manifest["extraction_gaps"]:
            print(f"    - {g}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
