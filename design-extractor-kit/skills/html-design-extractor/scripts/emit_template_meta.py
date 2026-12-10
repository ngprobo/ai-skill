"""Generate template_meta.json from HTML extraction data."""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any


def generate_template_meta(
    spec: dict[str, Any],
    manifest: dict[str, Any],
    pack_dir: Path,
) -> dict[str, Any]:
    """Generate template_meta.json from HTML spec.

    Args:
        spec: The spec.json content
        manifest: The manifest.json content
        pack_dir: Path to the pack directory

    Returns:
        template_meta dict ready to write to JSON
    """
    # Colors - take top colors by priority
    colors = []
    for color in spec.get("colors", [])[:8]:
        colors.append({
            "hex": color["hex"],
            "role": color["role"],
            "var": color.get("var"),
        })

    # Font label from extracted fonts
    fonts = spec.get("fonts", [])
    font_label = " / ".join(fonts[:2]) if fonts else None

    # Text styles
    text_styles = []
    for style in spec.get("text_styles", [])[:10]:
        text_styles.append({
            "name": style["selector"],
            "size": style["size"],
            "weight": style["weight"],
            "font": style.get("family"),
        })

    # Components summary
    components = []
    for comp in spec.get("components", []):
        components.append({
            "type": comp["type"],
            "variants": comp["variant_count"],
        })

    # Token summaries
    tokens = spec.get("tokens", {})
    token_counts = {
        "css_variables": len(tokens.get("css_variables", {})),
        "spacing": len(tokens.get("spacing", {})),
        "radii": len(tokens.get("radii", {})),
        "shadows": len(tokens.get("shadows", {})),
    }

    # Source filename without extension
    source_name = manifest.get("source_filename", manifest.get("name", ""))
    name = source_name.rsplit(".", 1)[0] if source_name else "Untitled"

    return {
        "name": name,
        "kind": "html",
        "summary": None,  # Deferred: LLM generation
        "colors": colors,
        "font_label": font_label,
        "text_styles": text_styles,
        "logos": [],  # HTML templates typically don't have embedded logos
        "tone_label": None,  # Deferred: LLM inference
        "guidelines": None,  # Deferred: LLM inference
        "components": components,
        "token_counts": token_counts,
        "fonts": fonts,
    }


def write_template_meta(
    spec: dict[str, Any],
    manifest: dict[str, Any],
    pack_dir: Path,
) -> Path:
    """Generate and write template_meta.json to the pack directory.

    Returns:
        Path to the written file
    """
    template_meta = generate_template_meta(spec, manifest, pack_dir)

    meta_path = pack_dir / "template_meta.json"
    with open(meta_path, "w", encoding="utf-8") as f:
        json.dump(template_meta, f, indent=2)

    return meta_path
