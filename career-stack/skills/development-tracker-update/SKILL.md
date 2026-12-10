---
name: development-tracker-update
display_name: Development Tracker Update
description: "Update Probo's Development Plan & Progress Tracker from ALL evidence since the plan started (23 Oct 2026) through the current week: sent email, Amazon Meetings summaries, Slack, Procore and MCM. Every claim links to its source. Also produce a 1-page 1:1 summary for manager Ade Santoso, and save both to Downloads/career journey/development tracker. Use whenever the user says 'update development tracker', 'lengkapi progress update', 'siapkan 1:1 dengan Ade', 'isi bukti development plan', 'ringkasan 1:1', or asks for weekly development progress with evidence."
icon: "📈"
trigger: update development tracker
integration: outlook_builtin
inputs:
  - name: week_label
    description: "Week to update, e.g. W45. Defaults to the current ISO week."
    type: string
    required: false
  - name: since_date
    description: "Earliest date to scan for evidence (YYYY-MM-DD). Defaults to the plan start, so all past history is included."
    type: string
    default: "2026-10-23"
tools: [kg_search, file_rag_search, folder_list, folder_create, file_read, file_write, file_edit, file_copy, run_python, run_python_with_write, run_javascript, file_get_pages_raster, file_read_image, open_in_session_tab, email_search, email_read, load_tools]
---

## Overview
This skill keeps the manager-agreed Development Plan (Ade Santoso, 1:1 on 23 Oct 2026) up to date, using every source where Probo's work leaves a trace: sent email, Amazon Meetings summaries, Slack, Procore and MCM. Each run rebuilds the evidence from {{since_date}} through today, so earlier weeks are never lost. Each run produces two deliverables: the full tracker DOCX and a short 1:1 summary for the weekly meeting with Ade.

**The plan being tracked (fixed, don't change it):**
| Focus area | LP | Action items |
|---|---|---|
| 1. Project planning & execution | Deliver Results, Bias for Action | By 6 Nov 2026: WBS → Gantt (durations + dependencies) → critical path → milestones/inspection gates → baseline for every assigned project. Track vendor/RFQ/CAR/material commitments and escalate in time. |
| 2. Communication & stakeholder mgmt | Earn Trust, Customer Obsession | Weekly status email (status, completed, upcoming, risks/issues, **decisions required**, action items with owner + due date). Follow up every verbal discussion or site walk by email with owners + due dates. |
| 3. Quality of Work | Ownership, Insist on Highest Standards | Own Kingpin #1061688 (vendor audit, 95%) and #1115956 (UOR > 100.64): engage PMs, audit the data, send monthly reports, write a one-pager per Kingpin. |

Active projects and their Procore PIDs are listed in `agent_files/apac_dcpd_hackathon_2026/epic_a_ingestion/seed_projects.json`. They cover MV Space Heater (CGK063/064/065), ERV & PFE Degauss (CGK060–065), LPS & Corrosion Retrofit (CGK060–065) and Long-term Hydrant / SHLP02 (CGK062/065).

## Workflow

### Step 1: Prepare connectors, folder and baseline
- **Mode**: `agentic`
- **Input**: {{week_label}}, {{since_date}}
- **Output**: Connectors loaded, output folder ready, last week's tracker found
- **Validate**: Each connector answers one test call, or is marked as unavailable
- **On failure**: Continue with the sources that work. List any missing source in the final reply, and don't stop the whole run.

Load the `outlook_builtin`, `slack_builtin` and `procore_mcp` skills. MCM status can be read from MCM notification emails, so the MCM connector is optional. If Procore returns "No SAMLResponse from Federate", ask the user to run `mwinit -o` (or `mwinit -f` with a FIDO key) and restart the MCP client. Meanwhile, continue with the other sources. Read the PIDs from `seed_projects.json` rather than listing all Procore projects: the full list is too large to relay from the device.

Make sure `/Users/ngprobo/Downloads/career journey/development tracker/` exists (create it with `folder_create` if needed). Take the newest `Development_Tracker_Probo_W*.docx` as the baseline. Compute the current week label and the days left to 6 Nov 2026 from real dates.

### Step 2: Collect evidence from all sources
- **Mode**: `agentic`
- **Input**: {{since_date}} → today
- **Output**: One evidence list. Each item has: date, source, title, 1-line summary, link, focus area, and the action item it proves.
- **Validate**: Every source was paged to the end (follow `next_offset` / cursors until done)
- **On failure**: Retry once with a narrower window, then record the gap

Sources, in order of strength:
1. **Sent email:** `email_search(fromAddress=ngprobo@amazon.id, startDate={{since_date}})`. Read the full body of each email (owners and due dates are in the body, not in the preview). Link = `webLink`. Keep any Procore links that appear in the body.
2. **Meeting summaries:** `email_search` for "Meeting summary" from Amazon Meetings Summary in the same window. These prove that meetings took place and record the action items agreed in them. Pair each one with Probo's written follow-up, if there is one.
3. **Slack:** messages from Probo since {{since_date}} in project channels and DMs (`from:me after:<date>`). Count only decisions, escalations, chases and follow-ups with an owner or date. Link = message permalink.
4. **Procore:** for each PID, list RetroWSU correspondence (generic_tool_id 562949953453348). Field 101167 = weekly status narrative and field 74900 = CSD. Also check AWSPrivate correspondence, submittals and observations that Probo created or responded to. Link = the Procore item URL.
5. **MCM:** MCM state-change emails (cm-admin@amazon.com) for shutdowns that were created, approved or completed. Link = `https://mcm.amazon.com/cms/<MCM-ID>`.

Skip auto-replies, bounces, Accepted/Declined notices and drafts. When the same event shows up in several sources, keep the strongest one (the written email or the Procore record) and list the others under it.

Mapping guide:
- Weekly status emails / WSU 101167 → FA2 (weekly status) + FA1 (schedule drives activity)
- Site finding, walkdown or meeting recap with owner + due date → FA2 (written follow-up)
- Risks with escalation dates; chasing vendors, BOQ, PO, CAR or MCM → FA1 (commitments & escalation)
- WBS / Gantt / critical path / baseline files → FA1 Goal 1 (deadline 6 Nov)
- PM chases, observation/vendor-audit work, monthly Kingpin report, one-pagers → FA3

### Step 3: Score status per focus area
- **Mode**: `agentic`
- **Input**: The evidence list
- **Output**: ON TRACK / IN PROGRESS / AT RISK per focus area, plus a "gap to close" line
- **Validate**: Each status claim is backed by at least one link
- **On failure**: Write "No new evidence — confirm manually". Don't guess.

Name the gaps plainly, because the manager reads this document. Check whether the weekly emails contain a **Decision required** section and an **owner/due-date action table**. Goal 1 stays IN PROGRESS until real WBS/Gantt/baseline files exist, and becomes AT RISK once 6 Nov passes without them. Kingpin figures count as current only if they come from a report dated this month. Otherwise, show the date of the report they come from.

### Step 4: Rebuild the tracker DOCX
- **Mode**: `agentic`
- **Tool**: `run_javascript`
- **Input**: Plan table, evidence list, status
- **Output**: Landscape DOCX containing: cover with the nearest-deadline callout; the plan table (6 columns, Progress Updates last); an Evidence Map (goal → artefact → source → status); and a Weekly 1:1 log with one row per week since W43, plus 2 blank future rows
- **Validate**: Render all pages in one `file_get_pages_raster` call. Check that links are blue and underlined, numbering restarts in each cell, and Status cells show text.
- **On failure**: Fix the specific bug and re-run with `timeout=90`

Make every link a docx-js `ExternalHyperlink`. In the Evidence Map, add a "Source" column (Email / Meeting / Slack / Procore / MCM). Number list items in table cells by hand.

### Step 5: Draft the 1:1 summary for Ade
- **Mode**: `agentic`
- **Tool**: `run_javascript`, `email_draft`
- **Input**: Status + the evidence list for the current week only
- **Output**: A 1-page DOCX `1on1_Summary_Probo_{{week_label}}_<date>.docx`, plus an unsent Outlook draft to adesants@amazon.com
- **Validate**: The summary fits on one page, and the draft is in Drafts (unsent)
- **On failure**: If the draft can't be created, keep the DOCX and paste the text into chat

Keep it short and decision-oriented:
- **Headline:** one sentence on overall progress this week.
- **Per focus area:** status chip, 2–3 wins with links, 1 gap.
- **Next week:** 3–5 commitments, each with a date.
- **Support needed from Ade:** concrete asks only (unblock, approval, decision, introduction). If none, say so.
- **Deadline watch:** days left to 6 Nov and progress on Goal 1.

Write it in English. Create the email with `email_draft(operation='create', to=['adesants@amazon.com'], subject='1:1 prep — Probo — {{week_label}}', is_html=True)` with the DOCX attached. Never send it: Probo reviews it first.

### Step 6: Save, open, report
- **Mode**: `deterministic`
- **Tool**: `file_copy`
- **Input**: Both DOCX files
- **Output**: Both files in `/Users/ngprobo/Downloads/career journey/development tracker/` (dated, previous weeks kept), plus refreshed copies in `agent_files/artifacts/pm_capability_portfolio/`
- **Validate**: Both files exist and have a plausible size
- **On failure**: If the Mac is offline, keep the Agent Files copies and say the Downloads copy is pending

Open both files in tabs. Reply in Bahasa Indonesia with: a table per focus area (evidence + link + source), the open gaps, sources unavailable this run, a note that the 1:1 draft email is in Drafts, and a decision card for the next step.

## Output
In `Downloads/career journey/development tracker/`:
- `Development_Tracker_Probo_<W>_<date>.docx`: cumulative tracker with evidence links from all sources.
- `1on1_Summary_Probo_<W>_<date>.docx`: 1-page meeting prep.

Plus an unsent Outlook draft to Ade, and a chat summary in Bahasa Indonesia.

## Lessons Learned
### Do
- Rebuild from the full history ({{since_date}} → today) every run.
- Link every claim to its source and say which source type it is.
- Name gaps plainly, especially Goal 1 deliverables and missing "decision required" sections.
- DOCX and 1:1 summary in English; chat replies in Bahasa Indonesia.

### Don't
- Don't invent progress, percentages or dates. Without a source, write "confirm manually".
- Don't count drafts, auto-replies, bounces or RSVP notices as evidence.
- Don't send the 1:1 email. Only create the draft.
- Don't list all Procore projects (payload too large). Use the PIDs from `seed_projects.json`.
- Don't build URLs with Python `.format()` on dynamic strings (sandbox blocks it). Concatenate instead.

### Common Failures
- Procore "No SAMLResponse" → ask for `mwinit`, continue with other sources.
- Numbering carrying over between table cells → number by hand.
- Helper argument order drift (hex colour in Status column) → check signatures against calls.
- JS sandbox start-up timeout → re-run with `timeout=90`.
- Missed evidence → page every source to the end.

### When to Ask the User
- Evidence that could fit more than one focus area.
- Work done verbally or with no trace in any source.
- Moving a focus area to AT RISK before the manager sees it.
- What to ask Ade for under "Support needed" if the evidence doesn't make it obvious.
