---
name: select-top-safety-observations
display_name: Select Top Safety Observations
description: "Select the monthly CPI APJC Kingpin Top 5 safety observations (plus one recognition) from a CPI Observations breakout XLSX, using the locked data-driven model. Use when the user says 'select top safety observations', 'pick the top safety observations for <month>', 'build key safety observations', or wants the monthly Best Safety Awareness / newsletter picks chosen from the Procore export."
icon: "🦺"
trigger: select top safety observations
inputs:
  - name: breakout_xlsx_path
    description: "Path to the month's CPI Observations breakout XLSX export (must include the Observation Potential Severity, Hazard, and Description columns — the 2026-10-22-era export schema)."
    type: path
    required: true
  - name: target_month
    description: "Month to select observations for, as YYYY-MM (e.g. 2026-10)."
    type: string
    required: true
tools: [run_python, run_python_on_device, file_read, file_write, file_read_docx, file_edit, run_javascript, file_get_pages_raster, open_in_session_tab, folder_list, fdfind, file_copy]
scripts: [select_top_safety_obs.py]
---

## Overview

Selects the CPI APJC Kingpin monthly **Top 5 safety observations** (hazard picks across regions) plus **one separate Recognition** (best positive observation), from a Procore "CPI Observations breakout" XLSX. The selection model is **locked** (confirmed 2026-10-22). This skill applies it deterministically through a bundled scorer, so results are reproducible and auditable rather than a fresh judgment each month.

Use it at month-end (or whenever the user wants the picks) once the month's breakout export is available. The output is the ranked Top 5 with full Procore descriptions, ready for the Key Safety Observations document, the Best Safety Awareness email, or the monthly CPI Safety Review. Each entry is written as **What happened → Why it matters → Lesson + PM recognition**.

## The locked selection model (do not re-litigate)

Two steps, in order:

1. **Region representation first.** Fixed slot quota per region (not man-hours-derived; man-hours is context only): **North Asia 2 · SEA 1 · India 1 · Australia 1** = 5 slots.
   - Region → cluster map: **SEA** = CGK, KUL, BKK · **India** = HYD, BOM · **Australia** = SYD, MEL · **North Asia** = SIN, ZHY, ICN, NRT.
2. **Score within each region** to fill its slots:
   ```
   Score = PotentialSeverity × 0.60 + HazardTrend × 0.20 + ActionQuality × 0.20
   ```
   - **PotentialSeverity**: from `Observation Potential Severity`. Tier 1 = 4, Tier 2 = 3, Tier 3 = 2, Tier 4 = 1, missing = 0.
   - **HazardTrend**: `(0.10 × YTD-frequency-relative + 0.90 × Tier-1-share) × 4` over the YTD CPI-PM safety set (the 10/90 split is locked).
   - **ActionQuality**: 4 if the Description names a permanent control (install/replace/barricade/eliminate/SOP/permit/LOTO/isolate/engineer/sling/stop-work…), else 2.5 if a Contributing Condition is present, else 1.

**Locked rules that are easy to get wrong:**
- **No severity gate.** A Tier 4 can win a slot if a region only has Tier 4 candidates.
- **Positives never fill a hazard slot.** The single best-scoring Positive of the month becomes the separate **Recognition**.
- **Evidence and Proactivity are not in the formula** (removed during calibration).

## Scope of the candidate set

- **Category = Safety, raised by a registered CPI PM.** The roster is the same one as Appendix A of the UOR report: `mapping.json` → `cpi_pms` in the workspace (33 PMs as of 2026-11-20). Pass it to the scorer so roster changes (joiners, promotions, exclusions) flow through automatically. Match names **exactly** on the Procore `Created By` value. Partial matching can pick up similar names, and Procore display names differ from email names (e.g. "Eric Wang (CPI)", "Pawankumar Kharat").
- **Exclude Type = "Incident Action".** These are follow-up actions tied to incidents, not observations, and the user excludes them from every observation count. They're removed before both the month's candidates and the YTD hazard-trend base.

## Workflow

### Step 1: Load, filter, score, select
- **Mode**: `deterministic`
- **Tool**: `run_python` (bundled `select_top_safety_obs.py`), or `run_python_on_device` as the fallback below
- **Input**: `{{breakout_xlsx_path}}`, `{{target_month}}`, roster from `mapping.json`
- **Output**: `select_top_safety(path, month, roster)` returns `{top5, recognition, runner_ups, diagnostics}`: 5 hazard picks (region quota 2/1/1/1), the best Positive as recognition, the next-best hazard per region, and diagnostics (counts by region, shortfalls, hazard-trend sample, roster size).
- **How**: run the bundled script fresh each time. A module loaded in a prior turn doesn't survive a sandbox reset, and `importlib` is blocked.
- **Fallback when the file won't reach the cloud sandbox**: the breakout often lives on the user's Mac (`~/Downloads/Kingpin/raw/`), and copying it to the workspace can fail (gateway timeout / 408). In that case, paste the script body into `run_python_on_device`, pass the roster list inline, and print the result as JSON. The scoring is identical.
- **Validate**: exactly 5 hazard slots filled with non-Positive observations; recognition is a Positive and not among the 5; `shortfalls` is empty. Print each pick's score and the runner-up per region so the ranking is auditable, and flag near-ties (within ~0.02).
- **On failure**: a `ValueError` about missing columns means an old export schema; ask for the current breakout. If the path is wrong, find the month's XLSX with `fdfind` under Downloads/Kingpin.

### Step 2: Compose
- **Mode**: `agentic`
- **Input**: the selected `top5` + `recognition` (each carries the verbatim Description)
- **Output**: each pick written as **What happened → Why it matters → Lesson for your site**, plus a ★ Recognition line, in the locked Key Safety Observations DOCX format. "What happened" and any recorded action come from the Procore Description. "Why it matters" and "Lesson" are the guidance layer.
- **Validate**: every factual claim traces to the Description. If no corrective action is recorded, say "the record does not state the corrective action taken" rather than inventing one.

### Step 3: Deliver (optional)
- **Mode**: `agentic`
- **Input**: the composed Top 5 + Recognition
- **Output**: the Key Safety Observations DOCX, Best Safety Awareness email, or CPI Safety Review section, saved to `Downloads/Kingpin/report/` and `analysis/` if the user wants it kept. If the same month's file already exists, say it will be replaced.
- **Validate**: render/preview before finalizing.

## Output

- **Top 5 hazard observations** across regions (North Asia 2 · SEA 1 · India 1 · Australia 1), ranked by the locked score, each with region/cluster, tier, hazard, PM, Finding ID and verbatim description.
- **One Recognition** (best Positive of the month), separate from the five.
- Runner-ups per region and any near-ties, so the user can see how close the calls were.

## Lessons Learned

### Do
- Treat the model as **locked**: apply it, show the scores, report the result.
- Use the current roster from `mapping.json` every run. The old hard-coded list went stale as PMs joined, left or were promoted.
- Pull a **fresh** export each month. Late entries change a month's counts and tiers between pulls, though a re-run usually confirms the same picks.
- Flag when a pick, or the runner-up, is the curator's own (Probo) observation.

### Don't
- Don't re-introduce the severity gate, Evidence/Proactivity, or a man-hours quota.
- Don't let a Positive fill a hazard slot.
- Don't count Incident Actions as observations or let them into the hazard-trend base.
- Don't invent corrective actions, clause numbers, or Procore links that aren't in the export.

### Common Failures
- **Old export schema** → `ValueError`; ask for the current breakout.
- **Untiered observations** score severity 0 and effectively can't win; nudge PMs to fill the field.
- **Region shortfall** → `shortfalls` names it; fill what exists and flag.
- **Cloud upload of the breakout fails** → run on-device with the roster passed inline.

### When to Ask the User
- A region can't fill its quota, or a pick is the curator's own observation.
- The target month is still in progress (picks can change); confirm before treating as final.
- Any change to the locked model or the roster.
