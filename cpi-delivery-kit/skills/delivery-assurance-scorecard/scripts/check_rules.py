"""Minimal assurance checker: reads projects.csv, outputs (project, RAG, results).
Columns: project,csd,cfd,progress_pct,po_date,baseline_approved,gate_ok,open_ncr_max_days,obs_open_max_days,safety_plan_ok,vendor_audit_ok
"""
import csv, sys, datetime as dt
T=dict(tol=10,ncr=30,obs=14)
CRIT=["S1","D1","D2","H2"]
def d(s): return dt.date.fromisoformat(s) if s else None
def run(path, today=None):
    today=today or dt.date.today(); out=[]
    for r in csv.DictReader(open(path)):
        res={}
        csd,cfd=d(r["csd"]),d(r["cfd"])
        if csd and cfd and r["progress_pct"]:
            exp=max(0,min(100,(today-csd).days/max(1,(cfd-csd).days)*100))
            res["S3"]="PASS" if float(r["progress_pct"])>=exp-T["tol"] else f"FAIL ({r['progress_pct']}% vs {exp:.0f}%)"
        else: res["S3"]="NO-DATA"
        res["S1"]="PASS" if r["baseline_approved"]=="Y" else "FAIL"
        po=d(r["po_date"]); res["D2"]="NO-DATA" if not (po and csd) else ("PASS" if po<=csd else "FAIL (PO after start)")
        res["D1"]="PASS" if r["gate_ok"]=="Y" else "FAIL"
        res["Q3"]="NO-DATA" if r["open_ncr_max_days"]=="" else ("PASS" if int(r["open_ncr_max_days"])<=T["ncr"] else "FAIL")
        res["H3"]="NO-DATA" if r["obs_open_max_days"]=="" else ("PASS" if int(r["obs_open_max_days"])<=T["obs"] else "FAIL")
        res["H2"]="PASS" if r["safety_plan_ok"]=="Y" else "FAIL"
        res["H1"]="PASS" if r["vendor_audit_ok"]=="Y" else "FAIL"
        crit=any(res[k].startswith("FAIL") for k in CRIT)
        fails=sum(v.startswith("FAIL") for v in res.values()); nod=sum(v=="NO-DATA" for v in res.values())
        rag="RED" if crit or fails>2 else ("AMBER" if fails or nod else "GREEN")
        out.append((r["project"],rag,res))
    return out
if __name__=="__main__":
    for p,rag,res in run(sys.argv[1], d(sys.argv[2]) if len(sys.argv)>2 else None): print(p,rag,res)
