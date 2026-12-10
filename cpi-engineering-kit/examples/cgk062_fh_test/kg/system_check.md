# System check — CGK062 Fire Hydrant System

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
