# QA report: CGK062 Fire Hydrant (test)

Generated 2026-12-10T08:16:41+00:00 by pid-to-kg 0.1.0.

**0 errors, 2 warnings, 1 info.**

Errors must be fixed in the page extraction files before the graph is trusted. Warnings are things to re-check on the drawing (the *Re-check* column names the tiles). Info items are for the record.

| Severity | Code | Count |
|---|---|---|
| warning | `equipment_not_connected` | 1 |
| warning | `unmatched_off_page` | 1 |
| info | `inferred_flow_direction` | 1 |

## Details

| Severity | Page | Code | Item | Message | Re-check |
|---|---|---|---|---|---|
| warning | 1 | `equipment_not_connected` | TK-FH-P2 | equipment TK-FH-P2 has no process connections | r1c2 |
| warning | 1 | `unmatched_off_page` | P01.OPC_FUEL | off-page connector 'FUEL TANK DETAIL REFER TO CGK061-SD-M-1030' (from CGK061-SD-M-1030) has no matching connector or item | r1c3, r2c3 |
| info |  | `inferred_flow_direction` |  | 14 flow edges have inferred (not drawn) direction |  |
