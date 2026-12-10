# DEXPI export report

**Status: VALID, WITH MAPPING WARNINGS**

`graph.dexpi.xml` is the DEXPI 2.0.1 native XML export of this build.

| Check | Result |
|---|---|
| Official XSD | passed |
| DEXPI metamodel (classes, properties, multiplicity, types, references) | passed |
| DEXPI objects written | 174 |
| Source graph QA errors | 0 |
| `graph.json` SHA-256 | `e6f0b3a09048b533f932adcc628e7519204f613de375fcb59c119b95447b2a90` |
| `graph.dexpi.xml` SHA-256 | `108c4a27b550a499003984daab04cb5ff73fd87db93dda367cdd2b2d3412daf0` |

This is a semantic export: plant objects, connectivity and instrumentation, with no drawing graphics, so CAD tools will not redraw it as a P&ID. It is machine-extracted, is not a certified DEXPI export, and needs engineering review before use in design, operations or safety work. Confidence scores and drawing provenance stay in `graph.json`.

## Coverage

| Outcome | Nodes | Edges |
|---|---|---|
| Mapped directly | 24 | 0 |
| Represented in a different structure | 30 | 57 |
| Omitted, derivable from the export | 0 | 10 |
| Not represented | 1 | 1 |
| **Total** | **55** | **68** |

## Objects added to satisfy the DEXPI model

These were not read from the drawings.

| Object | Count |
|---|---|
| InstrumentNozzle | 3 |
| PipeTee | 5 |
| PipingNetworkSystem (unconnected items) | 1 |
| ProcessNozzle | 9 |

## Mapping warnings

### `equipment_actuation_by_tag` (3)

DEXPI has no direct link from a signal to this equipment. The target is identified by tag only.

`FHPR-1-01`, `FHJPR-1-01`, `FHPR-1-02`

### `flow_direction_inferred` (14)

Flow direction was inferred, not drawn. DEXPI records it as a normal direction.

`L_TEST [1/3] -> FM (untagged)`, `FM (untagged) -> L_TEST [2/3]`, `L_TEST [2/3] -> gate valve`, `gate valve -> L_TEST [3/3]`, `Ø250 HYD U/G DICL [1/3] -> butterfly valve`, `butterfly valve -> Ø250 HYD U/G DICL [2/3]`, `Ø250 HYD U/G DICL [2/3] -> butterfly valve`, `butterfly valve -> Ø250 HYD U/G DICL [3/3]`, `TK-FH-P1 -> Ø300 suction header`, `Ø300 suction header -> Pump suction header Ø300`, `L_P1D [1/4] -> L_TEST [1/3]`, `L_TEST [3/3] -> TK-FH-P1`, `L_P1D [1/4] -> Ø250 HYD U/G DICL [1/3]`, `Ø250 HYD U/G DICL [3/3] -> Ø250 HYD U/G ring main to ~25 hydrant pillars (H), Siamese connection (S) and future 8-POD provisions`

### `item_not_connected` (1)

The item has no pipe connection and was placed in the 'unconnected_items' system.

`FUEL TANK DETAIL REFER TO CGK061-SD-M-1030`

### `junction_synthesized` (5)

A tee or coupling was added where lines join. Its position along the pipe is not known.

`Ø300 suction header -> L_P1 [1/2]`, `Ø300 suction header -> L_J [1/2]`, `Ø300 suction header -> L_P2 [1/2]`, `L_P1D [1/4] -> L_TEST [1/3]`, `L_P1D [1/4] -> Ø250 HYD U/G DICL [1/3]`

### `nozzle_synthesized` (4)

Nozzles were added because DEXPI connects pipes and instruments to nozzles. They were not read from the drawing.

`TK-FH-P1`, `FHPR-1-01`, `FHJPR-1-01`, `FHPR-1-02`

### `sheet_not_represented` (1)

Sheet identity and title-block data are not in the semantic export. See graph.json.

`CGK062-SD-M-1008`

### `status_not_represented` (1)

Status is not exported, so this item looks like normal plant equipment.

`TK-FH-P2 (future)`
