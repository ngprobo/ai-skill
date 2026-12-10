# CGK062 Fire Hydrant (test): process knowledge graph summary

Built from `CGK062-SD-M-1008.pdf` (1 sheets) by pid-to-kg 0.1.0 on 2026-12-10. The graph has 55 nodes and 68 edges; this summary covers equipment-level flow, instruments and control loops. Query `graph.duckdb` or `graph.json` for pipe-segment and valve detail.

| Equipment | Instruments | Valves & fittings | Pipe segments | Control loops | Off-page links |
|---|---|---|---|---|---|
| 5 | 4 | 14 | 25 | 0 | 1 |

## Sheets

| Page | Drawing | Title | Type |
|---|---|---|---|
| 1 | CGK062-SD-M-1008 | OVERALL - FIRE HYDRANT (FH) SYSTEM SCHEMATICS | pid |

## Process flow (equipment to equipment)

Each line reads *upstream → downstream*, with the pipe lines and in-line items between them. Pipes, valves and instruments are collapsed; use `kg_query.py path` for the full route.

- **FROM INCOMING INDUSTRIAL WATER (tenant meter chamber)** → **TK-FH-P1** (Fire hydrant water tank Phase 1 (14x7x4m, eff. 313 m3, HDG pressed steel)): lines Ø150 U/G DICL
- **TK-FH-P1** (Fire hydrant water tank Phase 1 (14x7x4m, eff. 313 m3, HDG pressed steel)) → **FHPR-1-02** (Diesel engine driven split casing pump (STANDBY) 700 kPa 80 L/s 104 kW): lines Ø300 suction header; through butterfly valve
- **TK-FH-P1** (Fire hydrant water tank Phase 1 (14x7x4m, eff. 313 m3, HDG pressed steel)) → **FHJPR-1-01** (Jockey pump, electric vertical multistage 800 kPa 2 L/s 3 kW): lines Ø300 suction header; through butterfly valve
- **TK-FH-P1** (Fire hydrant water tank Phase 1 (14x7x4m, eff. 313 m3, HDG pressed steel)) → **FHPR-1-01** (Diesel engine driven split casing pump (DUTY) 700 kPa 80 L/s 104 kW): lines Ø300 suction header; through butterfly valve
- **TK-FH-P1** (Fire hydrant water tank Phase 1 (14x7x4m, eff. 313 m3, HDG pressed steel)) → **Pump suction header Ø300**: lines Ø300 suction header
- **FHPR-1-02** (Diesel engine driven split casing pump (STANDBY) 700 kPa 80 L/s 104 kW) → **Pump discharge header Ø250 to aboveground HDGS 'B' pipe**: through check valve, relief valve, butterfly valve
- **FHJPR-1-01** (Jockey pump, electric vertical multistage 800 kPa 2 L/s 3 kW) → **Pump discharge header Ø250 to aboveground HDGS 'B' pipe**: through check valve, butterfly valve
- **FHPR-1-01** (Diesel engine driven split casing pump (DUTY) 700 kPa 80 L/s 104 kW) → **Ø250 HYD U/G ring main to ~25 hydrant pillars (H), Siamese connection (S) and future 8-POD provisions**: lines Ø250 HYD U/G DICL; through butterfly valve, butterfly valve
- **FHPR-1-01** (Diesel engine driven split casing pump (DUTY) 700 kPa 80 L/s 104 kW) → **TK-FH-P1** (Fire hydrant water tank Phase 1 (14x7x4m, eff. 313 m3, HDG pressed steel)): through FM (untagged), gate valve
- **FHPR-1-01** (Diesel engine driven split casing pump (DUTY) 700 kPa 80 L/s 104 kW) → **Pump discharge header Ø250 to aboveground HDGS 'B' pipe**: through check valve, relief valve, butterfly valve

## Equipment

| Tag | Kind | Description | Fed by | Feeds | Status | Sheets |
|---|---|---|---|---|---|---|
| FHJPR-1-01 | centrifugal_pump | Jockey pump, electric vertical multistage 800 kPa 2 L/s 3 kW | TK-FH-P1 | Pump discharge header Ø250 to aboveground HDGS 'B' pipe |  | CGK062-SD-M-1008 |
| FHPR-1-01 | centrifugal_pump | Diesel engine driven split casing pump (DUTY) 700 kPa 80 L/s 104 kW | TK-FH-P1 | Pump discharge header Ø250 to aboveground HDGS 'B' pipe, TK-FH-P1, Ø250 HYD U/G ring main to ~25 hydrant pillars (H), Siamese connection (S) and future 8-POD provisions |  | CGK062-SD-M-1008 |
| FHPR-1-02 | centrifugal_pump | Diesel engine driven split casing pump (STANDBY) 700 kPa 80 L/s 104 kW | TK-FH-P1 | Pump discharge header Ø250 to aboveground HDGS 'B' pipe |  | CGK062-SD-M-1008 |
| TK-FH-P1 | tank | Fire hydrant water tank Phase 1 (14x7x4m, eff. 313 m3, HDG pressed steel) | FHPR-1-01, FROM INCOMING INDUSTRIAL WATER (tenant meter chamber) | FHJPR-1-01, FHPR-1-01, FHPR-1-02, Pump suction header Ø300 |  | CGK062-SD-M-1008 |
| TK-FH-P2 | tank | Fire hydrant water tank Phase 2 (future, 313 m3) |  |  | future | CGK062-SD-M-1008 |

## Instruments

Location is where the instrument senses the process. Pipe locations read `line (upstream item -> downstream item)`.

| Tag | Variable | Function | Mounted | Senses | Loop |
|---|---|---|---|---|---|
| FM (untagged) | flow | other | field | in-line on line (FHPR-1-01 -> gate valve) |  |
| PS (untagged) | pressure | switch | field | FHPR-1-01 |  |
| PS (untagged) | pressure | switch | field | FHJPR-1-01 |  |
| PS (untagged) | pressure | switch | field | FHPR-1-02 |  |

## Control loops

No control loops were identified.

## Off-page connections

| Sheet | Connector | Direction | Other drawing | Linked to |
|---|---|---|---|---|
| CGK062-SD-M-1008 | FUEL TANK DETAIL REFER TO CGK061-SD-M-1030 | in | CGK061-SD-M-1030 | unmatched |

## Data quality

0 errors, 2 warnings and 1 informational items; see `qa_report.md`. Every node carries `confidence` and the sheet region it was read from (`provenance`). This graph was machine-extracted from drawings and must be verified by a qualified engineer before use in design, operations or safety work.
