"""Extract design tokens and patterns from HTML templates with CSS custom properties."""

from __future__ import annotations

import json
import logging
import re
import sys
from pathlib import Path
from typing import Any

# Add this directory to path for sibling imports (same pattern as pptx-design-extractor)
sys.path.insert(0, str(Path(__file__).resolve().parent))

logger = logging.getLogger(__name__)


def extract_spec(template_path: str | Path, output_dir: str | Path | None = None) -> dict[str, Any]:
    """Extract a design specification from an HTML template.

    Args:
        template_path: Path to the .html file.
        output_dir: Directory to write spec.json. If None, uses template filename as directory name.

    Returns:
        The spec dictionary.
    """
    tpl_path = Path(template_path)
    if output_dir is None:
        out_dir = tpl_path.parent / f"{tpl_path.stem}_spec"
    else:
        out_dir = Path(output_dir)
    out_dir.mkdir(parents=True, exist_ok=True)

    with open(tpl_path, "r", encoding="utf-8") as f:
        content = f.read()

    # Extract CSS custom properties from all :root blocks
    css_vars = _extract_css_variables(content)

    # Classify tokens
    colors = _extract_color_tokens(css_vars)
    spacing = _extract_spacing_tokens(css_vars)
    typography = _extract_typography_tokens(css_vars)
    radii = _extract_radius_tokens(css_vars)
    shadows = _extract_shadow_tokens(css_vars)

    # Extract fonts from CSS
    fonts = _extract_fonts(content)

    # Extract component patterns
    components = _extract_component_patterns(content)

    # Extract text style definitions
    text_styles = _extract_text_styles(content)

    spec: dict[str, Any] = {
        "source_file": tpl_path.name,
        "colors": colors,
        "fonts": fonts,
        "text_styles": text_styles,
        "tokens": {
            "css_variables": css_vars,
            "spacing": spacing,
            "typography": typography,
            "radii": radii,
            "shadows": shadows,
        },
        "components": components,
    }

    # Write spec.json
    spec_path = out_dir / "spec.json"
    with open(spec_path, "w", encoding="utf-8") as f:
        json.dump(spec, f, indent=2)

    # Generate template_meta.json
    try:
        from emit_template_meta import write_template_meta
        manifest = {
            "source_filename": tpl_path.name,
            "name": tpl_path.stem.replace("_", " ").replace("-", " ").title(),
        }
        write_template_meta(spec, manifest, out_dir)
    except Exception as e:
        logger.warning("Failed to generate template_meta.json: %s", e)

    return spec


def _extract_css_variables(content: str) -> dict[str, str]:
    """Extract all CSS custom properties from :root blocks."""
    vars_dict: dict[str, str] = {}

    # Match :root { ... } blocks (handle multi-line)
    root_pattern = re.compile(r':root\s*\{([^}]+)\}', re.DOTALL)
    for match in root_pattern.finditer(content):
        block = match.group(1)
        # Match --name: value; pairs
        var_pattern = re.compile(r'--([a-zA-Z0-9_-]+)\s*:\s*([^;]+);')
        for var_match in var_pattern.finditer(block):
            name, value = var_match.groups()
            vars_dict[f"--{name}"] = value.strip()

    return vars_dict


def _extract_color_tokens(css_vars: dict[str, str]) -> list[dict[str, Any]]:
    """Extract and classify color tokens from CSS variables."""
    colors: list[dict[str, Any]] = []
    seen_hex: set[str] = set()

    # Color-related keywords in variable names
    color_keywords = [
        "color", "bg", "background", "brand", "primary", "accent",
        "surface", "ink", "text", "border", "success", "error",
        "warning", "info", "muted", "line", "shadow"
    ]

    for var_name, value in css_vars.items():
        var_lower = var_name.lower()

        # Check if this is likely a color variable
        is_color_var = any(kw in var_lower for kw in color_keywords)

        # Check if the value is a color
        hex_match = re.match(r'^#([0-9A-Fa-f]{3,8})$', value)
        rgb_match = re.match(r'^rgba?\s*\(', value)
        hsl_match = re.match(r'^hsla?\s*\(', value)

        hex_val = None
        if hex_match:
            hex_val = _normalize_hex(value)
        elif rgb_match:
            hex_val = _rgb_to_hex(value)
        elif hsl_match:
            # Skip HSL for now - complex to convert
            continue

        if hex_val and (is_color_var or hex_match or rgb_match):
            # Dedupe by hex value
            if hex_val.upper() in seen_hex:
                continue
            seen_hex.add(hex_val.upper())

            role = _classify_color_role(var_name)
            colors.append({
                "hex": hex_val.upper(),
                "var": var_name,
                "role": role,
            })

    # Sort by role priority
    role_priority = ["primary", "brand", "accent", "background", "surface", "text", "border", "success", "error", "warning", "info", "other"]
    colors.sort(key=lambda c: (role_priority.index(c["role"]) if c["role"] in role_priority else 99, c["var"]))

    return colors[:20]  # Limit to top 20 colors


def _normalize_hex(hex_color: str) -> str:
    """Normalize hex color to 6-digit uppercase format."""
    hex_color = hex_color.lstrip("#")
    if len(hex_color) == 3:
        hex_color = "".join(c * 2 for c in hex_color)
    elif len(hex_color) == 8:
        hex_color = hex_color[:6]  # Strip alpha
    return f"#{hex_color.upper()}"


def _rgb_to_hex(rgb_str: str) -> str | None:
    """Convert rgb/rgba string to hex."""
    match = re.match(r'rgba?\s*\(\s*(\d+)\s*,\s*(\d+)\s*,\s*(\d+)', rgb_str)
    if match:
        r, g, b = int(match.group(1)), int(match.group(2)), int(match.group(3))
        return f"#{r:02X}{g:02X}{b:02X}"
    return None


def _classify_color_role(var_name: str) -> str:
    """Classify color role based on variable name."""
    name_lower = var_name.lower()

    if "primary" in name_lower:
        return "primary"
    if "brand" in name_lower:
        return "brand"
    if "accent" in name_lower:
        return "accent"
    if any(kw in name_lower for kw in ["bg", "background", "surface"]):
        return "background"
    if any(kw in name_lower for kw in ["text", "ink", "foreground"]):
        return "text"
    if any(kw in name_lower for kw in ["border", "line", "divider"]):
        return "border"
    if "success" in name_lower:
        return "success"
    if "error" in name_lower or "danger" in name_lower:
        return "error"
    if "warning" in name_lower:
        return "warning"
    if "info" in name_lower:
        return "info"
    return "other"


def _extract_spacing_tokens(css_vars: dict[str, str]) -> dict[str, str]:
    """Extract spacing tokens from CSS variables."""
    spacing: dict[str, str] = {}
    for var_name, value in css_vars.items():
        if "spacing" in var_name.lower() or "gap" in var_name.lower():
            spacing[var_name] = value
    return spacing


def _extract_typography_tokens(css_vars: dict[str, str]) -> dict[str, str]:
    """Extract typography tokens from CSS variables."""
    typography: dict[str, str] = {}
    for var_name, value in css_vars.items():
        var_lower = var_name.lower()
        if any(kw in var_lower for kw in ["font", "text-", "letter-spacing", "line-height"]):
            typography[var_name] = value
    return typography


def _extract_radius_tokens(css_vars: dict[str, str]) -> dict[str, str]:
    """Extract border radius tokens from CSS variables."""
    radii: dict[str, str] = {}
    for var_name, value in css_vars.items():
        if "radius" in var_name.lower() or "rounded" in var_name.lower():
            radii[var_name] = value
    return radii


def _extract_shadow_tokens(css_vars: dict[str, str]) -> dict[str, str]:
    """Extract shadow tokens from CSS variables."""
    shadows: dict[str, str] = {}
    for var_name, value in css_vars.items():
        if "shadow" in var_name.lower():
            shadows[var_name] = value
    return shadows


def _extract_fonts(content: str) -> list[str]:
    """Extract font family names from CSS."""
    fonts: list[str] = []
    seen: set[str] = set()

    # Match font-family declarations
    font_pattern = re.compile(r'font-family\s*:\s*([^;]+);', re.IGNORECASE)
    for match in font_pattern.finditer(content):
        font_stack = match.group(1).strip()
        # Extract first font (primary)
        first_font = font_stack.split(",")[0].strip().strip("'\"")
        if first_font and first_font.lower() not in seen:
            seen.add(first_font.lower())
            fonts.append(first_font)

    # Also check CSS variable values for font stacks
    var_pattern = re.compile(r'--[a-zA-Z0-9_-]*font[a-zA-Z0-9_-]*\s*:\s*([^;]+);', re.IGNORECASE)
    for match in var_pattern.finditer(content):
        font_stack = match.group(1).strip()
        first_font = font_stack.split(",")[0].strip().strip("'\"")
        if first_font and first_font.lower() not in seen:
            seen.add(first_font.lower())
            fonts.append(first_font)

    return fonts[:5]  # Limit to 5 fonts


def _extract_text_styles(content: str) -> list[dict[str, Any]]:
    """Extract text style patterns from CSS rules."""
    text_styles: list[dict[str, Any]] = []

    # Match CSS rules with font-size (simplified parsing)
    # This pattern captures selector and the rule block
    rule_pattern = re.compile(
        r'([.#]?[a-zA-Z][a-zA-Z0-9_-]*(?:\s*,\s*[.#]?[a-zA-Z][a-zA-Z0-9_-]*)*)\s*\{([^}]+)\}',
        re.DOTALL
    )

    for match in rule_pattern.finditer(content):
        selector = match.group(1).strip()
        block = match.group(2)

        # Extract font-size
        size_match = re.search(r'font-size\s*:\s*([^;]+);', block)
        if not size_match:
            continue

        size = size_match.group(1).strip()

        # Extract font-weight
        weight_match = re.search(r'font-weight\s*:\s*([^;]+);', block)
        weight = weight_match.group(1).strip() if weight_match else "400"

        # Extract font-family
        family_match = re.search(r'font-family\s*:\s*([^;]+);', block)
        family = family_match.group(1).strip().split(",")[0].strip("'\"") if family_match else None

        # Extract letter-spacing
        spacing_match = re.search(r'letter-spacing\s*:\s*([^;]+);', block)
        letter_spacing = spacing_match.group(1).strip() if spacing_match else None

        # Extract line-height
        line_height_match = re.search(r'line-height\s*:\s*([^;]+);', block)
        line_height = line_height_match.group(1).strip() if line_height_match else None

        # Extract color (exclude border-color, outline-color, text-decoration-color, etc.)
        color_match = re.search(r'(?<![a-z-])color\s*:\s*([^;]+);', block)
        color = color_match.group(1).strip() if color_match else None

        # Use first selector only
        primary_selector = selector.split(",")[0].strip()

        text_styles.append({
            "selector": primary_selector,
            "size": size,
            "weight": weight,
            "family": family,
            "letter_spacing": letter_spacing,
            "line_height": line_height,
            "color": color,
        })

    # Dedupe by selector
    seen_selectors: set[str] = set()
    deduped: list[dict[str, Any]] = []
    for style in text_styles:
        if style["selector"] not in seen_selectors:
            seen_selectors.add(style["selector"])
            deduped.append(style)

    return deduped[:20]  # Limit to 20 styles


def _extract_component_patterns(content: str) -> list[dict[str, Any]]:
    """Extract reusable component class patterns."""
    components: list[dict[str, Any]] = []

    # Common component class prefixes
    component_prefixes = [
        "btn", "button", "card", "pill", "tag", "chip", "badge",
        "modal", "nav", "header", "footer", "hero", "grid",
        "form", "input", "label", "icon", "avatar", "tooltip"
    ]

    for prefix in component_prefixes:
        # Count variants matching this prefix
        pattern = re.compile(rf'\.{prefix}[a-zA-Z0-9_-]*\s*\{{', re.IGNORECASE)
        matches = pattern.findall(content)
        if matches:
            # Extract unique class names
            class_pattern = re.compile(rf'\.({prefix}[a-zA-Z0-9_-]*)', re.IGNORECASE)
            class_matches = class_pattern.findall(content)
            unique_classes = list(set(class_matches))

            components.append({
                "type": prefix,
                "variant_count": len(unique_classes),
                "variants": unique_classes[:10],  # Cap at 10 variants
            })

    return components
