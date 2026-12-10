"""Restructure logo assets into a dedicated logos/ folder with semantic naming."""

from __future__ import annotations

import shutil
from pathlib import Path
from typing import Any


def restructure_logos(
    asset_index: dict[str, Any],
    assets_dir: Path,
    pack_dir: Path,
) -> list[dict[str, Any]]:
    """Move logo assets to logos/ folder with semantic naming.

    Args:
        asset_index: The asset_index.json content
        assets_dir: Path to assets/ folder
        pack_dir: Path to pack root

    Returns:
        List of logo entries for template_meta.json
    """
    logos_dir = pack_dir / "logos"
    logos_dir.mkdir(exist_ok=True)

    # Get asset details from asset_index
    assets = asset_index.get("assets", {})

    # Filter logo assets (by_category or individual classification)
    logo_filenames = asset_index.get("by_category", {}).get("logo", [])

    if not logo_filenames:
        return []

    # Build logo asset list with metadata
    # Note: classify_assets produces {category, occurrences, slides, on_layouts}
    logo_assets = []
    for fn in logo_filenames:
        info = assets.get(fn, {})
        logo_assets.append({
            "filename": fn,
            "slides": info.get("slides", []),
            "occurrences": info.get("occurrences", 0),
            "on_layouts": info.get("on_layouts", False),
        })

    # Rank logos by frequency of appearance (occurrences count)
    logo_assets.sort(key=lambda a: a.get("occurrences", 0), reverse=True)

    logos_meta = []
    used_ids: set[str] = set()

    for i, asset in enumerate(logo_assets):
        src_path = assets_dir / asset["filename"]
        if not src_path.exists():
            continue

        # Determine semantic ID
        logo_id = _determine_logo_id(asset, i, used_ids)
        used_ids.add(logo_id)

        # Preserve extension
        ext = src_path.suffix
        dest_filename = f"{logo_id}{ext}"
        dest_path = logos_dir / dest_filename

        # Copy (not move) to preserve asset_index references
        shutil.copy2(src_path, dest_path)

        logos_meta.append({
            "id": logo_id,
            "path": f"logos/{dest_filename}",
            "original": asset["filename"],
            "usage_count": asset.get("occurrences", 0),
        })

    return logos_meta


def _determine_logo_id(asset: dict[str, Any], index: int, used_ids: set[str]) -> str:
    """Determine semantic ID for a logo asset.

    Heuristics:
    - Most frequent logo → "primary"
    - Second most frequent → "secondary"
    - Logo only on slide 1 → "title-only"
    - Logo appearing on layouts (master/layout slides) → prioritized
    """
    slides = asset.get("slides", [])
    on_layouts = asset.get("on_layouts", False)

    # Primary is most frequent (index 0 after sorting by occurrences)
    if index == 0:
        base_id = "primary"
    elif index == 1:
        base_id = "secondary"
    else:
        base_id = f"logo-{index + 1}"

    # Logo only on slide 1 could be title-only
    if slides == [1] and not on_layouts:
        base_id = "title-only" if "title-only" not in used_ids else base_id

    # Ensure uniqueness
    final_id = base_id
    counter = 2
    while final_id in used_ids:
        final_id = f"{base_id}-{counter}"
        counter += 1

    return final_id


def detect_logo_background_context(
    logo_asset: dict[str, Any],
    slide_records: list[dict[str, Any]],
) -> str:
    """Detect if logo appears primarily on dark or light backgrounds.

    Args:
        logo_asset: Logo asset info with slides list
        slide_records: List of slide record dicts

    Returns:
        "dark", "light", or "mixed"
    """
    dark_count = 0
    light_count = 0

    for slide_idx in logo_asset.get("slides", []):
        # slide_refs are 1-indexed
        if slide_idx > len(slide_records):
            continue
        slide = slide_records[slide_idx - 1]

        bg = slide.get("background", {})
        bg_color = bg.get("fill_color") or bg.get("color", "#FFFFFF")

        if _is_dark_color(bg_color):
            dark_count += 1
        else:
            light_count += 1

    if dark_count > light_count * 2:
        return "dark"
    elif light_count > dark_count * 2:
        return "light"
    return "mixed"


def _is_dark_color(hex_color: str) -> bool:
    """Check if a hex color is dark (luminance < 0.5)."""
    hex_color = hex_color.lstrip("#")
    if len(hex_color) != 6:
        return False
    try:
        r = int(hex_color[0:2], 16)
        g = int(hex_color[2:4], 16)
        b = int(hex_color[4:6], 16)
        luminance = (0.299 * r + 0.587 * g + 0.114 * b) / 255
        return luminance < 0.5
    except ValueError:
        return False
