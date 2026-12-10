"""RetroWSU CSD auto-check for CPI Vendor Audit Coverage.

Reads the current CSD (custom_field_74900) and stage narrative
(custom_field_101167) from the Procore RetroWSU correspondence for a
list of not-started projects. Field IDs confirmed 2026-07-22.

Usage (inside run_python with procore_mcp__procore_correspondence injected):
    rows = retrowsu_csd_check(procore_ids, corr_fn=procore_mcp__procore_correspondence)
"""
import re, datetime

RETRO_TOOL = 562949953453348  # 'Retrofit Project Weekly Status Update'
CSD_FIELD = 'custom_field_74900'      # Construction Start Date (authoritative)
NARR_FIELD = 'custom_field_101167'    # weekly status narrative (current stage)
NARR_MIRROR = 'custom_field_77534'
RAG_FIELD = 'custom_field_77523'


def _strip_html(s):
    if not s:
        return ''
    return re.sub(r'<[^>]+>', '', s).replace('&quot;', '"').strip()


def retrowsu_csd_check(procore_ids, corr_fn):
    """procore_ids: list of {'Site','Name','ProcoreID'} dicts.
    corr_fn: the injected procore_mcp__procore_correspondence callable.
    Returns list of {site,name,pid,csd,narrative,rag,updated}.
    """
    out = []
    for p in procore_ids:
        pid = p.get('ProcoreID')
        if not pid:
            continue
        try:
            recs = corr_fn(action='list', project_id=str(pid),
                           generic_tool_id=str(RETRO_TOOL))
        except Exception as e:
            out.append({'site': p.get('Site'), 'name': p.get('Name'),
                        'pid': pid, 'error': str(e)})
            continue
        if not recs:
            out.append({'site': p.get('Site'), 'name': p.get('Name'),
                        'pid': pid, 'csd': None, 'narrative': '(no RetroWSU record)',
                        'rag': '', 'updated': ''})
            continue
        rec = sorted(recs, key=lambda r: r.get('updated_at', ''), reverse=True)[0]
        cf = rec.get('custom_fields', {})
        csd = cf.get(CSD_FIELD, {}).get('value')
        narr = _strip_html(cf.get(NARR_FIELD, {}).get('value')) or \
            _strip_html(cf.get(NARR_MIRROR, {}).get('value'))
        rag = cf.get(RAG_FIELD, {}).get('value')
        rag = rag.get('label') if isinstance(rag, dict) else ''
        out.append({'site': p.get('Site'), 'name': p.get('Name'), 'pid': pid,
                    'csd': csd[:10] if csd else None,
                    'narrative': narr or '(blank)', 'rag': rag,
                    'updated': rec.get('updated_at', '')})
    return out


def classify(csd_iso, narrative, today=None):
    """Return ('Upcoming'|'CSD passed, not started', 'in N wk'|'N wk ago').
    A passed CSD with a pre-construction narrative is the watch-list.
    """
    import math
    today = today or datetime.date.today()
    if not csd_iso:
        return ('Upcoming', 'TBC')
    d = datetime.datetime.strptime(csd_iso[:10], '%Y-%m-%d').date()
    wks = math.ceil((d - today).days / 7)
    if d > today:
        return ('Upcoming', f'in {wks} wk')
    return ('CSD passed, not started', f'{abs(wks)} wk ago')
