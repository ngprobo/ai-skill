---
name: cpi-uor-report
display_name: CPI Safety UOR Report (DCCD-tied)
description: "Refresh the CPI APJC Kingpin Unsafe Observation Rate report (goal #1115956) from a new Procore 'CPI Observations breakout' XLSX. Use whenever the user says 'refresh UOR report', 'update UOR', 'new observations raw data', 'build the safety report (Obs + UOR)', or asks to confirm UOR against the DCCD dashboard. Ties the headline to DCCD by re-pulling every month's hours fresh, keeps the 2026 CPI PM roster current, then produces the PDF and saves it to report/ and analysis/."
icon: "📉"
trigger: refresh UOR report
inputs:
  - name: observations_breakout_path
    description: "Path to the Procore 'CPI Observations  breakout_YYYY-MM-DD.xlsx' (note the DOUBLE space). Usually in workspace/attached_files/ or /Users/ngprobo/Downloads/Kingpin/raw/."
    type: path
    required: true
  - name: data_pull_date
    description: "Procore export date shown on the report and appendix labels, e.g. 20-Nov-2026 (taken from the filename)."
    type: string
    required: true
tools: [fdfind, run_python, run_python_with_write, get_dashboard_filter_info, get_dashboard_sheet, file_get_page_raster, file_read_image, open_in_session_tab, file_copy, file_matches, load_tools, run_python_on_device]
scripts: [uor_build.py]
---

## Overview

Builds the CPI APJC Kingpin Safety Report — Observations & UOR (goal #1115956, target UOR > 100.64, higher is better). Unsafe counts come from the Procore breakout. Hours come from the DCCD Health & Safety 2.0 dashboard, pulled month by month **on every run**, so the headline ties exactly to the dashboard UOR leadership sees. The goal is measured on the **cumulative** UOR, so that leads the GSU, the KPI tiles and the summary. Output is a PDF: GSU + KPIs + cumulative line, a dual-axis monthly chart, and Appendix A (CPI PMs) / B (Cluster Managers) with monthly Unsafe/Positive subtotal rows, saved to both Kingpin folders.

**State from previous chats** lives in `/Users/ngprobo/Downloads/Kingpin/state/` (`mapping.json` roster, `HANDOFF_Kingpin_Skills.md`). Copy `mapping.json` into the workspace before Step 4 if it isn't there.

## Workflow

### Step 1: Refine the breakout
- **Mode**: `deterministic`
- **Tool**: `run_python` (`refine_breakout()` from `uor_build.py`), or `run_python_on_device` if the file won't upload
- **Input**: `{{observations_breakout_path}}`
- **Output**: `obs_<date>.json` with monthly obs/unsafe/positive counts, YTD totals and per-creator monthly counts (Feb onward)
- **Filter**: Category = Safety, year = 2026, Project Region = APAC, Project Department contains "Critical Projects Implementation". **Type = "Incident Action" is excluded** (built into the script): these are follow-up actions on incidents, not observations, and the user excludes them from every count. Unsafe = Unsafe Act + Unsafe Condition. Positive = Positive Safety Observation.
- **Validate**: The date range reaches the pull date. Compare each month to the last cycle and state the change; rises in past months come from late entries in Procore, not errors.
- **On failure**: If `import uor_build` fails after a sandbox reset, re-run `load_skill("cpi-uor-report")` or inline the logic. If the breakout won't copy into the workspace (gateway timeout / 408), read and summarise it with `run_python_on_device` and print the counts as JSON.

### Step 2: Pull every month's hours fresh from DCCD
- **Mode**: `deterministic`
- **Tool**: `get_dashboard_sheet` (loop inside `run_python` with `tools=["get_dashboard_sheet"]`, `timeout=120`; use `pull_dccd_months()`)
- **Input**: Dashboard `arn:aws:quicksight:us-east-1:764946308314:dashboard/122776a7-9cfa-40a4-b029-f7461dcc82b0`, Global Summary sheet `122776a7-9cfa-40a4-b029-f7461dcc82b0_11383c8d-ae92-479e-aad7-52aa6bb26c99`. One call per month with Reporting Month `0d86a063-f74d-4383-9fd3-3c44c52cc099` = ["MM-Month"] and Department `5fa10ea7-2924-4c40-a73b-cbe22e651634` = ["Critical Projects Implementation"].
- **Output**: Per-month Hours Worked, UO Count and UOR, saved to `dccd_<date>.json`
- **Batching**: about 6s per call. Pull in two batches (Jan–Jun, Jul→current) or set `timeout=120`. If a run times out, parse the saved partial results with the pre-loaded `parse_dccd_kpi_values` and fetch only the missing months.
- **Validate**: DCCD UO Count equals the breakout unsafe count for every month. If `appliedFilters` doesn't show the Department, the filter reset to All.
- **On failure**: Re-read filter IDs with `get_dashboard_filter_info`.

### Step 3: Decide reconciled months and compute UOR
- **Mode**: `agentic`
- **Tool**: `run_python` (`compute_uor()`)
- **Input**: Breakout monthly counts + DCCD hours
- **Output**: Cumulative UOR (Σunsafe × 200,000 ÷ Σhours, never an average of monthly rates), monthly series, variance vs target, Feb-onward hours↔UOR correlation
- **Basis**: Jan through the last reconciled month (Jan-inclusive since 06-Oct-2026). A full month runs about 60–75k hours. If the most recent completed month is clearly below that, ask the user whether it's provisional, final, or held out. Once its hours look complete, treat it as final and show the data as is, even if that month alone is below target (October 2026 settled at 96.0; the user kept it with the same colour and the cumulative focus). The current, still-open month goes in the appendix only.
- **Validate**: The DCCD multi-month selection gives the same UOR as the computed headline.

### Step 4: Confirm the roster, then build the appendix
- **Mode**: `agentic`
- **Tool**: `run_python_with_write` (`build_appendix()`, `orphan_creators()`)
- **Input**: Per-creator counts. CPI PM roster = `mapping.json` → `cpi_pms` (33 PMs as of 20-Nov-2026), with `roster_notes`. Cluster managers: Ade Santoso, Alexia Chen, Clint Paget, Prasad Mahajan, Xiaoxun Zhu.
- **Roster rules for 2026**:
  - Add 2026 joiners as soon as they join, even with 0 observations.
  - 2026 leavers (Garen Sun, Yogesh Amrutkar) stay for all of 2026 and drop off in 2027.
  - A PM promoted to Cluster Manager moves to Appendix B only (Ade Santoso).
  - Exclude yellow-badge/contractor staff (Vannapa Techaprasert) and people the user says aren't CPI PMs (Zilola).
  - David Matika is a CPI PM in SYD under Clint Paget (added 20-Nov).
  - Match on the Procore `Created By` value exactly (e.g. "Pawankumar Kharat" = Pawan Kharat, "Eric Wang (CPI)").
- **Orphan check**: Run `orphan_creators()` and show the user anyone with observations who isn't on either roster, with counts and projects. Many are vendors, GC or safety staff, so don't add anyone automatically.
- **Output**: Appendix A and B. One count per person per month (Feb → current month), plus Total Obs (as of {{data_pull_date}}), Unsafe and Positive columns. Each table ends with **Subtotal — all observations**, **of which Unsafe** and **of which Positive** rows. The split is shown only in these subtotal rows.
- **Validate**: Every roster name appears, including zeros. Save roster changes to `mapping.json` (and the copy in Kingpin/state) with a note.

### Step 5: Write the GSU (user's locked wording)
- **Mode**: `agentic`
- **Tool**: `run_python` (`gsu_text(calc, 'MM/DD', current_month_name, current_month_counts, provisional)`)
- **Input**: Step 3 calc + Step 1 counts for the still-open month
- **Output**: GSU text for the green box and the chat summary, using this template:
  > As of {MM/DD}: cumulative UOR is {UOR} ({first month}–{last included month}), above the target of 100.64 (+{var}%). The projected EOY performance is to remain above 100.64 with CPI sustaining proactive safety reporting through consistent PM and Cluster Manager observations across APJC. YTD, {unsafe} unsafe observation logged across {hours} man-hours ({first month}–{last included month}) with {current month} to date adds {N} ({U} unsafe / {P} positive) observations.
- **Example (20-Nov-2026)**: "As of 11/20: cumulative UOR is 118.6 (Jan–Oct), above the target of 100.64 (+18%). The projected EOY performance is to remain above 100.64 with CPI sustaining proactive safety reporting through consistent PM and Cluster Manager observations across APJC. YTD, 412 unsafe observation logged across 694,665 man-hours (Jan–Oct) with November to date adds 69 (58 unsafe / 11 positive) observations."
- **Variants**: if the last included month is provisional, `gsu_text` adds "{Month} is provisional while its man-hours reconcile." after the first sentence. If the cumulative falls below target, it switches to "below" and leaves a placeholder for a short path-to-green and confidence line (per the GSU SOP) — write that line, don't leave the placeholder. Keep the user's wording as written.
- **Validate**: every figure matches Steps 1–3; English only.

### Step 6: Render the PDF
- **Mode**: `deterministic`
- **Tool**: `run_python` (`render_pdf()`, ReportLab + resvg)
- **Input**: Calc + appendix + GSU text from Step 5
- **Output**: `artifacts/CPI Safety Report (Obs + UOR)_<YYYY-MM-DD>.pdf`
- **Layout**:
  - Page 1: orange title; grey subtitle naming both sources and pull dates; green GSU box (Step 5 text); 3 KPI tiles (Target / Cumulative UOR / % vs target); Part 1 cumulative line with a dashed red target.
  - Page 2: dual-axis chart, Feb → last included month. **All bars one green**, whether or not a single month is above target. Blue Hours line on the right axis, ticks on the same gridlines, labels clear of the bar values. Only a month the user has agreed is provisional gets the amber hatched bar. The caption says the goal is measured on the cumulative and states this cycle's correlation.
  - Appendix page: yellow banner (overall counts, subtotal-row legend, Incident Actions excluded), short roster note, then both tables with white header text on navy.
- **Validate**: Render pages 1–3 (change `scale` to avoid a cached image) and confirm with pypdf text extraction that new content is present.
- **On failure**: ReportLab consumes the story list on `build()`, so rebuild the whole list before re-rendering.

### Step 7: Save and summarize
- **Mode**: `deterministic`
- **Tool**: `file_copy`, `open_in_session_tab`
- **Input**: The PDF from the backend workspace path
- **Output**: Copies in `/Users/ngprobo/Downloads/Kingpin/report/` and `analysis/`, opened in a tab
- **Summary**: Lead with the Step 5 GSU text, then the change since last cycle and its cause, roster changes, PMs still at zero, and the top observers.
- **On failure**: "This turn is not allowed to access that device" is a surface restriction; tell the user and retry.

## Output

A PDF saved to report/ and analysis/, a chat summary led by the GSU text, and an updated `mapping.json` roster.

## Lessons Learned

### Do
- Re-pull every month's hours from DCCD each run; stale cached hours once inflated the headline from 132.0 to 161.0.
- Lead with the cumulative UOR everywhere; monthly rates are context.
- Expect a partial month to look extreme, and say the cumulative will move as hours land (Oct 2026: 50.5k → 66.7k hrs moved the headline 122.7 → 118.6).
- Run the orphan check each cycle and record roster decisions in `mapping.json`.

### Don't
- Don't count Incident Actions as observations.
- Don't colour monthly bars red/green by target; keep them one colour.
- Don't use `dce_procore.db_observation` for counts (it overshoots ~5×), or back out a month's hours from a total.
- Don't carry a correlation claim over from a prior cycle, show the U/P split per person, or use non-English words.

### Common Failures
- **DCCD loop timeout** → batch months or `timeout=120`, parse saved partial results.
- **Breakout upload fails (408 / gateway)** → read on-device.
- **`ModuleNotFoundError: uor_build`** → reload the skill or inline.
- **Stale page preview** → change `scale`, verify with pypdf.
- **Sandbox blocks dunder attributes** → redefine functions instead of introspecting.

### When to Ask the User
- Whether a below-normal month is provisional, final, or held out.
- Which orphan creators are CPI PMs.
- Before changing the basis or the GSU template.
- If breakout unsafe counts and DCCD UO counts disagree.
