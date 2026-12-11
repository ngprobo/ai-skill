# Intelligent UI Cards — pola untuk prototipe HTML single-file

Sumber ide: pengumuman om-hui ("agents reply with cards you click, fill in and drag: timelines, cost estimates, forms, comparisons"). Tidak ada kode om-hui yang disalin.

## Skema
```js
// Balasan asisten (simulasi) = teks opsional + kartu
{ text: "Ini 3 opsi kelas merek", cards: [
  { id:"c1", type:"compare", title:"Pilih kelas",
    data:{ options:[{name:"Kelas 25",pros:["Pakaian"],cost:1800000},{name:"Kelas 35",pros:["Toko online"],cost:1800000}] },
    actions:["pick"] } ] }
```

## Renderer + dispatch berbasis indeks
```js
var _actions=[];
function act(kind,cardId,payload){ _actions.push({kind:kind,cardId:cardId,payload:payload}); return _actions.length-1; }
function doAction(i){ var a=_actions[i]; if(!a) return; sendMessage({role:"user",action:a.kind,card_id:a.cardId,payload:a.payload}); }
var R={
 timeline:function(c){ return c.data.items.map(function(m,k){ return '<div class="tl-item" draggable="true" data-k="'+k+'">'+(m.critical?'◆ ':'')+esc(m.name)+' · '+esc(m.date)+'</div>'; }).join(''); },
 form:function(c){ return c.data.fields.map(function(f){ return '<label>'+esc(f.label)+'<input name="'+esc(f.name)+'" '+(f.required?'required':'')+'></label>'; }).join('')+'<button onclick="submitForm('+act('submit',c.id,null)+',this)">Kirim</button>'; },
 compare:function(c){ return '<div class="cmp">'+c.data.options.map(function(o){ return '<div class="opt"><b>'+esc(o.name)+'</b><ul>'+o.pros.map(function(p){return '<li>'+esc(p)+'</li>';}).join('')+'</ul><button onclick="doAction('+act('pick',c.id,o.name)+')">Pilih</button></div>'; }).join('')+'</div>'; },
 estimate:function(c){ return c.data.lines.map(function(l,k){ return '<div>'+esc(l.name)+' <input type="range" min="'+l.min+'" max="'+l.max+'" value="'+l.qty+'" oninput="recalc(\''+c.id+'\')" data-k="'+k+'"> '+l.unit_cost+'</div>'; }).join('')+'<div class="total" id="tot-'+c.id+'"></div><small>Angka simulasi</small>'; },
 checklist:function(c){ return c.data.items.map(function(it,k){ return '<label><input type="checkbox" '+(it.done?'checked':'')+' onchange="doAction('+act('check',c.id,k)+')"> '+esc(it.text)+'</label>'; }).join(''); },
 approve:function(c){ setStatus('Needs you'); return '<p>'+esc(c.data.summary)+'</p>'+['Setujui','Ubah','Tolak'].map(function(b){ return '<button onclick="doAction('+act(b,c.id,null)+')">'+b+'</button>'; }).join(''); }
};
function renderCard(c){ var f=R[c.type]; return '<section class="card card-'+c.type+'"><h4>'+esc(c.title)+'</h4>'+(f?f(c):'')+'</section>'; }
function esc(s){ return String(s).replace(/[&<>"]/g,function(x){return {"&":"&amp;","<":"&lt;",">":"&gt;",'"':"&quot;"}[x];}); }
```
(`\'` di contoh `estimate` adalah escaping JS dalam string; untuk produksi pakai juga `act()`.)

## Status agen
`setStatus('Working'|'Needs you'|'Done')` → pill di header. Kartu `approve` → Needs you; setelah aksi → Working → Done.

## Contoh penerapan
| Prototipe | Kartu |
|---|---|
| ASSIST (CPI cockpit) | `approve` draft WSU sebelum kirim; `timeline` milestone CSD/CFD; `checklist` closeout gate |
| Flash Merek | `compare` kelas merek; `form` data pemohon; `estimate` biaya PNBP + jasa (simulasi) |
| Delivery assurance | `compare` RAG per pilar; `approve` eskalasi |

## Uji minimal
Setiap tipe kartu dirender, setiap tombol memicu `doAction`, tidak ada error di konsol, dan semua angka berlabel simulasi.
