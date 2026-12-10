"""backlog.py — Markdown task board for Probo (adapted from MrLesk/Backlog.md, MIT; no code copied).
One task = one .md file with YAML front matter in backlog/tasks/. Three review checkpoints: spec → plan → result.
Usage (Quick, on device):  exec(open(os.path.expanduser("~/Downloads/CPI-Kiro/backlog/tools/backlog.py")).read())
  create("Verify ring NOP on E-017", area="cpi", project="cpi-cgk065-mv", ac=["NOP location confirmed"], ...)
  plan("CPI-3", ["read E-017", "compare with E-111", "update system description §14"])
  move("CPI-3", "In Progress") ; check_ac("CPI-3", 1) ; done("CPI-3", "summary")
  board() -> backlog/board.md + board.html ; ls(status=..., area=..., ready=True)
"""
import os, re, json, datetime as dt
ROOT = os.path.expanduser("~/Downloads/CPI-Kiro/backlog")
STATUSES = ["Draft", "To Do", "In Progress", "Review", "Done"]
PREFIX = {"cpi": "CPI", "ip-consulting": "IPC", "prototypes": "PRO", "career": "CAR", "learning": "LRN", "skills": "SKL"}
DOD = ["Acceptance criteria all checked", "Output verified against source (verify-before-trust)", "No outbound action without approval (draft-not-send)",
       "Work Documentation run (chat-log + tracker updated)"]

def _d(): return {k: os.path.join(ROOT, k) for k in ("tasks", "archive", "decisions", "docs")}
def init():
    for p in _d().values(): os.makedirs(p, exist_ok=True)
    cfg = os.path.join(ROOT, "config.json")
    if not os.path.exists(cfg): json.dump({"statuses": STATUSES, "prefix": PREFIX, "dod": DOD}, open(cfg, "w"), indent=1)
    return ROOT

def _fm(meta):
    out = ["---"]
    for k, v in meta.items():
        out.append(f"{k}: {json.dumps(v, ensure_ascii=False)}")
    return "\n".join(out + ["---"])

def _parse(path):
    t = open(path, encoding="utf8").read(); m = re.match(r"---\n(.*?)\n---\n(.*)", t, re.S)
    meta = {}
    for line in m.group(1).splitlines():
        k, _, v = line.partition(": ")
        try: meta[k] = json.loads(v)
        except Exception: meta[k] = v
    return meta, m.group(2)

def _path(tid):
    for d in ("tasks", "archive"):
        for f in os.listdir(_d()[d]):
            if f.startswith(tid + " "): return os.path.join(_d()[d], f)
    raise KeyError(tid)

def _next_id(area):
    p = PREFIX.get(area, "TSK"); n = 0
    for d in ("tasks", "archive"):
        for f in os.listdir(_d()[d]):
            m = re.match(rf"{p}-(\d+) ", f)
            if m: n = max(n, int(m.group(1)))
    return f"{p}-{n + 1}"

def _slug(s): return re.sub(r"[^a-z0-9]+", "-", s.lower()).strip("-")[:50]

def _write(meta, sections, path=None):
    body = []
    for h in ("Description", "Acceptance Criteria", "Implementation Plan", "Notes", "Final Summary", "Definition of Done"):
        body.append(f"## {h}\n{sections.get(h, '').rstrip()}\n")
    meta["updated"] = dt.date.today().isoformat()
    path = path or os.path.join(_d()["tasks"], f"{meta['id']} - {_slug(meta['title'])}.md")
    open(path, "w", encoding="utf8").write(_fm(meta) + "\n\n" + "\n".join(body)); return path

def _sections(body):
    out = {}; cur = None
    for line in body.splitlines():
        if line.startswith("## "): cur = line[3:].strip(); out[cur] = ""
        elif cur: out[cur] += line + "\n"
    return out

def create(title, area="cpi", project="", description="", ac=(), priority="medium", milestone="", depends_on=(), owner="Probo",
           due="", links=(), labels=(), status="Draft"):
    init(); tid = _next_id(area)
    meta = {"id": tid, "title": title, "status": status, "area": area, "project": project, "owner": owner, "priority": priority,
            "milestone": milestone, "depends_on": list(depends_on), "due": due, "labels": list(labels), "links": list(links),
            "checkpoint": "spec", "created": dt.date.today().isoformat()}
    sec = {"Description": description, "Acceptance Criteria": "\n".join(f"- [ ] #{i+1} {a}" for i, a in enumerate(ac)),
           "Definition of Done": "\n".join(f"- [ ] {d}" for d in DOD)}
    return tid, _write(meta, sec)

def _edit(tid, fn):
    p = _path(tid); meta, body = _parse(p); sec = _sections(body); fn(meta, sec); _write(meta, sec, p); return meta

def approve_spec(tid): return _edit(tid, lambda m, s: m.update(status="To Do", checkpoint="plan"))
def plan(tid, steps):
    def f(m, s): s["Implementation Plan"] = "\n".join(f"{i+1}. {x}" for i, x in enumerate(steps)); m["checkpoint"] = "plan-review"
    return _edit(tid, f)
def approve_plan(tid): return _edit(tid, lambda m, s: m.update(checkpoint="execute"))
def move(tid, status):
    assert status in STATUSES, status
    def f(m, s):
        if status == "In Progress" and m.get("checkpoint") not in ("execute", "result"):
            raise ValueError(f"{tid}: plan not approved yet (checkpoint={m.get('checkpoint')})")
        m["status"] = status
    return _edit(tid, f)
def note(tid, text):
    return _edit(tid, lambda m, s: s.update({"Notes": s.get("Notes", "") + f"- {dt.date.today().isoformat()}: {text}\n"}))
def check_ac(tid, n, done=True):
    def f(m, s):
        s["Acceptance Criteria"] = re.sub(rf"- \[[ x]\] #{n} ", f"- [{'x' if done else ' '}] #{n} ", s.get("Acceptance Criteria", ""))
    return _edit(tid, f)
def check_dod(tid, i, done=True):
    def f(m, s):
        L = s.get("Definition of Done", "").splitlines(); L[i - 1] = re.sub(r"- \[[ x]\]", f"- [{'x' if done else ' '}]", L[i - 1]); s["Definition of Done"] = "\n".join(L)
    return _edit(tid, f)
def to_review(tid, summary):
    return _edit(tid, lambda m, s: (m.update(status="Review", checkpoint="result"), s.update({"Final Summary": summary})))
def done(tid, summary=None):
    def f(m, s):
        if summary: s["Final Summary"] = summary
        open_ac = re.findall(r"- \[ \] #\d+", s.get("Acceptance Criteria", ""))
        if open_ac: raise ValueError(f"{tid}: {len(open_ac)} acceptance criteria still open")
        m["status"] = "Done"; m["checkpoint"] = "closed"; m["closed"] = dt.date.today().isoformat()
    return _edit(tid, f)
def archive(tid, reason="done"):
    p = _path(tid); meta, body = _parse(p); meta["archived"] = reason
    newp = os.path.join(_d()["archive"], os.path.basename(p)); _write(meta, _sections(body), newp); os.remove(p); return newp

def tasks(include_archive=False):
    out = []
    for d in (["tasks", "archive"] if include_archive else ["tasks"]):
        for f in sorted(os.listdir(_d()[d])):
            if f.endswith(".md"):
                m, b = _parse(os.path.join(_d()[d], f)); m["_file"] = os.path.join(_d()[d], f); m["_sec"] = _sections(b); out.append(m)
    return out

def ls(status=None, area=None, project=None, ready=False):
    T = tasks(); st = {t["id"]: t["status"] for t in tasks(True)}
    r = [t for t in T if (not status or t["status"] == status) and (not area or t["area"] == area) and (not project or t["project"] == project)]
    if ready: r = [t for t in r if t["status"] == "To Do" and all(st.get(d) == "Done" for d in t.get("depends_on", []))]
    return [(t["id"], t["status"], t["checkpoint"], t["priority"], t["title"], t.get("due", "")) for t in r]

def decision(title, context, decision_text, consequences=""):
    init(); n = len(os.listdir(_d()["decisions"])) + 1; p = os.path.join(_d()["decisions"], f"DEC-{n} - {_slug(title)}.md")
    open(p, "w").write(f"# DEC-{n}: {title}\nDate: {dt.date.today().isoformat()}\n\n## Context\n{context}\n\n## Decision\n{decision_text}\n\n## Consequences\n{consequences}\n"); return p

def board():
    T = tasks(); ac = lambda t: (len(re.findall(r"- \[x\] #", t["_sec"].get("Acceptance Criteria", ""))), len(re.findall(r"- \[[ x]\] #", t["_sec"].get("Acceptance Criteria", ""))))
    md = [f"# Backlog board — {dt.date.today().isoformat()}\n"]
    for s in STATUSES:
        col = [t for t in T if t["status"] == s]; md.append(f"## {s} ({len(col)})")
        md += [f"- **{t['id']}** {t['title']} · {t['area']}/{t['project']} · {t['priority']} · AC {ac(t)[0]}/{ac(t)[1]} · cp:{t['checkpoint']}" + (f" · due {t['due']}" if t.get('due') else "") + (f" · waits on {', '.join(t['depends_on'])}" if t.get('depends_on') else "") for t in col]
        md.append("")
    open(os.path.join(ROOT, "board.md"), "w").write("\n".join(md))
    pc = {"high": "#e5484d", "medium": "#f5a524", "low": "#8b8d98"}
    cols = "".join(f'<section><h2>{s} <span>{sum(1 for t in T if t["status"]==s)}</span></h2>' + "".join(
        f'<article style="border-left-color:{pc.get(t["priority"],"#8b8d98")}"><b>{t["id"]}</b><p>{t["title"]}</p><small>{t["area"]} · {t["project"]}<br>AC {ac(t)[0]}/{ac(t)[1]} · {t["checkpoint"]}' + (f' · due {t["due"]}' if t.get("due") else "") + (f'<br>waits on {", ".join(t["depends_on"])}' if t.get("depends_on") else "") + '</small></article>'
        for t in T if t["status"] == s) + "</section>" for s in STATUSES)
    html = f"""<!DOCTYPE html><html><head><meta charset="UTF-8"><title>Backlog</title><style>
body{{font-family:-apple-system,Segoe UI,Arial,sans-serif;margin:20px;background:#f7f7f8;color:#1c1c1e}}h1{{font-size:20px}}
main{{display:grid;grid-template-columns:repeat(5,minmax(200px,1fr));gap:12px;overflow-x:auto}}section{{background:#ececef;border-radius:8px;padding:8px}}
h2{{font-size:13px;margin:4px 4px 8px}}h2 span{{color:#8b8d98}}article{{background:#fff;border-left:4px solid;border-radius:6px;padding:8px;margin-bottom:8px;font-size:13px}}
article p{{margin:4px 0}}small{{color:#60646c}}</style></head><body><h1>Backlog board · {dt.date.today().isoformat()}</h1><main>{cols}</main></body></html>"""
    open(os.path.join(ROOT, "board.html"), "w").write(html)
    return os.path.join(ROOT, "board.md")
