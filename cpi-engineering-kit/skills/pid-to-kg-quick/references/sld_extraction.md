# SLD extraction procedure: one sheet → `extract_sld/page_NN.json`

## Reading order
1. Overview: title block (drawing no., rev, status), legend, general notes (they often state interlocks, open-loop schemes, which sources may not parallel).
2. Trace **from each source downward**: utility/PLN incomer, generator, UPS → incomer breaker → busbar → bus coupler → feeders → cable → RMU loop-in/loop-out → transformer feeder (VFI/fuse) → transformer → LV board.
3. For each bay read: switching device + normal state, CT/VT (ratio, class, VA, cores), relay (model, ANSI functions), meters (PQM/DPM/EPMS), cable spec on the link.
4. Zoom (`crop`) on every bay; ratings are small text.

## Node kinds (use exactly)
sources: utility_source, generator, ups, battery, solar_pv · buses: busbar, junction · switching: circuit_breaker, vfi, load_break_switch, disconnector, earthing_switch, fuse, fuse_switch, contactor, ats, isolator · transformers: transformer, transformer_3w, autotransformer · measurement: ct, vt, meter, pqm, dpm · protection: relay, surge_arrester · assemblies: switchboard, rmu, panel · loads: load, motor, capacitor, reactor, distribution_board, cable_termination, other

## Fields
```json
{"schema":"sld-1.0","page":3,
 "sheet":{"drawing_number":"…","title":"…","revision":"R1","issue_status":"…","legend_notes":["…"]},
 "nodes":[{"id":"INC-1","tag":"(as printed, optional)","kind":"circuit_breaker","name":"Incomer 1 VCB","part_of":"MVSB-1",
           "voltage_kv":20,"normal_state":"closed","status":"existing|future|aux","attributes":{"rated_current_a":630}}],
 "connections":[{"from":"PLN-A1","to":"INC-1","cable":"2x3C 300sqmm CU/XLPE"}],
 "protection":[{"relay":"REL-INC-1","inputs":["CT-INC-1","VT-INC-1"],"trips":["INC-1"],"functions":["50/51","50N/51N","87L"]}],
 "interlocks":[{"between":["INC-1","INC-2"],"type":"mechanical+electrical","rule":"no parallel of two utility incomers"}],
 "off_page":[{"name":"TO EXISTING PONTOON BRIDGE RMU","other_drawing":null}],
 "unreadable":["text strings"], "tiles_reviewed":["r1c1"]}
```

## Modelling rules
- **Power path only in `connections`**; CT/VT/relay/meter connect through `protection`, not as series elements.
- A switchboard/RMU is an assembly node; its busbar and devices are separate nodes with `part_of`.
- **`normal_state` on every switching device.** Use the drawing (NO/NC labels, open-loop note, interlock note). If inferred, say so in `notes`.
- Future sources/feeders: `status: "future"` (excluded from normal-state energisation). Control supplies (24 VDC, UPS for relays): `status: "aux"`.
- Transformers: `rated_kva`, `primary_kv`, `secondary_kv`, `vector_group`, `impedance_pct`, `cooling`.
- Ring/loop: model each RMU's loop-in and loop-out as devices on an RMU busbar; put the normally-open point where the drawing or scheme says. Topology you infer from cable routing → note it in `unreadable`.
- Never invent ratings or tags; ANSI codes as printed (50/51, 50N/51N, 87T, 87L, 74, 86).

## Self-check
every non-aux power node connected · every breaker/VFI has a tripping relay or a note · every switching device has normal_state · interlocks recorded from the notes · off-page links listed.
