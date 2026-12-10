# CGK065 MV distribution (E-111 R1): electrical single-line knowledge graph

Built from 1 sheet(s): CGK065-TATA-RFA-SD-E-111-R1 p1. 110 nodes, 53 connections. Machine-extracted; needs engineering review before switching, MOP or protection decisions.

## Sources
| Tag | Kind | Name | kV | Status |
|---|---|---|---|---|
| PLN-MV-1A-D1 | utility_source | PLN 20 kV, Utility incomer A (Day 1) → MV-1A | 20 | in service |
| PLN-MV-1A-FU | utility_source | PLN 20 kV, Utility incomer A (future) → MV-1A | 20 | future |
| PLN-MV-1B-D1 | utility_source | PLN 20 kV, Utility incomer A (Day 1) → MV-1B | 20 | in service |
| PLN-MV-1B-FU | utility_source | PLN 20 kV, Utility incomer A (future) → MV-1B | 20 | future |
| UPS-DC | ups | RMU control supply: UPS source (by GC) → charge controller → 24 VDC, 2x battery 180 min; DB by RMU vendor, 32A TPN isolator (GC/vendor scope split) |  | aux |

## Buses / switchboards
| Tag | Kind | Name | kV | Ratings | Fed by (normal) |
|---|---|---|---|---|---|
| MV-1A | switchboard | MV-1A 20 kV AIS switchboard (Switch room L1 MV-1A, existing Pontoon Bridge building) | 20 | {"bus": "20kV 1250A 25kA 3s AIS", "earthing": "1x185sqmm CPC, 25kA 3s"} |  |
| MV-1A-BUS | busbar |  | 20 | {"rating": "20kV 1250A 25kA 3s"} | PLN-MV-1A-D1 |
| MV-1B | switchboard | MV-1B 20 kV AIS switchboard (Switch room L1 MV-1B, existing Pontoon Bridge building) | 20 | {"bus": "20kV 1250A 25kA 3s AIS", "earthing": "1x185sqmm CPC, 25kA 3s"} |  |
| MV-1B-BUS | busbar |  | 20 | {"rating": "20kV 1250A 25kA 3s"} | PLN-MV-1B-D1 |
| RMU-1.1C | rmu | RMU-1.1C ring main unit, IP54 weatherproof | 20 | {"rating": "20kV 3P3W 630A 16kA/3s", "modules": "M1/M2 V-breaker loop-in/out (mo |  |
| RMU-1.1C-RB | busbar |  | 20 | {"rating": "20kV 630A 25kA/3s"} | PLN-MV-1B-D1 |
| RMU-1.1A | rmu | RMU-1.1A ring main unit, IP54 weatherproof | 20 | {"rating": "20kV 3P3W 630A 16kA/3s", "modules": "M1/M2 V-breaker loop-in/out (mo |  |
| RMU-1.1A-RB | busbar |  | 20 | {"rating": "20kV 630A 25kA/3s"} | PLN-MV-1B-D1 |
| RMU-1.1MA | rmu | RMU-1.1MA ring main unit, IP54 weatherproof | 20 | {"rating": "20kV 3P3W 630A 16kA/3s", "modules": "M1/M2 V-breaker loop-in/out (mo |  |
| RMU-1.1MA-RB | busbar |  | 20 | {"rating": "20kV 630A 25kA/3s"} | PLN-MV-1B-D1 |
| RMU-1.1B | rmu | RMU-1.1B ring main unit, IP54 weatherproof | 20 | {"rating": "20kV 3P3W 630A 16kA/3s", "modules": "M1/M2 V-breaker loop-in/out (mo |  |
| RMU-1.1B-RB | busbar |  | 20 | {"rating": "20kV 630A 25kA/3s"} | PLN-MV-1A-D1 |
| RMU-HS | rmu | RMU-HS ring main unit, IP54 weatherproof | 20 | {"rating": "20kV 3P3W 630A 16kA/3s", "modules": "M1/M2 V-breaker loop-in/out (mo |  |
| RMU-HS-RB | busbar |  | 20 | {"rating": "20kV 630A 25kA/3s"} | PLN-MV-1A-D1 |
| RMU-1.2C | rmu | RMU-1.2C ring main unit, IP54 weatherproof | 20 | {"rating": "20kV 3P3W 630A 16kA/3s", "modules": "M1/M2 V-breaker loop-in/out (mo |  |
| RMU-1.2C-RB | busbar |  | 20 | {"rating": "20kV 630A 25kA/3s"} | PLN-MV-1A-D1 |
| RTU | panel | Local control panel + marshalling box, remote control box, battery charger unit (single point of switching control, status of all equipment) |  | {} |  |
| PONTOON-RMU-A | rmu | Existing Pontoon Bridge RMU (from MV-1A, outside scope) | 20 | {} | PLN-MV-1A-D1 |
| PONTOON-RMU-B | rmu | Existing Pontoon Bridge RMU (from MV-1B, outside scope) | 20 | {} | PLN-MV-1B-D1 |

## Switching devices
| Tag | Kind | In | Normal | Ratings |
|---|---|---|---|---|
| MV-1A-INC-D1 | circuit_breaker | MV-1A | closed | {"rated_current_a": 630, "type": "motorised VCB, BTC/MTC"} |
| MV-1A-INC-FU | circuit_breaker | MV-1A | open | {"rated_current_a": 630, "type": "motorised VCB, BTC/MTC"} |
| MV-1A-F1 | circuit_breaker | MV-1A | closed | {"rated_current_a": 630, "type": "motorised VCB, mechanical interlock  |
| MV-1A-F2 | circuit_breaker | MV-1A | closed | {"rated_current_a": 630, "type": "motorised VCB, mechanical interlock  |
| MV-1A-F3 | circuit_breaker | MV-1A | closed | {"rated_current_a": 630, "type": "motorised VCB, mechanical interlock  |
| MV-1A-TIE | circuit_breaker | MV-1A | open | {"rated_current_a": 630} |
| MV-1B-INC-D1 | circuit_breaker | MV-1B | closed | {"rated_current_a": 630, "type": "motorised VCB, BTC/MTC"} |
| MV-1B-INC-FU | circuit_breaker | MV-1B | open | {"rated_current_a": 630, "type": "motorised VCB, BTC/MTC"} |
| MV-1B-F1 | circuit_breaker | MV-1B | closed | {"rated_current_a": 630, "type": "motorised VCB, mechanical interlock  |
| MV-1B-F2 | circuit_breaker | MV-1B | closed | {"rated_current_a": 630, "type": "motorised VCB, mechanical interlock  |
| MV-1B-F3 | circuit_breaker | MV-1B | closed | {"rated_current_a": 630, "type": "motorised VCB, mechanical interlock  |
| MV-1B-TIE | circuit_breaker | MV-1B | open | {"rated_current_a": 630} |
| RMU-1.1C-LI | circuit_breaker | RMU-1.1C | closed | {"rated_current_a": 630} |
| RMU-1.1C-LO | circuit_breaker | RMU-1.1C | closed | {"rated_current_a": 630} |
| RMU-1.1C-VFI | vfi | RMU-1.1C | closed | {"rated_current_a": 630, "fault_ka": 16} |
| RMU-1.1A-LI | circuit_breaker | RMU-1.1A | closed | {"rated_current_a": 630} |
| RMU-1.1A-LO | circuit_breaker | RMU-1.1A | closed | {"rated_current_a": 630} |
| RMU-1.1A-VFI | vfi | RMU-1.1A | closed | {"rated_current_a": 630, "fault_ka": 16} |
| RMU-1.1MA-LI | circuit_breaker | RMU-1.1MA | closed | {"rated_current_a": 630} |
| RMU-1.1MA-LO | circuit_breaker | RMU-1.1MA | closed | {"rated_current_a": 630} |
| RMU-1.1MA-VFI | vfi | RMU-1.1MA | closed | {"rated_current_a": 630, "fault_ka": 16} |
| RMU-1.1B-LI | circuit_breaker | RMU-1.1B | closed | {"rated_current_a": 630} |
| RMU-1.1B-LO | circuit_breaker | RMU-1.1B | closed | {"rated_current_a": 630} |
| RMU-1.1B-VFI | vfi | RMU-1.1B | closed | {"rated_current_a": 630, "fault_ka": 16} |
| RMU-HS-LI | circuit_breaker | RMU-HS | closed | {"rated_current_a": 630} |
| RMU-HS-LO | circuit_breaker | RMU-HS | closed | {"rated_current_a": 630} |
| RMU-HS-VFI | vfi | RMU-HS | closed | {"rated_current_a": 630, "fault_ka": 16} |
| RMU-1.2C-LI | circuit_breaker | RMU-1.2C | closed | {"rated_current_a": 630} |
| RMU-1.2C-LO | circuit_breaker | RMU-1.2C | closed | {"rated_current_a": 630} |
| RMU-1.2C-VFI | vfi | RMU-1.2C | closed | {"rated_current_a": 630, "fault_ka": 16} |
| NOP-1 | load_break_switch |  | open | {} |

## Transformers
| Tag | kVA | HV kV | LV kV | Vector | %Z | Fed by (normal) | Can be fed by |
|---|---|---|---|---|---|---|---|
| XFMR-1.1C | 750 | 20 | 0.4 | Dyn11 | 6 | PLN-MV-1B-D1 | PLN-MV-1A-D1, PLN-MV-1A-FU, PLN-MV-1B-D1, PLN-MV-1B-FU |
| XFMR-1.1A | 750 | 20 | 0.4 | Dyn11 | 6 | PLN-MV-1B-D1 | PLN-MV-1A-D1, PLN-MV-1A-FU, PLN-MV-1B-D1, PLN-MV-1B-FU |
| XFMR-1.1MA | 750 | 20 | 0.4 | Dyn11 | 6 | PLN-MV-1B-D1 | PLN-MV-1A-D1, PLN-MV-1A-FU, PLN-MV-1B-D1, PLN-MV-1B-FU |
| XFMR-1.1B | 750 | 20 | 0.4 | Dyn11 | 6 | PLN-MV-1A-D1 | PLN-MV-1A-D1, PLN-MV-1A-FU, PLN-MV-1B-D1, PLN-MV-1B-FU |
| XFMR-HS | 750 | 20 | 0.4 | Dyn11 | 6 | PLN-MV-1A-D1 | PLN-MV-1A-D1, PLN-MV-1A-FU, PLN-MV-1B-D1, PLN-MV-1B-FU |
| XFMR-1.2C | 750 | 20 | 0.4 | Dyn11 | 6 | PLN-MV-1A-D1 | PLN-MV-1A-D1, PLN-MV-1A-FU, PLN-MV-1B-D1, PLN-MV-1B-FU |

## Protection
| Relay | ANSI functions | Inputs (CT/VT) | Trips |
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
| LOOP-SCHEME | loop fault isolation & reconfiguration |  | RMU-1.1C-LI, RMU-1.1C-LO, RMU-1.1A-LI, RMU-1.1A-LO, RMU-1.1MA-LI, RMU-1.1MA-LO, RMU-1.1B-LI, RMU-1.1B-LO, RMU-HS-LI, RMU-HS-LO, RMU-1.2C-LI, RMU-1.2C-LO |

## Interlocks
| Between | Type | Rule |
|---|---|---|
| MV-1A-INC-D1 / MV-1A-INC-FU | mechanical+electrical | no parallel of two utility incomers |
| MV-1B-INC-D1 / MV-1B-INC-FU | mechanical+electrical | no parallel of two utility incomers |
| MV-1A-TIE / MV-1B-TIE | mechanical+electrical | no parallel: tie closes only when one board has lost its incomer |
| MV-1A-F1 / earth switch | mechanical | feeder VCB / earth switch interlock (all feeders) |

## Normally-open points
- MV-1A-INC-FU
- MV-1A-TIE
- MV-1B-INC-FU
- MV-1B-TIE
- NOP-1

## Single-source items (no alternative feed by switching)
- none

## Unreadable / not extracted
- p1: RMU loop order and which MV-1A/MV-1B feeder lands on which loop-in are inferred from cyan cable routing; normally-open point location not printed
- p1: Whether MV-1A-F3 and MV-1B-F3 both feed the same Pontoon Bridge RMU or two different units
- p1: Bus-tie normal state inferred from interlock notes (not labelled NO/NC)
- p1: RMU-1.1MA, RMU-HS and RMU-1.1A module 2 are inside revision clouds (R1) — confirm final arrangement
