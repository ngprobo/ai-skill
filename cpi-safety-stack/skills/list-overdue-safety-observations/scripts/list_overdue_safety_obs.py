"""List CPI APJC Safety observations still open past a day threshold, grouped by PM.

Step 1 of the list-overdue-safety-observations skill. Filters the CPI Observations
breakout XLSX to: Category == Safety, Type != Incident Action, Created By exactly in the
registered CPI PM roster (33 people, Appendix A of CPI Safety Report 2026-11-05),
Status != Closed, and age (today - Date Created, whole days) > day_threshold.

URL assembly uses project_id resolved from Redshift dce_procore.db_observation.
Never fabricate project_id; the breakout export has no project_id/URL column.
"""
import datetime
import pandas as pd

COMPANY_ID = "562949953433542"
URL_TMPL = ("https://us02.procore.com/webclients/host/companies/"
            + COMPANY_ID + "/projects/{project_id}/tools/observations/details/{observation_id}")

# 2026 APJC CPI PM roster - Appendix A, CPI Safety Report (Obs + UOR) 2026-11-05.
# Leavers (Garen Sun, Yogesh Amrutkar) remain until 2027. Ade Santoso -> Cluster Manager (excluded).
REGISTERED_PMS = [
    "Probo Nogoya", "Eric Wang", "Ankit Vaidya", "Qing Wan", "David Makang",
    "Grant Rout", "Sudipt Mishra", "Sarat Chandra Raja Nallana", "Rajesh K V",
    "Satya Tarun", "Garen Sun", "Rian Rizandy", "Declan Rodden", "Keisuke Imoto",
    "Bryan Gilchrist", "Andrew Schefe", "Appearl Loh", "Tan Sze Jia",
    "Leonardo Gastaud", "Adele Stephenson", "Vincent Casuga", "Pawankumar Kharat",
    "Kosei Kimura", "Arjun Paudel", "Jay Raymund De Asis", "Yogesh Amrutkar",
    "Cheong Foo Yuen", "Kent Smiley", "Mohameed Shameem", "John Yue",
    "Dejwaruth Pimpradub", "Devender Madireddy", "Alexia Chen",
]
LEAVERS = {"garen sun", "yogesh amrutkar"}


def _norm(name):
    return str(name).replace("(CPI)", "").strip().lower()


_ROSTER = {_norm(p) for p in REGISTERED_PMS}


def list_overdue_safety(breakout_xlsx_path, day_threshold=7, today=None):
    today = today or datetime.datetime.now()
    if isinstance(today, str):
        today = pd.to_datetime(today)
    d = pd.read_excel(breakout_xlsx_path, dtype={"Observations Id": str})
    d.columns = [str(c).strip() for c in d.columns]
    is_pm = d["Created By"].map(_norm).isin(_ROSTER)
    is_safety = d["Category"].astype(str).str.strip().eq("Safety")
    not_ia = ~d["Type"].astype(str).str.strip().eq("Incident Action") if "Type" in d else True
    is_open = ~d["Status"].astype(str).str.strip().str.lower().eq("closed")
    sub = d[is_pm & is_safety & not_ia & is_open].copy()
    sub["age_days"] = (today - pd.to_datetime(sub["Date Created"])).dt.days
    sub = sub.sort_values(["Created By", "age_days"], ascending=[True, False])

    def pack(r):
        return {
            "observation_id": str(r["Observations Id"]).split(".")[0],
            "pm": r["Created By"],
            "pm_is_leaver": _norm(r["Created By"]) in LEAVERS,
            "site": r.get("Location"),
            "project_name": r["Project Name"],
            "status": r["Status"],
            "type": r.get("Type"),
            "age_days": int(r["age_days"]),
            "title": r.get("Title"),
        }

    overdue = [pack(r) for _, r in sub[sub["age_days"] > day_threshold].iterrows()]
    pending = [pack(r) for _, r in sub[sub["age_days"] <= day_threshold].iterrows()]
    by_pm = {}
    for row in overdue:
        by_pm.setdefault(row["pm"], []).append(row)
    return {
        "overdue": overdue,
        "by_pm": by_pm,
        "ids": [row["observation_id"] for row in overdue],
        "open_not_yet_overdue": pending,
        "day_threshold": day_threshold,
        "as_of": today.strftime("%Y-%m-%d"),
        "count": len(overdue),
    }


def build_url(project_id, observation_id):
    """Assemble the Procore deep link. project_id MUST come from Redshift - never guessed."""
    return URL_TMPL.format(project_id=project_id, observation_id=observation_id)


if __name__ == "__main__":
    import json
    import sys
    thr = int(sys.argv[2]) if len(sys.argv) > 2 else 7
    print(json.dumps(list_overdue_safety(sys.argv[1], thr), indent=2, default=str))
