---
name: safety-vendor-audit-tentative-list
display_name: Safety Vendor Audit Tentative Project List
description: "Build/refresh the tentative CPI Safety Vendor Audit project list (CIPP > $750k USD, CSD in a target year) from DCCP Redshift. Use whenever the user says 'update tentative vendor audit list', 'refresh project list vendor audit 2027', 'project list > 750k', or asks which upcoming projects need a safety vendor audit."
icon: "🦺"
trigger: update tentative vendor audit list
inputs:
  - name: csd_year
    description: "Calendar year the CSD must fall in"
    type: number
    default: 2027
  - name: min_cipp_usd
    description: "Minimum CIPP amount in USD (strictly greater than)"
    type: number
    default: 750000
  - name: site_filter
    description: "ILIKE pattern for site, e.g. 'CGK%'; use '%' for all APJC"
    type: string
    default: "%"
tools: [load_tools, run_python, open_in_session_tab]
depends-on: [dce_redshift_mcp]
---

## Overview
Builds the tentative project list for the CPI APJC Kingpin Safety Vendor Audit: projects with CIPP > {{min_cipp_usd}} USD and CSD in {{csd_year}}. Data comes from Redshift DC-ENGINEERING / dcedb (dce_cipp, dce_procore, infradw_po). Output: an Excel file with a dated snapshot, so changes can be tracked over time. Respond to the user in Bahasa Indonesia.

Columns: Project Name, Procore ID, CPI PM, CIPP Amount (USD), GC, CAR, CAR Status, PO Amount, CSD, CFD, CSD Source.

## Workflow

### Step 1: Connect to Redshift
- **Mode**: `deterministic`
- **Tool**: `load_tools`
- **Input**: load the `dce_redshift_mcp` skill, then `ac077517037a_dce_redshift_mcp__execute_query`
- **Output**: query tool ready; quick test `SELECT 1`
- **Validate**: test returns 1
- **On failure**: a timeout is a temporary connection failure. Ask the user to check VPN and that the Redshift server on the laptop is running, then retry once. Never fabricate data.

### Step 2: Validate assumptions (first run only, or when results look wrong)
- **Mode**: `agentic`
- **Input**: these queries
  - `SELECT car_status, COUNT(*) FROM infradw_po.d_infr_car_dim GROUP BY 1` → actual status values
  - `SELECT DISTINCT custom_field_definitions_id, custom_field_name FROM dce_procore.db_correspondence_custom_fields WHERE custom_field_definitions_id=74900 OR custom_field_name ILIKE '%finish%' OR custom_field_name ILIKE '%start%'` → confirm the CSD field (74900) and find the CFD field ID
  - Compare `car_total` against `cipp_cost` (USD) and PO `line_amount` (IDR) for 5 FBNs → CAR currency
- **Output**: confirmed values; record them in Lessons Learned / the Kamus_Data_Gabungan "Cek CAR" sheet
- **Validate**: the CFD field ID is known; status values are known
- **On failure**: fall back to `procore_consolidated_data.csd/cfd` and mark the CSD Source column

### Step 3: Run the main query
- **Mode**: `deterministic`
- **Tool**: `ac077517037a_dce_redshift_mcp__execute_query` (write_to_file=true)
- **Input**: the SQL below with {{csd_year}}, {{min_cipp_usd}}, {{site_filter}}
- **Output**: PSV file with the results
- **Validate**: row_count > 0; Procore ID is not empty for most rows
- **On failure**: run each CTE separately to find which join breaks (type cast project_id::varchar, FBN casing)

```sql
WITH c AS (
  SELECT project_name, site, fbn, cipp_cost, cost_type, procore_id, final_car
  FROM dce_cipp.cipp_transformed_list
  WHERE cipp_cost > {{min_cipp_usd}} AND site ILIKE '{{site_filter}}'),
pc AS (
  SELECT procore_admin_project_id, cpi_owner, csd, cfd
  FROM dce_cipp.procore_consolidated_data
  WHERE data_pull_date = (SELECT MAX(data_pull_date) FROM dce_cipp.procore_consolidated_data)),
wsu AS (
  SELECT cf.project_id::varchar AS pid,
    MAX(CASE WHEN cf.custom_field_definitions_id = 74900 THEN cf.custom_field_value END) AS wsu_csd,
    MAX(CASE WHEN cf.custom_field_name ILIKE '%finish%' THEN cf.custom_field_value END) AS wsu_cfd -- replace with the CFD field ID from Step 2
  FROM dce_procore.db_correspondence_custom_fields cf
  WHERE cf.snapshot_day = (SELECT MAX(snapshot_day) FROM dce_procore.db_correspondence_custom_fields)
  GROUP BY 1),
car AS (
  SELECT fbn, LISTAGG(DISTINCT car_name, ', ') AS car_list,
         LISTAGG(DISTINCT car_status, ', ') AS car_status
  FROM infradw_po.d_infr_car_dim GROUP BY 1),
po AS (
  SELECT car.fbn, LISTAGG(DISTINCT p.vendor, ' | ') AS gc, SUM(l.line_amount) AS po_amount
  FROM infradw_po.d_infr_car_dim car
  JOIN infradw_po.d_infr_prcmt_car_po_fact f ON f.car_prcmt_id = car.car_prcmt_id
  JOIN infradw_po.o_infr_dly_prcmt_po p ON p.po_number = f.po_number
  JOIN infradw_po.o_infr_dly_prcmt_po_line l ON l.po_number = f.po_number
  GROUP BY 1)
SELECT c.project_name, c.site, c.procore_id, pc.cpi_owner AS cpi_pm,
       c.cipp_cost AS cipp_amount_usd, c.cost_type, po.gc,
       COALESCE(car.car_list, c.final_car) AS car, car.car_status, po.po_amount,
       COALESCE(wsu.wsu_csd, pc.csd::varchar) AS csd,
       COALESCE(wsu.wsu_cfd, pc.cfd::varchar) AS cfd,
       CASE WHEN wsu.wsu_csd IS NOT NULL THEN 'RetroWSU' ELSE 'procore_consolidated' END AS csd_source
FROM c
LEFT JOIN pc  ON pc.procore_admin_project_id = c.procore_id
LEFT JOIN wsu ON wsu.pid = c.procore_id
LEFT JOIN car ON car.fbn = c.fbn
LEFT JOIN po  ON po.fbn = c.fbn
WHERE EXTRACT(year FROM COALESCE(wsu.wsu_csd, pc.csd::varchar)::date) = {{csd_year}}
ORDER BY csd;
```

### Step 4: Build the Excel file and track changes
- **Mode**: `agentic`
- **Tool**: `run_python`
- **Input**: the PSV from Step 3 + the previous snapshot (if one exists) in `agent_files/safety_vendor_audit/`
- **Output**: `agent_files/artifacts/safety_vendor_audit/Tentative_Vendor_Audit_{{csd_year}}_<YYYY-MM-DD>.xlsx` with sheets:
  1. **Project List**: the columns above, with headers in English, PO Amount labeled "(IDR)", and a CPI PM name filter
  2. **Changes**: comparison with the previous snapshot, by Procore ID (new, dropped, CSD/CFD changed, PO added)
  3. **Notes**: data pull date, filters, assumptions not yet verified
- Save a copy of the PSV/JSON to `agent_files/safety_vendor_audit/` as the next baseline
- **Validate**: row count matches the query; no duplicate Procore IDs (multiple CARs → merged)
- **On failure**: if duplicates appear, group by procore_id

### Step 5: Present
- **Mode**: `deterministic`
- **Tool**: `open_in_session_tab`
- **Input**: the file from Step 4
- **Output**: a short summary in Bahasa Indonesia: total projects, number of new/changed projects, and projects without PO/GC

## Output
An Excel file with a tentative project list for CSD {{csd_year}}, CIPP > {{min_cipp_usd}} USD, plus a changes sheet comparing it with the previous run.

## Lessons Learned
### Do
- Use RetroWSU field 74900 for CSD; it is more accurate than `estimated_start_date` in Procore admin or the CIPP plan date.
- Report PO amount in the PO's local currency (IDR for ID* POs); do not mix it with CIPP USD.
- Merge multiple CARs/POs per FBN (LISTAGG/SUM) so projects are not duplicated.
- Apply the vendor audit exclusion rules: cancelled projects, and projects where the PM confirms actual cost < $750k, should be flagged, not removed automatically.
### Don't
- Don't fill in the table when Redshift is unreachable; report the connection failure.
- Don't filter `car_status = 'Approved'` before Step 2 confirms the actual values; a tentative project often has no approved CAR yet.
### Common Failures
- Redshift timeout (VPN) → ask the user to connect, retry.
- `procore_id` empty in CIPP → try `procore_id_derived`, or match by name to `procore_consolidated_data.project_name`.
- Type mismatch project_id (bigint) vs procore_id (string) → cast `::varchar`.
- CSD stored as text in custom fields → cast `::date`, guard against invalid formats.
### When to Ask the User
- The CIPP list says ≥ $750k but the PM says the actual cost is lower.
- A project's CSD is moving out of {{csd_year}}.
- The CAR currency or CFD field ID is still unclear after Step 2.
