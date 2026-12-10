# System Description — CGK062 Fire Hydrant System

| | |
|---|---|
| Source drawing | CGK062-SD-M-1008 |
| Title | OVERALL - FIRE HYDRANT (FH) SYSTEM SCHEMATICS |
| Prepared | 10 Dec 2026 by Probo Nogoya (CPI) with pid-to-kg-quick (draft, generated from the P&ID knowledge graph) |
| Status | **DRAFT — for FRE / FE / designer review. Not for operation, isolation, LOTO or MOP.** |

## 1. Purpose and scope
Describes the process configuration, normal operation, control, protection and contingency behaviour of the CGK062 Fire Hydrant System as drawn on the P&ID / schematic above. Items outside the sheet are listed as interfaces (Section 11).

## 2. Work flow used to produce this description
1. Probe and render the drawing (vector / scan route).
2. Agent reads every tile and writes one extraction file per sheet (equipment, valves, instruments, lines, signals, off-page links).
3. Build the knowledge graph; QA loop until 0 errors.
4. **System check** (Section 10): engineering-standard checks from the graph + field verification against site.
5. Generate this description; contingency cases are computed by removing equipment in the graph and re-tracing flow.
6. Review and sign-off by FRE / FE / designer (Section 13).

## 3. System overview
- **Sources / sinks:** FROM INCOMING INDUSTRIAL WATER (tenant meter chamber); Ø250 HYD U/G ring main to ~25 hydrant pillars (H), Siamese connection (S) and future 8-POD provisions; Pump suction header Ø300
- **Storage:** TK-FH-P1 — Fire hydrant water tank Phase 1 (14x7x4m, eff. 313 m3, HDG pressed steel); TK-FH-P2 — Fire hydrant water tank Phase 2 (future, 313 m3)
- **Pumps:** FHPR-1-01 (duty) — Diesel engine driven split casing pump (DUTY) 700 kPa 80 L/s 104 kW; FHPR-1-02 (standby) — Diesel engine driven split casing pump (STANDBY) 700 kPa 80 L/s 104 kW; FHJPR-1-01 (jockey) — Jockey pump, electric vertical multistage 800 kPa 2 L/s 3 kW
- **Counts:** 6 equipment, 14 valves/fittings, 4 instruments, 25 pipe segments.

## 4. Equipment
| Tag | Kind | Description | Attributes |
|---|---|---|---|
| TK-FH-P1 | tank | Fire hydrant water tank Phase 1 (14x7x4m, eff. 313 m3, HDG pressed steel) | {} |
| TK-FH-P2 | tank | Fire hydrant water tank Phase 2 (future, 313 m3) | {} |
| FHPR-1-01 | centrifugal_pump | Diesel engine driven split casing pump (DUTY) 700 kPa 80 L/s 104 kW | {"driver": "diesel", "brand": "Pentair Aurora 6-481-18B"} |
| FHPR-1-02 | centrifugal_pump | Diesel engine driven split casing pump (STANDBY) 700 kPa 80 L/s 104 kW | {"driver": "diesel", "brand": "Pentair Aurora 6-481-18B"} |
| FHJPR-1-01 | centrifugal_pump | Jockey pump, electric vertical multistage 800 kPa 2 L/s 3 kW | {"driver": "electric", "brand": "Pentair Aurora PVM 10-9"} |
| HDR-DIS | other | Pump discharge header Ø250 (common to duty, standby and jockey pumps) | {} |

## 5. Process flow (equipment to equipment)
- TK-FH-P1 → FHPR-1-02
- TK-FH-P1 → FHJPR-1-01
- TK-FH-P1 → FHPR-1-01
- TK-FH-P1 → Pump suction header Ø300
- FHPR-1-01 → HDR-DIS
- FHPR-1-02 → HDR-DIS
- FHJPR-1-01 → HDR-DIS
- HDR-DIS → Ø250 HYD U/G ring main to ~25 hydrant pillars (H), Siamese connection (S) and future 8-POD provisions
- HDR-DIS → TK-FH-P1
- FROM INCOMING INDUSTRIAL WATER (tenant meter chamber) → TK-FH-P1

## 6. Valves and isolation
| Item | Type | Size | Normal position | Between |
|---|---|---|---|---|
| P01.V1 | butterfly_valve | 250 |  | L_P1 [1/2] → L_P1 [2/2] |
| P01.V2 | check_valve | 200 |  | L_P1D [1/4] → L_P1D [2/4] |
| P01.V3 | butterfly_valve | 200 |  | L_P1D [3/4] → L_P1D [4/4] |
| P01.V4 | butterfly_valve | 50 |  | L_J [1/2] → L_J [2/2] |
| P01.V5 | check_valve | 50 |  | L_JD [1/3] → L_JD [2/3] |
| P01.V6 | butterfly_valve | 50 |  | L_JD [2/3] → L_JD [3/3] |
| P01.V7 | butterfly_valve | 250 |  | L_P2 [1/2] → L_P2 [2/2] |
| P01.V8 | check_valve | 200 |  | L_P2D [1/4] → L_P2D [2/4] |
| P01.V9 | butterfly_valve | 200 |  | L_P2D [3/4] → L_P2D [4/4] |
| P01.PRV1 | relief_valve |  |  | L_P1D [2/4] → L_P1D [3/4] |
| P01.PRV2 | relief_valve |  |  | L_P2D [2/4] → L_P2D [3/4] |
| P01.V10 | gate_valve | 150 | closed | L_TEST [2/3] → L_TEST [3/3] |
| P01.V11 | butterfly_valve | 250 |  | Ø250 HYD U/G DICL [1/3] → Ø250 HYD U/G DICL [2/3] |
| P01.V12 | butterfly_valve | 250 |  | Ø250 HYD U/G DICL [2/3] → Ø250 HYD U/G DICL [3/3] |

## 7. Instrumentation and control
| Instrument | Location | Measures | Signals to |
|---|---|---|---|
| FM (untagged) | field | L_TEST [1/3] |  |
| PS (untagged) | field | FHPR-1-01 | FHPR-1-01 |
| PS (untagged) | field | FHJPR-1-01 | FHJPR-1-01 |
| PS (untagged) | field | FHPR-1-02 | FHPR-1-02 |

## 8. Sequence of operation (normal)

1. System is kept full and pressurised from storage TK-FH-P1 via the suction header.
2. **FHJPR-1-01** (jockey) starts/stops on its pressure switch to make up small leakage and hold system pressure.
3. On a larger pressure drop (hydrant or system demand), **FHPR-1-01** (duty) starts on its pressure switch and supplies the discharge header / ring main.
4. If the duty pump fails to start or pressure keeps falling, **FHPR-1-02** (standby) starts on its own pressure switch.
5. Fire pumps, once started automatically, are stopped manually at the controller (confirm against pump controller settings / NFPA 20).
6. Test line with flow meter returns to the tank for periodic pump performance tests (normally closed gate valve).

> Start pressures and timings are not shown on the P&ID; take them from the pump controller schedule.

## 9. Contingency (computed from the graph)

| Event | Outlets that lose supply | Remaining / alternative |
|---|---|---|
| FHPR-1-01 out of service | none (parallel pump available) | FHPR-1-02, FHJPR-1-01 |
| FHPR-1-02 out of service | none (parallel pump available) | FHPR-1-01, FHJPR-1-01 |
| FHJPR-1-01 out of service | none (parallel pump available) | FHPR-1-01, FHPR-1-02 |
| TK-FH-P1 unavailable / low level | all pump suction | no alternative storage in service on this sheet |

Indicative only — confirm against the approved fire-water strategy and impairment procedure.

## 10. System check (engineering standard + field)
Result summary: {'pass': 21, 'warn': 5, 'info': 2, 'not checked': 1}. Checks: equipment connected and isolable, pump suction/discharge isolation, non-return and relief, instruments located, flow direction, control/interlock signals, build QA, and field walk-down.

| Category | Item | Check | Result | Note |
|---|---|---|---|---|
| Equipment | TK-FH-P1 | connected to process | PASS | Fire hydrant water tank Phase 1 (14x7x4m, eff. 313 m3, HDG pressed steel) |
| Instruments | TK-FH-P1 | level indication / alarm | WARN | low-level alarm to protect pumps (fire water storage) |
| Equipment | TK-FH-P1 | make-up / fill line | PASS |  |
| Equipment | TK-FH-P2 | in scope | INFO | future — excluded |
| Equipment | FHPR-1-01 | connected to process | PASS | Diesel engine driven split casing pump (DUTY) 700 kPa 80 L/s 104 kW |
| Equipment | FHPR-1-01 | suction isolation valve | PASS |  |
| Equipment | FHPR-1-01 | discharge check valve (non-return) | PASS |  |
| Equipment | FHPR-1-01 | discharge isolation valve | PASS |  |
| Safety | FHPR-1-01 | discharge pressure relief / PRV | PASS | required for fire pumps (NFPA 20 / SNI) unless pump shut-off pressure is within system rating |
| Instruments | FHPR-1-01 | pressure switch / start signal | PASS | PS (untagged) |
| Equipment | FHPR-1-02 | connected to process | PASS | Diesel engine driven split casing pump (STANDBY) 700 kPa 80 L/s 104 kW |
| Equipment | FHPR-1-02 | suction isolation valve | PASS |  |
| Equipment | FHPR-1-02 | discharge check valve (non-return) | PASS |  |
| Equipment | FHPR-1-02 | discharge isolation valve | PASS |  |
| Safety | FHPR-1-02 | discharge pressure relief / PRV | PASS | required for fire pumps (NFPA 20 / SNI) unless pump shut-off pressure is within system rating |
| Instruments | FHPR-1-02 | pressure switch / start signal | PASS | PS (untagged) |
| Equipment | FHJPR-1-01 | connected to process | PASS | Jockey pump, electric vertical multistage 800 kPa 2 L/s 3 kW |
| Equipment | FHJPR-1-01 | suction isolation valve | PASS |  |
| Equipment | FHJPR-1-01 | discharge check valve (non-return) | PASS |  |
| Equipment | FHJPR-1-01 | discharge isolation valve | PASS |  |
| Safety | FHJPR-1-01 | discharge pressure relief / PRV | WARN | required for fire pumps (NFPA 20 / SNI) unless pump shut-off pressure is within system rating |
| Instruments | FHJPR-1-01 | pressure switch / start signal | PASS | PS (untagged) |
| Equipment | HDR-DIS | connected to process | PASS | Pump discharge header Ø250 (common to duty, standby and jockey pumps) |
| Lines & valves | 25 pipe segments | flow direction shown on drawing | WARN | 14 edges inferred |
| Safety interlocks | control/start logic | loops or start signals modelled | PASS | 0 loops, 3 signals |
| QA (build) | P01.OPC_FUEL | unmatched_off_page | WARN | off-page connector 'FUEL TANK DETAIL REFER TO CGK061-SD-M-1030' (from CGK061-SD-M-1030) has no matching connector or item |
| QA (build) | TK-FH-P2 | equipment_not_connected | WARN | equipment TK-FH-P2 has no process connections |
| QA (build) |  | inferred_flow_direction | INFO | 14 flow edges have inferred (not drawn) direction |
| Field verification | all | site walk-down vs drawing (as-built) | NOT CHECKED | requires site walk-down; record with field=[...] |

## 11. Interfaces
- FUEL TANK DETAIL REFER TO CGK061-SD-M-1030

## 12. Assumptions and open items
- off-page connector 'FUEL TANK DETAIL REFER TO CGK061-SD-M-1030' (from CGK061-SD-M-1030) has no matching connector or item
- equipment TK-FH-P2 has no process connections
- 14 flow edges have inferred (not drawn) direction
- Individual hydrant pillar branches (H) and their valves on the Ø250 ring main were not extracted in this test (region bbox 0.08,0.38,0.80,0.62)
- Field verification: NOT DONE — schedule site walk-down

## 13. Review
| Role | Name | Date | Comment |
|---|---|---|---|
| CPI PM | | | |
| FRE / Fire | | | |
| FE / DCEO | | | |
| Designer | | | |
