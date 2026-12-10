---
name: cpi-monthly-safety-review
display_name: "CPI APJC Monthly Safety Review"
description: "Build the monthly CPI APJC Safety Review Word document (Kingpin scorecard, UOR, Key Safety Observations, CPI PM of the Month award, vendor audit coverage, forward look and asks) in the locked September-2026 layout. Use whenever the user says 'build monthly CPI safety review', 'build safety review for <month>', 'CPI safety review for <month>', 'monthly safety review', or wants the month-end review that goes to Prasad for final check and then to CPI APJC."
icon: "🛡️"
trigger: build monthly CPI safety review
inputs:
  - name: review_month
    description: "Month being reviewed, as YYYY-MM (e.g. 2026-11). Ideally the data pull is after month end; if not, the review is a draft with 'Data as of <date>'."
    type: string
    required: true
  - name: theme
    description: "Optional theme title for the month (e.g. 'Recognizing Invisible Hazards'). If blank, propose one from the common thread in the month's Top 5 picks."
    type: string
    required: false
tools: [fdfind, run_python, run_python_on_device, get_dashboard_filter_info, get_dashboard_sheet, file_read, file_read_docx, file_get_page_raster, file_read_image, open_in_session_tab, file_copy, file_write, file_matches, run_javascript, load_tools]
scripts: [build_safety_review.js]
depends-on: [cpi-uor-report, cpi-vendor-audit-coverage, select-top-safety-observations]
---

## Overview

Produces the monthly **CPI APJC · Safety Review**, the leadership-facing summary of all six Kingpin safety goals plus the month's proactive observations. It doesn't recompute anything itself: it assembles figures from the three existing CPI skills (UOR report, vendor audit coverage, Top 5 selection) and the DCCD dashboard, so every number matches the reports already published. Layout and voice are locked to the September 2026 review.

**Release flow (2027 standard):** Probo prepares → Prasad Mahajan contributes and does the final check → sent to CPI APJC by Prasad or Probo, by about the 5th working day. The PM in the #1 Key Safety Observation slot receives the Phone Tool award "CPI PM of the month · Safety Observer Award".

## Document structure (locked)

1. **Header**: orange kicker "CPI APJC · SAFETY REVIEW"; title "<Month YYYY> — {{theme}}"; grey subtitle "Kingpin Safety Goals · Key Metrics · Proactive Observations · Unified Dashboard Roadmap"; "Amazon Confidential · Owner: CPI APJC · Data as of <pull date> (Procore / DCCD)".
2. **Executive Summary**: one paragraph — lagging goals, cumulative UOR vs ≥100.64 (+%), vendor audit coverage vs ≥95%, one sentence linking the theme to the observations. Key figures bold green when on target.
3. **Kingpin Safety Scorecard**: six rows, columns Goal · Metric · <Mon> Actual · Target · Variance · Status; navy header with white text; status cell coloured. Order: #1061603 SIR · #1115930 Serious Property Damage Rate · #1061687 RIR · #1115956 UOR · #1061688 Vendor Audit Coverage · #1115952 SNMR.
4. **UOR basis & source note** + italic note that current-month hours reconcile late.
5. **Key Safety Observations — <Month>**: italic intro, "How these were selected" (2 steps + weight table + no-gate note), five entries (tag / title / What happened / Why it matters / Lesson for your site / ★ Recognition), then the boxed Positive Safety Observation recognition.
6. **CPI PM of the Month award**: centred gold box with the Phone Tool icon, #1 PM name and region, one-line citation.
7. **Vendor Audit Coverage — Goal #1061688**: coverage paragraph, KPI tiles (Target · Coverage · Audited · Audit to start/In progress · Upcoming), watch-list table, boxed classification note.
8. **Forward Look & Asks**: CPI Unified Safety Dashboard status + bullets; boxed "The one thing to take to your next shift" (themed); "Open asks for Regional Safety" (2–4 bullets tied to real items).
9. **Footer**: "CPI APJC Safety Review · <Month YYYY> · Amazon Confidential — Page X of Y".

## Workflow

### Step 1: Confirm the data pull
- **Mode**: `agentic`
- **Tool**: `fdfind`
- **Input**: `{{review_month}}`; latest `CPI Observations  breakout_*.xlsx` and `CPI Safety GMR Audit_*.xlsx` in `/Users/ngprobo/Downloads/Kingpin/raw/`
- **Output**: the raw files and the "Data as of" date
- **Validate**: if the breakout doesn't cover the whole month, tell the user it's a draft and use the pull date in the header. The user has accepted mid-month drafts (Nov 2026 was built on 20-Nov data).
- **On failure**: no newer export → ask the user to run the Procore reports.

### Step 2: UOR figures
- **Mode**: `agentic`
- **Tool**: reuse `cpi-uor-report`
- **Input**: breakout + DCCD
- **Output**: cumulative UOR Jan → last reconciled month, variance vs 100.64, unsafe count and man-hours, YTD and month observation split (unsafe/positive, Incident Actions excluded)
- **Validate**: if this month's UOR report already exists, reuse its figures so the two documents match. Lead with the cumulative figure — the goal is measured on it.

### Step 3: Lagging-goal actuals
- **Mode**: `deterministic`
- **Tool**: `get_dashboard_sheet`
- **Input**: DCCD dashboard `arn:aws:quicksight:us-east-1:764946308314:dashboard/122776a7-9cfa-40a4-b029-f7461dcc82b0`, Global Summary sheet `122776a7-9cfa-40a4-b029-f7461dcc82b0_11383c8d-ae92-479e-aad7-52aa6bb26c99`, Department `5fa10ea7-2924-4c40-a73b-cbe22e651634` = Critical Projects Implementation, Reporting Month `0d86a063-f74d-4383-9fd3-3c44c52cc099` = the month, then all months for YTD
- **Output**: SI/SPD/RI/SNM counts and rates, month and YTD
- **Validate**: `appliedFilters` shows the CPI Department. Any non-zero count → that goal isn't "GREEN at zero"; flag it to the user before writing.
- **On failure**: re-read filter IDs with `get_dashboard_filter_info`.

### Step 4: Vendor audit coverage
- **Mode**: `agentic`
- **Tool**: reuse `cpi-vendor-audit-coverage`
- **Output**: coverage (covered/started), audited, audit-to-start, upcoming, watch-list rows, classification note including what coverage drops to if watch-list audits are missed
- **Validate**: reuse this month's vendor audit report if it exists. Watch-list = projects starting in the review month whose audit still needs initiating; a submitted CSMP awaiting close-out is covered but not on the watch-list.

### Step 5: Key Safety Observations and award
- **Mode**: `agentic`
- **Tool**: reuse `select-top-safety-observations`
- **Output**: Top 5 + Recognition in the locked format; #1 pick = CPI PM of the Month
- **Validate**: reuse the month's Key Safety Observations document if it exists. Flag picks with no recorded corrective action, near-ties, and Probo's own picks.

### Step 6: Write the narrative
- **Mode**: `agentic`
- **Input**: Steps 2–5 + `{{theme}}`
- **Output**: theme (propose one if blank), Executive Summary, "one thing to take to your next shift", dashboard status, Regional Safety asks
- **Validate**: every number matches Steps 2–5; asks come from real items (watch-list, slipped start dates, missing corrective actions, figure alignment). English only.

### Step 7: Build the document
- **Mode**: `deterministic`
- **Tool**: `run_javascript` with the bundled `build_safety_review.js`
- **Input**: `WORKSPACE_DIR/review_data_<mon>.json` (schema in the script header) + `artifacts/award_2027.png` (the user's 120×30 Phone Tool icon; copy it from the attachment or a prior month)
- **How**: write the data JSON with `run_python`; set `session.reviewFile` in a short `run_javascript` call; then `file_read` the bundled script and pass its full text as the `code` argument. `run_javascript(file=…)` can't see skill or workspace-artifact paths and `eval` is blocked, so pasting the code is the reliable path.
- **Output**: `artifacts/CPI APJC Safety Review — <Month YYYY>.docx`
- **Validate**: render pages 1 and the award/vendor-audit page with `file_get_page_raster` + `file_read_image`; check scorecard colours and that nothing overflows.

### Step 8: Save and hand off
- **Mode**: `deterministic`
- **Tool**: `file_copy`, `open_in_session_tab`
- **Output**: copies in `/Users/ngprobo/Downloads/Kingpin/report/` and `analysis/`, opened in a tab
- **Summary**: headline figures, anything not GREEN, the award recipient, open data gaps, and whether it's a draft. Remind the user it goes to Prasad for final check; offer to draft the cover note.

## Output

`CPI APJC Safety Review — <Month YYYY>.docx` (about 4–5 pages) in report/ and analysis/, plus a short chat summary.

## Lessons Learned

### Do
- Reuse the month's published UOR, vendor audit and Key Safety Observations outputs so the review never disagrees with them.
- Lead UOR with the cumulative figure; keep monthly bars and rates as context only.
- Put the data pull date in the header — observations and hours keep moving after month end.
- Keep the September voice: short, factual, recognition-first.

### Don't
- Don't write "GREEN at zero" without checking the month's lagging-goal counts.
- Don't count Incident Actions as observations.
- Don't invent corrective actions or Procore links.
- Don't send to CPI APJC yourself; it goes through Prasad first.

### Common Failures
- **Raw file won't upload to the workspace** (gateway timeout/408) → read it on-device.
- **Procore "No SAMLResponse"** → user runs `mwinit -o`, then retry.
- **`run_javascript` can't find the script file / eval blocked** → paste the script text as `code`.
- **Stale page preview** → change `scale`.

### When to Ask the User
- Theme, if none given.
- Any goal not GREEN, before writing the summary.
- Whether a not-fully-reconciled month is provisional or final.
- Whether the award icon's year label matches the review period.
