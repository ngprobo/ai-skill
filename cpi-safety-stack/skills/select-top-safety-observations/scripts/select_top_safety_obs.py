"""Select CPI APJC Kingpin Top 5 safety observations + 1 recognition (v2, 2026-11-20).

Locked model (confirmed 2026-10-22):
  Step 1 - region quota North Asia 2 / SEA 1 / India 1 / Australia 1.
  Step 2 - Score = PotentialSeverity*0.60 + HazardTrend*0.20 + ActionQuality*0.20
    PotentialSeverity: Tier1=4, Tier2=3, Tier3=2, Tier4=1, missing=0
    HazardTrend = (0.10*freq_rel + 0.90*tier1_share)*4 over YTD CPI-PM safety set
    ActionQuality: 4 permanent control, else 2.5 contributing condition, else 1
  No severity gate. Positives -> separate Recognition.
v2: roster passed in (mapping.json cpi_pms), exact name match; Incident Actions excluded;
    runner-ups per region returned.

Usage:
    res = select_top_safety(path, 'YYYY-MM', roster=None)
"""
import re
import pandas as pd

DEFAULT_ROSTER = [
    "Eric Wang (CPI)", "Bryan Gilchrist", "Grant Rout", "Ankit Vaidya", "Probo Nogoya",
    "Rajesh K V", "Satya Tarun", "David Makang", "Garen Sun", "Sudipt Mishra",
    "Keisuke Imoto", "Qing Wan", "Rian Rizandy", "Appearl Loh", "Tan Sze Jia",
    "Declan Rodden", "Leonardo Gastaud", "Vincent Casuga", "Kosei Kimura",
    "Sarat Chandra Raja Nallana", "Arjun Paudel", "Andrew Schefe", "Jay Raymund De Asis",
    "Cheong Foo Yuen", "Kent Smiley", "Yogesh Amrutkar", "Mohameed Shameem", "John Yue",
    "Dejwaruth Pimpradub", "Devender Madireddy", "Adele Stephenson", "Pawankumar Kharat",
    "David Matika",
]
REGION = {
    "CGK": "SEA", "KUL": "SEA", "BKK": "SEA",
    "HYD": "India", "BOM": "India",
    "SYD": "Australia", "MEL": "Australia",
    "SIN": "North Asia", "ZHY": "North Asia", "ICN": "North Asia", "NRT": "North Asia",
}
QUOTA = {"North Asia": 2, "SEA": 1, "India": 1, "Australia": 1}
TIER = {
    "Tier 1 - High Severity Potential": 4,
    "Tier 2 - Moderate Severity Potential": 3,
    "Tier 3 - Low Severity Potential": 2,
    "Tier 4 - No EHS Risk Potential": 1,
}
POSITIVE_TYPES = ["Positive Safety Observation", "Positive Environmental Observation"]
EXCLUDED_TYPES = ["Incident Action"]
PERM = (r"install|replac|barricad|guard|cover|eliminat|redesign|SOP|procedure|permit|"
        r"lockout|LOTO|isolat|engineer|rectif|sling|stopp|stop work")
REQUIRED_COLS = ["Observation Potential Severity", "Hazard", "Description"]
CLUSTER_RE = r"(BOM|CGK|HYD|SIN|SYD|ZHY|BKK|NRT|ICN|MEL|KUL)"


def _cluster(row):
    for field in ("Project Name", "Location"):
        m = re.search(CLUSTER_RE, str(row.get(field, "")))
        if m:
            return m.group(1)
    return None


def select_top_safety(breakout_xlsx_path, target_month, roster=None):
    roster = list(roster or DEFAULT_ROSTER)
    d = pd.read_excel(breakout_xlsx_path)
    missing = [c for c in REQUIRED_COLS if c not in d.columns]
    if missing:
        raise ValueError("Export is missing columns %s - older breakout schema." % missing)

    safety = d[d["Created By"].isin(roster) & (d["Category"] == "Safety")
               & ~d["Type"].isin(EXCLUDED_TYPES)].copy()
    safety["ym"] = pd.to_datetime(safety["Date Created"]).dt.strftime("%Y-%m")
    ytd = safety[safety["ym"].str[:4] == target_month[:4]].copy()
    month = safety[safety["ym"] == target_month].copy()
    if len(month) == 0:
        raise ValueError("No CPI-PM safety observations found for %s" % target_month)

    freq = ytd["Hazard"].value_counts(normalize=True)
    fmax = freq.max() if len(freq) else 1.0

    def tier1_share(h):
        sub = ytd[ytd["Hazard"] == h]
        if not len(sub):
            return 0.0
        return sub["Observation Potential Severity"].astype(str).str.contains("Tier 1").sum() / len(sub)

    def hazard_trend(h):
        if pd.isna(h):
            return 0.0
        return (0.10 * (freq.get(h, 0) / fmax) + 0.90 * tier1_share(h)) * 4

    def severity(r):
        return TIER.get(str(r["Observation Potential Severity"]), 0)

    def action_quality(r):
        if re.search(PERM, str(r["Description"]).lower()):
            return 4.0
        return 2.5 if str(r.get("Contributing Condition", "nan")) != "nan" else 1.0

    month["cluster"] = month.apply(_cluster, axis=1)
    month["region"] = month["cluster"].map(REGION)
    month["score"] = month.apply(lambda r: round(severity(r) * 0.60 + hazard_trend(r["Hazard"]) * 0.20
                                                 + action_quality(r) * 0.20, 3), axis=1)

    def pack(r):
        return {"finding_id": int(r["Observations Id"]), "region": r["region"], "cluster": r["cluster"],
                "pm": r["Created By"], "type": r["Type"], "severity": r["Observation Potential Severity"],
                "hazard": r["Hazard"], "score": r["score"], "title": r["Title"],
                "date": str(r["Date Created"])[:10], "description": str(r["Description"])}

    hazard_cand = month[~month["Type"].isin(POSITIVE_TYPES)]
    top5, shortfalls, runner_ups = [], {}, {}
    for region, q in QUOTA.items():
        sub = hazard_cand[hazard_cand["region"] == region].sort_values("score", ascending=False)
        if len(sub) < q:
            shortfalls[region] = {"quota": q, "available": len(sub)}
        top5 += [pack(r) for _, r in sub.head(q).iterrows()]
        if len(sub) > q:
            runner_ups[region] = pack(sub.iloc[q])
    top5 = sorted(top5, key=lambda x: -x["score"])

    pos = month[month["Type"].isin(POSITIVE_TYPES)].sort_values("score", ascending=False)
    recognition = pack(pos.iloc[0]) if len(pos) else None

    return {
        "top5": top5, "recognition": recognition, "runner_ups": runner_ups,
        "diagnostics": {
            "target_month": target_month, "roster_size": len(roster),
            "month_safety_count": int(len(month)),
            "by_region": month["region"].value_counts().to_dict(),
            "unmapped_region": int(month["region"].isna().sum()),
            "shortfalls": shortfalls,
            "hazard_trend_sample": {h: round(hazard_trend(h), 3) for h in
                                    ["Chemical", "Fall", "Electrical", "Struck By",
                                     "Heat / Fire / Explosion", "Workplace", "Trip"]},
        },
    }


if __name__ == "__main__":
    import json, sys
    print(json.dumps(select_top_safety(sys.argv[1], sys.argv[2]), indent=2, default=str))
