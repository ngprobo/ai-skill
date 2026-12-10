"""SLD (single-line diagram) -> electrical knowledge graph. Part of pid-to-kg-quick.
Vocabulary after IEC 60617 (symbol set as in synergycodes/ng-diagram-single-line-diagram).
Usage (Quick):  exec(open(f"{SKILL_DIR}/scripts/sld_kg.py").read());  res = sld_build(work, "cgk065_mv", "CGK065 MV")
Reads <work>/extract_sld/page_NN.json; writes <work>/kg_sld/: graph.json, graph.duckdb, summary.md, qa_report.md, diagram.mmd
"""
import json
from pathlib import Path

SLD_KINDS = {
  "sources": ["utility_source", "generator", "ups", "battery", "solar_pv"],
  "buses": ["busbar", "junction"],
  "switching": ["circuit_breaker", "vfi", "load_break_switch", "disconnector", "earthing_switch", "fuse", "fuse_switch", "contactor", "ats", "isolator"],
  "transformers": ["transformer", "transformer_3w", "autotransformer"],
  "measurement": ["ct", "vt", "meter", "pqm", "dpm"],
  "protection": ["relay", "surge_arrester"],
  "assemblies": ["switchboard", "rmu", "panel"],
  "loads": ["load", "motor", "capacitor", "reactor", "distribution_board", "cable_termination", "other"],
}
ALL_KINDS = {k for v in SLD_KINDS.values() for k in v}
SWITCHING = set(SLD_KINDS["switching"])
POWER_KINDS = ALL_KINDS - set(SLD_KINDS["measurement"]) - {"relay", "switchboard", "rmu", "panel"}
REQUIRED_ATTR = {"transformer": ["rated_kva", "primary_kv", "secondary_kv", "vector_group"],
                 "circuit_breaker": ["rated_current_a"], "vfi": ["rated_current_a"], "ct": ["ratio"], "vt": ["ratio"]}

def _load(work):
    pages = []
    for p in sorted(Path(work, "extract_sld").glob("page_*.json")):
        pages.append(json.loads(p.read_text()))
    if not pages: raise ValueError("no extract_sld/page_*.json")
    return pages

def sld_merge(pages):
    nodes, edges, prot, inter, offp, unread, sheets, errors = {}, [], [], [], [], [], [], []
    for pg in pages:
        n = pg.get("page"); sheets.append(dict(pg.get("sheet", {}), page=n, tiles_reviewed=pg.get("tiles_reviewed", [])))
        for x in pg.get("nodes", []):
            k = x.get("tag") or x["id"]
            if x.get("kind") not in ALL_KINDS: errors.append(f"p{n}: {x['id']} kind '{x.get('kind')}' not in SLD vocabulary")
            if k in nodes:
                for f, v in x.items():
                    if v and not nodes[k].get(f): nodes[k][f] = v
                nodes[k].setdefault("sheets", []).append(n)
            else: nodes[k] = dict(x, key=k, sheets=[n])
        idmap = {x["id"]: (x.get("tag") or x["id"]) for x in pg.get("nodes", [])}
        R = lambda i: idmap.get(i, i)
        for e in pg.get("connections", []):
            edges.append({"a": R(e["from"]), "b": R(e["to"]), "cable": e.get("cable"), "notes": e.get("notes"), "page": n})
        for p_ in pg.get("protection", []):
            prot.append({"relay": R(p_["relay"]), "inputs": [R(i) for i in p_.get("inputs", [])], "trips": [R(t) for t in p_.get("trips", [])],
                         "functions": p_.get("functions", []), "page": n})
        for i in pg.get("interlocks", []):
            inter.append({"between": [R(b) for b in i["between"]], "type": i.get("type"), "rule": i.get("rule"), "page": n})
        offp += [dict(o, page=n) for o in pg.get("off_page", [])]
        unread += [f"p{n}: {u}" for u in pg.get("unreadable", [])]
    for e in edges:
        for end in ("a", "b"):
            if e[end] not in nodes: errors.append(f"p{e['page']}: connection end '{e[end]}' is not a node")
    return {"nodes": nodes, "edges": edges, "protection": prot, "interlocks": inter, "off_page": offp, "unreadable": unread, "sheets": sheets, "errors": errors}

def _adj(g, closed_only):
    adj = {k: set() for k in g["nodes"]}
    for e in g["edges"]:
        if e["a"] in adj and e["b"] in adj: adj[e["a"]].add(e["b"]); adj[e["b"]].add(e["a"])
    def passable(k):
        n = g["nodes"][k]
        return not (closed_only and n.get("kind") in SWITCHING and str(n.get("normal_state", "closed")).lower() in ("open", "no"))
    return adj, passable

def _reach(g, src, closed_only=True):
    adj, ok = _adj(g, closed_only); seen, stack = {src}, [src]
    while stack:
        u = stack.pop()
        if u != src and not ok(u): continue
        for v in adj[u]:
            if v not in seen: seen.add(v); stack.append(v)
    return seen

def sld_analyse(g):
    srcs = [k for k, n in g["nodes"].items() if n.get("kind") in SLD_KINDS["sources"] and n.get("status") not in ("future", "aux")]
    norm = {s: _reach(g, s, True) for s in srcs}
    alt = {s: _reach(g, s, False) for s in [k for k, n in g["nodes"].items() if n.get("kind") in SLD_KINDS["sources"]]}
    for k, n in g["nodes"].items():
        n["fed_by_normal"] = sorted(s for s in srcs if k in norm[s])
        n["fed_by_any_switching"] = sorted(s for s in alt if k in alt[s])
    return srcs

def sld_qa(g):
    out = [("error", "schema", m) for m in g["errors"]]
    deg = {k: 0 for k in g["nodes"]}
    for e in g["edges"]:
        for end in ("a", "b"):
            if e[end] in deg: deg[e[end]] += 1
    monitored = {i for p in g["protection"] for i in p["inputs"]}; tripped = {t for p in g["protection"] for t in p["trips"]}
    for k, n in g["nodes"].items():
        kd = n.get("kind")
        if kd in POWER_KINDS and deg[k] == 0 and n.get("status") not in ("future", "aux"): out.append(("warning", "not_connected", f"{k} ({kd}) has no power connection"))
        if kd in ("circuit_breaker", "vfi") and k not in tripped: out.append(("warning", "breaker_without_protection", f"{k}: no relay trips this device"))
        if kd in ("ct", "vt") and k not in monitored: out.append(("info", "instrument_transformer_unused", f"{k}: not wired to a relay/meter in extraction"))
        if kd in SWITCHING and "normal_state" not in n: out.append(("warning", "normal_state_missing", f"{k}: normal_state (open/closed) not recorded"))
        for a in REQUIRED_ATTR.get(kd, []):
            if not (n.get("attributes") or {}).get(a): out.append(("info", "rating_missing", f"{k}: attribute '{a}' not recorded"))
        if kd in POWER_KINDS and n.get("status") != "future" and kd not in SLD_KINDS["sources"]:
            if not n.get("fed_by_normal"): out.append(("warning", "deenergised_normal", f"{k} is not fed by any in-service source in the normal state"))
    for k, n in g["nodes"].items():
        if n.get("kind") in ("busbar", "rmu", "transformer") and len(n.get("fed_by_normal", [])) > 1:
            out.append(("error", "parallel_sources", f"{k} is fed by {len(n['fed_by_normal'])} in-service sources at once in the normal state ({', '.join(n['fed_by_normal'])}); check normally-open points / interlocks"))
    for o in g["off_page"]:
        out.append(("info", "off_page", f"off-page '{o.get('name')}' -> {o.get('other_drawing') or '?'}"))
    return out

def _md_table(rows, hdr):
    return "| " + " | ".join(hdr) + " |\n|" + "---|" * len(hdr) + "\n" + "\n".join("| " + " | ".join(str(c) if c not in (None, "") else "" for c in r) + " |" for r in rows) + "\n"

def sld_summary(g, srcs, name):
    N = g["nodes"]; by = lambda ks: [n for n in N.values() if n.get("kind") in ks]
    s = f"# {name}: electrical single-line knowledge graph\n\nBuilt from {len(g['sheets'])} sheet(s): " + ", ".join(f"{x.get('drawing_number','?')} p{x['page']}" for x in g["sheets"]) + \
        f". {len(N)} nodes, {len(g['edges'])} connections. Machine-extracted; needs engineering review before switching, MOP or protection decisions.\n\n"
    s += "## Sources\n" + _md_table([[n["key"], n["kind"], n.get("name"), n.get("voltage_kv"), n.get("status", "in service")] for n in by(SLD_KINDS["sources"])], ["Tag", "Kind", "Name", "kV", "Status"])
    s += "\n## Buses / switchboards\n" + _md_table([[n["key"], n["kind"], n.get("name"), n.get("voltage_kv"), json.dumps(n.get("attributes", {}))[:80], ", ".join(n.get("fed_by_normal", []))] for n in by(SLD_KINDS["buses"] + SLD_KINDS["assemblies"])], ["Tag", "Kind", "Name", "kV", "Ratings", "Fed by (normal)"])
    s += "\n## Switching devices\n" + _md_table([[n["key"], n["kind"], n.get("part_of"), n.get("normal_state", "?"), json.dumps(n.get("attributes", {}))[:70]] for n in by(SLD_KINDS["switching"])], ["Tag", "Kind", "In", "Normal", "Ratings"])
    s += "\n## Transformers\n" + _md_table([[n["key"], (n.get("attributes") or {}).get("rated_kva"), (n.get("attributes") or {}).get("primary_kv"), (n.get("attributes") or {}).get("secondary_kv"), (n.get("attributes") or {}).get("vector_group"), (n.get("attributes") or {}).get("impedance_pct"), ", ".join(n.get("fed_by_normal", [])), ", ".join(n.get("fed_by_any_switching", []))] for n in by(SLD_KINDS["transformers"])], ["Tag", "kVA", "HV kV", "LV kV", "Vector", "%Z", "Fed by (normal)", "Can be fed by"])
    s += "\n## Protection\n" + _md_table([[p["relay"], ", ".join(p["functions"]), ", ".join(p["inputs"]), ", ".join(p["trips"])] for p in g["protection"]], ["Relay", "ANSI functions", "Inputs (CT/VT)", "Trips"])
    s += "\n## Interlocks\n" + _md_table([[" / ".join(i["between"]), i.get("type"), i.get("rule")] for i in g["interlocks"]], ["Between", "Type", "Rule"])
    opens = [n["key"] for n in by(SLD_KINDS["switching"]) if str(n.get("normal_state", "")).lower() in ("open", "no")]
    s += "\n## Normally-open points\n" + ("\n".join(f"- {o}" for o in opens) if opens else "- none recorded") + "\n"
    single = [n["key"] for n in by(SLD_KINDS["transformers"] + SLD_KINDS["buses"]) if len(n.get("fed_by_any_switching", [])) <= 1]
    s += "\n## Single-source items (no alternative feed by switching)\n" + ("\n".join(f"- {x}" for x in single) if single else "- none") + "\n"
    if g["unreadable"]: s += "\n## Unreadable / not extracted\n" + "\n".join(f"- {u}" for u in g["unreadable"]) + "\n"
    return s

def sld_mermaid(g):
    shape = {"utility_source": ("((", "))"), "busbar": ("[/", "/]"), "transformer": ("{{", "}}"), "rmu": ("[[", "]]"), "switchboard": ("[[", "]]")}
    lines = ["flowchart TD"]
    for k, n in g["nodes"].items():
        if n.get("kind") in ("ct", "vt", "meter", "pqm", "dpm", "relay"): continue
        a, b = shape.get(n.get("kind"), ("[", "]"))
        lab = f"{k}<br/>{n.get('kind')}" + (" NO" if str(n.get('normal_state', '')).lower() in ("open", "no") else "")
        lines.append(f'  {k.replace("-","_").replace(".","_")}{a}"{lab}"{b}')
    for e in g["edges"]:
        if all(g["nodes"].get(x, {}).get("kind") not in ("ct", "vt", "meter", "pqm", "dpm", "relay") for x in (e["a"], e["b"])):
            lines.append(f'  {e["a"].replace("-","_").replace(".","_")} --- {e["b"].replace("-","_").replace(".","_")}')
    return "\n".join(lines) + "\n"

def sld_duckdb(g, path):
    import duckdb
    if Path(path).exists(): Path(path).unlink()
    con = duckdb.connect(str(path))
    con.execute("CREATE TABLE nodes(id VARCHAR, kind VARCHAR, name VARCHAR, part_of VARCHAR, voltage_kv DOUBLE, normal_state VARCHAR, status VARCHAR, attributes JSON, fed_by_normal VARCHAR[], fed_by_any VARCHAR[])")
    con.executemany("INSERT INTO nodes VALUES (?,?,?,?,?,?,?,?,?,?)", [[k, n.get("kind"), n.get("name"), n.get("part_of"), n.get("voltage_kv"), n.get("normal_state"), n.get("status"), json.dumps(n.get("attributes", {})), n.get("fed_by_normal", []), n.get("fed_by_any_switching", [])] for k, n in g["nodes"].items()])
    con.execute("CREATE TABLE edges(a VARCHAR, b VARCHAR, cable VARCHAR, page INTEGER)")
    con.executemany("INSERT INTO edges VALUES (?,?,?,?)", [[e["a"], e["b"], e["cable"], e["page"]] for e in g["edges"]])
    con.execute("CREATE TABLE protection(relay VARCHAR, functions VARCHAR[], inputs VARCHAR[], trips VARCHAR[])")
    con.executemany("INSERT INTO protection VALUES (?,?,?,?)", [[p["relay"], p["functions"], p["inputs"], p["trips"]] for p in g["protection"]])
    con.execute("CREATE VIEW links AS SELECT a AS u, b AS v FROM edges UNION ALL SELECT b, a FROM edges")
    con.execute("""CREATE MACRO connected(start) AS TABLE WITH RECURSIVE r(id) AS (SELECT start UNION SELECT l.v FROM r JOIN links l ON l.u = r.id
                   JOIN nodes n ON n.id = r.id WHERE r.id = start OR coalesce(lower(n.normal_state),'closed') NOT IN ('open','no')) SELECT n.* FROM r JOIN nodes n USING(id)""")
    con.close()

def sld_build(work, plant_id, name):
    work = Path(work); out = work / "kg_sld"; out.mkdir(parents=True, exist_ok=True)
    g = sld_merge(_load(work)); srcs = sld_analyse(g); issues = sld_qa(g)
    (out / "graph.json").write_text(json.dumps({"plant_id": plant_id, "name": name, **{k: v for k, v in g.items() if k != "errors"}, "issues": issues}, indent=1, default=str))
    sld_duckdb(g, out / "graph.duckdb")
    (out / "summary.md").write_text(sld_summary(g, srcs, name))
    (out / "diagram.mmd").write_text(sld_mermaid(g))
    sev = {}
    for s_, c, m in issues: sev[s_] = sev.get(s_, 0) + 1
    (out / "qa_report.md").write_text(f"# QA report: {name}\n\n{sev}\n\n" + "\n".join(f"- **{s_}** `{c}` {m}" for s_, c, m in issues) + "\n")
    kinds = {}
    for n in g["nodes"].values(): kinds[n.get("kind")] = kinds.get(n.get("kind"), 0) + 1
    return {"nodes": len(g["nodes"]), "edges": len(g["edges"]), "kinds": kinds, "issues": sev, "issue_list": issues, "sources": srcs}

# ---------------- System description generator ----------------
def _energised(g, srcs, force_open=(), force_closed=(), dead_sources=()):
    adj = {k: set() for k in g["nodes"]}
    for e in g["edges"]:
        if e["a"] in adj and e["b"] in adj: adj[e["a"]].add(e["b"]); adj[e["b"]].add(e["a"])
    def closed(k):
        if k in force_open: return False
        if k in force_closed: return True
        n = g["nodes"][k]
        return not (n.get("kind") in SWITCHING and str(n.get("normal_state", "closed")).lower() in ("open", "no"))
    live = set()
    for s in srcs:
        if s in dead_sources: continue
        seen, stack = {s}, [s]
        while stack:
            u = stack.pop()
            if u != s and not closed(u): continue
            for v in adj[u]:
                if v not in seen: seen.add(v); stack.append(v)
        live |= seen
    return live

def _loads(g):
    return [k for k, n in g["nodes"].items() if n.get("kind") in ("transformer", "transformer_3w", "load", "motor", "distribution_board")]

def sld_scenarios(g):
    srcs = [k for k, n in g["nodes"].items() if n.get("kind") in SLD_KINDS["sources"] and n.get("status") not in ("future", "aux")]
    loads = _loads(g); base = _energised(g, srcs)
    sw_open = [k for k, n in g["nodes"].items() if n.get("kind") in SWITCHING and str(n.get("normal_state", "")).lower() in ("open", "no") and n.get("status") != "future"]
    out = []
    for s in srcs:
        live = _energised(g, srcs, dead_sources={s}); lost = [l for l in loads if l in base and l not in live]
        fix = None
        for k in sw_open:
            if all(l in _energised(g, srcs, force_closed={k}, dead_sources={s}) for l in lost): fix = k; break
        out.append({"case": f"Loss of {s}", "lost": lost, "restore_by_closing": fix})
    for k, n in g["nodes"].items():
        if n.get("kind") in ("circuit_breaker", "vfi") and k in base and n.get("part_of") and g["nodes"].get(n["part_of"], {}).get("kind") in ("switchboard",) and "INC" not in k and "TIE" not in k:
            live = _energised(g, srcs, force_open={k}); lost = [l for l in loads if l in base and l not in live]
            fix = None
            if lost:
                for o in sw_open:
                    if all(l in _energised(g, srcs, force_open={k}, force_closed={o}) for l in lost): fix = o; break
            out.append({"case": f"{k} opened / tripped", "lost": lost, "restore_by_closing": fix})
    return out, base

def sld_system_description(g, name, meta=None):
    meta = meta or {}; N = g["nodes"]; S = g["sheets"][0] if g["sheets"] else {}
    by = lambda ks: [(k, n) for k, n in N.items() if n.get("kind") in ks]
    A = lambda n, a: (n.get("attributes") or {}).get(a)
    srcs = by(SLD_KINDS["sources"]); sbs = by(["switchboard"]); rmus = [(k, n) for k, n in by(["rmu"]) if n.get("status") != "existing"]
    xfs = by(SLD_KINDS["transformers"]); scen, base = sld_scenarios(g)
    tot_kva = sum(A(n, "rated_kva") or 0 for _, n in xfs)
    nops = [k for k, n in by(SLD_KINDS["switching"]) if str(n.get("normal_state", "")).lower() in ("open", "no") and n.get("status") != "future"]
    d = []; P = d.append
    P(f"# System Description — {name}\n")
    P(f"| | |\n|---|---|\n| Source drawing | {S.get('drawing_number','')} rev {S.get('revision','')} |\n| Drawing title | {S.get('title','')} |\n| Drawing status | {S.get('issue_status','')} |\n| Prepared | {meta.get('date','')} by {meta.get('author','')} (draft, generated from the SLD knowledge graph) |\n| Status | **DRAFT — for FRE / FE / designer review. Not for switching, LOTO or MOP.** |\n")
    P("## 1. Purpose and scope\n" + f"This document describes the configuration, normal operation, protection, control and contingency behaviour of the {name} system as shown on the single-line diagram listed above. It covers the medium-voltage (MV) system from the utility incoming supply down to the HV terminals of the distribution transformers. LV distribution downstream of the transformers is outside this description (see Section 13).\n")
    P("## 2. Reference documents\n" + "\n".join(f"- {o.get('name')}" + (f": `{o['other_drawing']}`" if o.get("other_drawing") else "") for o in g["off_page"]) + f"\n- Source SLD: `{S.get('drawing_number','')}`\n")
    P("## 3. System overview\n" + f"- **Supply:** {len([1 for _, n in srcs if n.get('kind')=='utility_source'])} utility incomer positions ({len([1 for _, n in srcs if n.get('kind')=='utility_source' and n.get('status')!='future'])} in service on Day 1, the rest future).\n"
      f"- **MV switchboards:** {len(sbs)} — " + "; ".join(f"{k} ({A(n,'bus') or ''})" for k, n in sbs) + ".\n"
      f"- **MV distribution:** {len(rmus)} ring main units on an open-loop ring" + (f", normally open at {', '.join(nops)}" if nops else "") + ".\n"
      f"- **Transformers:** {len(xfs)} × " + ", ".join(sorted({f'{A(n,"rated_kva")} kVA {A(n,"primary_kv")}/{A(n,"secondary_kv")} kV {A(n,"vector_group")} {A(n,"impedance_pct")}%Z {A(n,"cooling")}' for _, n in xfs})) + f"; total installed {tot_kva:,} kVA.\n"
      f"- **Design principle:** each switchboard is fed from its own utility incomer; the two utility sources are never paralleled (interlocked). The MV ring is operated open so each transformer is fed from one switchboard at a time, with an alternative feed available by switching.\n")
    P("## 4. Incoming supply\n" + "| Source | Description | Voltage | Status | Incomer device |\n|---|---|---|---|---|\n" + "\n".join(
        f"| {k} | {n.get('name','')} | {n.get('voltage_kv','')} kV | {n.get('status','in service')} | " + ", ".join(e['b'] if e['a']==k else e['a'] for e in g['edges'] if k in (e['a'], e['b'])) + " |" for k, n in srcs if n.get("kind") == "utility_source") + "\n")
    P("## 5. MV switchboards\n")
    for k, n in sbs:
        devs = [(kk, nn) for kk, nn in N.items() if nn.get("part_of") == k and nn.get("kind") in SLD_KINDS["switching"]]
        P(f"### {k}\n{n.get('name','')}. Busbar {A(n,'bus') or ''}.\n\n| Device | Function | Rating | Normal state |\n|---|---|---|---|\n" + "\n".join(
            f"| {kk} | {nn.get('name','')} | {A(nn,'rated_current_a') or ''} A | {nn.get('normal_state','?')}{' (future)' if nn.get('status')=='future' else ''} |" for kk, nn in devs) + "\n")
    P("## 6. MV distribution ring and RMUs\n" + "The ring is formed by loop-in / loop-out V-breakers in each RMU, linked by " + (sorted({e['cable'] for e in g['edges'] if e.get('cable') and N.get(e['a'],{}).get('part_of','').startswith('RMU') and N.get(e['b'],{}).get('part_of','').startswith('RMU')} | {e['cable'] for e in g['edges'] if e.get('cable') and (e['a'].startswith('NOP') or e['b'].startswith('NOP'))}) or ['MV cable'])[0] + ". "
      "Under the open-loop protection scheme the ring is run open; relays at adjacent RMUs communicate to isolate a faulted cable section and re-close the open point so that healthy sections are restored.\n\n"
      "| RMU | Rating | Normal feed (source) | Alternative feed (by switching) | Transformer |\n|---|---|---|---|---|\n" + "\n".join(
        f"| {k} | {A(n,'rating') or ''} | {', '.join(N.get(k+'-RB',{}).get('fed_by_normal',[])) or '—'} | {', '.join(s for s in N.get(k+'-RB',{}).get('fed_by_any_switching',[]) if s not in N.get(k+'-RB',{}).get('fed_by_normal',[]) and N[s].get('status')!='future') or '—'} | {', '.join(e['b'] for e in g['edges'] if e['a']==k+'-VFI')} |" for k, n in rmus) + "\n\n"
      f"Each RMU: {A(rmus[0][1],'modules') if rmus else ''}.\n")
    P("## 7. Transformers\n| Tag | kVA | HV/LV kV | Vector | %Z | Cooling | Fed from |\n|---|---|---|---|---|---|---|\n" + "\n".join(
        f"| {k} | {A(n,'rated_kva')} | {A(n,'primary_kv')}/{A(n,'secondary_kv')} | {A(n,'vector_group')} | {A(n,'impedance_pct')} | {A(n,'cooling')} | {', '.join(e['a'] for e in g['edges'] if e['b']==k)} |" for k, n in xfs) + "\n")
    P("## 8. Protection\n| Relay | Functions (ANSI) | Measuring inputs | Trips |\n|---|---|---|---|\n" + "\n".join(
        f"| {p['relay']} | {', '.join(p['functions'])} | {', '.join(p['inputs'])} | {', '.join(p['trips'][:6])}{' …' if len(p['trips'])>6 else ''} |" for p in g["protection"]) + "\n\nFinal relay settings are to be confirmed by the approved protection coordination study.\n")
    P("## 9. Control, interlocks and monitoring\n" + "\n".join(f"- **{' / '.join(i['between'])}** ({i.get('type','')}): {i.get('rule','')}" for i in g["interlocks"]) + "\n" +
      "\n".join(f"- {n.get('name')}" for k, n in by(["panel"])) + "\n- Metering: " + ", ".join(sorted({k.split('-')[-1] for k, n in by(['pqm','dpm','meter'])}) or ['PQM / DPM / PM to EPMS as shown on the SLD']) + ".\n")
    P("## 10. Auxiliary supplies\n" + "\n".join(f"- {n.get('name')}" for k, n in N.items() if n.get("status") == "aux") + "\n")
    P("## 11. Normal operation\n" + f"- In-service sources: {', '.join(k for k, n in srcs if n.get('status') not in ('future','aux'))}.\n- Normally open: {', '.join(nops) or 'none recorded'}" + (" plus future incomers " + ", ".join(k for k, n in N.items() if n.get('status')=='future' and n.get('kind') in SWITCHING) if any(n.get('status')=='future' and n.get('kind') in SWITCHING for n in N.values()) else "") + ".\n" +
      "\n".join(f"- {k} ← {', '.join(n.get('fed_by_normal',[])) or 'NOT ENERGISED'}" for k, n in xfs) + "\n")
    P("## 12. Abnormal and contingency operation (derived from the graph)\n| Event | Transformers that lose supply | Restored by closing |\n|---|---|---|\n" + "\n".join(
        f"| {s['case']} | {', '.join(s['lost']) or 'none'} | {s['restore_by_closing'] or ('—' if not s['lost'] else 'NO single switching action found — check')} |" for s in scen) + "\n\n"
      "These cases are computed by opening the device in the knowledge graph and re-tracing supply through closed devices. They are indicative only and must be confirmed against the approved switching procedures (MCM / MOP).\n")
    P("## 13. Interfaces and scope split\n" + "\n".join(f"- {x}" for x in S.get("legend_notes", [])) + "\n")
    P("## 14. Assumptions and open items\n" + "\n".join(f"- {u}" for u in g["unreadable"]) + "\n" + "\n".join(f"- {n.get('id', k)}: {n.get('notes')}" for k, n in N.items() if n.get("notes")) + "\n")
    P("## 15. Review\n| Role | Name | Date | Comment |\n|---|---|---|---|\n| CPI PM | | | |\n| FRE / Electrical | | | |\n| FE / DCEO | | | |\n| Designer | | | |\n")
    return "\n".join(d)

def sld_write_sysdesc(work, name, meta=None, docx=True):
    work = Path(work); g = json.loads((work / "kg_sld" / "graph.json").read_text())
    md = sld_system_description(g, name, meta); p = work / "kg_sld" / "system_description.md"; p.write_text(md)
    if docx:
        from docx import Document
        from docx.shared import Pt
        doc = Document(); st = doc.styles["Normal"]; st.font.name = "Arial"; st.font.size = Pt(10)
        rows = None
        for line in md.splitlines():
            if line.startswith("|"):
                cells = [c.strip().replace("**", "") for c in line.strip("|").split("|")]
                if set("".join(cells)) <= set("-: "): continue
                if rows is None: rows = doc.add_table(rows=0, cols=len(cells)); rows.style = "Table Grid"
                r = rows.add_row().cells
                for i, c in enumerate(cells[:len(r)]): r[i].text = c.replace("`", "")
                continue
            rows = None
            if line.startswith("# "): doc.add_heading(line[2:], 0)
            elif line.startswith("## "): doc.add_heading(line[3:], 1)
            elif line.startswith("### "): doc.add_heading(line[4:], 2)
            elif line.startswith("- "): doc.add_paragraph(line[2:].replace("**", "").replace("`", ""), style="List Bullet")
            elif line.strip(): doc.add_paragraph(line.replace("**", "").replace("`", ""))
        doc.save(work / "kg_sld" / "system_description.docx")
    return p
