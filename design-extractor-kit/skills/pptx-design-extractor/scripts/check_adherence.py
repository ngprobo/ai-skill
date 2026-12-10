"""check_adherence.py — audit a new .pptx against an existing design pack or external DESIGN.md.

Usage:
    python3 check_adherence.py <design-pack-dir> <new.pptx> [--out report.json]
    python3 check_adherence.py --against-design-md <DESIGN.md> <new.pptx> [--out report.json]

Compares every slide in the new .pptx against the spec at <design-pack-dir>
(or the YAML front matter of an external DESIGN.md file) and produces a JSON
adherence report. Adds WCAG AA contrast checking on every text-on-fill pair.
"""
from __future__ import annotations

import argparse
import json
import re
import sys
from pathlib import Path
from typing import Any

from pptx import Presentation

sys.path.insert(0, str(Path(__file__).resolve().parent))
from _ooxml import contrast_ratio, normalize_hex, read_theme_from_pptx, wcag_grade
from extract_design import _shape_fill_hex, _text_runs, _shape_kind, _slide_background


SCHEMA_VERSION = 2
WCAG_AA_NORMAL = 4.5
WCAG_AA_LARGE  = 3.0  # large text = 18pt+ regular or 14pt+ bold


def _approved_colors(spec: dict[str, Any]) -> set[str]:
    """Build the set of acceptable colors from the spec: theme colors + tokens
    + the top observed colors."""
    colors: set[str] = set()
    for v in spec.get("theme", {}).get("colors", {}).values():
        if v:
            colors.add(v)
    for k, v in spec.get("tokens", {}).items():
        if isinstance(v, str) and v.startswith("#"):
            colors.add(v)
    # The most common observed colors are de-facto brand colors
    for entry in spec.get("observed_colors", [])[:8]:
        colors.add(entry["hex"])
    return colors


def _approved_fonts(spec: dict[str, Any]) -> set[str]:
    fonts: set[str] = set()
    fs = spec.get("theme", {}).get("fonts", {})
    for v in fs.values():
        if v:
            fonts.add(v)
    for k in ("font_heading", "font_body"):
        v = spec.get("tokens", {}).get(k)
        if v:
            fonts.add(v)
    for entry in spec.get("observed_fonts", []):
        if entry.get("occurrences", 0) >= 2:
            fonts.add(entry["name"])
    return fonts


def _approved_sizes(spec: dict[str, Any]) -> set[float]:
    sizes: set[float] = set()
    for entry in spec.get("observed_fonts", []):
        for sz in entry.get("sizes_seen_pt", []):
            sizes.add(round(float(sz), 1))
    for style in spec.get("text_styles", {}).values():
        sz = style.get("size_pt")
        if sz is not None:
            sizes.add(round(float(sz), 1))
    return sizes


def check_slide(slide: Any, idx: int, spec: dict[str, Any],
                approved_colors: set[str], approved_fonts: set[str],
                approved_sizes: set[float], theme_colors: dict[str, str | None],
                check_contrast: bool = True) -> list[dict[str, Any]]:
    violations: list[dict[str, Any]] = []

    bg = _slide_background(slide, theme_colors)
    slide_bg_color = bg.get("color")
    if slide_bg_color and slide_bg_color not in approved_colors:
        violations.append({
            "slide": idx,
            "severity": "critical",
            "category": "color",
            "found": slide_bg_color,
            "expected_one_of": sorted(approved_colors),
            "where": "slide background",
            "fix_hint": "Use a color from the brand palette",
        })

    for shape in slide.shapes:
        kind = _shape_kind(shape)
        # Shape fill color
        fill = _shape_fill_hex(shape, theme_colors)
        if fill and fill not in approved_colors:
            violations.append({
                "slide": idx,
                "severity": "critical",
                "category": "color",
                "found": fill,
                "expected_one_of": sorted(approved_colors),
                "where": f"{kind} shape fill",
                "fix_hint": "Replace with an approved brand color",
            })
        # Determine the effective background for contrast checks on text inside this shape:
        # use shape fill if shape contains text, else slide background.
        local_bg = fill or slide_bg_color
        # Text runs
        if shape.has_text_frame:
            for run in _text_runs(shape, theme_colors):
                if run.get("font") and run["font"] not in approved_fonts:
                    violations.append({
                        "slide": idx,
                        "severity": "critical",
                        "category": "font",
                        "found": run["font"],
                        "expected_one_of": sorted(approved_fonts),
                        "where": f"text run: '{(run.get('text') or '')[:40]}'",
                        "fix_hint": "Switch to an approved font",
                    })
                if run.get("color") and run["color"] not in approved_colors:
                    violations.append({
                        "slide": idx,
                        "severity": "critical",
                        "category": "color",
                        "found": run["color"],
                        "expected_one_of": sorted(approved_colors),
                        "where": f"text color in: '{(run.get('text') or '')[:40]}'",
                        "fix_hint": "Use a color from the brand palette",
                    })
                if run.get("size_pt") is not None:
                    sz = round(float(run["size_pt"]), 1)
                    if approved_sizes and sz not in approved_sizes:
                        nearest = min(approved_sizes, key=lambda x: abs(x - sz))
                        if abs(nearest - sz) > 1.0:
                            violations.append({
                                "slide": idx,
                                "severity": "warning",
                                "category": "type_scale",
                                "found": f"{sz}pt",
                                "expected_one_of": [f"{s}pt" for s in sorted(approved_sizes)],
                                "where": f"text run: '{(run.get('text') or '')[:40]}'",
                                "fix_hint": f"Use nearest approved size: {nearest}pt",
                            })
                # WCAG contrast: text color on local background
                if check_contrast and run.get("color") and local_bg:
                    sz_val = float(run["size_pt"]) if run.get("size_pt") else 12.0
                    is_bold = bool(run.get("bold"))
                    large_text = sz_val >= 18.0 or (sz_val >= 14.0 and is_bold)
                    threshold = WCAG_AA_LARGE if large_text else WCAG_AA_NORMAL
                    ratio = contrast_ratio(run["color"], local_bg)
                    if ratio < threshold:
                        violations.append({
                            "slide": idx,
                            "severity": "warning" if ratio >= 3.0 else "critical",
                            "category": "contrast",
                            "found": f"{ratio}:1",
                            "expected_one_of": [f">= {threshold}:1 (WCAG AA)"],
                            "where": (f"text '{(run.get('text') or '')[:40]}' "
                                      f"({run['color']}) on background ({local_bg})"),
                            "fix_hint": ("Increase contrast — pick a darker text color or a "
                                         "lighter background"),
                        })
    return violations


def _build_category_feedback(violations: list[dict[str, Any]],
                             approved_colors: set[str],
                             approved_fonts: set[str],
                             approved_sizes: set[float],
                             spec: dict[str, Any]) -> dict[str, dict[str, Any]]:
    """Build per-category summary with actionable feedback for the fixing agent."""
    categories: dict[str, list[dict[str, Any]]] = {}
    for v in violations:
        cat = v["category"]
        categories.setdefault(cat, []).append(v)

    result: dict[str, dict[str, Any]] = {}
    all_cats = ["color", "font", "type_scale", "contrast"]
    for cat in all_cats:
        cat_violations = categories.get(cat, [])
        critical = sum(1 for v in cat_violations if v["severity"] == "critical")
        warning = sum(1 for v in cat_violations if v["severity"] == "warning")
        cat_score = max(0.0, 1.0 - 0.15 * critical - 0.05 * warning)

        feedback = ""
        if cat == "color" and cat_violations:
            off_colors = sorted(set(v["found"] for v in cat_violations))
            palette_list = sorted(approved_colors)[:6]
            palette_str = ", ".join(c if c.startswith("#") else f"#{c}" for c in palette_list)
            off_str = ", ".join(c if c.startswith("#") else f"#{c}" for c in off_colors[:5])
            feedback = (f"{len(cat_violations)} off-palette color(s) found: "
                        f"{off_str}. "
                        f"Replace with brand palette: {palette_str}.")
        elif cat == "font" and cat_violations:
            off_fonts = sorted(set(v["found"] for v in cat_violations))
            approved_str = ", ".join(sorted(approved_fonts)[:4])
            feedback = (f"{len(cat_violations)} off-brand font(s): "
                        f"{', '.join(off_fonts[:4])}. "
                        f"Use approved fonts: {approved_str}.")
        elif cat == "type_scale" and cat_violations:
            off_sizes = sorted(set(v["found"] for v in cat_violations))
            scale_str = ", ".join(f"{s}pt" for s in sorted(approved_sizes)[:8])
            feedback = (f"{len(cat_violations)} off-scale size(s): "
                        f"{', '.join(off_sizes[:5])}. "
                        f"Use approved type scale: {scale_str}.")
        elif cat == "contrast" and cat_violations:
            feedback = (f"{len(cat_violations)} low-contrast text instance(s). "
                        f"Increase text/background contrast to meet WCAG AA "
                        f"(4.5:1 normal, 3:1 large text).")
        elif not cat_violations:
            feedback = "All checks passed."

        result[cat] = {
            "score": round(cat_score, 3),
            "critical": critical,
            "warning": warning,
            "total_violations": len(cat_violations),
            "feedback": feedback,
        }
    return result


def _build_per_slide_report(all_violations: list[dict[str, Any]],
                            slide_count: int) -> list[dict[str, Any]]:
    """Build per-slide score and category breakdown."""
    per_slide: list[dict[str, Any]] = []
    for idx in range(1, slide_count + 1):
        slide_violations = [v for v in all_violations if v["slide"] == idx]
        # Category-level scoring per slide
        cat_scores: dict[str, float] = {}
        for cat in ["color", "font", "type_scale", "contrast"]:
            cat_v = [v for v in slide_violations if v["category"] == cat]
            critical = sum(1 for v in cat_v if v["severity"] == "critical")
            warning = sum(1 for v in cat_v if v["severity"] == "warning")
            cat_scores[cat] = round(max(0.0, 1.0 - 0.2 * critical - 0.1 * warning), 3)

        slide_score = round(
            max(0.0, 1.0
                - 0.1 * sum(1 for v in slide_violations if v["severity"] == "critical")
                - 0.02 * sum(1 for v in slide_violations if v["severity"] == "warning")),
            3
        )

        entry: dict[str, Any] = {
            "slide": idx,
            "score": slide_score,
            "categories": cat_scores,
            "violations": slide_violations,
        }
        # Only include fix_actions for slides that need fixing
        if slide_violations:
            actions: list[str] = []
            for v in slide_violations:
                actions.append(f"[{v['severity']}] {v['category']}: {v['fix_hint']} "
                               f"(found {v['found']} at {v['where']})")
            entry["fix_actions"] = actions
        per_slide.append(entry)
    return per_slide


def check_adherence(pack_dir: Path, pptx_path: Path) -> dict[str, Any]:
    spec_path = pack_dir / "design_spec.json"
    if not spec_path.exists():
        raise FileNotFoundError(f"design_spec.json not found in {pack_dir}")
    with open(spec_path, encoding="utf-8") as f:
        spec = json.load(f)

    approved_colors = _approved_colors(spec)
    approved_fonts = _approved_fonts(spec)
    approved_sizes = _approved_sizes(spec)

    theme = read_theme_from_pptx(pptx_path)
    theme_colors = {k: v for k, v in theme["colors"].items() if v}
    # Inject font names so theme-default text can resolve fonts
    theme_colors["__major_font__"] = theme["fonts"].get("major_latin")
    theme_colors["__minor_font__"] = theme["fonts"].get("minor_latin")

    prs = Presentation(str(pptx_path))
    all_violations: list[dict[str, Any]] = []
    for i, slide in enumerate(prs.slides, start=1):
        all_violations.extend(
            check_slide(slide, i, spec, approved_colors, approved_fonts,
                        approved_sizes, theme_colors)
        )

    counts = {"critical": 0, "warning": 0, "info": 0}
    for v in all_violations:
        counts[v["severity"]] = counts.get(v["severity"], 0) + 1

    score = max(0.0, 1.0 - 0.1 * counts["critical"]
                - 0.02 * counts["warning"] - 0.005 * counts["info"])

    slide_count = len(prs.slides)
    per_slide = _build_per_slide_report(all_violations, slide_count)
    category_summary = _build_category_feedback(
        all_violations, approved_colors, approved_fonts, approved_sizes, spec)

    return {
        "schema_version": SCHEMA_VERSION,
        "compared_against": "design_spec",
        "target": pptx_path.name,
        "summary": {**counts, "score": round(score, 3),
                    "violations_total": len(all_violations)},
        "category_summary": category_summary,
        "per_slide": per_slide,
        "violations": all_violations,
    }


# ---------------------------------------------------------------------------
# DESIGN.md mode
# ---------------------------------------------------------------------------

def parse_design_md_tokens(design_md_text: str) -> dict[str, Any]:
    """Parse the YAML front matter of a DESIGN.md file into a spec-like dict.
    Minimal hand-rolled YAML parsing — we only need colors, typography, rounded,
    and spacing — no need for PyYAML."""
    m = re.match(r"^---\s*\n(.*?)\n---\s*\n", design_md_text, re.DOTALL)
    if not m:
        raise ValueError("No YAML front matter found in DESIGN.md")
    yaml_text = m.group(1)
    return _parse_minimal_yaml(yaml_text)


def _parse_minimal_yaml(text: str) -> dict[str, Any]:
    """Two-level nested YAML parser sufficient for DESIGN.md token namespaces.
    Recognizes:
        key: value
        key:
          subkey: value
          subkey:
            subsubkey: value
    """
    root: dict[str, Any] = {}
    stack: list[tuple[int, dict]] = [(0, root)]

    def _strip_quotes(s: str) -> str:
        s = s.strip()
        if (s.startswith('"') and s.endswith('"')) or (s.startswith("'") and s.endswith("'")):
            return s[1:-1]
        return s

    for raw_line in text.splitlines():
        if not raw_line.strip() or raw_line.lstrip().startswith("#"):
            continue
        indent = len(raw_line) - len(raw_line.lstrip(" "))
        line = raw_line.strip()
        if ":" not in line:
            continue
        # Pop stack to current indent
        while len(stack) > 1 and indent <= stack[-1][0] - 2:
            stack.pop()
        # Re-resolve parent
        while len(stack) > 1 and indent < stack[-1][0]:
            stack.pop()

        key, _, value = line.partition(":")
        key = key.strip()
        value = value.strip()
        parent = stack[-1][1]
        if not value:
            new_dict: dict[str, Any] = {}
            parent[key] = new_dict
            stack.append((indent + 2, new_dict))
        else:
            parent[key] = _strip_quotes(value)
    return root


def design_md_to_spec(design_md_path: Path) -> dict[str, Any]:
    """Convert a parsed DESIGN.md front-matter dict into a synthetic design_spec
    suitable for the existing _approved_* functions."""
    text = design_md_path.read_text(encoding="utf-8")
    tokens = parse_design_md_tokens(text)

    colors_block = tokens.get("colors", {})
    # Hex normalize
    colors: dict[str, str] = {}
    for k, v in colors_block.items():
        nh = normalize_hex(v) if isinstance(v, str) else None
        if nh:
            colors[k] = nh

    # Build observed_colors from the colors block
    observed_colors = [{"hex": h, "occurrences": 1} for h in colors.values()]

    # Typography
    typography = tokens.get("typography", {})
    observed_fonts_by_family: dict[str, dict[str, Any]] = {}
    sizes_seen: set[float] = set()
    for role, t in typography.items():
        if not isinstance(t, dict):
            continue
        fam = t.get("fontFamily")
        size = t.get("fontSize")
        size_pt = None
        if isinstance(size, str):
            if size.endswith("rem"):
                try:
                    size_pt = round(float(size[:-3]) * 16.0, 1)
                except ValueError:
                    pass
            elif size.endswith("pt"):
                try:
                    size_pt = round(float(size[:-2]), 1)
                except ValueError:
                    pass
            elif size.endswith("px"):
                try:
                    size_pt = round(float(size[:-2]) * 0.75, 1)
                except ValueError:
                    pass
        if size_pt:
            sizes_seen.add(size_pt)
        if fam:
            entry = observed_fonts_by_family.setdefault(
                fam, {"name": fam, "occurrences": 0, "weights_seen": [], "sizes_seen_pt": []}
            )
            entry["occurrences"] += 1
            if size_pt and size_pt not in entry["sizes_seen_pt"]:
                entry["sizes_seen_pt"].append(size_pt)

    return {
        "schema_version": SCHEMA_VERSION,
        "theme": {
            "name": tokens.get("name", "DESIGN.md"),
            "colors": {},  # external DESIGN.md doesn't carry theme color slots
            "fonts": {},
        },
        "observed_colors": observed_colors,
        "observed_fonts": list(observed_fonts_by_family.values()),
        "text_styles": {},
        "tokens": {
            "color_primary":  colors.get("primary"),
            "color_accent":   colors.get("tertiary") or colors.get("secondary"),
            "color_neutral":  colors.get("neutral"),
            "color_dark":     colors.get("dark"),
            "color_light":    colors.get("light") or colors.get("neutral"),
            "font_heading": next((typography[k].get("fontFamily") for k in ("h1", "h2", "h3") if isinstance(typography.get(k), dict) and typography[k].get("fontFamily")), None),
            "font_body": (typography.get("body-md") or {}).get("fontFamily"),
        },
    }


def check_adherence_against_design_md(design_md_path: Path, pptx_path: Path) -> dict[str, Any]:
    spec = design_md_to_spec(design_md_path)
    approved_colors = _approved_colors(spec)
    approved_fonts = _approved_fonts(spec)
    approved_sizes = _approved_sizes(spec)

    theme = read_theme_from_pptx(pptx_path)
    theme_colors = {k: v for k, v in theme["colors"].items() if v}
    # Inject font names so theme-default text can resolve fonts
    theme_colors["__major_font__"] = theme["fonts"].get("major_latin")
    theme_colors["__minor_font__"] = theme["fonts"].get("minor_latin")

    prs = Presentation(str(pptx_path))
    all_violations: list[dict[str, Any]] = []
    for i, slide in enumerate(prs.slides, start=1):
        all_violations.extend(
            check_slide(slide, i, spec, approved_colors, approved_fonts,
                        approved_sizes, theme_colors)
        )

    counts = {"critical": 0, "warning": 0, "info": 0}
    for v in all_violations:
        counts[v["severity"]] = counts.get(v["severity"], 0) + 1

    score = max(0.0, 1.0 - 0.1 * counts["critical"]
                - 0.02 * counts["warning"] - 0.005 * counts["info"])

    slide_count = len(prs.slides)
    per_slide = _build_per_slide_report(all_violations, slide_count)
    category_summary = _build_category_feedback(
        all_violations, approved_colors, approved_fonts, approved_sizes, spec)

    return {
        "schema_version": SCHEMA_VERSION,
        "compared_against": "DESIGN.md",
        "design_md_source": str(design_md_path),
        "target": pptx_path.name,
        "summary": {**counts, "score": round(score, 3),
                    "violations_total": len(all_violations)},
        "category_summary": category_summary,
        "per_slide": per_slide,
        "violations": all_violations,
    }


def main() -> int:
    p = argparse.ArgumentParser(description="Check a .pptx against a design pack or external DESIGN.md.")
    p.add_argument("pack_or_design_md", nargs="?",
                   help="Path to design pack directory (default mode) "
                        "OR path to DESIGN.md when used with --against-design-md")
    p.add_argument("pptx", help="Path to .pptx to audit")
    p.add_argument("--against-design-md", action="store_true",
                   help="Treat the first positional argument as a DESIGN.md file instead of a pack dir")
    p.add_argument("--out", help="Write the report to this JSON file")
    args = p.parse_args()

    target = Path(args.pack_or_design_md).resolve()
    pptx_path = Path(args.pptx).resolve()
    if args.against_design_md:
        report = check_adherence_against_design_md(target, pptx_path)
    else:
        report = check_adherence(target, pptx_path)

    out_text = json.dumps(report, indent=2)
    if args.out:
        Path(args.out).write_text(out_text, encoding="utf-8")
        print(f"report written: {args.out}")
    print(json.dumps(report["summary"], indent=2))

    # Category summary
    if report.get("category_summary"):
        print("\nCategory scores:")
        for cat, info in report["category_summary"].items():
            icon = "✓" if info["score"] == 1.0 else "✗"
            print(f"  {icon} {cat}: {info['score']:.1%} — {info['feedback']}")

    # Per-slide highlights (only failing slides)
    failing = [s for s in report.get("per_slide", []) if s["score"] < 1.0]
    if failing:
        print(f"\nSlides needing fixes ({len(failing)}/{len(report.get('per_slide', []))}):")
        for s in failing[:10]:
            cats = ", ".join(f"{k}={v:.0%}" for k, v in s["categories"].items() if v < 1.0)
            print(f"  slide {s['slide']}: {s['score']:.0%} ({cats})")

    if report["violations"] and not args.out:
        print(f"\nFirst {min(5, len(report['violations']))} violations:")
        for v in report["violations"][:5]:
            print(f"  - slide {v['slide']} [{v['severity']}/{v['category']}] "
                  f"{v['found']} at {v['where']}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
