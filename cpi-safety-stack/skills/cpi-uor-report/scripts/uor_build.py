"""CPI Kingpin UOR report helpers (v3, 20-Nov-2026).
refine_breakout -> pull_dccd_months -> compute_uor -> orphan_creators / build_appendix -> gsu_text -> render_pdf
v3: Incident Actions excluded by default; monthly bars one colour; gsu_text() writes the user's locked GSU wording.
"""
import json, io
import pandas as pd
import numpy as np

TARGET = 100.64
MN = {1:'Jan',2:'Feb',3:'Mar',4:'Apr',5:'May',6:'Jun',7:'Jul',8:'Aug',9:'Sep',10:'Oct',11:'Nov',12:'Dec'}
MONTH_FULL = {1:'January',2:'February',3:'March',4:'April',5:'May',6:'June',7:'July',8:'August',9:'September',10:'October',11:'November',12:'December'}
DCCD_MONTH = {m:f"{m:02d}-{MONTH_FULL[m]}" for m in range(1,13)}
DASH_ARN = 'arn:aws:quicksight:us-east-1:764946308314:dashboard/122776a7-9cfa-40a4-b029-f7461dcc82b0'
SHEET_ID = '122776a7-9cfa-40a4-b029-f7461dcc82b0_11383c8d-ae92-479e-aad7-52aa6bb26c99'
F_MONTH = '0d86a063-f74d-4383-9fd3-3c44c52cc099'
F_DEPT = '5fa10ea7-2924-4c40-a73b-cbe22e651634'
CLUSTER_MGRS = ['Ade Santoso','Alexia Chen','Clint Paget','Prasad Mahajan','Xiaoxun Zhu']
UNSAFE = ['Unsafe Act','Unsafe Condition']
POSITIVE = 'Positive Safety Observation'
EXCLUDED_TYPES = ['Incident Action']


def load_refined(path, year=2026):
    df = pd.read_excel(path)
    df['Date Created'] = pd.to_datetime(df['Date Created'], errors='coerce')
    df = df[(df['Category']=='Safety') & (df['Date Created'].dt.year==year) &
            (df['Project Region']=='APAC') &
            (df['Project Department'].astype(str).str.contains('Critical Projects Implementation', na=False)) &
            (~df['Type'].isin(EXCLUDED_TYPES))].copy()
    df['Month'] = df['Date Created'].dt.month
    df['U'] = df['Type'].isin(UNSAFE).astype(int)
    df['P'] = (df['Type']==POSITIVE).astype(int)
    return df


def refine_breakout(path, out_json, year=2026):
    df = load_refined(path, year)
    last = int(df['Month'].max())
    monthly = {m:{'obs':int((df['Month']==m).sum()),'unsafe':int(df.loc[df['Month']==m,'U'].sum()),
                  'positive':int(df.loc[df['Month']==m,'P'].sum())} for m in range(1,last+1)}
    creators = {}
    for pm, sub in df[df['Month']>=2].groupby('Created By'):
        r = {'Total':int(len(sub)),'U':int(sub['U'].sum()),'P':int(sub['P'].sum()),
             'projects':sorted(set(str(v)[:30] for v in sub['Project Name']))[:3]}
        for m in range(2,last+1):
            sm = sub[sub['Month']==m]
            r[str(m)] = [int(len(sm)), int(sm['U'].sum()), int(sm['P'].sum())]
        creators[pm] = r
    data = {'monthly':monthly,'creators':creators,'last_month':last,'n_rows':int(len(df)),
            'ytd':{'total':int(len(df)),'unsafe':int(df['U'].sum()),'positive':int(df['P'].sum())},
            'date_min':str(df['Date Created'].min())[:10],'date_max':str(df['Date Created'].max())[:10]}
    json.dump(data, open(out_json,'w'), default=str)
    return data


def dccd_kpis(result):
    vis = result['data']['dashboard_context']['visuals']
    return {v['chartTitle']:v['response'][1][0] for v in vis if v.get('visualType')=='KPI' and len(v['response'])>1}


def pull_dccd_months(get_dashboard_sheet, months):
    """Call inside run_python with tools=['get_dashboard_sheet'], timeout=120. Batch if >6 months."""
    out = {}
    f = lambda x: float(x) if x not in (None,'') else None
    for m in months:
        r = get_dashboard_sheet(dashboard_arn=DASH_ARN, sheet_id=SHEET_ID,
            filter_overrides={F_MONTH:[DCCD_MONTH[m]], F_DEPT:['Critical Projects Implementation']})
        k = dccd_kpis(r)
        out[m] = {'hours':f(k.get('Hours Worked')),'uo':f(k.get('UO Count')),'uor':f(k.get('UOR'))}
    return out


def compute_uor(monthly, dccd, months):
    monthly = {int(k):v for k,v in monthly.items()}; dccd = {int(k):v for k,v in dccd.items()}
    cu = ch = 0; series = {}; mismatch = []
    for m in months:
        u = int(dccd[m]['uo']); h = dccd[m]['hours']
        if int(monthly[m]['unsafe']) != u: mismatch.append((MN[m], monthly[m]['unsafe'], u))
        cu += u; ch += h
        series[MN[m]] = {'unsafe':u,'hours':h,'individual_uor':round(u*200000/h,1),'cumulative_uor':round(cu*200000/ch,1)}
    uor = cu*200000/ch
    months = list(months)
    feb = [MN[m] for m in months if m>=2]
    r = float(np.corrcoef([series[x]['hours'] for x in feb],[series[x]['individual_uor'] for x in feb])[0,1]) if len(feb)>2 else None
    return {'series':series,'tot_u':cu,'tot_h':round(ch),'uor':round(uor,1),'var':round((uor/TARGET-1)*100),
            'first':MN[months[0]],'last':MN[months[-1]],'mo2':feb,'r':round(r,2) if r is not None else None,'mismatch':mismatch}


def gsu_text(calc, snapshot_mmdd, cur_month_name=None, cur=None, provisional=None):
    """User's locked UOR GSU wording. cur = {'obs','unsafe','positive'} for the open month."""
    rng = f"{calc['first']}\u2013{calc['last']}"
    above = calc['uor'] >= TARGET
    s = (f"As of {snapshot_mmdd}: cumulative UOR is {calc['uor']} ({rng}), "
         f"{'above' if above else 'below'} the target of {TARGET} ({'+' if calc['var']>=0 else ''}{calc['var']}%).")
    if provisional:
        s += f" {provisional} is provisional while its man-hours reconcile."
    if above:
        s += (f" The projected EOY performance is to remain above {TARGET} with CPI sustaining proactive safety reporting "
              f"through consistent PM and Cluster Manager observations across APJC.")
    else:
        s += " {PATH_TO_GREEN: mechanism + confidence level, per the GSU SOP}"
    s += f" YTD, {calc['tot_u']} unsafe observation logged across {calc['tot_h']:,} man-hours ({rng})"
    if cur and cur_month_name:
        s += f" with {cur_month_name} to date adds {cur['obs']} ({cur['unsafe']} unsafe / {cur['positive']} positive) observations."
    else:
        s += "."
    return s


def orphan_creators(creators, cpi_pms, cluster_mgrs=CLUSTER_MGRS):
    known = set(cpi_pms) | set(cluster_mgrs)
    rows = [(n, v['Total'], v['U'], v['P'], '; '.join(v.get('projects',[]))) for n,v in creators.items() if n not in known]
    return sorted(rows, key=lambda r:-r[1])


def build_appendix(creators, cpi_pms, last_month, cluster_mgrs=CLUSTER_MGRS):
    months = list(range(2, last_month+1))
    def build(names):
        out = []
        for n in names:
            a = creators.get(n) or {}
            r = {'Name':n,'Total':int(a.get('Total',0)),'U':int(a.get('U',0)),'P':int(a.get('P',0))}
            for m in months: r[m] = tuple(a.get(str(m), [0,0,0]))
            out.append(r)
        return sorted(out, key=lambda r:-r['Total'])
    return {'months':months,'cols':[MN[m] for m in months],'a':build(cpi_pms),'b':build(cluster_mgrs),
            'zero':[n for n in cpi_pms if not (creators.get(n) or {}).get('Total')]}


def _svg_cum(series, provisional=None):
    mo = list(series.keys()); cum = [series[m]['cumulative_uor'] for m in mo]
    cw,chh,pl,pr,pt,pb = 560,220,50,40,20,40; plw=cw-pl-pr; plh=chh-pt-pb; ymax = max(200, max(cum)*1.2)
    sy = lambda v: pt+plh-v/ymax*plh
    g = [f'<svg xmlns="http://www.w3.org/2000/svg" width="{cw}" height="{chh}"><rect width="{cw}" height="{chh}" fill="white"/>']
    for gv in range(50,int(ymax)+1,50):
        g.append(f'<line x1="{pl}" y1="{sy(gv)}" x2="{cw-pr}" y2="{sy(gv)}" stroke="#eee"/><text x="{pl-5}" y="{sy(gv)+4}" text-anchor="end" font-family="Helvetica" font-size="9" fill="#666">{gv}</text>')
    g.append(f'<line x1="{pl}" y1="{sy(TARGET)}" x2="{cw-pr}" y2="{sy(TARGET)}" stroke="#E74C3C" stroke-width="1.5" stroke-dasharray="5,3"/><text x="{cw-pr+3}" y="{sy(TARGET)+4}" font-family="Helvetica" font-size="8" fill="#E74C3C">Tgt</text>')
    pts = [(pl+i*plw/max(1,len(mo)-1), sy(cum[i])) for i in range(len(mo))]
    solid = pts[:-1] if provisional == mo[-1] else pts
    g.append('<polyline points="'+' '.join(f'{x},{y}' for x,y in solid)+'" fill="none" stroke="#27AE60" stroke-width="2.5"/>')
    if provisional == mo[-1] and len(pts)>1:
        g.append(f'<line x1="{pts[-2][0]}" y1="{pts[-2][1]}" x2="{pts[-1][0]}" y2="{pts[-1][1]}" stroke="#D4AC0D" stroke-width="2.5" stroke-dasharray="4,3"/>')
    for i,(x,y) in enumerate(pts):
        pv = mo[i]==provisional; col = '#D4AC0D' if pv else '#27AE60'
        g.append(f'<circle cx="{x}" cy="{y}" r="4" fill="{col}"/><text x="{x}" y="{y-10}" text-anchor="middle" font-family="Helvetica" font-size="9" font-weight="bold" fill="#1B2631">{cum[i]}{"*" if pv else ""}</text><text x="{x}" y="{chh-10}" text-anchor="middle" font-family="Helvetica" font-size="10" fill="#333">{mo[i]}</text>')
    g.append('</svg>'); return ''.join(g)


def _svg_dual(series, mo2, provisional=None, um=300, hhi=90000):
    """All bars one green (user rule). Only a user-agreed provisional month gets the amber hatch."""
    iv = [series[m]['individual_uor'] for m in mo2]; hr = [series[m]['hours'] for m in mo2]
    um = max(um, max(iv)*1.15); hhi = max(hhi, max(hr)*1.1)
    cw,chh,pl,pr,pt,pb = 560,250,52,60,24,42; plw=cw-pl-pr; plh=chh-pt-pb
    sU = lambda v: pt+plh-v/um*plh; sH = lambda v: pt+plh-v/hhi*plh
    g = [f'<svg xmlns="http://www.w3.org/2000/svg" width="{cw}" height="{chh}"><rect width="{cw}" height="{chh}" fill="white"/>',
         '<defs><pattern id="h" width="6" height="6" patternUnits="userSpaceOnUse" patternTransform="rotate(45)"><rect width="6" height="6" fill="#D4AC0D"/><line x1="0" y1="0" x2="0" y2="6" stroke="#1B2631" stroke-width="1.5"/></pattern></defs>']
    for k in range(1,7):
        y = sU(um*k/6)
        g.append(f'<line x1="{pl}" y1="{y}" x2="{cw-pr}" y2="{y}" stroke="#eee"/><text x="{pl-5}" y="{y+4}" text-anchor="end" font-family="Helvetica" font-size="9" fill="#666">{int(um*k/6)}</text><text x="{cw-pr+6}" y="{y+4}" font-family="Helvetica" font-size="8" fill="#2E86C1">{int(hhi*k/6)//1000}k</text>')
    g.append(f'<text x="{pl-5}" y="12" text-anchor="end" font-family="Helvetica" font-size="8" fill="#666">UOR</text><text x="{cw-pr+6}" y="12" font-family="Helvetica" font-size="8" fill="#2E86C1">Hours</text>')
    ba = plw/len(mo2); bw = ba*0.5
    for i,m in enumerate(mo2):
        x = pl+i*ba+ba*0.25; pv = m==provisional
        fill = 'url(#h)' if pv else '#27AE60'
        g.append(f'<rect x="{x}" y="{sU(iv[i])}" width="{bw}" height="{sU(0)-sU(iv[i])}" fill="{fill}" rx="2"/><text x="{x+bw/2}" y="{sU(iv[i])-5}" text-anchor="middle" font-family="Helvetica" font-size="8.5" font-weight="bold" fill="#1B2631">{iv[i]}{"*" if pv else ""}</text><text x="{x+bw/2}" y="{chh-10}" text-anchor="middle" font-family="Helvetica" font-size="10" fill="#333">{m}</text>')
    g.append(f'<line x1="{pl}" y1="{sU(TARGET)}" x2="{cw-pr}" y2="{sU(TARGET)}" stroke="#E74C3C" stroke-width="1.5" stroke-dasharray="5,3"/><text x="{cw-pr+6}" y="{sU(TARGET)+14}" font-family="Helvetica" font-size="7.5" fill="#E74C3C">Tgt</text>')
    hp = [(pl+i*ba+ba*0.25+bw/2, sH(hr[i])) for i in range(len(mo2))]
    g.append('<polyline points="'+' '.join(f'{x},{y}' for x,y in hp)+'" fill="none" stroke="#2E86C1" stroke-width="2"/>')
    for i,(x,y) in enumerate(hp):
        g.append(f'<circle cx="{x}" cy="{y}" r="3" fill="#2E86C1"/><text x="{x}" y="{y-7}" text-anchor="middle" font-family="Helvetica" font-size="7.5" fill="#2E86C1">{int(hr[i])//1000}k</text>')
    g.append('</svg>'); return ''.join(g)


def render_pdf(doc_path, rd):
    """rd keys: pull_label ('20-Nov-2026'), dccd_label, calc (compute_uor), appendix (build_appendix),
    gsu (text from gsu_text), provisional (month label or None), roster_note (str)."""
    from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle, PageBreak, Image as RLImage
    from reportlab.lib.pagesizes import LETTER
    from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
    from reportlab.lib.units import inch
    from reportlab.lib.colors import HexColor, white
    import resvg_py
    st = getSampleStyleSheet()
    def mk(n, base='Normal', **kw):
        if n not in st.byName: st.add(ParagraphStyle(n, parent=st[base], **kw))
    ORANGE=HexColor('#E67E22'); GREENB=HexColor('#27AE60'); DARK=HexColor('#1B2631'); GRAY=HexColor('#5D6D7E')
    mk('T2','Title',fontSize=16,leading=20,textColor=ORANGE,fontName='Helvetica-Bold',spaceAfter=4)
    mk('Sub',fontSize=9,leading=12,textColor=GRAY,spaceAfter=12)
    mk('SH','Heading2',fontSize=13,leading=16,textColor=DARK,fontName='Helvetica-Bold',spaceBefore=12,spaceAfter=6)
    mk('note',fontSize=7.5,leading=10,textColor=GRAY)
    mk('gb',fontSize=9.5,leading=13,textColor=DARK,backColor=HexColor('#D5F5E3'),borderColor=GREENB,borderWidth=1,borderPadding=8)
    mk('ban',fontSize=9,leading=12,textColor=DARK,backColor=HexColor('#FEF9E7'),borderColor=HexColor('#D4AC0D'),borderWidth=1,borderPadding=8)
    mk('hdrw',fontSize=7.5,leading=9,textColor=white,fontName='Helvetica-Bold')
    mk('hdrc',fontSize=7,leading=8.5,textColor=white,fontName='Helvetica-Bold',alignment=1)
    mk('cellc',fontSize=7,leading=8.5,textColor=DARK,alignment=1); mk('cellsm',fontSize=7,leading=8.5,textColor=DARK)
    c = rd['calc']; ser = c['series']; pv = rd.get('provisional'); usable = LETTER[0]-1.2*inch
    img = lambda svg,h: RLImage(io.BytesIO(resvg_py.svg_to_bytes(svg_string=svg,zoom=2)),width=5.8*inch,height=h*inch)
    rng = f"{c['first']}\u2013{c['last']}"; star = '*' if pv else ''
    kt = Table([[f'{TARGET}', f"{c['uor']}", f"{'+' if c['var']>=0 else ''}{c['var']}%"],['Target', f"Cumulative UOR ({rng}{star})", 'vs Target']],
               colWidths=[usable/3]*3, rowHeights=[0.5*inch,0.3*inch])
    kt.setStyle(TableStyle([('ALIGN',(0,0),(-1,-1),'CENTER'),('VALIGN',(0,0),(-1,0),'MIDDLE'),('VALIGN',(0,1),(-1,1),'TOP'),
        ('FONTNAME',(0,0),(-1,0),'Helvetica-Bold'),('FONTSIZE',(0,0),(-1,0),22),('FONTSIZE',(0,1),(-1,1),9),
        ('TEXTCOLOR',(1,0),(2,0),GREENB),('TEXTCOLOR',(0,1),(-1,1),GRAY),('LINEBELOW',(0,1),(-1,1),0.5,HexColor('#DEE2E6'))]))
    s = [Paragraph('CPI APJC Kingpin Safety Report \u2014 Observations &amp; UOR (YTD)', st['T2']),
         Paragraph(f"Goal #1115956 \u00b7 Unsafe Observation Rate \u00b7 Region APJC / Dept Critical Projects Implementation \u00b7 <b>Observations pulled from Procore {rd['pull_label']}; man-hours &amp; UOR per DCCD dashboard {rd['dccd_label']}</b>", st['Sub']),
         Paragraph('<b>GOAL STATUS UPDATE \u2014 #1115956 Unsafe Observation Rate</b><br/><br/>'+rd['gsu'].replace('&','&amp;'), st['gb']), Spacer(1,10), kt, Spacer(1,14),
         Paragraph(f"<b>Part 1 \u2014 Cumulative UOR vs Target ({rng})</b>", st['SH']), img(_svg_cum(ser, pv), 2.3),
         Paragraph(f"Cumulative UOR = cumulative unsafe \u00d7 200,000 \u00f7 cumulative hours ({c['tot_u']} unsafe / {c['tot_h']:,} hrs).{(' *'+pv+' provisional.') if pv else ''} Source: DCCD dashboard ({rd['dccd_label']}) \u00b7 Procore CPI Observations breakout ({rd['pull_label']}).", st['note']),
         PageBreak(), Paragraph(f"<b>Part 2 \u2014 Individual Monthly UOR vs Hours Worked ({c['mo2'][0]}\u2013{c['mo2'][-1]})</b>", st['SH']),
         img(_svg_dual(ser, c['mo2'], pv), 2.6),
         Paragraph(f"Bars = individual monthly UOR (left axis); blue line = Hours Worked (right axis). The goal is measured on the cumulative UOR (Part 1). Hours\u2194UOR correlation this cycle: r = {c['r']}. January omitted (ramp-up). Source: DCCD dashboard ({rd['dccd_label']}).", st['note']),
         PageBreak(),
         Paragraph('<b>Appendix A &amp; B show OVERALL observation counts (Unsafe + Positive), NOT only Unsafe.</b> Subtotal rows split each month into <font color="#C0392B">Unsafe</font> (Unsafe Act + Unsafe Condition) and <font color="#1E8449">Positive</font>. Incident Actions are not observations and are excluded.', st['ban']),
         Spacer(1,6), Paragraph(f"Source: refined Observation dataset, data pull {rd['pull_label']}. January excluded from appendix columns; included in the cumulative headline. {rd.get('roster_note','')}", st['note'])]
    ap = rd['appendix']; months = ap['months']; cols = ap['cols']; short = rd['pull_label'][:6]
    def tbl(rows, title):
        hdr = [Paragraph('Name',st['hdrw'])]+[Paragraph(m,st['hdrc']) for m in cols]+[Paragraph(f'Total Obs<br/>(as of {short})',st['hdrc']),Paragraph('Unsafe',st['hdrc']),Paragraph('Positive',st['hdrc'])]
        data = [hdr]+[[Paragraph(r['Name'],st['cellsm'])]+[Paragraph(str(r[m][0]) if r[m][0] else '\u2013',st['cellc']) for m in months]
                      +[Paragraph(f"<b>{r['Total']}</b>",st['cellc']),Paragraph(str(r['U']),st['cellc']),Paragraph(str(r['P']),st['cellc'])] for r in rows]
        n = len(data)
        tot=[sum(r[m][0] for r in rows) for m in months]; tu=[sum(r[m][1] for r in rows) for m in months]; tp=[sum(r[m][2] for r in rows) for m in months]
        T_,U_,P_ = sum(r['Total'] for r in rows), sum(r['U'] for r in rows), sum(r['P'] for r in rows)
        data.append([Paragraph('<b>Subtotal \u2014 all observations</b>',st['cellsm'])]+[Paragraph(f'<b>{v}</b>',st['cellc']) for v in tot]+[Paragraph(f'<b>{T_}</b>',st['cellc']),Paragraph(f'<b>{U_}</b>',st['cellc']),Paragraph(f'<b>{P_}</b>',st['cellc'])])
        data.append([Paragraph('<font color="#C0392B">of which Unsafe</font>',st['cellsm'])]+[Paragraph(f'<font color="#C0392B">{v}</font>',st['cellc']) for v in tu]+[Paragraph('',st['cellc'])]*3)
        data.append([Paragraph('<font color="#1E8449">of which Positive</font>',st['cellsm'])]+[Paragraph(f'<font color="#1E8449">{v}</font>',st['cellc']) for v in tp]+[Paragraph('',st['cellc'])]*3)
        nw=1.55*inch; tw=0.6*inch; sw=0.48*inch; mw=(usable-nw-tw-2*sw)/len(cols)
        t = Table(data, colWidths=[nw]+[mw]*len(cols)+[tw,sw,sw], repeatRows=1)
        t.setStyle(TableStyle([('BACKGROUND',(0,0),(-1,0),HexColor('#2C3E50')),('ROWBACKGROUNDS',(0,1),(-1,n-1),[white,HexColor('#F8F9FA')]),
            ('GRID',(0,0),(-1,-1),0.3,HexColor('#DEE2E6')),('VALIGN',(0,0),(-1,-1),'MIDDLE'),
            ('TOPPADDING',(0,0),(-1,-1),2),('BOTTOMPADDING',(0,0),(-1,-1),2),('LEFTPADDING',(0,0),(-1,-1),2),('RIGHTPADDING',(0,0),(-1,-1),2),
            ('BACKGROUND',(0,n),(-1,n),HexColor('#E5E8E8')),('LINEABOVE',(0,n),(-1,n),1,HexColor('#2C3E50'))]))
        s.extend([Paragraph(f'<b>{title}</b>',st['SH']), t, Spacer(1,8)])
        return (T_,U_,P_)
    sa = tbl(ap['a'], 'Appendix A \u2014 CPI PM Observations Created by Month')
    sb = tbl(ap['b'], 'Appendix B \u2014 Cluster Manager Observations Created by Month')
    SimpleDocTemplate(doc_path, pagesize=LETTER, leftMargin=0.6*inch, rightMargin=0.6*inch, topMargin=0.6*inch, bottomMargin=0.6*inch).build(s)
    return {'path':doc_path,'subtotal_a':sa,'subtotal_b':sb}
