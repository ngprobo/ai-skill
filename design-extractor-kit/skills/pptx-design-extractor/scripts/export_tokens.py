"""export_tokens.py — convert a design pack into DTCG, Tailwind v3, or Tailwind v4 tokens.

Usage:
    python3 export_tokens.py <pack-dir> --format <dtcg|json-tailwind|css-tailwind> [--out file]

Formats:
    dtcg          — W3C Design Tokens Format Module (tokens.json)
    json-tailwind — Tailwind v3 theme.extend JSON
    css-tailwind  — Tailwind v4 @theme { ... } CSS block
"""
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path
from typing import Any


def _pt_to_rem(pt: float) -> str:
    # Project convention: 1rem = 16pt (aligned with emit_design_md.py PT_PER_REM)
    return f"{round(pt / 16.0, 3)}rem"


def _slug(name: str) -> str:
    return name.replace("_", "-").lower()


# ---------------------------------------------------------------------------
# DTCG (W3C Design Tokens Format Module)
# ---------------------------------------------------------------------------

def to_dtcg(spec: dict[str, Any]) -> dict[str, Any]:
    tokens = spec.get("tokens", {})
    semantic = spec.get("semantic_colors", {})
    extended = spec.get("text_styles_extended", {})
    rounded = spec.get("rounded", {})
    spacing = spec.get("spacing", {})

    color_tree: dict[str, Any] = {}

    def _put_color(name: str, value: str | None) -> None:
        if value:
            color_tree[name] = {"$type": "color", "$value": value}

    _put_color("primary", tokens.get("color_primary"))
    _put_color("tertiary", tokens.get("color_accent"))
    _put_color("neutral", tokens.get("color_neutral"))
    _put_color("dark", tokens.get("color_dark"))
    _put_color("light", tokens.get("color_light"))

    sem_pairs = {
        "on-primary": "on_primary",
        "on-tertiary": "on_accent",
        "on-dark": "on_dark",
        "on-light": "on_light",
        "primary-container": "primary_container",
        "tertiary-container": "accent_container",
    }
    for dtcg_name, key in sem_pairs.items():
        _put_color(dtcg_name, semantic.get(key))

    typo_tree: dict[str, Any] = {}
    for role, style in extended.items():
        if not style.get("font_family") or not style.get("font_size_pt"):
            continue
        typo_tree[_slug(role)] = {
            "$type": "typography",
            "$value": {
                "fontFamily": style["font_family"],
                "fontSize": _pt_to_rem(style["font_size_pt"]),
                "fontWeight": style.get("font_weight", 400),
                **({"lineHeight": style["line_height"]}
                   if style.get("line_height") is not None else {}),
                **({"letterSpacing": f"{style['letter_spacing_em']}em"}
                   if style.get("letter_spacing_em") is not None else {}),
            },
        }

    rounded_tree = {
        k: {"$type": "dimension", "$value": v} for k, v in rounded.items()
    }
    spacing_tree = {
        k: {"$type": "dimension", "$value": v} for k, v in spacing.items()
    }

    out: dict[str, Any] = {"$schema": "https://design-tokens.github.io/community-group/format/"}
    if color_tree:
        out["color"] = color_tree
    if typo_tree:
        out["typography"] = typo_tree
    if rounded_tree:
        out["rounded"] = rounded_tree
    if spacing_tree:
        out["spacing"] = spacing_tree
    return out


# ---------------------------------------------------------------------------
# Tailwind v3 theme.extend JSON
# ---------------------------------------------------------------------------

def to_tailwind_v3(spec: dict[str, Any]) -> dict[str, Any]:
    tokens = spec.get("tokens", {})
    semantic = spec.get("semantic_colors", {})
    extended = spec.get("text_styles_extended", {})
    rounded = spec.get("rounded", {})
    spacing = spec.get("spacing", {})

    colors: dict[str, str] = {}
    color_pairs = (
        ("primary", tokens.get("color_primary")),
        ("tertiary", tokens.get("color_accent")),
        ("neutral", tokens.get("color_neutral")),
        ("dark", tokens.get("color_dark")),
        ("light", tokens.get("color_light")),
        ("on-primary", semantic.get("on_primary")),
        ("on-tertiary", semantic.get("on_accent")),
        ("on-dark", semantic.get("on_dark")),
        ("on-light", semantic.get("on_light")),
        ("primary-container", semantic.get("primary_container")),
        ("tertiary-container", semantic.get("accent_container")),
    )
    for name, value in color_pairs:
        if value:
            colors[name] = value

    font_family_set: set[str] = set()
    font_sizes: dict[str, list[Any] | str] = {}
    line_heights: dict[str, float] = {}
    letter_spacings: dict[str, str] = {}
    for role, style in extended.items():
        if not style.get("font_size_pt"):
            continue
        slug = _slug(role)
        size = _pt_to_rem(style["font_size_pt"])
        extras: dict[str, Any] = {}
        if style.get("line_height") is not None:
            extras["lineHeight"] = round(style["line_height"], 2)
            line_heights[slug] = round(style["line_height"], 2)
        if style.get("letter_spacing_em") is not None:
            extras["letterSpacing"] = f"{style['letter_spacing_em']}em"
            letter_spacings[slug] = f"{style['letter_spacing_em']}em"
        font_sizes[slug] = [size, extras] if extras else size
        if style.get("font_family"):
            font_family_set.add(style["font_family"])

    extend: dict[str, Any] = {"colors": colors}
    if font_sizes:
        extend["fontSize"] = font_sizes
    if font_family_set:
        extend["fontFamily"] = {"sans": list(font_family_set)}
    if rounded:
        extend["borderRadius"] = dict(rounded)
    if spacing:
        extend["spacing"] = dict(spacing)
    return {"theme": {"extend": extend}}


# ---------------------------------------------------------------------------
# Tailwind v4 @theme CSS
# ---------------------------------------------------------------------------

def to_tailwind_v4(spec: dict[str, Any]) -> str:
    tokens = spec.get("tokens", {})
    semantic = spec.get("semantic_colors", {})
    extended = spec.get("text_styles_extended", {})
    rounded = spec.get("rounded", {})
    spacing = spec.get("spacing", {})

    lines = ["@theme {"]

    color_pairs = (
        ("primary",            tokens.get("color_primary")),
        ("tertiary",           tokens.get("color_accent")),
        ("neutral",            tokens.get("color_neutral")),
        ("dark",               tokens.get("color_dark")),
        ("light",              tokens.get("color_light")),
        ("on-primary",         semantic.get("on_primary")),
        ("on-tertiary",        semantic.get("on_accent")),
        ("on-dark",            semantic.get("on_dark")),
        ("on-light",           semantic.get("on_light")),
        ("primary-container",  semantic.get("primary_container")),
        ("tertiary-container", semantic.get("accent_container")),
    )
    for name, value in color_pairs:
        if value:
            lines.append(f"  --color-{name}: {value};")

    fonts_emitted: set[str] = set()
    for role, style in extended.items():
        fam = style.get("font_family")
        if fam and fam not in fonts_emitted:
            fonts_emitted.add(fam)
            lines.append(f"  --font-sans: \"{fam}\", system-ui, sans-serif;")
            break  # Tailwind v4 wants a single primary --font-sans

    for role, style in extended.items():
        if not style.get("font_size_pt"):
            continue
        slug = _slug(role)
        lines.append(f"  --text-{slug}: {_pt_to_rem(style['font_size_pt'])};")
        if style.get("line_height") is not None:
            lines.append(f"  --leading-{slug}: {round(style['line_height'], 2)};")
        if style.get("letter_spacing_em") is not None:
            lines.append(f"  --tracking-{slug}: {style['letter_spacing_em']}em;")
        weight = style.get("font_weight")
        if weight:
            lines.append(f"  --font-weight-{slug}: {weight};")

    for k, v in rounded.items():
        lines.append(f"  --radius-{k}: {v};")
    for k, v in spacing.items():
        lines.append(f"  --spacing-{k}: {v};")

    lines.append("}")
    return "\n".join(lines)


# ---------------------------------------------------------------------------
# CLI
# ---------------------------------------------------------------------------

def main() -> int:
    p = argparse.ArgumentParser(description="Export design tokens from a pack.")
    p.add_argument("pack", help="Path to design pack directory")
    p.add_argument("--format", required=True,
                   choices=["dtcg", "json-tailwind", "tailwind", "css-tailwind"],
                   help="Output format")
    p.add_argument("--out", help="Output file (default: stdout)")
    args = p.parse_args()

    spec_path = Path(args.pack).resolve() / "design_spec.json"
    if not spec_path.exists():
        print(f"error: {spec_path} not found", file=sys.stderr)
        return 2
    with open(spec_path, encoding="utf-8") as f:
        spec = json.load(f)

    if args.format == "dtcg":
        out = json.dumps(to_dtcg(spec), indent=2)
    elif args.format in ("json-tailwind", "tailwind"):
        out = json.dumps(to_tailwind_v3(spec), indent=2)
    else:  # css-tailwind
        out = to_tailwind_v4(spec)

    if args.out:
        Path(args.out).write_text(out, encoding="utf-8")
        print(f"wrote {args.out}")
    else:
        print(out)
    return 0


if __name__ == "__main__":
    sys.exit(main())
