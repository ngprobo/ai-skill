"""emit_design_md.py — render a DESIGN.md file from a design pack.

Usage:
    python3 emit_design_md.py <pack-dir>

Reads <pack-dir>/design_spec.json and writes <pack-dir>/DESIGN.md.
The output conforms to https://github.com/google-labs-code/design.md (alpha spec).
"""
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path
from typing import Any

sys.path.insert(0, str(Path(__file__).resolve().parent))
from _ooxml import contrast_ratio, wcag_grade


# ---------------------------------------------------------------------------
# YAML emission (we write our own minimal YAML — no PyYAML dependency)
# ---------------------------------------------------------------------------

def _yaml_value(v: Any) -> str:
    if v is None:
        return "null"
    if isinstance(v, bool):
        return "true" if v else "false"
    if isinstance(v, (int, float)):
        return str(v)
    # Quote strings that look like hex, em values, or contain special chars
    s = str(v)
    if any(ch in s for ch in ":#{}[],&*!|>'\"%@`") or s.startswith(("-", "?")):
        return f'"{s}"'
    return s


def _emit_yaml_block(d: dict, indent: int = 0) -> list[str]:
    out = []
    pad = "  " * indent
    for k, v in d.items():
        if isinstance(v, dict):
            out.append(f"{pad}{k}:")
            out.extend(_emit_yaml_block(v, indent + 1))
        elif isinstance(v, list):
            out.append(f"{pad}{k}:")
            for item in v:
                if isinstance(item, dict):
                    first = True
                    for ik, iv in item.items():
                        prefix = f"{pad}  - " if first else f"{pad}    "
                        out.append(f"{prefix}{ik}: {_yaml_value(iv)}")
                        first = False
                else:
                    out.append(f"{pad}  - {_yaml_value(item)}")
        else:
            out.append(f"{pad}{k}: {_yaml_value(v)}")
    return out


# ---------------------------------------------------------------------------
# Token mapping: design_spec.json → DESIGN.md YAML
# ---------------------------------------------------------------------------

PT_PER_REM = 16.0  # 1rem == 16pt baseline


def _pt_to_rem(pt: float | int | None) -> str | None:
    if pt is None:
        return None
    return f"{round(pt / PT_PER_REM, 3)}rem"


def build_yaml_tokens(spec: dict[str, Any]) -> dict[str, Any]:
    name = spec.get("theme", {}).get("name") or "Template"
    tokens = spec.get("tokens", {})
    semantic = spec.get("semantic_colors", {})
    extended = spec.get("text_styles_extended", {})

    colors: dict[str, str] = {}
    color_map = (
        ("primary", "color_primary"),
        ("tertiary", "color_accent"),
        ("neutral", "color_neutral"),
    )
    for slot, token_key in color_map:
        v = tokens.get(token_key)
        if v:
            colors[slot] = v

    # secondary: prefer theme accent2 if it differs from primary
    primary = tokens.get("color_primary")
    accent2 = (spec.get("theme", {}).get("colors") or {}).get("accent2")
    if accent2 and accent2 != primary:
        colors["secondary"] = accent2

    # surface tokens for backgrounds
    if tokens.get("color_dark"):
        colors["dark"] = tokens["color_dark"]
    if tokens.get("color_light"):
        colors["light"] = tokens["color_light"]

    # Semantic on-* and container colors
    sem_map = (
        ("on-primary",        "on_primary"),
        ("on-tertiary",       "on_accent"),
        ("on-dark",           "on_dark"),
        ("on-light",          "on_light"),
        ("primary-container", "primary_container"),
        ("tertiary-container", "accent_container"),
    )
    for slot, key in sem_map:
        v = semantic.get(key)
        if v:
            colors[slot] = v

    # Typography
    typography: dict[str, dict[str, Any]] = {}
    for key, style in extended.items():
        token_key = key.replace("_", "-")  # body_md → body-md, label_caps → label-caps
        t: dict[str, Any] = {}
        if style.get("font_family"):
            t["fontFamily"] = style["font_family"]
        if style.get("font_size_pt"):
            t["fontSize"] = _pt_to_rem(style["font_size_pt"])
        if style.get("font_weight"):
            t["fontWeight"] = style["font_weight"]
        if style.get("line_height"):
            t["lineHeight"] = round(style["line_height"], 2)
        if style.get("letter_spacing_em") is not None:
            t["letterSpacing"] = f"{style['letter_spacing_em']}em"
        if t:
            typography[token_key] = t

    rounded = {k: v for k, v in (spec.get("rounded") or {}).items()}
    spacing = {k: v for k, v in (spec.get("spacing") or {}).items()}

    # Components: build with token references where possible
    components: dict[str, dict[str, Any]] = {}
    for comp_name, comp in (spec.get("components_v2") or {}).items():
        c: dict[str, Any] = {}
        bg = comp.get("background")
        if bg:
            # Map to token reference if it equals a known token
            if bg == primary:
                c["backgroundColor"] = "{colors.primary}"
            elif bg == tokens.get("color_accent"):
                c["backgroundColor"] = "{colors.tertiary}"
            elif bg == tokens.get("color_dark"):
                c["backgroundColor"] = "{colors.dark}"
            elif bg == tokens.get("color_light"):
                c["backgroundColor"] = "{colors.light}"
            elif bg == tokens.get("color_neutral"):
                c["backgroundColor"] = "{colors.neutral}"
            else:
                c["backgroundColor"] = bg
        tc = comp.get("text_color")
        if tc:
            if tc == semantic.get("on_primary"):
                c["textColor"] = "{colors.on-primary}"
            elif tc == semantic.get("on_accent"):
                c["textColor"] = "{colors.on-tertiary}"
            else:
                c["textColor"] = tc
        if comp.get("rounded") and comp["rounded"] != "0" and rounded.get(comp["rounded"]):
            c["rounded"] = f"{{rounded.{comp['rounded']}}}"
        if comp.get("padding"):
            c["padding"] = comp["padding"]
        if c:
            components[comp_name] = c

    out: dict[str, Any] = {
        "name": name,
        "description": _build_description(spec),
    }
    if colors:
        out["colors"] = colors
    if typography:
        out["typography"] = typography
    if rounded:
        out["rounded"] = rounded
    if spacing:
        out["spacing"] = spacing
    if components:
        out["components"] = components
    return out


def _build_description(spec: dict[str, Any]) -> str:
    """Auto-generate a brief description line from observed signals."""
    tokens = spec.get("tokens", {})
    primary = tokens.get("color_primary")
    accent = tokens.get("color_accent")
    dark = tokens.get("color_dark")
    light = tokens.get("color_light")
    font = tokens.get("font_heading") or tokens.get("font_body")

    surface = "dark canvas" if dark else ("light canvas" if light else "mixed surface")
    accent_phrase = ""
    if primary and accent:
        accent_phrase = f", {primary} primary with {accent} accent"
    elif primary:
        accent_phrase = f", {primary} primary"
    font_phrase = f", {font} typography" if font else ""
    return f"Auto-extracted from .pptx template — {surface}{accent_phrase}{font_phrase}."


# ---------------------------------------------------------------------------
# Prose section emission
# ---------------------------------------------------------------------------

def _section_overview(spec: dict[str, Any], slide_index: dict[str, Any]) -> str:
    tokens = spec.get("tokens", {})
    primary = tokens.get("color_primary") or "—"
    accent = tokens.get("color_accent") or "—"
    dark = tokens.get("color_dark")
    light = tokens.get("color_light")
    font_h = tokens.get("font_heading") or "the heading typeface"

    canvas = "deep, dark surfaces" if dark else "bright, light surfaces"
    if dark and light:
        canvas = "a contrast pairing of deep dark surfaces and clean light surfaces"

    purposes = []
    for s in slide_index.get("slides", []):
        if s["purpose"] not in purposes:
            purposes.append(s["purpose"])
    purpose_phrase = ", ".join(p.replace("_", " ") for p in purposes[:4]) or "general content"

    lines = [
        "_Auto-generated from the source `.pptx`. Review and edit before shipping._",
        "",
        f"The system centers on {canvas}, with **{primary}** as the primary brand color "
        f"and **{accent}** as a sparing accent. Display copy is set in **{font_h}** with "
        f"strong weight, while body copy uses the same family at smaller sizes.",
        "",
        f"Observed slide patterns: {purpose_phrase}. The pack ships matching previews and "
        "per-slide design records so coding agents can compose new screens that stay on-brand.",
    ]
    return "\n".join(lines)


def _section_colors(spec: dict[str, Any]) -> str:
    tokens = spec.get("tokens", {})
    semantic = spec.get("semantic_colors", {})

    lines: list[str] = []
    pairs = [
        ("Primary",   tokens.get("color_primary"),
         "Brand-defining color. Use for section dividers, primary CTAs, and the heaviest brand moments."),
        ("Tertiary (accent)", tokens.get("color_accent"),
         "Sparing accent for emphasis, the logo mark, and small interaction surfaces — never for body copy."),
        ("Neutral",   tokens.get("color_neutral"),
         "Quiet supporting color for captions, secondary body copy, and inactive UI."),
        ("Dark surface", tokens.get("color_dark"),
         "Deep canvas for title and closing slides. Pair with on-dark text from the contrast pair."),
        ("Light surface", tokens.get("color_light"),
         "Default content canvas. Keep text contrast at WCAG AA or above."),
    ]
    for name, hex_val, blurb in pairs:
        if hex_val:
            lines.append(f"- **{name} (`{hex_val}`):** {blurb}")

    if semantic:
        lines.append("")
        lines.append("**Contrast pairings (observed):**")
        for label, key in (("on primary", "on_primary"), ("on tertiary", "on_accent"),
                           ("on dark", "on_dark"), ("on light", "on_light")):
            fg = semantic.get(key)
            bg_key = {
                "on_primary": "color_primary",
                "on_accent": "color_accent",
                "on_dark":    "color_dark",
                "on_light":   "color_light",
            }[key]
            bg = tokens.get(bg_key)
            if fg and bg:
                ratio = contrast_ratio(fg, bg)
                grade = wcag_grade(ratio)
                lines.append(f"- `{fg}` on `{bg}` ({label}) — {ratio}:1 ({grade})")
    return "\n".join(lines)


def _section_typography(spec: dict[str, Any]) -> str:
    ext = spec.get("text_styles_extended", {})
    if not ext:
        return "_No extended typography data extracted._"

    role_blurbs = {
        "h1": "Display headlines on title and closing slides. Bold, large, anchoring the slide.",
        "h2": "Section dividers and primary slide titles. Bold; pairs with light surfaces.",
        "h3": "Sub-titles and emphasis within content slides.",
        "body_md": "Default body copy for bullets, two-column content, and most slide text.",
        "body_sm": "Captions, footers, and secondary metadata. Use for supporting information only.",
        "label_caps": "Uppercase labels and eyebrow tags. Use sparingly for hierarchy.",
    }
    lines: list[str] = []
    for key in ("h1", "h2", "h3", "body_md", "body_sm", "label_caps"):
        s = ext.get(key)
        if not s:
            continue
        blurb = role_blurbs.get(key, "")
        fam = s.get("font_family") or "—"
        sz = s.get("font_size_pt")
        weight = s.get("font_weight", 400)
        size_str = f"{sz}pt" if sz else "—"
        lines.append(f"- **{key.replace('_', '-')}** — {fam}, {size_str}, weight {weight}. {blurb}")
    return "\n".join(lines)


def _section_layout(spec: dict[str, Any]) -> str:
    ss = spec.get("slide_size", {})
    aspect = ss.get("aspect_ratio", "16:9")
    spacing = spec.get("spacing", {})
    spacing_str = ", ".join(f"`{k}: {v}`" for k, v in spacing.items()) if spacing else "no explicit scale extracted"
    lines = [
        f"Slides are authored at **{aspect}** aspect ratio.",
        "",
        "**Spacing scale (inferred from observed gaps between content blocks):**",
        f"- {spacing_str}",
        "",
        "**Margins:** keep at least one base unit of clear space from slide edges. Title text sits "
        "approximately 0.5–0.7 inches from the top edge across content slides.",
    ]
    return "\n".join(lines)


def _section_elevation(spec: dict[str, Any]) -> str:
    elev = spec.get("elevation") or []
    if not elev:
        return ("**Flat.** No drop shadows or outer-glow effects were observed. Hierarchy is conveyed "
                "through color, scale, and whitespace rather than depth.")
    lines = ["The template uses the following elevation levels:"]
    for lv in elev:
        lines.append(
            f"- **Level {lv['level']}** — offset ({lv.get('x_pt', 0)}pt, {lv.get('y_pt', 0)}pt), "
            f"blur {lv.get('blur_pt', 0)}pt, color `{lv.get('color', '#000000')}` "
            f"at {lv.get('alpha_pct', 100)}% opacity."
        )
    return "\n".join(lines)


def _section_shapes(spec: dict[str, Any]) -> str:
    rounded = spec.get("rounded") or {}
    if not rounded or list(rounded.values()) == ["0px"]:
        return ("**Sharp.** Shapes have square corners. The aesthetic favors precise, "
                "rectilinear forms over softness.")
    parts = ["Corner-radius scale observed across the template:"]
    for k, v in rounded.items():
        parts.append(f"- `rounded.{k}` — {v}")
    return "\n".join(parts)


def _section_components(spec: dict[str, Any]) -> str:
    comps = spec.get("components_v2") or {}
    if not comps:
        return "_No recurring component patterns were detected (each shape appeared only once)._"
    lines = ["Recurring shape + text patterns detected across the template:"]
    for name, c in comps.items():
        bg = c.get("background", "—")
        tc = c.get("text_color", "—")
        n = c.get("instances", "?")
        lines.append(f"- **`{name}`** ({n} instances) — `{bg}` background with `{tc}` text.")
    return "\n".join(lines)


def _section_dos_donts(spec: dict[str, Any], extraction_gaps: list[str]) -> str:
    tokens = spec.get("tokens", {})
    primary = tokens.get("color_primary")
    accent = tokens.get("color_accent")
    dark = tokens.get("color_dark")
    light = tokens.get("color_light")

    dos: list[str] = []
    if primary and dark:
        dos.append(f"Use `{primary}` as section-divider canvas — it appears on full-bleed dividers in the template.")
    if accent:
        dos.append(f"Reserve `{accent}` for accent moments (logo mark, single inline emphasis). Never use it for body copy.")
    if light:
        dos.append(f"Keep content slides on `{light}` and let dark/primary do the eyebrow-of-section work.")

    donts = [
        "Introduce colors outside the palette — the adherence check will flag them as critical.",
        "Mix more than two type sizes per slide. Hierarchy should be obvious at a glance.",
        "Apply the accent color to large surfaces. It's a punctuation mark, not a paragraph.",
    ]
    lines: list[str] = []
    if dos:
        lines.append("### Do")
        lines.append("")
        for d in dos:
            lines.append(f"- {d}")
        lines.append("")
    lines.append("### Don't")
    lines.append("")
    for d in donts:
        lines.append(f"- {d}")
    return "\n".join(lines)


# ---------------------------------------------------------------------------
# Driver
# ---------------------------------------------------------------------------

def render_design_md(spec: dict[str, Any], slide_index: dict[str, Any],
                     extraction_gaps: list[str]) -> str:
    yaml_tokens = build_yaml_tokens(spec)
    yaml_lines = _emit_yaml_block(yaml_tokens, 0)
    parts: list[str] = []
    parts.append("---")
    parts.extend(yaml_lines)
    parts.append("---")
    parts.append("")
    parts.append("## Overview")
    parts.append("")
    parts.append(_section_overview(spec, slide_index))
    parts.append("")
    parts.append("## Colors")
    parts.append("")
    parts.append(_section_colors(spec))
    parts.append("")
    parts.append("## Typography")
    parts.append("")
    parts.append(_section_typography(spec))
    parts.append("")
    parts.append("## Layout")
    parts.append("")
    parts.append(_section_layout(spec))
    parts.append("")
    parts.append("## Elevation & Depth")
    parts.append("")
    parts.append(_section_elevation(spec))
    parts.append("")
    parts.append("## Shapes")
    parts.append("")
    parts.append(_section_shapes(spec))
    parts.append("")
    parts.append("## Components")
    parts.append("")
    parts.append(_section_components(spec))
    parts.append("")
    parts.append("## Do's and Don'ts")
    parts.append("")
    parts.append(_section_dos_donts(spec, extraction_gaps))
    parts.append("")
    return "\n".join(parts)


def main() -> int:
    p = argparse.ArgumentParser(description="Emit a DESIGN.md from a design pack.")
    p.add_argument("pack", help="Path to design pack directory")
    args = p.parse_args()

    pack = Path(args.pack).resolve()
    spec_path = pack / "design_spec.json"
    idx_path = pack / "slide_index.json"
    manifest_path = pack / "manifest.json"
    if not spec_path.exists():
        print(f"error: {spec_path} not found", file=sys.stderr)
        return 2

    with open(spec_path, encoding="utf-8") as f:
        spec = json.load(f)
    if idx_path.exists():
        with open(idx_path, encoding="utf-8") as f:
            slide_index = json.load(f)
    else:
        slide_index = {"slides": []}
    if manifest_path.exists():
        with open(manifest_path, encoding="utf-8") as f:
            manifest = json.load(f)
    else:
        manifest = {"extraction_gaps": []}

    md = render_design_md(spec, slide_index, manifest.get("extraction_gaps", []))
    out_path = pack / "DESIGN.md"
    out_path.write_text(md, encoding="utf-8")
    print(f"wrote {out_path}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
