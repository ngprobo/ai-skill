---
name: cpi-vendor-audit-coverage
display_name: CPI Vendor Audit Coverage (RetroWSU CSD auto-check)
description: "Refresh the CPI APJC Kingpin Safety Vendor Audit coverage report (goal #1061688). Use when the user says 'refresh vendor audit coverage', 'update vendor audit report', 'check CSD via RetroWSU', or asks whether started/upcoming projects have slipped. Matches audits to the project list, auto-checks each start date in Procore RetroWSU, classifies coverage, writes the GSU in the user's locked wording, and saves the PDF to report/ and analysis/."
icon: "🏗️"
trigger: refresh vendor audit coverage
integration: user_mcp__procore_mcp
patterns:
  - {pattern: "\\bvendor audit\\b", confidence: 0.9}
  - {pattern: "\\bretrowsu\\b", confidence: 0.95}
  - {pattern: "\\bCSD\\b.*\\b(slip|check|refresh)\\b", confidence: 0.85}
inputs:
  - name: gmr_audit_path
    description: "Path to the latest 'CPI Safety GMR Audit_YYYY-MM-DD.xlsx' (Inspection Summary sheet), usually in /Users/ngprobo/Downloads/Kingpin/raw/."
    type: path
    required: true
  - name: project_list_path
    description: "Path to the Vendor Audit Project List (Smartsheet 'Kingpin SVA Monitoring' export) with Site, Project Name, PM, CIPP Value, CSD, Revised CSD and Procore ID. If the list hasn't changed, reuse the last classified coverage JSON (Kingpin/state/coverage_latest.json)."
    type: path
    required: false
tools: [folder_list, fdfind, run_python, run_python_with_write, run_python_on_device, file_write, file_copy, file_matches, file_read_pdf, file_get_page_raster, file_read_image, open_in_session_tab, load_tools]
scripts: [retrowsu_csd_check.py]
---

## Overview

Produces the CPI APJC Kingpin **Safety Vendor Audit Coverage** report (goal #1061688: 95% vendor audit within 14 days of GC construction start). The project list's start dates are often stale, and PMs' verbal dates often disagree with both. This skill reads the current start date (CSD) straight from Procore **RetroWSU** for every project that isn't audited yet, then classifies coverage against today. Load the Procore connector (`procore_mcp`) and the Redshift connector (`dce_redshift_mcp`) before Steps 2 and 4.

**Coverage % = covered ÷ started projects**: a count of projects, never of audits. Audit counts (YTD and this month) are reported separately.

**State from previous chats** lives in `/Users/ngprobo/Downloads/Kingpin/state/` (`coverage_latest.json`, `HANDOFF_Kingpin_Skills.md`). Start from `coverage_latest.json` and update it; after the run, copy the new classification back there.

## Classification rules (user decisions, 2026)

- **Audited**: a closed CxA Vendor H&S Audit, closed CSMP Assessment (GMR3.0), or closed CPI Construction Zone H&S Checklist matched to the project. A Kickoff Meeting alone doesn't count. A PM's written confirmation (email or Procore inspection link) that an audit is closed counts when Redshift can't confirm it.
- **Covered, audit in progress**: an open/submitted CSMP, or a project whose CSD has passed with no audit record yet but is still within its follow-up window (CSD + 2 weeks + grace). This is a forward-looking call. The report footnotes it and states what coverage would drop to if those audits are missed.
- **Watch-list** (a subset of covered): projects whose CSD falls in the current audit month and whose audit still needs to be initiated. A CSMP that's already submitted and only needs close-out is covered but not on the watch-list.
- **Upcoming**: CSD in the future.
- **Excluded**: CSD before the policy roll-out; CSD outside the current calendar year; cancelled; or confirmed below $750k (a missing CAR/PO alone doesn't prove this — cross-check CIPP/PO first). Each exclusion states its evidence.

## Workflow

### Step 1: Load the inputs
- **Mode**: `deterministic`
- **Tool**: `run_python`, or `run_python_on_device` when the file won't upload
- **Input**: `{{gmr_audit_path}}`, `{{project_list_path}}` (or the last coverage JSON)
- **Output**: refined audit records (APAC, 2026, Critical Projects Implementation; the four CPI templates: "Health & Safety- CxA Vendor H&S Audit", "Record of H&S Project Kickoff Meeting", "Construction Safety Management Plan CSMP - Assessment (GMR3.0)", "Health & Safety - SMP_STD_017_DOC_003a - Construction Zone H&S Inspection Checklist - CPI") and the project spine with Procore IDs
- **Validate**: list the audits created since the last report, and flag any that are on projects not on the Kingpin list.
- **On failure**: if copying a Downloads file into the workspace fails (gateway timeout / 408), read and filter it on-device and print a compact JSON summary.

### Step 2: Confirm inspection status
- **Mode**: `agentic`
- **Tool**: Redshift `execute_query` (load the `dce_redshift_mcp` skill, then `load_tools` the device-prefixed `execute_query`; use `write_to_file=True` and read the PSV on-device)
- **Input**: `dce_procore.db_inspections` (project_id, template_name, status, date_closed, created_by_name) for the in-scope Procore IDs; PM of record from `dce_cipp.procore_consolidated_data.cpi_owner` (join key `procore_admin_project_id`, a string) at the latest `data_pull_date`
- **Output**: per-project closed/open audit evidence and the current PM ("Last First" → "First Last"; fix compound names such as "De Asis Jay Raymund" → "Jay Raymund De Asis", "Foo Yuen Cheong" → "Cheong Foo Yuen", "K V Rajesh" → "Rajesh K V")
- **On failure**: Redshift connection timeouts usually mean the VPN or the MCP server is down. Retry once, then fall back to the GMR file plus any PM confirmation, and footnote that Redshift wasn't reachable.

### Step 3: Match audits to projects (strict, scope-aware)
- **Mode**: `agentic`
- **Input**: audit evidence + project spine
- **Output**: Audited / not-audited per project with evidence (template · date · auditor)
- **Validate**: normalise site codes (BKK60 ≡ BKK060). Don't credit a same-site audit whose scope differs; flag it and ask for the Procore link. A shared CSMP across the same GC/PM/scope can cover sibling projects (e.g. ZHY050/051/052 ROMP06).

### Step 4: Re-check start dates in RetroWSU
- **Mode**: `deterministic`
- **Tool**: `procore_mcp__procore_correspondence` (load via `load_tools`), `action="list"`, `generic_tool_id=562949953453348`
- **Input**: every not-audited, in-scope project
- **Output**: CSD (`custom_field_74900`), stage narrative (`custom_field_101167`) and the record's `updated_at`; take the most recent record per project
- **Validate**: diff against the last report and name every date that moved. When a PM has confirmed a new date that RetroWSU doesn't show yet, the user may choose to use the PM date marked "prelim*", with a footnote, until Procore catches up.
- **On failure**: "No SAMLResponse from Federate" means Midway expired. Ask the user to run `mwinit -o` (or `-f`), wait for "Midway cookie stored", then retry with one call before re-running the batch.

### Step 5: Classify and count
- **Mode**: `deterministic`
- **Tool**: `run_python`
- **Input**: Steps 1–4
- **Output**: coverage (covered/started), audited, in progress, watch-list, upcoming, excluded; new audits since the last report; audits YTD and this month
- **Validate**: re-classify any project whose CSD has now passed (it moves from Upcoming to started), and any whose CSD slipped into the future (back to Upcoming).

### Step 6: Write the GSU (user's locked wording)
- **Mode**: `agentic`
- **Input**: Step 5 counts
- **Output**: GSU text for the green box and the chat summary:
  > As of {DD-Mon-YYYY}, vendor audit coverage is {X}% of started projects ({covered}/{started}), meeting the target of 95%. {New-audit clause}, {W} projects in watch list to initiate audit, {U} upcoming project until end of {Mon}. The projected EOY performance is to remain above 95%, with CPI actively managing monthly follow-up audits.
- **Example (20-Nov-2026)**: "As of 20-Nov-2026, vendor audit coverage is 100% of started projects (14/14), meeting the target of 95%. No new audits were recorded till date, 2 projects in watch list to initiate audit, 1 upcoming project until end of Nov. The projected EOY performance is to remain above 95%, with CPI actively managing monthly follow-up audits."
- **Variants**: new audits → "{N} new audit(s) were recorded since {last report date}"; no watch-list items → drop that clause; below 95% → "not meeting the target of 95%" and replace the EOY sentence with a short path-to-green and confidence line, per the GSU SOP. Keep the user's wording as written.
- **Validate**: coverage is a project count; the counts match Step 5.

### Step 7: Render the PDF
- **Mode**: `deterministic`
- **Tool**: `run_python` (ReportLab, landscape)
- **Input**: classification + GSU text
- **Output**: `artifacts/CPI Vendor Audit Coverage_<YYYY-MM-DD>.pdf`
- **Layout**:
  - Page 1: orange title; grey subtitle with the data pull and RetroWSU check dates; green GSU box; KPI tiles (Target · Coverage · Watch-list · Upcoming); donut (Audited / Audit to be initiated / Upcoming).
  - Page 2: CSD-sorted coverage table (CSD* · Site · Project Name · CPI PM · GC · Coverage Status), navy header with white text; gold watch-list table with the current stage and audit due date; revision log against the last released report.
  - Page 3: Excluded from Scope with evidence.
- **Validate**: render pages 1–2 with `file_get_page_raster` + `file_read_image` (change `scale` if the preview looks stale).

### Step 8: Save and summarise
- **Mode**: `deterministic`
- **Tool**: `file_copy`, `open_in_session_tab`
- **Input**: the PDF and the updated classification JSON
- **Output**: PDF copies in `/Users/ngprobo/Downloads/Kingpin/report/` and `analysis/`, opened in a tab; classification copied to `Kingpin/state/coverage_latest.json`
- **Summary**: lead with the Step 6 GSU text, then the start-date changes, new audits, the watch-list due dates and the risk if they're missed.

## Lessons Learned

### Do
- Treat RetroWSU field 74900 as the CSD, and diff it every run; dates slip by weeks between pulls (SYD053 WMW BBU 01-Oct → 24-Nov; BOM062 Busduct 20-Oct → 25-Mar-2027).
- Compare against the last released report and keep its user decisions unless the data has clearly moved on.
- Keep coverage (projects) and audit counts (audits) as separate figures.

### Don't
- Don't trust the project-list CSD, Procore admin dates, or a single PM message on their own.
- Don't count a Kickoff Meeting as an audit, or credit a same-site audit with a different scope.
- Don't exclude a project as sub-$750k without a CIPP/PO cross-check.
- Don't fabricate Procore links; use only links from Redshift or the user.

### Common Failures
- **Midway expired** → `mwinit -o`, then retry.
- **Redshift connection timeout** → VPN/MCP down; fall back and footnote.
- **File upload to the workspace fails** → read on-device.
- **Empty RetroWSU** (no weekly status yet) → keep the list CSD and mark Upcoming.

### When to Ask the User
- A PM-stated CSD conflicts with RetroWSU.
- A scope-mismatched or shared audit needs confirming.
- A watch-list audit is past its due date (it becomes a gap and coverage drops).
- Any exclusion that rests on a value or date the data doesn't confirm.
