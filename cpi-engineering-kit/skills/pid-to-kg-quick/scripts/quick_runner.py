"""Quick adapter for pid-to-kg (ScottDuncanAI, MIT). Quick's sandbox blocks sys.path, __file__,
importlib and .format(), so the pidkg package is flattened into pidkg_flat.py and loaded here.

Usage inside run_python_with_write:
    exec(open(f"{SKILL_DIR}/scripts/quick_runner.py").read())
    ns = load_pidkg(SKILL_DIR)                       # loads all pidkg functions
    probe(ns, pdf, work)                             # step 1: classify pages -> manifest.json
    render(ns, pdf, work, pages=[1])                 # step 2: page.png, overview.png, tiles/
    hints(ns, pdf, work, pages=[1])                  # step 4: text-layer tag hints (vector PDFs)
    build(ns, work, plant_id="cgk062_fh", plant_name="...")   # step 6: graph + QA + DEXPI
    q(work, "SELECT * FROM equipment_flow")          # query DuckDB
plant_id must match [A-Za-z_][A-Za-z_0-9]* (no hyphens) or DEXPI export fails.
"""
from pathlib import Path
import json, re

def load_pidkg(skill_dir):
    src = open(f"{skill_dir}/scripts/pidkg_flat.py").read().replace("PIDKG_ROOT = None", f"PIDKG_ROOT = {skill_dir!r}")
    ns = {"__name__": "pidkg_flat"}
    for part in src.split("# ===== "):
        code = part if part.startswith("from __future__") else "# ===== " + part
        exec(compile(code, "pidkg_flat", "exec"), ns)
    return ns

def probe(ns, pdf, work, plant_name=None):
    work = Path(work); work.mkdir(parents=True, exist_ok=True)
    pr = ns["probe_pdf"](str(pdf))
    man = {"source_pdf": str(pdf), "plant_name": plant_name or work.name,
           "pages": [{"page": p.page, "class": p.page_class, "rotation": p.pdf_rotation, "notes": p.notes} for p in pr]}
    (work / "manifest.json").write_text(json.dumps(man, indent=1))
    return pr

def render(ns, pdf, work, pages, rotation=0, tile=1400, overlap=200, long_edge=None):
    from PIL import Image
    work = Path(work); man_p = work / "manifest.json"; man = json.loads(man_p.read_text()); out = []
    for n in pages:
        info = man["pages"][n - 1]; cls = info["class"]
        img = ns["render_page"](str(pdf), n, cls, rotation, vector_long_edge=long_edge or ns["DEFAULT_VECTOR_EDGE"],
                                raster_long_edge=long_edge or ns["DEFAULT_RASTER_EDGE"])
        d = work / f"pages/page_{n:02d}"; (d / "tiles").mkdir(parents=True, exist_ok=True)
        img.save(d / "page.png")
        tiles = ns["tile_grid"](img.width, img.height, tile, overlap)
        for t in tiles:
            c = img.crop(tuple(t["px"])); t["ink"] = round(ns["ink_fraction"](c), 5); t["blank"] = t["ink"] < ns["BLANK_INK"]
            c.save(d / f"tiles/{t['name']}.png")
        scale = ns["OVERVIEW_LONG_EDGE"] / max(img.size)
        ov = img.resize((round(img.width * scale), round(img.height * scale)), Image.LANCZOS); ov.save(d / "overview.png")
        ns["draw_grid"](ov, tiles, scale, img.width, img.height).save(d / "overview_grid.png")
        (d / "tiles.json").write_text(json.dumps({"page": n, "page_class": cls, "rotation": rotation, "width": img.width,
            "height": img.height, "tile": tile, "overlap": overlap, "tiles": tiles}, indent=1))
        info["rotation"] = rotation; info["rendered"] = {"width": img.width, "height": img.height, "tiles": len(tiles),
            "non_blank_tiles": sum(not t["blank"] for t in tiles)}
        out.append((n, img.size, info["rendered"]["non_blank_tiles"]))
    man_p.write_text(json.dumps(man, indent=1)); return out

def crop(work, page, bbox, scale=1.0):
    from PIL import Image
    d = Path(work) / f"pages/page_{page:02d}"; im = Image.open(d / "page.png"); w, h = im.size
    c = im.crop((int(bbox[0]*w), int(bbox[1]*h), int(bbox[2]*w), int(bbox[3]*h)))
    if scale != 1.0: c = c.resize((int(c.width*scale), int(c.height*scale)))
    p = d / f"crop_{'_'.join(str(x) for x in bbox)}.png"; c.save(p); return p

def hints(ns, pdf, work, pages, rotation=0):
    work = Path(work); (work / "hints").mkdir(exist_ok=True); res = {}
    for n in pages:
        runs = ns["text_runs"](str(pdf), n, rotation)
        tags = [r for r in runs if re.match(r"^[A-Z]{1,6}-?\d", r["text"].strip())]
        (work / f"hints/page_{n:02d}.json").write_text(json.dumps({"page": n, "source": "text_layer", "candidates": tags}, indent=1))
        res[n] = len(tags)
    return res

def build(ns, work, plant_id, plant_name, source=None):
    work = Path(work)
    pages = ns["load_extractions"](work / "extract")
    kg = ns["build_graph"](pages, plant_id, plant_name, source)
    kg.issues.extend(ns["run_qa"](kg, work))
    sev = {}
    for i in kg.issues: sev[i["severity"]] = sev.get(i["severity"], 0) + 1
    kg.stats["issues_by_severity"] = sev
    out = work / "kg"; out.mkdir(exist_ok=True)
    (out / "graph.json").write_text(kg.model_dump_json(indent=1, exclude_none=True))
    db = out / "graph.duckdb"
    if db.exists(): db.unlink()
    ns["write_duckdb"](kg, db)
    (out / "summary.md").write_text(ns["write_summary"](kg))
    ns["write_report"](kg, kg.issues, out / "qa_report.md", work)
    dx = ns["export_dexpi"](kg, out)
    return {"nodes": kg.stats["nodes_by_type"], "issues": sev, "dexpi": dx.summary_line(),
            "issue_list": [(i["severity"], i["code"], i["message"]) for i in kg.issues]}

def q(work, sql):
    import duckdb
    con = duckdb.connect(str(Path(work) / "kg/graph.duckdb"), read_only=True)
    try: return con.execute(sql).fetchall()
    finally: con.close()
