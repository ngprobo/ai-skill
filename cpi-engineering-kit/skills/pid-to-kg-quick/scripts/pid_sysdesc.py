"""P&ID system description + system check. Part of pid-to-kg-quick.
Usage: exec(open(f"{SKILL_DIR}/scripts/pid_sysdesc.py").read()); PID_write_sysdesc(W, "CGK062 Fire Hydrant", {"date":..,"author":..}, field=None)
Reads <work>/kg/graph.json (from build()). Optional field= list of dicts {"item","check","result":"match|mismatch|not_checked","note"}.
Writes kg/system_check.md, kg/system_description.md + .docx
"""
import json
from pathlib import Path

PUMPS = {"pump", "centrifugal_pump", "positive_displacement_pump", "metering_pump", "slurry_pump", "sump_pump"}
VESSELS = {"tank", "vessel", "pressure_vessel", "sump", "pond", "silo", "bin", "hopper", "agitated_tank"}
CHECK_V = {"check_valve"}; RELIEF = {"relief_valve", "rupture_disc"}
ISOL = {"gate_valve", "butterfly_valve", "ball_valve", "plug_valve", "globe_valve", "knife_gate_valve", "manual_valve", "diaphragm_valve", "motor_operated_valve", "on_off_valve"}

def _g(work):
    g = json.loads((Path(work) / "kg" / "graph.json").read_text())
    N = {n["id"]: n for n in g["nodes"]}
    out = {}; inn = {}
    for e in g["edges"]:
        if e["type"] in ("FLOWS_TO", "FEEDS"):
            out.setdefault(e["source"], []).append(e["target"]); inn.setdefault(e["target"], []).append(e["source"])
    return g, N, out, inn

def _walk(start, nxt, N, stop_types=("Equipment",), limit=60):
    seen, path, frontier = {start}, [], [start]
    while frontier and len(path) < limit:
        u = frontier.pop(0)
        for v in nxt.get(u, []):
            if v in seen: continue
            seen.add(v); path.append(v)
            if N.get(v, {}).get("type") not in stop_types: frontier.append(v)
    return path

def n_status(n): return n.get('status') or (n.get('attributes') or {}).get('status')

def _kind(N, i): return N.get(i, {}).get("kind") or N.get(i, {}).get("type")

def pid_system_check(work, field=None):
    g, N, out, inn = _g(work)
    eq = [n for n in N.values() if n["type"] == "Equipment"]
    R = []
    def add(cat, item, check, res, note=""): R.append({"category": cat, "item": item, "check": check, "result": res, "note": note})
    for n in eq:
        k = n.get("kind"); st = n.get("status") or (n.get("attributes") or {}).get("status")
        if st == "future": add("Equipment", n["id"], "in scope", "info", "future — excluded"); continue
        conn = bool(out.get(n["id"]) or inn.get(n["id"]))
        add("Equipment", n["id"], "connected to process", "pass" if conn else "fail", n.get("name", ""))
        if k in PUMPS:
            up = _walk(n["id"], inn, N); dn = _walk(n["id"], out, N)
            has_si = any(_kind(N, x) in ISOL for x in up); has_cv = any(_kind(N, x) in CHECK_V for x in dn); has_di = any(_kind(N, x) in ISOL for x in dn)
            has_rv = any(_kind(N, x) in RELIEF for x in dn)
            add("Equipment", n["id"], "suction isolation valve", "pass" if has_si else "fail")
            add("Equipment", n["id"], "discharge check valve (non-return)", "pass" if has_cv else "fail")
            add("Equipment", n["id"], "discharge isolation valve", "pass" if has_di else "fail")
            add("Safety", n["id"], "discharge pressure relief / PRV", "pass" if has_rv else "warn", "required for fire pumps (NFPA 20 / SNI) unless pump shut-off pressure is within system rating")
            ins = [m for m in N.values() if m["type"] == "Instrument" and any(e["type"] == "MEASURES" and e["source"] == m["id"] and e["target"] == n["id"] for e in g["edges"])]
            add("Instruments", n["id"], "pressure switch / start signal", "pass" if ins else "warn", ", ".join(i.get("label", i["id"]) for i in ins))
        if k in VESSELS:
            lvl = [m for m in N.values() if m["type"] == "Instrument" and (m.get("attributes", {}).get("variable") == "level" or str(m.get("label", "")).upper().startswith(("L", "LS", "LT", "LG")))]
            add("Instruments", n["id"], "level indication / alarm", "pass" if lvl else "warn", "low-level alarm to protect pumps (fire water storage)")
            add("Equipment", n["id"], "make-up / fill line", "pass" if inn.get(n["id"]) else "fail")
    for n in N.values():
        if n["type"] == "Component" and not (out.get(n["id"]) or inn.get(n["id"])):
            add("Lines & valves", n["id"], "valve on a line", "fail", _kind(N, n["id"]))
        if n["type"] == "Component" and _kind(N, n["id"]) in ISOL | CHECK_V and not (n.get("attributes") or {}).get("size"):
            add("Lines & valves", n["id"], "size recorded", "info", "size not captured")
        if n["type"] == "Instrument" and not any(e["type"] == "MEASURES" and e["source"] == n["id"] for e in g["edges"]):
            add("Instruments", n["id"], "measures a located point", "fail")
    segs = [n for n in N.values() if n["type"] == "PipeSegment"]
    inferred = sum(1 for e in g["edges"] if e["type"] == "FLOWS_TO" and (e.get("attributes") or {}).get("flow_direction") == "inferred")
    add("Lines & valves", f"{len(segs)} pipe segments", "flow direction shown on drawing", "pass" if inferred == 0 else "warn", f"{inferred} edges inferred")
    loops = [n for n in N.values() if n["type"] == "ControlLoop"]; sigs = [e for e in g["edges"] if e["type"] == "SIGNAL_TO"]
    add("Safety interlocks", "control/start logic", "loops or start signals modelled", "pass" if loops or sigs else "warn", f"{len(loops)} loops, {len(sigs)} signals")
    for i in g.get("issues", []):
        add("QA (build)", i.get("node") or i.get("sheet") or "", i["code"], {"error": "fail", "warning": "warn"}.get(i["severity"], "info"), i["message"])
    for f in (field or []):
        add("Field verification", f["item"], f["check"], {"match": "pass", "mismatch": "fail"}.get(f["result"], "not checked"), f.get("note", ""))
    if not field:
        add("Field verification", "all", "site walk-down vs drawing (as-built)", "not checked", "requires site walk-down; record with field=[...]")
    return g, R

def _md(rows, hdr):
    return "| " + " | ".join(hdr) + " |\n|" + "---|" * len(hdr) + "\n" + "\n".join("| " + " | ".join(str(c) if c not in (None, "") else "" for c in r) + " |" for r in rows) + "\n"

def pid_system_description(work, name, meta=None, field=None):
    meta = meta or {}; g, R = pid_system_check(work, field); _, N, out, inn = _g(work)
    sheet = next((n for n in N.values() if n["type"] == "Sheet"), {})
    A = lambda n, a: (n.get("attributes") or {}).get(a)
    eq = [n for n in N.values() if n["type"] == "Equipment"]; bnd = [n for n in N.values() if n["type"] == "Boundary"]
    ins = [n for n in N.values() if n["type"] == "Instrument"]; comps = [n for n in N.values() if n["type"] == "Component"]
    pumps = [n for n in eq if n.get("kind") in PUMPS]; tanks = [n for n in eq if n.get("kind") in VESSELS]
    feeds = [(e["source"], e["target"]) for e in g["edges"] if e["type"] == "FEEDS"]
    lab = lambda i: N.get(i, {}).get("label") or N.get(i, {}).get("name") or i
    def role(p):
        t = (p.get("name") or "").lower()
        return "duty" if "duty" in t else "standby" if "standby" in t else "jockey" if "jockey" in t else "—"
    cnt = {}
    for r in R: cnt[r["result"]] = cnt.get(r["result"], 0) + 1
    d = []; P = d.append
    P(f"# System Description — {name}\n")
    P(f"| | |\n|---|---|\n| Source drawing | {A(sheet,'drawing_number') or sheet.get('label','')} |\n| Title | {A(sheet,'title') or ''} |\n| Prepared | {meta.get('date','')} by {meta.get('author','')} (draft, generated from the P&ID knowledge graph) |\n| Status | **DRAFT — for FRE / FE / designer review. Not for operation, isolation, LOTO or MOP.** |\n")
    P("## 1. Purpose and scope\n" + f"Describes the process configuration, normal operation, control, protection and contingency behaviour of the {name} as drawn on the P&ID / schematic above. Items outside the sheet are listed as interfaces (Section 11).\n")
    P("## 2. Work flow used to produce this description\n1. Probe and render the drawing (vector / scan route).\n2. Agent reads every tile and writes one extraction file per sheet (equipment, valves, instruments, lines, signals, off-page links).\n3. Build the knowledge graph; QA loop until 0 errors.\n4. **System check** (Section 10): engineering-standard checks from the graph + field verification against site.\n5. Generate this description; contingency cases are computed by removing equipment in the graph and re-tracing flow.\n6. Review and sign-off by FRE / FE / designer (Section 13).\n")
    P("## 3. System overview\n" + f"- **Sources / sinks:** " + "; ".join(f"{b.get('name') or b['label']}" for b in bnd) + "\n" +
      f"- **Storage:** " + "; ".join(f"{t['id']} — {t.get('name','')}" for t in tanks) + "\n" +
      f"- **Pumps:** " + "; ".join(f"{p['id']} ({role(p)}) — {p.get('name','')}" for p in pumps) + "\n" +
      f"- **Counts:** {len(eq)} equipment, {len(comps)} valves/fittings, {len(ins)} instruments, {len([n for n in N.values() if n['type']=='PipeSegment'])} pipe segments.\n")
    P("## 4. Equipment\n" + _md([[n["id"], n.get("kind"), n.get("name"), json.dumps(n.get("attributes") or {})[:90]] for n in eq], ["Tag", "Kind", "Description", "Attributes"]))
    P("## 5. Process flow (equipment to equipment)\n" + "\n".join(f"- {lab(a)} → {lab(b)}" for a, b in feeds) + "\n")
    P("## 6. Valves and isolation\n" + _md([[c["id"], c.get("kind"), (c.get("attributes") or {}).get("size", ""), (c.get("attributes") or {}).get("normal_position", ""), ", ".join(lab(x) for x in inn.get(c['id'], [])[:1]) + " → " + ", ".join(lab(x) for x in out.get(c['id'], [])[:1])] for c in comps], ["Item", "Type", "Size", "Normal position", "Between"]))
    P("## 7. Instrumentation and control\n" + _md([[i.get("label", i["id"]), A(i, "location") or i.get("location", ""), ", ".join(lab(e["target"]) for e in g["edges"] if e["type"] == "MEASURES" and e["source"] == i["id"]), ", ".join(lab(e["target"]) for e in g["edges"] if e["type"] == "SIGNAL_TO" and e["source"] == i["id"])] for i in ins], ["Instrument", "Location", "Measures", "Signals to"]))
    P("## 8. Sequence of operation (normal)\n")
    jockey = [p for p in pumps if role(p) == "jockey"]; duty = [p for p in pumps if role(p) == "duty"]; stby = [p for p in pumps if role(p) == "standby"]
    if pumps:
        P("1. System is kept full and pressurised from storage " + ", ".join(t["id"] for t in tanks if n_status(t) != 'future') + " via the suction header.\n" +
          (f"2. **{jockey[0]['id']}** (jockey) starts/stops on its pressure switch to make up small leakage and hold system pressure.\n" if jockey else "") +
          (f"3. On a larger pressure drop (hydrant or system demand), **{duty[0]['id']}** (duty) starts on its pressure switch and supplies the discharge header / ring main.\n" if duty else "") +
          (f"4. If the duty pump fails to start or pressure keeps falling, **{stby[0]['id']}** (standby) starts on its own pressure switch.\n" if stby else "") +
          "5. Fire pumps, once started automatically, are stopped manually at the controller (confirm against pump controller settings / NFPA 20).\n6. Test line with flow meter returns to the tank for periodic pump performance tests (normally closed gate valve).\n")
    P("> Start pressures and timings are not shown on the P&ID; take them from the pump controller schedule.\n")
    P("## 9. Contingency (computed from the graph)\n")
    rows = []
    sinks = [b["id"] for b in bnd if (b.get("attributes") or {}).get("direction") != "source" and ( (b.get("attributes") or {}).get("direction") == "sink" or "ring" in (b.get("name") or "").lower() or "header" in (b.get("name") or "").lower())]
    def reach(start_nodes, removed):
        seen = set(start_nodes); fr = list(start_nodes)
        while fr:
            u = fr.pop()
            for v in out.get(u, []):
                if v in removed or v in seen: continue
                seen.add(v); fr.append(v)
        return seen
    srcs = [t["id"] for t in tanks if (n_status(t)) != "future"]
    base = reach(srcs, set())
    for p in pumps:
        lost = [s for s in sinks if s in base and s not in reach(srcs, {p["id"]})]
        others = [q["id"] for q in pumps if q["id"] != p["id"]]
        rows.append([f"{p['id']} out of service", ", ".join(lab(x) for x in lost) or "none (parallel pump available)", ", ".join(others)])
    for t in tanks:
        if t["id"] in srcs: rows.append([f"{t['id']} unavailable / low level", "all pump suction", "no alternative storage in service on this sheet" if len(srcs) == 1 else "other tank"])
    P(_md(rows, ["Event", "Outlets that lose supply", "Remaining / alternative"]) + "\nIndicative only — confirm against the approved fire-water strategy and impairment procedure.\n")
    P("## 10. System check (engineering standard + field)\n" + f"Result summary: {cnt}. Checks: equipment connected and isolable, pump suction/discharge isolation, non-return and relief, instruments located, flow direction, control/interlock signals, build QA, and field walk-down.\n\n" +
      _md([[r["category"], r["item"], r["check"], r["result"].upper(), r["note"]] for r in R], ["Category", "Item", "Check", "Result", "Note"]))
    P("## 11. Interfaces\n" + "\n".join(f"- {n.get('label') or n['id']}" for n in N.values() if n["type"] == "OffPageConnector") + "\n")
    P("## 12. Assumptions and open items\n" + "\n".join(f"- {i['message']}" for i in g.get("issues", [])) + "\n" + "\n".join(f"- {u}" for n in N.values() if n["type"] == "Sheet" for u in (n.get("attributes") or {}).get("unreadable", [])) + "\n- Field verification: " + ("recorded" if field else "NOT DONE — schedule site walk-down") + "\n")
    P("## 13. Review\n| Role | Name | Date | Comment |\n|---|---|---|---|\n| CPI PM | | | |\n| FRE / Fire | | | |\n| FE / DCEO | | | |\n| Designer | | | |\n")
    return "\n".join(d), R

def _to_docx(md, path):
    from docx import Document
    from docx.shared import Pt
    doc = Document(); st = doc.styles["Normal"]; st.font.name = "Arial"; st.font.size = Pt(10); tbl = None
    for line in md.splitlines():
        if line.startswith("|"):
            cells = [c.strip().replace("**", "") for c in line.strip("|").split("|")]
            if set("".join(cells)) <= set("-: "): continue
            if tbl is None: tbl = doc.add_table(rows=0, cols=len(cells)); tbl.style = "Table Grid"
            r = tbl.add_row().cells
            for i, c in enumerate(cells[:len(r)]): r[i].text = c.replace("`", "")
            continue
        tbl = None
        s = line.replace("**", "").replace("`", "")
        if line.startswith("# "): doc.add_heading(s[2:], 0)
        elif line.startswith("## "): doc.add_heading(s[3:], 1)
        elif line.startswith("- "): doc.add_paragraph(s[2:], style="List Bullet")
        elif line[:2].rstrip(".").isdigit() and ". " in line[:4]: doc.add_paragraph(s.split(". ", 1)[1], style="List Number")
        elif line.startswith("> "): doc.add_paragraph(s[2:]).italic = True
        elif s.strip(): doc.add_paragraph(s)
    doc.save(path)

def PID_write_sysdesc(work, name, meta=None, field=None, docx=True):
    work = Path(work); md, R = pid_system_description(work, name, meta, field)
    (work / "kg" / "system_description.md").write_text(md)
    (work / "kg" / "system_check.md").write_text("# System check — " + name + "\n\n" + _md([[r["category"], r["item"], r["check"], r["result"].upper(), r["note"]] for r in R], ["Category", "Item", "Check", "Result", "Note"]))
    if docx: _to_docx(md, work / "kg" / "system_description.docx")
    cnt = {}
    for r in R: cnt[r["result"]] = cnt.get(r["result"], 0) + 1
    return {"check": cnt, "fails": [r for r in R if r["result"] == "fail"], "path": str(work / "kg" / "system_description.md")}
