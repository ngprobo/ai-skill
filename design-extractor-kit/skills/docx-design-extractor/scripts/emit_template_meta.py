"""Generate template_meta.json from DOCX extraction data."""

from __future__ import annotations

import json
import logging
import re
import sys
from pathlib import Path
from typing import Any, Callable

# Add this directory to path for sibling imports
sys.path.insert(0, str(Path(__file__).resolve().parent))
from style_grouping import group_styles, get_style_summary

logger = logging.getLogger(__name__)


def _safe_extract(func: Callable[..., Any], *args: Any, default: Any = None, **kwargs: Any) -> Any:
    """Call func with args, return default on any exception."""
    try:
        return func(*args, **kwargs)
    except Exception:
        return default


def generate_template_meta(
    spec: dict[str, Any],
    manifest: dict[str, Any],
    pack_dir: Path,
) -> dict[str, Any]:
    """Generate template_meta.json from DOCX spec.

    Each field is extracted defensively - if one field fails, others still populate.

    Args:
        spec: The spec.json content
        manifest: The manifest.json content
        pack_dir: Path to the pack directory

    Returns:
        template_meta dict ready to write to JSON
    """
    # Source filename without extension
    source_name = manifest.get("source_filename", manifest.get("name", ""))
    name = source_name.rsplit(".", 1)[0] if source_name else "Untitled"

    # Colors from theme
    def extract_colors() -> list[dict[str, Any]]:
        theme = spec.get("theme", {})
        colors: list[dict[str, Any]] = []
        theme_colors = theme.get("colors", {})
        color_priority = ["accent1", "accent2", "dk1", "lt1", "dk2", "lt2"]
        for role in color_priority:
            hex_val = theme_colors.get(role)
            if hex_val:
                colors.append({
                    "hex": f"#{hex_val}" if not hex_val.startswith("#") else hex_val,
                    "role": role,
                })
            if len(colors) >= 4:
                break
        return colors

    # Font label from theme fonts
    def extract_font_label() -> str | None:
        theme = spec.get("theme", {})
        theme_fonts = theme.get("fonts", {})
        major_font = theme_fonts.get("major", "")
        minor_font = theme_fonts.get("minor", "")
        fonts = [f for f in [major_font, minor_font] if f]
        return " / ".join(fonts) if fonts else None

    # Style grouping
    def extract_style_summary() -> list[dict[str, Any]]:
        styles = spec.get("styles", [])
        grouped_styles = group_styles(styles)
        return get_style_summary(grouped_styles)

    # Text styles
    def extract_text_styles() -> list[dict[str, Any]]:
        styles = spec.get("styles", [])
        return _synthesize_text_styles(styles)

    return {
        "name": name,
        "kind": "document",
        "summary": None,
        "when_to_use": _safe_extract(_generate_when_to_use, spec, default=None),
        "colors": _safe_extract(extract_colors, default=[]),
        "font_label": _safe_extract(extract_font_label, default=None),
        "text_styles": _safe_extract(extract_text_styles, default=[]),
        "logos": _safe_extract(_detect_logos, spec.get("images", []), default=[]),
        "tone_label": None,
        "guidelines": None,
        "outline": _safe_extract(_extract_outline, spec.get("content_structure", []), default=[]),
        "style_summary": _safe_extract(extract_style_summary, default=[]),
        "page_dimensions": _safe_extract(_extract_page_dimensions, spec.get("page_layout", []), default=[]),
        "rules": _safe_extract(_extract_text_rules, spec, default=[]),
    }


def _synthesize_text_styles(styles: list[dict[str, Any]]) -> list[dict[str, Any]]:
    """Synthesize text style entries from extracted styles."""
    text_styles = []

    # Map of style names to look for
    target_styles = {
        "Heading 1": "h1",
        "Heading 2": "h2",
        "Heading 3": "h3",
        "Normal": "body",
        "Title": "title",
        "Subtitle": "subtitle",
    }

    for style in styles:
        style_name = style.get("name", "")
        role = target_styles.get(style_name)
        if not role:
            continue

        font_info = style.get("font", {})
        text_styles.append({
            "name": role,
            "original_name": style_name,
            "font": font_info.get("name"),
            "size_pt": font_info.get("size"),
            "weight": 700 if font_info.get("bold") else 400,
            "color": font_info.get("color"),
        })

    return text_styles


def _extract_outline(content_structure: list[dict[str, Any]]) -> list[dict[str, Any]]:
    """Extract document outline from heading-styled paragraphs.

    Collects all text that has heading formatting (Title, Heading 1-9, Subtitle)
    to show the document's structural outline.

    Returns:
        List of outline entries with level and text.
    """
    outline = []

    for para in content_structure:
        style = para.get("style", "")
        text = para.get("text", "").strip()

        if not style or not text:
            continue

        # Determine heading level from style name
        level = _get_heading_level(style)
        if level is None:
            continue

        outline.append({
            "level": level,
            "style": style,
            "text": text[:200],  # Cap at 200 chars
        })

    return outline


def _get_heading_level(style: str) -> int | None:
    """Get heading level from style name.

    Returns:
        0 for Title/DocTitle, 1-9 for Heading N, 1 for Subtitle/SectionHeading, None for non-headings.
    """
    if style in ("Title", "DocTitle"):
        return 0
    if style in ("Subtitle", "DocSubtitle"):
        return 1

    # Match "Heading N" or "HeadingN" patterns
    if style.startswith("Heading "):
        try:
            return int(style.replace("Heading ", "").strip())
        except ValueError:
            return None
    if style.startswith("Heading"):
        try:
            return int(style.replace("Heading", "").strip())
        except ValueError:
            return None

    # Match "TOC Heading" as level 1
    if style == "TOC Heading":
        return 1

    # Custom heading styles commonly used in templates
    style_lower = style.lower()
    if "sectionheading" in style_lower or "section heading" in style_lower:
        return 1
    if "chapterheading" in style_lower or "chapter heading" in style_lower:
        return 1

    return None


def _extract_page_dimensions(page_layout: list[dict[str, Any]]) -> list[dict[str, Any]]:
    """Extract page dimension info from page layout."""
    dimensions = []

    for section in page_layout:
        dim = {
            "width_in": section.get("page_width"),
            "height_in": section.get("page_height"),
            "margins": {
                "left": section.get("left_margin"),
                "right": section.get("right_margin"),
                "top": section.get("top_margin"),
                "bottom": section.get("bottom_margin"),
            },
            "orientation": section.get("orientation"),
            "columns": section.get("columns", {}).get("num", 1),
        }
        dimensions.append(dim)

    return dimensions


# ---------------------------------------------------------------------------
# LLM-based metadata extraction (when_to_use + rules in single call)
# ---------------------------------------------------------------------------
#
# DOCX templates may contain interpretive guidance for users filling out the
# template. Unlike PPTX (which has dedicated instructional slides), DOCX
# guidance is interleaved with actual content, making pattern-based detection
# unreliable (e.g., FAQ content naturally contains "must", "should", etc.).
#
# We use a single Haiku call to:
# 1. Generate a "when_to_use" sentence describing when to use this template
# 2. Identify paragraphs that contain guidance text for template users

_TEMPLATE_ANALYSIS_PROMPT = """Analyze this document template and extract two things:

1. **when_to_use**: A single short sentence describing when to use this template.
   Examples: "Use for product launch announcements and press releases." or "Use for formal business proposals."

2. **rules**: List of guidance text found in the document. Each rule has:
   - "index": paragraph number where found
   - "category": "content" (writing/content guidance) or "visual" (formatting/style guidance)

   Guidance text is explicit instructions written BY the template author FOR people using the template.

   Content guidance examples (category: "content"):
   - "Lead with the strongest testimonial", "Write the headline last"
   - "Paragraph one must start with a date line"
   - "Get manager approval before publishing"

   Visual guidance examples (category: "visual"):
   - "Use only approved photography"
   - "Include 'Amazon Confidential' in the footer"
   - "Match these color values for brand consistency"

   NOT guidance (skip these):
   - The document's actual content (FAQ answers, product descriptions, filled-in examples)
   - Simple field placeholders like [Name], [Date], [Company]
   - Boilerplate (copyright notices, legal disclaimers)
   - Section headers or navigation text

PARAGRAPHS:
{paragraphs}

Return JSON only:
{{"when_to_use": "Use for ...", "rules": [{{"index": 1, "category": "content"}}, {{"index": 5, "category": "visual"}}]}}"""


# Cache for LLM results to avoid duplicate calls
_llm_cache: dict[str, dict[str, Any]] = {}


def _extract_json_from_response(text: str) -> dict[str, Any] | None:
    """Extract JSON object from LLM response that may include markdown or explanation."""
    # Try direct parse first
    try:
        return json.loads(text)
    except json.JSONDecodeError:
        pass

    # Try extracting from markdown code block
    code_block_match = re.search(r"```(?:json)?\s*\n?(.*?)\n?```", text, re.DOTALL)
    if code_block_match:
        try:
            return json.loads(code_block_match.group(1).strip())
        except json.JSONDecodeError:
            pass

    # Try finding JSON object pattern
    json_match = re.search(r"\{.*\}", text, re.DOTALL)
    if json_match:
        try:
            return json.loads(json_match.group(0))
        except json.JSONDecodeError:
            pass

    return None


def _analyze_template_with_llm(spec: dict[str, Any]) -> dict[str, Any]:
    """Analyze template with LLM to get when_to_use and guidance indices.

    Returns dict with 'when_to_use' (str|None) and 'guidance_indices' (list[int]).
    Results are cached per spec to avoid duplicate calls.
    """
    # Build cache key from first few paragraphs
    content_key = str(spec.get("content_structure", [])[:5])
    if content_key in _llm_cache:
        return _llm_cache[content_key]

    # Collect all candidate paragraphs
    candidates: list[tuple[str, str]] = []  # (text, location)

    for para in spec.get("content_structure", []):
        text = para.get("text", "").strip()
        if text and 10 <= len(text) <= 1000:
            candidates.append((text, "body"))

    headers_footers = spec.get("headers_footers", [])
    if isinstance(headers_footers, list):
        for hf_section in headers_footers:
            for section_type in ["header", "footer"]:
                hf_dict = hf_section.get(f"{section_type}s", {})
                if isinstance(hf_dict, dict):
                    for hf_type, paras in hf_dict.items():
                        if isinstance(paras, list):
                            for para in paras:
                                text = para.get("text", "").strip() if isinstance(para, dict) else str(para).strip()
                                if text and 10 <= len(text) <= 1000:
                                    candidates.append((text, section_type))

    for table in spec.get("tables", []):
        row_data = table.get("row_data", []) or table.get("rows", [])
        for row in row_data:
            if not isinstance(row, dict):
                continue
            for cell in row.get("cells", []):
                text = cell.get("text", "").strip() if isinstance(cell, dict) else str(cell).strip()
                if text and 10 <= len(text) <= 1000:
                    candidates.append((text, "table"))

    result = {"when_to_use": None, "rules": [], "candidates": candidates}

    if not candidates:
        _llm_cache[content_key] = result
        return result

    # Call LLM
    llm_result = _call_template_analysis_llm(candidates)
    result["when_to_use"] = llm_result.get("when_to_use")
    result["rules"] = llm_result.get("rules", [])

    _llm_cache[content_key] = result
    return result


def _call_template_analysis_llm(
    candidates: list[tuple[str, str]],
    model_id: str = "us.anthropic.claude-haiku-4-5-20251001-v1:0",
) -> dict[str, Any]:
    """Call Haiku to analyze template and extract when_to_use + rules."""
    try:
        from aws_quick_work.qw_core.clients.bedrock_runtime import get_bedrock_runtime_client
        from aws_quick_work.qw_core.clients.dataplane_headers import DataPlaneContext
        from aws_quick_work.qw_core.metrics.sources import BedrockCallSource
    except ImportError:
        return {}

    try:
        client = get_bedrock_runtime_client(
            source=BedrockCallSource.SYSTEM,
            context=DataPlaneContext.USER_FOREGROUND,
        )
    except Exception:
        return {}

    # Build numbered paragraph list
    paragraphs_text = "\n".join(
        f"{i}. {text[:500]}"
        for i, (text, _) in enumerate(candidates)
    )

    prompt = _TEMPLATE_ANALYSIS_PROMPT.format(paragraphs=paragraphs_text)

    try:
        response = client.invoke_model(
            modelId=model_id,
            body=json.dumps({
                "anthropic_version": "bedrock-2023-05-31",
                "max_tokens": 1000,
                "messages": [{"role": "user", "content": prompt}],
            }),
        )
        result = json.loads(response["body"].read())
        text = result["content"][0]["text"].strip()

        # Extract JSON from response (may be wrapped in markdown code blocks)
        parsed = _extract_json_from_response(text)
        if parsed is None:
            return {}
        return {
            "when_to_use": parsed.get("when_to_use"),
            "rules": parsed.get("rules", []),
        }
    except Exception:
        return {}


def _generate_when_to_use(spec: dict[str, Any]) -> str | None:
    """Generate when_to_use from cached LLM analysis."""
    result = _analyze_template_with_llm(spec)
    return result.get("when_to_use")


def _extract_text_rules(spec: dict[str, Any]) -> list[str]:
    """Extract guidance text rules from cached LLM analysis.

    Returns a simple list of rule strings for template_meta.json.
    """
    result = _analyze_template_with_llm(spec)
    candidates = result.get("candidates", [])
    llm_rules = result.get("rules", [])

    rules: list[str] = []
    seen_texts: set[str] = set()
    for rule_info in llm_rules:
        idx = rule_info.get("index") if isinstance(rule_info, dict) else None
        if idx is None or not (0 <= idx < len(candidates)):
            continue
        text, _location = candidates[idx]
        dedup_key = text[:50].lower()
        if dedup_key not in seen_texts:
            seen_texts.add(dedup_key)
            rules.append(text)

    return rules


def _detect_logos(images: list[dict[str, Any]]) -> list[dict[str, Any]]:
    """Detect potential logo images using heuristics.

    Heuristics:
    - Small images (< 15% of page area)
    - In header/footer regions
    - Image naming patterns ("logo", "brand", company names)
    """
    logos: list[dict[str, Any]] = []

    for img in images:
        is_logo = False
        confidence: float = 0.0

        # Check filename for logo-related keywords
        filename = img.get("filename", "").lower()
        extracted_path = img.get("extracted_path", "")

        if any(kw in filename for kw in ["logo", "brand", "icon", "emblem"]):
            is_logo = True
            confidence = 0.9

        # Check location (header/footer)
        location = img.get("location", "")
        if "header" in location.lower() or "footer" in location.lower():
            is_logo = True
            confidence = max(confidence, 0.7)

        # Check size (small images are more likely logos, but only if another signal is present)
        width = img.get("width", 0)
        height = img.get("height", 0)
        if width and height:
            # Assume ~8.5x11 page = ~7650x9900 EMU
            page_area = 7650 * 9900
            img_area = width * height
            if img_area < page_area * 0.15:
                # Size alone isn't sufficient - require at least one other signal
                if confidence >= 0.5:
                    is_logo = True
                confidence = max(confidence, 0.5)

        if is_logo and extracted_path:
            logo_id = f"logo-{len(logos) + 1}" if len(logos) > 0 else "primary"
            logos.append({
                "id": logo_id,
                "path": extracted_path,
                "confidence": confidence,
            })

    return logos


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
