---
name: list-overdue-safety-observations
display_name: List Overdue Safety Observations
description: "List CPI APJC Safety observations still open past a day threshold and compose the per-PM 'please close' reminder email with real Procore deep links. Use when the user says 'list overdue safety observations', 'which observations are open more than N days', 'email PMs to close observations', or wants the overdue-observation close-out reminder built from the CPI Observations breakout."
icon: "⏰"
trigger: list overdue safety observations
inputs:
  - name: breakout_xlsx_path
    description: "Path to the latest CPI Observations breakout XLSX export (needs Observations Id, Category, Type, Status, Date Created, Created By, Project Name, Location)."
    type: path
    required: true
  - name: day_threshold
    description: "Minimum age in days (from Date Created to today) for an open observation to count as overdue."
    type: number
    required: false
    default: 7
integration: dce_redshift_mcp
tools: [run_python, file_read, file_write, file_copy, run_javascript, folder_list, fdfind, load_tools]
scripts: [list_overdue_safety_obs.py]
---

## Overview

Finds CPI APJC **Safety** observations that are still open (status not Closed) and older than a day threshold, grouped by the CPI PM who raised them, and composes the **"[Action Required] Overdue Safety Observation"** reminder email. Each listed observation carries a **real Procore deep link** so the PM can open and close it and the sender can double-check. The links are built from the authoritative `project_id` in Redshift — never fabricated.

Use it when the user wants to chase PMs to close aged observations (typically month-end or during a close-out push).

## Scope (locked defaults)

- **Safety category only**, excluding **Type = Incident Action** (incident follow-up actions, not observations — they were never part of UOR tallies).
- Raised by the **registered CPI PMs** — the **33-person 2026 APJC CPI PM roster from Appendix A of the CPI Safety Report (Obs + UOR) 2026-11-05**, held in `REGISTERED_PMS` in the bundled script. Leavers (Garen Sun, Yogesh Amrutkar) stay on the roster until 2027; Ade Santoso moved to Cluster Manager and is excluded. When a newer UOR report's Appendix A changes the roster, update `REGISTERED_PMS` to match.
- Names are matched **exactly** (after stripping a "(CPI)" suffix and case) — substring matching wrongly picked up similar non-PM names (e.g. "Rajesh K" vs "Rajesh K V").
- **Open** = Status is not `Closed` (i.e. Initiated, Ready For Review, Not Accepted).
- **Age** = whole days from `Date Created` to today; overdue when age > `{{day_threshold}}`.
- **Company ID** for the URL is the Procore company `562949953433542` (constant, in the script).

## Workflow

### Step 1: Filter the breakout to overdue Safety observations
- **Mode**: `deterministic`
- **Tool**: `run_python` (run the bundled `list_overdue_safety_obs.py`; call `list_overdue_safety(path, day_threshold)`)
- **Input**: `{{breakout_xlsx_path}}`, `{{day_threshold}}`
- **Output**: `{overdue, by_pm, ids, as_of, count, open_not_yet_overdue}` — open Safety observations by registered CPI PMs older than the threshold, grouped by PM, each with Observations Id, site, status, type, age; plus the PM-raised open items still inside the window (useful as an early heads-up).
- **Validate**: print the count and per-PM grouping; flag an unusually old one (hundreds of days) as a force-close candidate rather than a routine nudge. Flag observations from roster leavers (Garen Sun, Yogesh Amrutkar) — the reminder may need to go to the successor PM or the Cluster Manager.
- **File access**: the latest raw breakout normally lives on the user's Mac under `Downloads/Kingpin/raw/` (named `CPI Observations  breakout_<date>.xlsx`). Cloud `run_python` cannot read the device path directly — `file_copy` it into the session workspace `tmp/` first, then pass that local path.
- **On failure**: if the path is wrong, locate the latest breakout with `fdfind` under the user's Downloads/Kingpin area. Don't rely on a helper module persisting from a prior turn — re-run the bundled script.

### Step 2: Resolve real Procore URLs from Redshift
- **Mode**: `deterministic`
- **Tool**: Redshift MCP `execute_query` (integration `dce_redshift_mcp`) — load the `dce_redshift_mcp` skill, then `load_tools` the device-prefixed `execute_query`; connector tools can't live in this skill's `tools:` list.
- **Input**: the overdue `ids` from Step 1
- **Query**:
  ```sql
  SELECT observation_id, project_id, status, observation_resource_url
  FROM dce_procore.db_observation
  WHERE observation_id IN (<ids>)
  ```
- **Output**: `project_id` per observation; build each link with `build_url(project_id, observation_id)` from the script →
  `https://us02.procore.com/webclients/host/companies/562949953433542/projects/{project_id}/tools/observations/details/{observation_id}`.
- **Why Redshift**: the breakout export has **no project_id or URL column**, so the link cannot be built from the XLSX alone. `db_observation` is the authoritative source. Do NOT fabricate a project_id or URL — a wrong link sends the PM to the wrong record.
- **Validate**: every overdue observation gets a `project_id`; compare the Redshift `status` to the breakout's — flag any that now read Closed (closed since the export).
- **On failure**:
  - Repeated **"Failed to connect to database: connection time out"** is a *connect* failure, not a query ReadTimeout a retry fixes. The DCE Redshift cluster needs the corporate **VPN**; have the user confirm VPN is up and the Redshift MCP server is running, then retry.
  - Procore MCP is a weak fallback: `procore_projects action=list` returns a ~6 MB payload that exceeds the device relay limit — avoid it. If Redshift is truly unavailable, deliver the email with a clearly-marked `{PROJECT_ID}` placeholder and fill links once it's back — never guess.

### Step 3: Compose the per-PM reminder email
- **Mode**: `agentic`
- **Input**: the grouped overdue list + resolved Procore links
- **Output**: the email in the user's locked format — subject **"[Action Required] Overdue Safety Observation - Please close ASAP"**, the standard intro ("A quick check on our open Safety Observation below… past the N-day close window measured from Date Created… please review and coordinate with GC to close asap"), signed, then one **bold PM name** per group with a numbered list of that PM's Procore links.
- **Validate**: match the day-window wording to `{{day_threshold}}` (the user's sample says 7). Links clickable and correct.
- **On failure**: if a PM name can't be resolved, still group by the raw Created By value.

### Step 4: Deliver
- **Mode**: `agentic`
- **Input**: the composed email
- **Output**: present as ready-to-send text, or draft in Outlook if asked. Offer per-PM split (one email each) vs one combined email. If the count is zero, say so plainly and mention the not-yet-overdue items that will cross the threshold soon.
- **Validate**: confirm with the user before actually sending anything.

## Output

- A per-PM grouped list of overdue open Safety observations (Finding ID, site, type, status, age), and
- the **"[Action Required] Overdue Safety Observation"** email with real, clickable Procore deep links, ready to send or draft in Outlook.

## Lessons Learned

### Do
- Keep `REGISTERED_PMS` in sync with the latest UOR report's Appendix A — an outdated roster silently hides overdue items (the old 23-PM list returned 0 where the 33-PM roster found 1).
- Build Procore links only from the Redshift `project_id` (use `build_url`).
- Read `Observations Id` as a string so 15-digit IDs keep full precision.
- Confirm scope up front: Safety-only vs all categories, CPI-PM-only vs all creators — the counts differ enormously (1 vs 244 open in one run).
- Flag an unusually old observation (hundreds of days) separately — likely a force-close decision, not a routine reminder.

### Don't
- Don't fabricate a `project_id` or Procore URL — the breakout export has neither.
- Don't count Type = Incident Action as an observation.
- Don't use substring matching on PM names.
- Don't use `procore_projects action=list` for project_ids — the payload exceeds the device relay limit.
- Don't treat repeated Redshift "connection time out" as a retry-able query timeout — it's a connect failure, usually VPN down.

### Common Failures
- **Sandbox blocks device path** (`shutil.copy ... outside allowed folders`) → use `file_copy` to bring the XLSX into workspace `tmp/` first.
- **Redshift connect timeout** → VPN/MCP-server issue, not the query; fix connectivity then retry.
- **Procore MCP "No SAMLResponse from Federate"** → Midway expired; `mwinit -o`/`-f` + restart the MCP client.
- **Status drift** → an observation open in the export may already be Closed in Redshift; trust the live Redshift status and drop/annotate it.

### When to Ask the User
- Scope (Safety-only vs all; CPI-PM-only vs all creators) and the day threshold, before listing.
- Who should receive items raised by a PM who has left (successor PM vs Cluster Manager).
- Whether to send per-PM emails or one combined email, and whether to draft in Outlook vs return text — never send without confirmation.
