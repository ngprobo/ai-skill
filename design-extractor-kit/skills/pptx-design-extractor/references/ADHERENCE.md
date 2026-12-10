# Brand Adherence Checking

Given a design pack and a `.pptx` to audit, `check_adherence.py` walks every shape and text run, comparing against approved colors, fonts, and type scale.

## Building the approved sets

From the spec:

- **Approved colors** = theme color slots ∪ all `#RRGGBB` token values ∪ top 8 observed colors
- **Approved fonts** = theme major/minor fonts ∪ token heading/body fonts ∪ observed fonts with ≥2 occurrences
- **Approved sizes** = every size observed across all slides ∪ every size in `text_styles`

This intentionally errs on the permissive side. The most common false-positive in adherence checking is a brand color that's also used as a legitimate variant (e.g., a slightly lighter tint of the primary). The "top 8 observed" rule absorbs those.

## Severity ladder

| Severity | Trigger |
|---|---|
| critical | Off-palette color (background, fill, or text); off-set font |
| warning  | Type-scale drift >1pt from the nearest approved size |
| info     | (reserved for future stylistic checks — alignment, spacing, etc.) |

## Score

```
score = 1.0 - 0.10 × critical - 0.02 × warning - 0.005 × info  (floored at 0.0)
```

A deck with no violations scores 1.0. Five criticals drops to 0.5. The score is meant to be a quick health gauge, not a precise grade — read the violations themselves for actionable info.

## Output

```json
{
  "schema_version": 1,
  "compared_against": "design_spec",
  "target": "new_deck.pptx",
  "summary": { "critical": 1, "warning": 4, "info": 0, "score": 0.82, "violations_total": 5 },
  "violations": [
    {
      "slide": 2,
      "severity": "critical",
      "category": "color",
      "found": "#FF00FF",
      "expected_one_of": ["#111827", "#1E40AF", "#6B7280", "#F59E0B", "#F9FAFB"],
      "where": "shape shape fill",
      "fix_hint": "Replace with an approved brand color"
    }
  ]
}
```

## Tuning

If the audit is too noisy or too lenient, change the constants at the top of `_approved_*`:

- Loosen colors: include more `observed_colors` (e.g., top 12 instead of top 8)
- Loosen fonts: drop the `occurrences >= 2` filter
- Tighten type scale: lower the 1pt tolerance to 0.5pt

## What's not checked (v1)

- Logo placement, sizing, or clear-space rules
- Layout drift (placeholder positions moved off-grid)
- Component-level rules (table header styling, chart color sequence ordering)
- Line spacing, character spacing, alignment
- Gradient fills, picture fills, transparency

These are tagged as planned for v2.
