# System Description — CGK065 MV Power Distribution

| | |
|---|---|
| Source drawing | CGK065-TATA-RFA-SD-E-111-R1 rev R1 (revision 1 marked 10-11-2021, clouds at RMU-1.1MA, RMU-HS, RMU-1.1A module 2) |
| Drawing title | Electrical services – MV single line diagram (Typical electrical single line diagram – MV power) |
| Drawing status | Shop drawing for inspection (DSCO Group Pte. Ltd) |
| Prepared | 10 Dec 2026 by Probo Nogoya (CPI) with pid-to-kg-quick (draft, generated from the SLD knowledge graph) |
| Status | **DRAFT — for FRE / FE / designer review. Not for switching, LOTO or MOP.** |

## 1. Purpose and scope
This document describes the configuration, normal operation, protection, control and contingency behaviour of the CGK065 MV Power Distribution system as shown on the single-line diagram listed above. It covers the medium-voltage (MV) system from the utility incoming supply down to the HV terminals of the distribution transformers. LV distribution downstream of the transformers is outside this description (see Section 13).

## 2. Reference documents
- Existing Pontoon Bridge RMU
- MV EPMS one-line: `CGK063-DSCO-ZZ-ZZ-DR-E-7302`
- PLN 20 kV substation / PLN meter
- LV side of transformers: `LV distribution (e.g. CGK065-TATA-RFA-SD-E-039)`
- Source SLD: `CGK065-TATA-RFA-SD-E-111-R1`

## 3. System overview
- **Supply:** 4 utility incomer positions (2 in service on Day 1, the rest future).
- **MV switchboards:** 2 — MV-1A (20kV 1250A 25kA 3s AIS); MV-1B (20kV 1250A 25kA 3s AIS).
- **MV distribution:** 6 ring main units on an open-loop ring, normally open at MV-1A-TIE, MV-1B-TIE, NOP-1.
- **Transformers:** 6 × 750 kVA 20/0.4 kV Dyn11 6%Z KNAN; total installed 4,500 kVA.
- **Design principle:** each switchboard is fed from its own utility incomer; the two utility sources are never paralleled (interlocked). The MV ring is operated open so each transformer is fed from one switchboard at a time, with an alternative feed available by switching.

## 4. Incoming supply
| Source | Description | Voltage | Status | Incomer device |
|---|---|---|---|---|
| PLN-MV-1A-D1 | PLN 20 kV, Utility incomer A (Day 1) → MV-1A | 20 kV | in service | MV-1A-INC-D1 |
| PLN-MV-1A-FU | PLN 20 kV, Utility incomer A (future) → MV-1A | 20 kV | future | MV-1A-INC-FU |
| PLN-MV-1B-D1 | PLN 20 kV, Utility incomer A (Day 1) → MV-1B | 20 kV | in service | MV-1B-INC-D1 |
| PLN-MV-1B-FU | PLN 20 kV, Utility incomer A (future) → MV-1B | 20 kV | future | MV-1B-INC-FU |

## 5. MV switchboards

### MV-1A
MV-1A 20 kV AIS switchboard (Switch room L1 MV-1A, existing Pontoon Bridge building). Busbar 20kV 1250A 25kA 3s AIS.

| Device | Function | Rating | Normal state |
|---|---|---|---|
| MV-1A-INC-D1 | Utility incomer A (Day 1) VCB | 630 A | closed |
| MV-1A-INC-FU | Utility incomer A (future) VCB | 630 A | open (future) |
| MV-1A-F1 | MV-1A outgoing feeder 1 VCB | 630 A | closed |
| MV-1A-F2 | MV-1A outgoing feeder 2 VCB | 630 A | closed |
| MV-1A-F3 | MV-1A outgoing feeder 3 VCB | 630 A | closed |
| MV-1A-TIE | MV-1A bus-tie VCB (TO MV-1B) | 630 A | open |

### MV-1B
MV-1B 20 kV AIS switchboard (Switch room L1 MV-1B, existing Pontoon Bridge building). Busbar 20kV 1250A 25kA 3s AIS.

| Device | Function | Rating | Normal state |
|---|---|---|---|
| MV-1B-INC-D1 | Utility incomer A (Day 1) VCB | 630 A | closed |
| MV-1B-INC-FU | Utility incomer A (future) VCB | 630 A | open (future) |
| MV-1B-F1 | MV-1B outgoing feeder 1 VCB | 630 A | closed |
| MV-1B-F2 | MV-1B outgoing feeder 2 VCB | 630 A | closed |
| MV-1B-F3 | MV-1B outgoing feeder 3 VCB | 630 A | closed |
| MV-1B-TIE | MV-1B bus-tie VCB (TO MV-1A) | 630 A | open |

## 6. MV distribution ring and RMUs
The ring is formed by loop-in / loop-out V-breakers in each RMU, linked by 3C x 300sqmm CU/XLPE/CTS/EVC/DSTA/PVC. Under the open-loop protection scheme the ring is run open; relays at adjacent RMUs communicate to isolate a faulted cable section and re-close the open point so that healthy sections are restored.

| RMU | Rating | Normal feed (source) | Alternative feed (by switching) | Transformer |
|---|---|---|---|---|
| RMU-1.1C | 20kV 3P3W 630A 16kA/3s | PLN-MV-1B-D1 | PLN-MV-1A-D1 | XFMR-1.1C |
| RMU-1.1A | 20kV 3P3W 630A 16kA/3s | PLN-MV-1B-D1 | PLN-MV-1A-D1 | XFMR-1.1A |
| RMU-1.1MA | 20kV 3P3W 630A 16kA/3s | PLN-MV-1B-D1 | PLN-MV-1A-D1 | XFMR-1.1MA |
| RMU-1.1B | 20kV 3P3W 630A 16kA/3s | PLN-MV-1A-D1 | PLN-MV-1B-D1 | XFMR-1.1B |
| RMU-HS | 20kV 3P3W 630A 16kA/3s | PLN-MV-1A-D1 | PLN-MV-1B-D1 | XFMR-HS |
| RMU-1.2C | 20kV 3P3W 630A 16kA/3s | PLN-MV-1A-D1 | PLN-MV-1B-D1 | XFMR-1.2C |

Each RMU: M1/M2 V-breaker loop-in/out (motor VCB, off-load break switch), M3 VFI transformer feeder.

## 7. Transformers
| Tag | kVA | HV/LV kV | Vector | %Z | Cooling | Fed from |
|---|---|---|---|---|---|---|
| XFMR-1.1C | 750 | 20/0.4 | Dyn11 | 6 | KNAN | RMU-1.1C-VFI |
| XFMR-1.1A | 750 | 20/0.4 | Dyn11 | 6 | KNAN | RMU-1.1A-VFI |
| XFMR-1.1MA | 750 | 20/0.4 | Dyn11 | 6 | KNAN | RMU-1.1MA-VFI |
| XFMR-1.1B | 750 | 20/0.4 | Dyn11 | 6 | KNAN | RMU-1.1B-VFI |
| XFMR-HS | 750 | 20/0.4 | Dyn11 | 6 | KNAN | RMU-HS-VFI |
| XFMR-1.2C | 750 | 20/0.4 | Dyn11 | 6 | KNAN | RMU-1.2C-VFI |

## 8. Protection
| Relay | Functions (ANSI) | Measuring inputs | Trips |
|---|---|---|---|
| MV-1A-REL-D1 | 50/51, 50N/51N, 87L, 87B (bus zone) | MV-1A-CT-D1, MV-1A-VT-D1 | MV-1A-INC-D1 |
| MV-1A-REL-FU | 50/51, 50N/51N, 87L, 87B (bus zone) | MV-1A-CT-FU, MV-1A-VT-FU | MV-1A-INC-FU |
| MV-1A-F1-REL | 50/51, 50N/51N, 87L, 87B | MV-1A-F1-CT | MV-1A-F1 |
| MV-1A-F2-REL | 50/51, 50N/51N, 87L, 87B | MV-1A-F2-CT | MV-1A-F2 |
| MV-1A-F3-REL | 50/51, 50N/51N, 87L, 87B | MV-1A-F3-CT | MV-1A-F3 |
| MV-1A-TIE-REL | 50/51, 50N/51N, 87L | MV-1A-TIE-CT | MV-1A-TIE |
| MV-1B-REL-D1 | 50/51, 50N/51N, 87L, 87B (bus zone) | MV-1B-CT-D1, MV-1B-VT-D1 | MV-1B-INC-D1 |
| MV-1B-REL-FU | 50/51, 50N/51N, 87L, 87B (bus zone) | MV-1B-CT-FU, MV-1B-VT-FU | MV-1B-INC-FU |
| MV-1B-F1-REL | 50/51, 50N/51N, 87L, 87B | MV-1B-F1-CT | MV-1B-F1 |
| MV-1B-F2-REL | 50/51, 50N/51N, 87L, 87B | MV-1B-F2-CT | MV-1B-F2 |
| MV-1B-F3-REL | 50/51, 50N/51N, 87L, 87B | MV-1B-F3-CT | MV-1B-F3 |
| MV-1B-TIE-REL | 50/51, 50N/51N, 87L | MV-1B-TIE-CT | MV-1B-TIE |
| RMU-1.1C-REL | 87T, 50/51, 50N/51N, 74, 79 | RMU-1.1C-CT, RMU-1.1C-VT | RMU-1.1C-VFI |
| RMU-1.1A-REL | 87T, 50/51, 50N/51N, 74, 79 | RMU-1.1A-CT, RMU-1.1A-VT | RMU-1.1A-VFI |
| RMU-1.1MA-REL | 87T, 50/51, 50N/51N, 74, 79 | RMU-1.1MA-CT, RMU-1.1MA-VT | RMU-1.1MA-VFI |
| RMU-1.1B-REL | 87T, 50/51, 50N/51N, 74, 79 | RMU-1.1B-CT, RMU-1.1B-VT | RMU-1.1B-VFI |
| RMU-HS-REL | 87T, 50/51, 50N/51N, 74, 79 | RMU-HS-CT, RMU-HS-VT | RMU-HS-VFI |
| RMU-1.2C-REL | 87T, 50/51, 50N/51N, 74, 79 | RMU-1.2C-CT, RMU-1.2C-VT | RMU-1.2C-VFI |
| LOOP-SCHEME | loop fault isolation & reconfiguration |  | RMU-1.1C-LI, RMU-1.1C-LO, RMU-1.1A-LI, RMU-1.1A-LO, RMU-1.1MA-LI, RMU-1.1MA-LO … |

Final relay settings are to be confirmed by the approved protection coordination study.

## 9. Control, interlocks and monitoring
- **MV-1A-INC-D1 / MV-1A-INC-FU** (mechanical+electrical): no parallel of two utility incomers
- **MV-1B-INC-D1 / MV-1B-INC-FU** (mechanical+electrical): no parallel of two utility incomers
- **MV-1A-TIE / MV-1B-TIE** (mechanical+electrical): no parallel: tie closes only when one board has lost its incomer
- **MV-1A-F1 / earth switch** (mechanical): feeder VCB / earth switch interlock (all feeders)
- Local control panel + marshalling box, remote control box, battery charger unit (single point of switching control, status of all equipment)
- Metering: PQM / DPM / PM to EPMS as shown on the SLD.

## 10. Auxiliary supplies
- RMU control supply: UPS source (by GC) → charge controller → 24 VDC, 2x battery 180 min; DB by RMU vendor, 32A TPN isolator (GC/vendor scope split)

## 11. Normal operation
- In-service sources: PLN-MV-1A-D1, PLN-MV-1B-D1.
- Normally open: MV-1A-TIE, MV-1B-TIE, NOP-1 plus future incomers MV-1A-INC-FU, MV-1B-INC-FU.
- XFMR-1.1C ← PLN-MV-1B-D1
- XFMR-1.1A ← PLN-MV-1B-D1
- XFMR-1.1MA ← PLN-MV-1B-D1
- XFMR-1.1B ← PLN-MV-1A-D1
- XFMR-HS ← PLN-MV-1A-D1
- XFMR-1.2C ← PLN-MV-1A-D1

## 12. Abnormal and contingency operation (derived from the graph)
| Event | Transformers that lose supply | Restored by closing |
|---|---|---|
| Loss of PLN-MV-1A-D1 | XFMR-1.1B, XFMR-HS, XFMR-1.2C | NOP-1 |
| Loss of PLN-MV-1B-D1 | XFMR-1.1C, XFMR-1.1A, XFMR-1.1MA | NOP-1 |
| MV-1A-F1 opened / tripped | none | — |
| MV-1A-F2 opened / tripped | none | — |
| MV-1A-F3 opened / tripped | none | — |
| MV-1B-F1 opened / tripped | none | — |
| MV-1B-F2 opened / tripped | none | — |
| MV-1B-F3 opened / tripped | none | — |

These cases are computed by opening the device in the knowledge graph and re-tracing supply through closed devices. They are indicative only and must be confirmed against the approved switching procedures (MCM / MOP).

## 13. Interfaces and scope split
- 1 Final relay settings per approved coordination study
- 2 Refer MV EPMS one-line CGK063-DSCO-ZZ-ZZ-DR-E-7302
- 3 Contractor to connect transformer VFI positions to terminal block
- 4 Contractor to complete cable connections for each phase
- 5 Open-loop protection scheme: protection & control relay comms isolate a loop fault and reconfigure the open connection to restore healthy portions
- 6 Switching controlled from one local panel showing status of all equipment and remote switching; electrical interlocks prevent misoperation and paralleling of the two incoming utility sources
- Colour legend: cyan = BBCS & SI; black = vendor scope / existing phase

## 14. Assumptions and open items
- p1: RMU loop order and which MV-1A/MV-1B feeder lands on which loop-in are inferred from cyan cable routing; normally-open point location not printed
- p1: Whether MV-1A-F3 and MV-1B-F3 both feed the same Pontoon Bridge RMU or two different units
- p1: Bus-tie normal state inferred from interlock notes (not labelled NO/NC)
- p1: RMU-1.1MA, RMU-HS and RMU-1.1A module 2 are inside revision clouds (R1) — confirm final arrangement
- MV-1A-TIE: normal state inferred: mechanical + electrical interlock, no paralleling of two utility sources (general note 6)
- MV-1B-TIE: normal state inferred: mechanical + electrical interlock, no paralleling of two utility sources (general note 6)

## 15. Review
| Role | Name | Date | Comment |
|---|---|---|---|
| CPI PM | | | |
| FRE / Electrical | | | |
| FE / DCEO | | | |
| Designer | | | |
