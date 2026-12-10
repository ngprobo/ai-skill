// build_safety_review.js - CPI APJC monthly Safety Review (layout locked to the Sep-2026 review)
// HOW TO RUN: read this file with file_read and pass its full text as the `code` argument of run_javascript.
// (run_javascript `file=` cannot see skill files and eval() is blocked in the sandbox.)
// Before running: write WORKSPACE_DIR/<reviewFile> (default review_data.json) and artifacts/award_2027.png.
// Optionally set session.reviewFile = 'review_data_<mon>.json' in an earlier run_javascript call.
//
// review_data.json schema:
// { month:'November 2026', mon:'Nov', asof:'20 Nov 2026', theme:'...',
//   exec:'html with <b>..</b> for green bold figures',
//   score:[[goal,metric,actual,target,variance,'GREEN|YELLOW|RED'] x6 in locked order],
//   uor_note:'html', uor_ital:'text', obs_src:'text',
//   obs:[{tag,title,what,why,lesson,pm} x5], recog:{title,text,pm},
//   award:{pm,region,cite}, va_text:'html', va_tiles:[[value,label] x5],
//   watch:[[site,project,pm,csd,status],...], watch_title:'optional heading', va_note:'text',
//   dash_status:'text', dash_bullets:[...], oneThing_title:'TEXT', oneThing:'text', asks:[...] }
const fs=require('fs');
const {Document,Packer,Paragraph,TextRun,Table,TableRow,TableCell,WidthType,ImageRun,AlignmentType,BorderStyle,ShadingType,Footer,PageNumber}=require('docx');
const DATA=(typeof session!=='undefined'&&session.reviewFile)||'review_data.json';
const D=JSON.parse(fs.readFileSync(WORKSPACE_DIR+'/'+DATA,'utf8'));
const NAVY='1B3A5C',ORANGE='E67E22',GREEN='1E8449',GRAY='5D6D7E',GOLD='D4AC0D',F='Calibri';
const R=(s,o={})=>new TextRun({text:s,font:F,size:21,...o});
const rich=(s,o={})=>s.split(/(<b>.*?<\/b>)/).filter(Boolean).map(p=>p.startsWith('<b>')?R(p.slice(3,-4),{bold:true,color:GREEN,...o}):R(p,o));
const P=(ch,opt={})=>new Paragraph({children:Array.isArray(ch)?ch:[ch],spacing:{after:110},...opt});
const H1=s=>new Paragraph({children:[R(s,{bold:true,size:30,color:NAVY})],spacing:{before:300,after:140},border:{bottom:{style:BorderStyle.SINGLE,size:8,color:ORANGE,space:4}}});
const H2=s=>P([R(s,{bold:true,size:24,color:NAVY})],{spacing:{before:180,after:90}});
const lab=(l,s)=>P([R(l+' ',{bold:true}),R(s)]);
const grid={style:BorderStyle.SINGLE,size:4,color:'D5D8DC'};
const C=(ch,o={})=>new TableCell({children:Array.isArray(ch)?ch:[ch],margins:{top:70,bottom:70,left:100,right:100},
  shading:o.fill?{type:ShadingType.CLEAR,fill:o.fill,color:'auto'}:undefined,borders:{top:grid,bottom:grid,left:grid,right:grid},
  width:o.w?{size:o.w,type:WidthType.DXA}:undefined,verticalAlign:'center'});
const box=(fill,border,children)=>new Table({width:{size:100,type:WidthType.PERCENTAGE},rows:[new TableRow({children:[new TableCell({
  children,margins:{top:160,bottom:160,left:220,right:220},shading:{type:ShadingType.CLEAR,fill,color:'auto'},
  borders:{top:{style:BorderStyle.SINGLE,size:10,color:border},bottom:{style:BorderStyle.SINGLE,size:10,color:border},left:{style:BorderStyle.SINGLE,size:24,color:border},right:{style:BorderStyle.SINGLE,size:10,color:border}}})]})]});
const hdrRow=(hs,ws)=>new TableRow({tableHeader:true,children:hs.map((h,i)=>C(P([R(h,{bold:true,color:'FFFFFF',size:19})],{spacing:{after:0}}),{fill:NAVY,w:ws[i]}))});
const ch=[];
ch.push(P([R('CPI APJC · SAFETY REVIEW',{bold:true,size:22,color:ORANGE})],{spacing:{after:60}}));
ch.push(P([R(`${D.month} — ${D.theme}`,{bold:true,size:40,color:NAVY})],{spacing:{after:60}}));
ch.push(P([R('Kingpin Safety Goals · Key Metrics · Proactive Observations · Unified Dashboard Roadmap',{color:GRAY})],{spacing:{after:40}}));
ch.push(P([R(`Amazon Confidential · Owner: CPI APJC · Data as of ${D.asof} (Procore / DCCD)`,{italics:true,size:18,color:GRAY})],{spacing:{after:160}}));
ch.push(H1('Executive Summary')); ch.push(P(rich(D.exec)));
ch.push(H1('Kingpin Safety Scorecard'));
const sw=[1100,3300,1300,1200,1100,1100], sF={GREEN:'D5F5E3',YELLOW:'FEF5E7',RED:'FADBD8'}, sC={GREEN:GREEN,YELLOW:'B9770E',RED:'C0392B'};
ch.push(new Table({width:{size:100,type:WidthType.PERCENTAGE},columnWidths:sw,rows:[hdrRow(['Goal','Metric',`${D.mon} Actual`,'Target','Variance','Status'],sw),
 ...D.score.map((r,ri)=>new TableRow({children:r.map((v,i)=>C(P([R(v,{bold:(i===1||i===2||i===5),size:19,color:i===5?sC[v]:(i===2?GREEN:'1B2631')})],{spacing:{after:0},alignment:i>=2?AlignmentType.CENTER:AlignmentType.LEFT}),{fill:i===5?sF[v]:(ri%2?'F8F9FA':'FFFFFF'),w:sw[i]}))}))]}));
ch.push(H2('UOR basis & source note')); ch.push(P(rich(D.uor_note))); ch.push(P([R(D.uor_ital,{italics:true,size:19,color:GRAY})]));
ch.push(H1(`Key Safety Observations — ${D.month.split(' ')[0]}`));
ch.push(P([R('Proactive hazards caught and corrected by CPI Project Managers before anyone was hurt. Each entry: what happened → why it matters → lesson for your site, with recognition to the PM who raised it.',{italics:true,color:GRAY})]));
ch.push(H2('How these were selected'));
ch.push(P([R('Selection is data-driven and runs in two steps. '),R('Step 1 — region representation:',{bold:true}),R(' each APJC region gets a fixed slot quota so the review is not dominated by the highest-volume sites — North Asia 2, SEA 1, India 1, Australia 1 (5 total). '),R('Step 2 — score within each region:',{bold:true}),R(" the hazard observations in that region are ranked by a three-component score computed from Procore fields, and the top-scoring ones fill the region's slots.")]));
const cw=[1900,5900,1200];
const comp=[['Potential Severity','Observation Potential Severity tier (Tier 1 High → Tier 4 No-risk), read directly from the field. Higher risk = more worth sharing.','60%'],['Hazard trend','Hazard category weighted 10% YTD frequency + 90% Tier-1 share — emphasises hazards that, when they occur, tend to be high-severity.','20%'],['Action quality','Whether a permanent control (eliminate / substitute / engineer) was applied, not just an on-the-spot fix.','20%']];
ch.push(new Table({width:{size:100,type:WidthType.PERCENTAGE},columnWidths:cw,rows:[hdrRow(['Component','What it measures (from Procore field)','Weight'],cw),...comp.map(r=>new TableRow({children:r.map((v,i)=>C(P([R(v,{bold:i!==1,size:19})],{spacing:{after:0},alignment:i===2?AlignmentType.CENTER:AlignmentType.LEFT}),{w:cw[i]}))}))]}));
ch.push(P([R('No severity gate is applied — scoring is pure three-component. Positive observations never fill a hazard slot; the best Positive of the month is shown separately as Recognition. Observed facts and recorded actions below are taken from the Procore observation description — not inferred. '+D.obs_src,{italics:true,size:19,color:GRAY})],{spacing:{before:100,after:160}}));
for(const o of D.obs){
 ch.push(P([R(o.tag,{bold:true,size:19,color:ORANGE})],{spacing:{before:200,after:40}}));
 ch.push(P([R(o.title,{bold:true,size:25,color:NAVY})],{spacing:{after:80}}));
 ch.push(lab('What happened:',o.what)); ch.push(lab('Why it matters:',o.why)); ch.push(lab('Lesson for your site:',o.lesson));
 ch.push(P([R('★ Recognition: '+o.pm,{bold:true,color:GOLD})]));
}
ch.push(box('FEF9E7',GOLD,[P([R('RECOGNITION · POSITIVE SAFETY OBSERVATION (separate from the five hazard picks)',{bold:true,size:18,color:GOLD})],{spacing:{after:80}}),P([R(D.recog.title+' ',{bold:true}),R(D.recog.text)],{spacing:{after:80}}),P([R('★ '+D.recog.pm,{bold:true,color:GOLD})],{spacing:{after:0}})]));
const imgPath=WORKSPACE_DIR+'/artifacts/award_2027.png';
ch.push(P([R(`CPI PM of the Month — ${D.month}`,{bold:true,size:28,color:NAVY})],{alignment:AlignmentType.CENTER,spacing:{before:320,after:120}}));
const awardKids=[];
if(fs.existsSync(imgPath)) awardKids.push(new Paragraph({alignment:AlignmentType.CENTER,spacing:{after:140},children:[new ImageRun({data:fs.readFileSync(imgPath),transformation:{width:240,height:60},type:'png'})]}));
awardKids.push(P([R(D.award.pm,{bold:true,size:30})],{alignment:AlignmentType.CENTER,spacing:{after:30}}),P([R(D.award.region,{color:GRAY})],{alignment:AlignmentType.CENTER,spacing:{after:120}}),
 P([R(D.award.cite)],{alignment:AlignmentType.CENTER,spacing:{after:90}}),P([R('Awarded through Phone Tool: CPI PM of the Month · Safety Observer Award',{italics:true,size:18,color:GRAY})],{alignment:AlignmentType.CENTER,spacing:{after:0}}));
ch.push(box('FEF9E7',GOLD,awardKids));
ch.push(H1('Vendor Audit Coverage — Goal #1061688')); ch.push(P(rich(D.va_text)));
ch.push(new Table({width:{size:100,type:WidthType.PERCENTAGE},rows:[new TableRow({children:D.va_tiles.map((t,i)=>C([P([R(t[0],{bold:true,size:30,color:i===1?GREEN:NAVY})],{alignment:AlignmentType.CENTER,spacing:{after:0}}),P([R(t[1],{size:16,color:GRAY})],{alignment:AlignmentType.CENTER,spacing:{after:0}})],{fill:'F8F9FA'}))})]}));
ch.push(H2(D.watch_title||'Watch-list — audit to be initiated (Regional Safety follow-up)'));
const ww=[1000,2900,1600,1000,2500];
if(D.watch&&D.watch.length){
 ch.push(new Table({width:{size:100,type:WidthType.PERCENTAGE},columnWidths:ww,rows:[hdrRow(['Site','Project','CPI PM','CSD','Status'],ww),...D.watch.map(r=>new TableRow({children:r.map((v,i)=>C(P([R(v,{bold:i===0,size:19})],{spacing:{after:0}}),{w:ww[i]}))}))]}));
} else { ch.push(P([R('No projects on the watch-list this month.',{italics:true,color:GRAY})])); }
ch.push(P([R('')],{spacing:{after:60}}));
ch.push(box('F4F6F7',GRAY,[P([R('CLASSIFICATION NOTE — forward-looking call',{bold:true,size:18,color:GRAY})],{spacing:{after:80}}),P([R(D.va_note,{size:20})],{spacing:{after:0}})]));
ch.push(H1('Forward Look & Asks')); ch.push(H2('CPI Unified Safety Dashboard')); ch.push(P([R(D.dash_status)]));
for(const b of D.dash_bullets) ch.push(P([R('•  '+b)],{indent:{left:300},spacing:{after:50}}));
ch.push(H2('The one thing to take to your next shift'));
ch.push(box('FDEBD0',ORANGE,[P([R(D.oneThing_title,{bold:true,size:20,color:ORANGE})],{spacing:{after:80}}),P([R(D.oneThing)],{spacing:{after:0}})]));
ch.push(H2('Open asks for Regional Safety'));
for(const a of D.asks) ch.push(P([R('•  '+a)],{indent:{left:300},spacing:{after:60}}));
const footer=new Footer({children:[new Paragraph({alignment:AlignmentType.CENTER,children:[R(`CPI APJC Safety Review · ${D.month} · Amazon Confidential — Page `,{size:16,color:GRAY}),new TextRun({children:[PageNumber.CURRENT],font:F,size:16,color:GRAY}),R(' of ',{size:16,color:GRAY}),new TextRun({children:[PageNumber.TOTAL_PAGES],font:F,size:16,color:GRAY})]})]});
const doc=new Document({sections:[{properties:{page:{margin:{top:900,bottom:900,left:1000,right:1000}}},footers:{default:footer},children:ch}]});
const out=WORKSPACE_DIR+`/artifacts/CPI APJC Safety Review — ${D.month}.docx`;
Packer.toBuffer(doc).then(b=>{fs.writeFileSync(out,b);console.log('built',out)});
