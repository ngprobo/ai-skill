"""Rule-based style grouping for DOCX templates."""

from __future__ import annotations

import re
from typing import Any

# Style group definitions - order matters for matching priority
STYLE_GROUPS = {
    "headings": {
        "label": "Headings",
        "patterns": [
            r"^Heading \d+$",
            r"^Heading\d+$",
            r"^Title$",
            r"^Subtitle$",
        ],
    },
    "body": {
        "label": "Body",
        "patterns": [
            r"^Normal$",
            r"^No Spacing$",
            r"^Quote$",
            r"^Block Text$",
            r"^Body Text.*$",
            r"^Plain Text$",
        ],
    },
    "lists": {
        "label": "Lists",
        "patterns": [
            r"^List Paragraph$",
            r"^List Bullet.*$",
            r"^List Number.*$",
            r"^List Continue.*$",
        ],
    },
    "table": {
        "label": "Table",
        "patterns": [
            r"^Table Grid$",
            r"^Grid Table.*$",
            r"^Table .*$",
        ],
    },
    "toc_nav": {
        "label": "TOC & Nav",
        "patterns": [
            r"^TOC \d+$",
            r"^TOC Heading$",
            r"^Hyperlink$",
            r"^FollowedHyperlink$",
            r"^Index \d+$",
        ],
    },
    "character": {
        "label": "Character",
        "patterns": [
            r"^Strong$",
            r"^Emphasis$",
            r"^Intense Emphasis$",
            r"^Subtle Emphasis$",
            r"^Subtle Reference$",
            r"^Intense Reference$",
            r"^Book Title$",
        ],
    },
    "layout": {
        "label": "Layout",
        "patterns": [
            r"^Header$",
            r"^Footer$",
            r"^Caption$",
            r"^Footnote.*$",
            r"^Endnote.*$",
            r"^Bibliography$",
            r"^Balloon Text$",
            r"^Comment.*$",
        ],
    },
}


def classify_style(style_name: str | None) -> str:
    """Classify a style name into a group.

    Returns group key (e.g., "headings", "body") or "other" if no match.
    """
    if not style_name:
        return "other"
    for group_key, group_def in STYLE_GROUPS.items():
        for pattern in group_def["patterns"]:
            if re.match(pattern, style_name, re.IGNORECASE):
                return group_key
    return "other"


def group_styles(styles: list[dict[str, Any]]) -> dict[str, list[dict[str, Any]]]:
    """Group extracted styles into categories.

    Args:
        styles: List of style dicts from extract.py

    Returns:
        Dict mapping group keys to lists of styles, with "other" for unmatched.
        Only includes groups that have at least one style.
    """
    grouped: dict[str, list[dict[str, Any]]] = {}

    for style in styles:
        style_name = style.get("name", "")
        group_key = classify_style(style_name)

        if group_key not in grouped:
            grouped[group_key] = []

        # Add group info to style for UI display
        style_with_group = style.copy()
        style_with_group["group"] = group_key
        grouped[group_key].append(style_with_group)

    # Sort groups by predefined order, "other" last
    ordered: dict[str, list[dict[str, Any]]] = {}
    for key in STYLE_GROUPS.keys():
        if key in grouped:
            ordered[key] = grouped[key]
    if "other" in grouped:
        ordered["other"] = grouped["other"]

    return ordered


def get_style_summary(grouped_styles: dict[str, list[dict[str, Any]]]) -> list[dict[str, Any]]:
    """Generate a summary of style groups for template_meta.json.

    Returns list suitable for display in UI:
    [
        {"group": "headings", "label": "Headings", "count": 11, "styles": ["Heading 1", ...]},
        ...
    ]
    """
    summary = []
    for group_key, styles in grouped_styles.items():
        label = STYLE_GROUPS.get(group_key, {}).get("label", "Other")
        if group_key == "other":
            label = "Other"

        summary.append({
            "group": group_key,
            "label": label,
            "count": len(styles),
            "styles": [s.get("name", "") for s in styles],
        })

    return summary
