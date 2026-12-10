"""Generate template_meta.json from existing PPTX extraction data."""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any, Callable


def _safe_extract(func: Callable[..., Any], *args: Any, default: Any = None, **kwargs: Any) -> Any:
    """Call func with args, return default on any exception."""
    try:
        return func(*args, **kwargs)
    except Exception:
        return default


def _purpose_to_label(purpose: str) -> str:
    """Convert LLM-validated slide purpose to human-readable label."""
    mapping = {
        "title_slide": "Title Slide",
        "section_divider": "Section break",
        "content_bullets": "Content",
        "content_flow": "Content",
        "data_table": "Data table",
        "data_chart": "Chart",
        "comparison": "Comparison",
        "timeline": "Timeline",
        "closing": "Closing",
        "agenda": "Agenda",
        "quote": "Quote",
        "team": "Team",
        "image_focus": "Image focus",
    }
    return mapping.get(purpose, purpose.replace("_", " ").title())


def generate_template_meta(
    design_spec: dict[str, Any],
    slide_index: dict[str, Any],
    manifest: dict[str, Any],
    pack_dir: Path,
    logos: list[dict[str, Any]] | None = None,
) -> dict[str, Any]:
    """Generate template_meta.json from existing extraction data.

    Each field is extracted defensively - if one field fails, others still populate.

    Args:
        design_spec: The design_spec.json content
        slide_index: The slide_index.json content
        manifest: The manifest.json content
        pack_dir: Path to the pack directory
        logos: Optional pre-computed logos list from logo_restructure

    Returns:
        template_meta dict ready to write to JSON
    """
    # Source filename without extension
    source_name = manifest.get("source_filename", "")
    name = source_name.rsplit(".", 1)[0] if source_name else "Untitled"

    def extract_colors() -> list[dict[str, Any]]:
        tokens = design_spec.get("tokens", {})
        theme = design_spec.get("theme", {})
        colors: list[dict[str, Any]] = []
        color_keys = ["color_primary", "color_accent", "color_dark", "color_light", "color_neutral"]
        for key in color_keys:
            hex_val = tokens.get(key)
            if hex_val:
                colors.append({
                    "hex": hex_val if hex_val.startswith("#") else f"#{hex_val}",
                    "role": key.replace("color_", ""),
                    "scheme_ref": _find_scheme_ref(hex_val, theme.get("colors", {})),
                })
        return colors

    def extract_text_styles() -> list[dict[str, Any]]:
        text_styles: list[dict[str, Any]] = []
        ext = design_spec.get("text_styles_extended", {})
        for role in ["h1", "h2", "h3", "body_md", "body_sm", "label_caps"]:
            style = ext.get(role)
            if style:
                text_styles.append({
                    "name": role,
                    "font": style.get("font_family"),
                    "size_pt": style.get("font_size_pt"),
                    "weight": style.get("font_weight", 400),
                    "color": style.get("color"),
                })
        return text_styles

    def extract_layout_variants() -> list[dict[str, Any]]:
        """Extract layout variants from slide_index using LLM-validated purpose."""
        layout_variants: list[dict[str, Any]] = []
        slides = slide_index.get("slides", [])
        for slide in slides:
            slide_idx = slide.get("index", 0)
            purpose = slide.get("purpose", "")
            preview = slide.get("preview", "")
            # Convert purpose to human-readable label
            label = _purpose_to_label(purpose)
            layout_variants.append({
                "id": f"slide_{slide_idx}",
                "label": label,
                "placeholders": 0,  # Not used for slide-based display
                "preview": preview,  # Direct path to preview image
            })
        return layout_variants

    def extract_slide_dimensions() -> dict[str, Any] | None:
        slide_size = design_spec.get("slide_size", {})
        if slide_size:
            return {
                "width_emu": slide_size.get("width_emu"),
                "height_emu": slide_size.get("height_emu"),
                "aspect": slide_size.get("aspect_ratio"),
            }
        return None

    def extract_font_label() -> str | None:
        tokens = design_spec.get("tokens", {})
        font_heading = tokens.get("font_heading", "")
        font_body = tokens.get("font_body", "")
        fonts = [f for f in [font_heading, font_body] if f]
        return " / ".join(fonts) if fonts else None

    def extract_logos() -> list[dict[str, Any]]:
        if logos is not None:
            return logos
        return _collect_logos_from_dir(pack_dir)

    return {
        "name": name,
        "kind": "presentation",
        "summary": None,
        "when_to_use": design_spec.get("when_to_use"),
        "colors": _safe_extract(extract_colors, default=[]),
        "font_label": _safe_extract(extract_font_label, default=None),
        "text_styles": _safe_extract(extract_text_styles, default=[]),
        "logos": _safe_extract(extract_logos, default=[]),
        "tone_label": None,
        "guidelines": None,
        "layout_variants": _safe_extract(extract_layout_variants, default=[]),
        "slide_dimensions": _safe_extract(extract_slide_dimensions, default=None),
        "rules": _safe_extract(_extract_rules_from_guidance, design_spec.get("design_guidance", []), default=[]),
    }


def _extract_rules_from_guidance(design_guidance: list[dict[str, Any]]) -> list[str]:
    """Extract rule text from design guidance entries.

    Returns a simple list of rule strings for template_meta.json.
    """
    rules = []
    for entry in design_guidance:
        text = entry.get("text", "")
        if text:
            rules.append(text)
    return rules


def _find_scheme_ref(hex_val: str, theme_colors: dict[str, str]) -> str | None:
    """Find the theme color scheme reference for a given hex value."""
    hex_normalized = hex_val.lstrip("#").upper()
    for scheme_name, scheme_hex in theme_colors.items():
        if scheme_hex and scheme_hex.lstrip("#").upper() == hex_normalized:
            return scheme_name
    return None


def _collect_logos_from_dir(pack_dir: Path) -> list[dict[str, Any]]:
    """Collect logo paths from the logos/ directory."""
    logos_dir = pack_dir / "logos"
    if not logos_dir.exists():
        return []

    logos = []
    for logo_file in sorted(logos_dir.iterdir()):
        if logo_file.is_file() and logo_file.suffix.lower() in (".png", ".svg", ".jpg", ".jpeg"):
            logo_id = logo_file.stem
            logos.append({
                "id": logo_id,
                "path": f"logos/{logo_file.name}",
            })

    return logos


def write_template_meta(
    design_spec: dict[str, Any],
    slide_index: dict[str, Any],
    manifest: dict[str, Any],
    pack_dir: Path,
    logos: list[dict[str, Any]] | None = None,
) -> Path:
    """Generate and write template_meta.json to the pack directory.

    Returns:
        Path to the written file
    """
    template_meta = generate_template_meta(
        design_spec, slide_index, manifest, pack_dir, logos
    )

    meta_path = pack_dir / "template_meta.json"
    with open(meta_path, "w", encoding="utf-8") as f:
        json.dump(template_meta, f, indent=2)

    return meta_path
