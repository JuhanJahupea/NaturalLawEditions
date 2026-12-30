// Shared viewer for every edition in catalogue.json: viewer/?ed=<edition id>#<unit id>
// Everything edition-specific (labels, layers, families, citations) comes from the edition's manifest.
const $=id=>document.getElementById(id);
const esc=s=>String(s??'').replace(/[&<>"]/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;'}[c]));
const fill=(t,o)=>String(t??'').replace(/\{(\w+)\}/g,(m,k)=>o[k]??'');
const QS=new URLSearchParams(location.search);
let VIEW=['list','skeleton'].includes(QS.get('view'))?QS.get('view'):'text',LTAB='out',LCH=QS.get('ch')||'',SKTO=QS.get('to')||'';
const SK=[];   // skeleton maps of this edition (catalogue.json skeletons): {to, path, fam, d}
let TP=null,CAT=null,ED='',BASE='',M=null,V={},RU={},DIVS={},TITLES={},FAMS=[],FAMI={},FN={},FB={},st={};
const LAYS=[],LAY={},MAN={},GL={};
// variants layers: any number (VLAYS, in the manifest's order); each item, and each mark through its item's id (data-v), is tied
// to its own layer (VL: item id -> layer; VIT: item id -> item). LAY.variants is the first, for the code that names one.
const VLAYS=[],VL={},VIT={};
const LANG={fr:'French',la:'Latin',grc:'Greek',en:'English',it:'Italian',es:'Spanish',de:'German',nl:'Dutch',pt:'Portuguese',he:'Hebrew'};
const SEC=[],ROWS=[],byId={},rowsBySec={},CH=[],chOf={},IN={},INROWS=[];
function save(){try{localStorage.setItem('nle:'+ED,JSON.stringify({src:st.src,pos:st.pos,att:st.att,layers:st.layers,widths:st.widths,fams:st.fams,boff:st.boff,chap:st.chap,sel:st.sel,fold:st.fold,focus:st.focus}))}catch(e){}}
async function getJSON(u){const r=await fetch(u);if(!r.ok)throw new Error(u+' ('+r.status+')');return r.json()}
function fail(h){$('page').innerHTML=`<div class="msg">${h}</div>`}
const edEntry=id=>CAT.editions.find(e=>e.id===id);
// options: parts of the interface the reader hides, and theme and text size, for every edition (localStorage nle:ui).
// The html element carries nx-<key> for each hidden part and sz-<size>; CSS in index.html does the rest.
const UI=(()=>{try{const u=JSON.parse(localStorage.getItem('nle:ui')||'{}');return u&&typeof u==='object'?u:{}}catch(e){return {}}})();UI.hide=Array.isArray(UI.hide)?UI.hide.filter(k=>k!=='tf'):[];
const hid=k=>UI.hide.includes(k);
const narrowR=()=>innerWidth<=760||hid('rail'),narrowP=()=>innerWidth<=1100||hid('panel');
function applyUI(){const h=document.documentElement;[...h.classList].filter(c=>/^(nx|sz)-/.test(c)).forEach(c=>h.classList.remove(c));UI.hide.forEach(k=>h.classList.add('nx-'+k));if(UI.size&&UI.size!=='m')h.classList.add('sz-'+UI.size);
 if(UI.theme==='light'||UI.theme==='dark')h.dataset.theme=UI.theme;else delete h.dataset.theme}
applyUI();
const saveUI=()=>{try{localStorage.setItem('nle:ui',JSON.stringify(UI))}catch(e){}};
const prepMan=m=>(m._divs=Object.fromEntries(m.divisions.map(d=>[d.key,d])),m);

// ---------- loading ----------
async function load(){
 fail('Loading…');
 CAT=await getJSON('../catalogue.json');
 ED=QS.get('ed')||(CAT.editions.length===1?CAT.editions[0].id:'');
 edMenu();
 const E=edEntry(ED);
 if(!E){fail('Choose an edition:'+CAT.editions.map(e=>`<a href="?ed=${encodeURIComponent(e.id)}">${esc(e.author)}, ${esc(e.short||e.title)}</a>`).join(''));return false}
 BASE='../'+E.path;
 SK.push(...(CAT.skeletons||[]).filter(x=>x.from===ED&&x.blocks).map(x=>({to:x.to,path:'../'+x.path.replace(/\.json$/,'.view.json'),fam:'',d:null})));
 M=prepMan(await getJSON(BASE+'edition.json'));V=M.viewer||{};RU=M.reuse||{};MAN[ED]=M;
 const out=(CAT.reuse||[]).filter(t=>t.from===ED),inc=(CAT.reuse||[]).filter(t=>(t.to===ED||t.repeats===ED)&&t.from!==ED),files=M.layers.filter(l=>l.file);
 const linked=[...new Set([...inc.map(t=>t.from),...out.map(t=>t.to),...out.map(t=>t.repeats)])].filter(id=>id&&id!==ED&&edEntry(id));
 const got=await Promise.all([getJSON(BASE+M.text),...files.map(l=>getJSON(BASE+l.file)),...out.map(t=>getJSON('../'+t.path)),...inc.map(t=>getJSON('../'+t.path)),
  ...linked.map(id=>getJSON('../'+edEntry(id).path+'edition.json'))]);
 let k=1;const T=got[0],data={};files.forEach(l=>data[l.id]=got[k++]);const outT=out.map(()=>got[k++]),incT=inc.map(()=>got[k++]);linked.forEach(id=>MAN[id]=prepMan(got[k++]));
 // ?asbuilt=1: the tables as the working edition built them, with the rows a later pass replaced and without the rows of passes/additions.json (for tools/check_edition.js)
 if(QS.get('asbuilt'))for(let i=0;i<outT.length;i++){const a=outT[i].addedSteps;if(outT[i].pass)outT[i]=await getJSON(BASE+'provenance/superseded/'+ED+'__'+outT[i].to+'.json').catch(()=>({to:outT[i].to,rows:[]}));else if(a)outT[i]=Object.assign({},outT[i],{rows:outT[i].rows.filter(r=>!a.includes(r.step))})}
 if(M.titlePage)TP=await getJSON(BASE+M.titlePage).catch(()=>null);
 build(T,data,outT,incT);return true}
// a page's scan link: the volume's own template (volumes.<vol>.pageLink) or the edition's
const pageLink=p=>{const vol=(V.volumes||{})[p.vol]||{},u=vol.pageLink||(V.pageLink&&V.pageLink.url);return u?fill(u,Object.assign({},vol,p)):''};
function famColors(fams){const L=fams.map(f=>`--f${f.key}:${f.color}`).join(';'),D=fams.map(f=>`--f${f.key}:${f.dark||f.color}`).join(';');
 const s=document.createElement('style');s.textContent=`:root{${L}}@media (prefers-color-scheme:dark){:root:not([data-theme="light"]){${D}}}:root[data-theme="dark"]{${D}}`;document.head.appendChild(s)}
// a reuse row in the viewer's internal shape
// a source named by a later text (reuse header `dating`, tools/source_dating.py): the label the viewer shows for its work
const workOf=r=>r.dating&&r.dating.work||r.work;
// the book of a row: its work label to the date in brackets ("Wolff, Jus gentium (1749), Praefatio" is "Wolff, Jus gentium (1749)")
const bookOf=w=>{w=String(w||'').trim();const m=w.match(/^(.*?\(\d{4}[^)]*\))/);return m?m[1]:w};
// the key of a book in the Authors menu: family and book (one book can stand under two families)
const bkey=(f,b)=>(f||'')+'|'+(b||'');
function rowObj(r,tb){const o={id:r.id,sec:r.unit,fam:r.family,work:r.work,locus:r.locus,page:r.page,note:r.inNote,label:r.label,conf:r.confidence,status:r.status,vp:r.passage,sp:r.source,reason:r.reason,links:r.links||[],
  where:r.at.length?r.at[0][0]:r.where==='margin'?'m':'',step:r.step};
 if(r.french)o.fr=r.french;if(r.earliest)o.ew=r.earliest;if(r.nearer)o.near=r.nearer;if(r.quoting)o.qa=r.quoting;if(r.noteRef)o.noteref=r.noteRef;if(r.sourcePart)o.part=r.sourcePart;
 o.to=tb.to;if(r.toUnit)o.toUnit=r.toUnit;if(r.repeats)o.rep=r.repeats;if(r.review)o.rev=r.review;if(r.attributed)o.attr=r.attributed;if(r.audit)o.audit=r.audit;if(r.labelCheck)o.labelCheck=r.labelCheck;if(r.locusCheck)o.locusCheck=r.locusCheck;
 if(tb.sourceLabel)Object.defineProperty(o,'slab',{value:tb.sourceLabel,enumerable:false});if(tb.dating)Object.defineProperty(o,'dating',{value:tb.dating,enumerable:false});Object.defineProperty(o,'at',{value:r.at||[],enumerable:false});Object.defineProperty(o,'book',{value:bookOf(workOf(o)),enumerable:false});return o}
function build(T,data,tables,incoming){
 TITLES=T.titles||{};DIVS=M._divs;
 const fams=RU.families||[];FAMS=fams.map(f=>[f.key,f.label]);FAMI=Object.fromEntries(fams.map(f=>[f.key,f]));FN=Object.fromEntries(FAMS);famColors(fams);
 const marks={},extra={};
 const mk=(u,kind,p)=>{const m=marks[u]=marks[u]||{reuse:{},vars:{},old:{},gloss:{},flag:{}};return m[kind][p]=m[kind][p]||(kind==='old'?{}:[])};
 const ex=u=>extra[u]=extra[u]||{vars:[],div:[],added:new Map(),gl:[]};
 tables.forEach(tb=>tb.rows.forEach(r=>{const o=rowObj(r,tb);ROWS[r.id]=o;(rowsBySec[r.unit]=rowsBySec[r.unit]||[]).push(o);
  r.at.forEach(([p,a,b])=>mk(r.unit,'reuse',p).push([a,b,r.id]))}));
 // rows of other texts' tables that point into this edition
 incoming.forEach(tb=>tb.rows.forEach(r=>{
  // a row of another edition whose source is this edition, or a later text that repeats this edition's unit
  let u=tb.to===ED?r.toUnit:null,via='';
  if(!u&&r.repeats&&r.repeats.edition===ED){u=r.repeats.unit;via=textShort(tb.to)+' '+(((CAT.texts||[]).find(x=>x.id===tb.to)||{}).date||'')}
  if(!u)return;
  // a derivative table into this edition: this edition is the later text, and the row's edition the earlier one it repeats
  const o=Object.assign(rowObj(r,tb),{from:tb.from,toUnit:u,via,earlier:tb.direction==='derivative'&&tb.to===ED});INROWS.push(o);(IN[u]=IN[u]||[]).push(o)}));
 M.layers.forEach(l=>{const L=data[l.id];LAYS.push(l);if(!LAY[l.kind])LAY[l.kind]=l;
  if(l.kind==='variants'){VLAYS.push(l);L.items.forEach(v=>{const e=ex(v.unit);
   // en: the item's English (base: the translation's words for the base text; other: an English of the other reading; by: its translator)
   const o={id:v.id,type:v.type,content:v.content,passage:v.passage,otherPassage:v.otherPassage,otherPages:v.otherPages,otherLink:v.otherLink,placed:v.placed,en:v.en,orT:(v.otherReadings||[]).filter(r=>r[0]==='t').map(r=>r[1])};
   // its layer (l): not enumerable, so that s.vars stays as data.json has it (tools/check_edition.js)
   Object.defineProperty(o,'l',{value:l,enumerable:false});e.vars.push(o);
   if(VL[v.id]&&VL[v.id]!==l)console.warn(`variants item ${v.id} in two layers (${VL[v.id].id}, ${l.id}): its marks go to ${l.id}`);VL[v.id]=l;VIT[v.id]=o;
   (v.at||[]).forEach(([p,a,b])=>mk(v.unit,'vars',p).push([a,b,v.id]));(v.wholeNotes||[]).forEach(n=>{if(!e.added.has(n))e.added.set(n,l)});
   (v.otherReadings||[]).forEach(([p,pos,txt])=>{const o=mk(v.unit,'old',p);(o[pos]=o[pos]||[]).push(`<span class="old" data-v="${v.id}" title="${Compose.esc(l.otherTitle)}">${Compose.esc(txt)}</span>`)})})}
  if(l.kind==='comments')L.items.forEach(d=>{const o={w:d.locus,wid:d.sourceId,rel:d.relation,sev:d.severity,c:d.comment,lat:d.sourcePassage,vp:d.passage,conf:d.confidence,q:d.question,link:d.links||[]};
   Object.defineProperty(o,'src',{value:d.author||textShort(d.text),enumerable:false});Object.defineProperty(o,'fam',{value:d.family||'',enumerable:false});Object.defineProperty(o,'txt',{value:d.text||'',enumerable:false});ex(d.unit).div.push(o)});
  // glosses: translations of foreign-language passages; left out of ?asbuilt=1, which rebuilds the working edition's HTML
  if(l.kind==='glosses'&&!QS.get('asbuilt'))L.items.forEach(g=>{GL[g.id]=g;(g.at||[]).forEach(([p,a,b])=>mk(g.unit,'gloss',p).push([a,b,g.id]));ex(g.unit).gl.push(g)});
  // translation layers: any number, one per language (lang, default en); the first is also s.en and s.fs
  if(l.kind==='translation'){const tl=l.lang||'en';if(!TRL[tl]){const t={l,tl,u:L.units};TRS.push(t);TRL[tl]=t}}});
 // translation divergences (the flags of the translation layers): a layer of their own, marked in the original and in the translation; not marked in the original under ?asbuilt=1
 let nf=0;const tfOf=new Set();T.units.forEach(u=>TRS.forEach(t=>{const en=t.u[u.id];if(!en)return;(en.flags||[]).forEach(f=>{nf++;tfOf.add(t.tl);f.id=TF.push(f);Object.defineProperty(f,'tl',{value:t.tl,enumerable:false,configurable:true});if(!f.fr||!u.text)return;const g=(en.align||[])[f.k]||[[],[]],fr=en.fr||[];
  const lo=g[0].length?Math.min(...g[0].map(i=>(fr[i]||[0])[0])):0,hi=g[0].length?Math.max(...g[0].map(i=>(fr[i]||[0,u.text.length])[1])):u.text.length;
  let i=u.text.slice(lo,hi).indexOf(f.fr),a=i>=0?lo+i:u.text.indexOf(f.fr);if(a>=0&&!QS.get('asbuilt'))mk(u.id,'flag','t').push([a,a+f.fr.length,f.id])})}));
 if(LAY.translation&&nf){const l={id:'tflags',kind:'tflags',label:LAY.translation.flagsLabel||'Translation divergences',default:true,
  tooltip:`Where the ${TRS.filter(t=>tfOf.has(t.tl)).map(t=>trLabel(t.tl)).join(' or ')} translation departs from the original: mistranslations, shifts, omissions, additions, terms. Marked in both texts and listed under each section. Click one to compare the passage.`};LAYS.push(l);LAY.tflags=l}
 // books: the work labels of the rows, by family; a divergence note's book is the book of the rows into its text
 const bt={};ROWS.forEach(r=>{if(!r)return;const k=r.fam;(FB[k]=FB[k]||{});FB[k][r.book]=(FB[k][r.book]||0)+1;(bt[r.to]=bt[r.to]||{})[r.book]=(bt[r.to][r.book]||0)+1});
 const dvBook=d=>{const c=bt[d.txt];if(c){const L=Object.keys(c).sort((a,b)=>c[b]-c[a]);if(L.length===1)return L[0];const w=String(d.w||'').toLowerCase(),hit=L.find(b=>{const t=b.replace(/^[^,]*,\s*/,'').replace(/\s*\(.*$/,'').toLowerCase();return t&&w.includes(t)});return hit||L[0]}
  const t=(CAT.texts||[]).find(x=>x.id===d.txt)||edEntry(d.txt);return t?`${textShort(d.txt)}, ${t.short||t.title}${t.date?' ('+t.date+')':''}`:(d.src||'')};
 Object.values(extra).forEach(e=>e.div.forEach(d=>{Object.defineProperty(d,'book',{value:dvBook(d),enumerable:false});const f=dvFam(d);FB[f]=FB[f]||{};FB[f][d.book]=FB[f][d.book]||0}));
 const order={},cited={};T.units.forEach((u,i)=>order[u.id]=i);
 T.units.forEach(u=>[...(u.xr||[]),...(u.notes||[]).flatMap(n=>n.xr||[])].forEach(x=>(cited[x[2]]=cited[x[2]]||new Set()).add(u.id)));
 const famOf=id=>ROWS[id].fam;
 T.units.forEach((u,i)=>{const e=extra[u.id]||{vars:[],div:[],added:new Map(),gl:[]};const c=Compose.composeUnit(u,vMarks(marks[u.id]||{}),famOf,V.pageBreak);
  const s={id:u.id,i,book:u.div,chap:u.chap,para:u.n,margin:u.margin||'',kind:u.kind,len:(u.text||'').length+(u.notes||[]).reduce((a,n)=>a+(n.text||'').length,0),unnum:!!u.unnumbered,html:c.html,
   // a note a variants item adds whole: added, and the index of its layer in VLAYS (vl, not enumerable)
   notes:c.notes.map((n,k)=>{const o={mark:n.mark,html:n.html,added:e.added.has(k)};if(o.added)Object.defineProperty(o,'vl',{value:VLAYS.indexOf(e.added.get(k)),enumerable:false});return o}),pages:(u.pages||[]).map(p=>Object.assign({},p,{z:pageLink(p)})),
   vars:e.vars,citedBy:[...(cited[u.id]||[])].sort((a,b)=>order[a]-order[b])};
  if(e.div.length)s.div=e.div;if(e.gl.length)Object.defineProperty(s,'gl',{value:e.gl,enumerable:false});
  // s.tr: the unit in each translation (s sentences, g groups, p page, f flags, n notes, fs spans in the original, m margin, pg pages)
  const tr={};TRS.forEach(t=>{const x=t.u[u.id];if(x)tr[t.tl]={s:x.sents,g:x.align,p:x.page,f:x.flags||[],n:x.notes||[],fs:x.fr,m:x.margin||'',pg:x.pages||null}});Object.defineProperty(s,'tr',{value:tr,enumerable:false});
  const en=TRS.length&&TRS[0].u[u.id];if(en){s.en={s:en.sents,g:en.align,p:en.page,f:en.flags||[],n:en.notes||[]};s.fs=en.fr}
  Object.defineProperty(s,'_u',{value:u,enumerable:false});Object.defineProperty(s,'_mk',{value:marks[u.id]||{},enumerable:false});
  SEC.push(s);byId[s.id]=s});
 SEC.forEach(s=>{if(s.kind==='heading')return;const k=keyOf(s);let c=CH[CH.length-1];if(!c||c.base!==k){let kk=k,n=2;while(CH.some(x=>x.key===kk))kk=k+'~'+(n++);c={key:kk,base:k,book:s.book,chap:s.chap,secs:[]};CH.push(c)}c.secs.push(s);chOf[s.id]=c});
 // headings: not in a chapter's units (secs), but in its hds: the chapter of their own key, else the chapter of the unit after them (a book's heading)
 let hp=[];const put=(h,c)=>{(c.hds=c.hds||[]).push(h);chOf[h.id]=c};SEC.forEach(s=>{if(s.kind!=='heading'){hp.forEach(h=>put(h,chOf[s.id]));hp=[];return}const c=CH.find(x=>x.key===keyOf(s));if(c)put(s,c);else hp.push(s)});
 st={src:true,pos:false,att:true,layers:{},fams:Object.fromEntries(FAMS.map(f=>[f[0],true])),boff:{},chap:null,sel:null,fold:false,focus:'orig'};
 LAYS.forEach(l=>{if(l.kind==='reuse'){if(l.default===false)st.fams[l.family]=false}else st.layers[l.id]=l.default!==false});
 try{const s=JSON.parse(localStorage.getItem('nle:'+ED)||'{}');Object.assign(st,s,{fams:Object.assign(st.fams,s.fams||{}),layers:Object.assign(st.layers,s.layers||{}),boff:s.boff&&typeof s.boff==='object'?s.boff:{}})}catch(e){}
 LAYS.forEach(l=>{if(l.toggle===false)st.layers[l.id]=true});
 if(QS.get('focus'))st.focus=TRL[QS.get('focus')]?QS.get('focus'):'orig'}
// a layer kind is on when a layer of that kind is on: for variants, any of them
const vOn=l=>!!l&&!!st.layers[l.id],varOn=v=>vOn(v.l),vLay=v=>v.l||LAY.variants||{};
const layerOn=kind=>kind==='variants'?VLAYS.some(vOn):!!LAY[kind]&&!!st.layers[LAY[kind].id];
// the variants marks of a unit's part where two layers mark the same characters: each layer keeps its own mark there, and the span
// names every item that marks it (data-v "<id> <id>"), in the order they were placed, so the last is the one shown with all layers
// on, as data.json has it. With one variants layer, and under ?asbuilt=1, the marks go to compose.js as placed.
function vMerge(L){if(VLAYS.length<2||QS.get('asbuilt')||!L||!L.length)return L;const per=[];
 L.forEach(([a,b,id])=>{const l=VL[id];for(let k=a;k<b;k++){const m=per[k]=per[k]||new Map();m.delete(l);m.set(l,id)}});
 const key=per.map(m=>m?[...m.values()].join(' '):''),out=[];let i=0;
 while(i<key.length){let j=i+1;while(j<key.length&&key[j]===key[i])j++;if(key[i])out.push([i,j,key[i]]);i=j}return out}
const vMarks=m=>!m.vars||VLAYS.length<2||QS.get('asbuilt')?m:Object.assign({},m,{vars:Object.fromEntries(Object.entries(m.vars).map(([p,L])=>[p,vMerge(L)]))});
// the text shown: the original, or one of the edition's translation layers by its language (?focus=en, ?focus=fr)
const TRS=[],TRL={};
const FOC=()=>TRL[st.focus]?st.focus:'orig';
const ORIG=()=>LANG[(edEntry(ED)||{}).lang]||'Original';
const trLabel=tl=>((TRL[tl]||{}).l||{}).label||LANG[tl]||'English';
// a unit in one translation, and the translations a unit has
const TR=(s,tl)=>s&&s.tr&&s.tr[tl]||null;
const trsOf=s=>TRS.filter(t=>TR(s,t.tl)).map(t=>t.tl);
// the translation flags a unit shows: in the original those of every translation, in a translation its own
const tfList=s=>{const F=FOC();return F!=='orig'?(TR(s,F)||{f:[]}).f:trsOf(s).flatMap(tl=>TR(s,tl).f)};
const tfTag=f=>TRS.length>1&&f.tl?trLabel(f.tl)+' · ':'';
// the scan of a page of a translation (layer pageLink and volumes; the page from the unit's pages)
const trPage=(tl,p)=>Object.assign({},(((TRL[tl]||{}).l||{}).volumes||{})[p.vol]||{},p);
const trPageLink=(tl,p)=>{const L=(TRL[tl]||{}).l||{},u=L.pageLink&&L.pageLink.url;return u&&p?fill(u,trPage(tl,p)):''};
// unit labels from the id and the manifest's divisions: <div>.<n> or <div>.<chap>.<n>
function unitLabel(man,id){const p=id.split('.'),d=man&&man._divs[p[0]];return d?fill(p.length>2&&p[1]==='0'&&d.introLabel||d.unitLabel,{n:p[p.length-1],chap:p.length>2?p[1]:''}):id}
const lbl=id=>byId[id]&&byId[id].kind==='heading'?hdName(byId[id])+', heading':unitLabel(M,id);
// the surname of a source text's author, from the catalogue
const textShort=id=>{const t=(CAT.texts||[]).find(x=>x.id===id)||edEntry(id)||{};return t.authorShort||String(t.author||id).split(' ').pop()};
// a source text that repeats a unit of an edition: link to that unit
const repLink=r=>{if(!r.rep||!MAN[r.rep.edition])return '';const tr=r.rep.route==='translation',w=tr?'translates':'repeats';
  return ` <span class="via" title="${esc(textShort(r.to))}'s passage ${w} this unit${tr?'':` (${r.rep.route}, ${r.rep.score})`}">${w}</span> ${xref(r.rep.edition,r.rep.unit)}`};
const edShort=id=>{const e=edEntry(id)||{};return e.authorShort||e.short||id};
const xref=(ed,u)=>`<a class="xed" href="?ed=${encodeURIComponent(ed)}#${u}" title="Open in the ${esc((edEntry(ed)||{}).short||ed)} edition">${esc(edShort(ed))} ${esc(unitLabel(MAN[ed],u))}</a>`;
// sort key from a unit id: division order, then its numbers
const unitKey=(man,id)=>{const p=id.split('.'),d=man.divisions.findIndex(x=>x.key===p[0]);return [d<0?99:d,...p.slice(1).map(Number)]};
const cmpKey=(a,b)=>{for(let i=0;i<Math.max(a.length,b.length);i++){const x=a[i]??-1,y=b[i]??-1;if(x!==y)return x<y?-1:1}return 0};
// rows the filters let through: confident matches (possible matches and commonplaces with the box), attributed rows unless switched off
const isAtt=r=>!!r.attr||r.label==='citation';
// a divergence note's family: its own, or the layer's
const dvFam=d=>d.fam||((LAY.comments||{}).family)||'';
// a divergence note the Authors menu lets through: its family and its book on
const dvPass=d=>{const f=dvFam(d);return (!f||!!st.fams[f])&&!st.boff[bkey(f,d.book)]};
const visDiv=d=>layerOn('comments')&&dvPass(d);
const shown=r=>r.status!=='rejected'&&((r.status==='match'&&r.label!=='commonplace')||st.pos)&&(st.att||!isAtt(r));
const visIn=r=>st.src&&shown(r);
const ctitle=c=>{const d=DIVS[c.book]||{};return d.chapters?(TITLES[c.key]||''):(d.chapterTitle||'')};
// the chapter key of a unit: <div>.<chap>, or <div> for a division without chapters
const keyOf=s=>(DIVS[s.book]||{}).chapters?s.book+'.'+s.chap:s.book;
const visRow=r=>st.src&&st.fams[r.fam]&&!st.boff[bkey(r.fam,r.book)]&&shown(r);
function famDots(s){const c={};(rowsBySec[s.id]||[]).filter(visRow).forEach(r=>c[r.fam]=(c[r.fam]||0)+1);return FAMS.filter(f=>c[f[0]]).map(f=>`<span style="--c:var(--f${f[0]})" title="${esc(f[1])}: ${c[f[0]]}">${f[0]} ${c[f[0]]}</span>`).join('')}
// edition menu
function edMenu(){const s=$('edSel');if(!s)return;s.innerHTML=CAT.editions.map(e=>`<option value="${esc(e.id)}" title="${esc(e.author+', '+e.title+', '+e.date)}"${e.id===ED?' selected':''}>${esc(e.menu||((e.authorShort||e.author)+' '+e.date))}</option>`).join('');const E=edEntry(ED);if(E)s.title=`${E.author}, ${E.title} (${E.date})`;
 if(!edEntry(ED))s.insertAdjacentHTML('afterbegin','<option value="" selected>Choose an edition</option>');
 $('brand').textContent=CAT.title||'Natural Law Editions';
 s.onchange=()=>{if(!s.value)return;const q=new URLSearchParams(location.search);q.set('ed',s.value);location.href='?'+q.toString()+location.hash}}
// rail
// title pages (titlepage.json): one per volume, shown before the unit it precedes
const tpBefore=id=>((TP&&TP.pages)||[]).find(p=>p.before===id);
const tpLabel=p=>p.label||'Title page'+(((TP&&TP.pages)||[]).length>1?', '+((V.volumes||{})[p.vol]||{label:p.vol}).label.replace(/^/,'t. '):'');
function tpHTML(p){const L=p.lines.map(([t,c])=>c==='rule'?'<hr class="tpr">':`<div class="tl ${c}">${esc(t).replace(/&lt;r&gt;(.*?)&lt;\/r&gt;/g,'<span class="rm">$1</span>')}</div>`).join('');
 return `<section class="tp" id="title-${esc(p.vol)}"><div class="chead">${esc(tpLabel(p))}</div><div class="tpg"><div class="tpt">${L}</div><figure class="tpi"><a href="${esc(p.source[1])}" title="Open the scan at the library"><img src="${esc(BASE+p.image)}" alt="${esc(tpLabel(p))}: scan" loading="lazy"></a><figcaption><a href="${esc(p.source[1])}">${esc(p.source[0])}</a></figcaption></figure></div></section>`}
function rail(){let h='',last='',lastL='';CH.forEach(c=>{const tp=tpBefore(c.secs[0].id);if(c.book!==last){if(tp)h+=`<a class="tpl" href="#title-${esc(tp.vol)}">${esc(tpLabel(tp))}</a>`;if(DIVS[c.book].label!==lastL)h+=`<h3>${esc(DIVS[c.book].label)}</h3>`;last=c.book;lastL=DIVS[c.book].label}else if(tp)h+=`<a class="tpl" href="#title-${esc(tp.vol)}">${esc(tpLabel(tp))}</a>`
 const t=ctitle(c);h+=`<a href="#${c.secs[0].id}" data-ch="${c.key}" data-t="${esc(t)}"><span class="n">${DIVS[c.book].chapters&&DIVS[c.book].chapterNumbers!==false?(c.chap==='0'?DIVS[c.book].introWord||'':'ch. '+c.chap):''}</span><span>${esc(t)}</span><span class="meter"><b></b></span><span class="skm"></span></a>`;
 if(DIVS[c.book].railUnits)h+=c.secs.map(s=>`<a class="ru" href="#${s.id}" data-u="${s.id}"><span class="n">${s.para&&s.para!='0'?esc(DIVS[c.book].unitMark||'')+' '+s.para:''}</span><span>${esc(incipit(s))}</span><span class="meter"><b></b></span></a>`).join('')});$('rail').innerHTML=h;meters()}
// a unit's text on one line, and its opening words after its printed number; a paragraph break (para offsets, no character in the text) counts as a space
const incCache={};
function flatText(s){const d=document.createElement('div');d.innerHTML=s.html;d.querySelectorAll('.old,.pb').forEach(x=>x.remove());d.querySelectorAll('.para').forEach(x=>x.replaceWith(' '));return d.textContent.replace(/\s+/g,' ').trim()}
function incipit(s){if(incCache[s.id]===undefined){const t=flatText(s).replace(/^\d+\s*\.\s*/,'');incCache[s.id]=t.length>48?t.slice(0,48).replace(/\s\S*$/,'')+' …':t}return incCache[s.id]}
const secOn=s=>(rowsBySec[s.id]||[]).some(visRow)||(s.div||[]).some(visDiv)||(s.vars||[]).some(varOn);
// characters of a unit (text and notes) under the rows the filters show
function cover(s){const P={};(rowsBySec[s.id]||[]).filter(visRow).forEach(r=>r.at.forEach(([p,a,b])=>(P[p]=P[p]||[]).push([a,b])));let n=0;
 for(const k in P){let e=-1;P[k].sort((x,y)=>x[0]-y[0]).forEach(([a,b])=>{if(b>e){n+=b-Math.max(a,e);e=b}})}return n}
// rail meters: the share of the text under the rows the filters show, for each chapter and each unit the rail lists
function meters(){const C={};SEC.forEach(s=>{if(s.kind!=='heading')C[s.id]=[cover(s),s.len]});
 const parts=st.src?'reuse':'nothing';
 const bar=(a,c,n)=>{const p=n?c/n:0;a.querySelector('.meter b').style.width=(c?Math.max(6,Math.round(100*p)):0)+'%';return Math.round(100*p)};
 document.querySelectorAll('.rail a[data-t]').forEach(a=>{const c=CH.find(x=>x.key===a.dataset.ch);const cv=c.secs.reduce((x,s)=>x+C[s.id][0],0),ln=c.secs.reduce((x,s)=>x+C[s.id][1],0);
  const n=c.secs.length,m=c.secs.filter(secOn).length;a.title=`${a.dataset.t} · ${bar(a,cv,ln)}% of the text under ${parts} shown by the current filters · ${m} of ${n} ${V.unitsWord||'units'} with something shown`});
 skelMeters();skelNotes();
 document.querySelectorAll('.rail a[data-u]').forEach(a=>{const s=byId[a.dataset.u];if(!C[s.id])return;a.title=`${lbl(s.id)} · ${bar(a,...C[s.id])}% of the text under ${parts} shown by the current filters`})}
// skeleton maps (skeleton/<a>__<b>.view.json): the order of topics an edition shares with a source, with or without wording
async function loadSk(){if(!SK.length){if(VIEW==='skeleton')skelView();return}
 await Promise.all(SK.map(x=>getJSON(x.path).then(d=>{x.d=d;x.bi=Object.fromEntries(d.bOrder.map((b,i)=>[b,i]));
  const c={},w={};ROWS.forEach(r=>{if(r&&r.to===x.to){c[r.fam]=(c[r.fam]||0)+1;w[workOf(r)]=(w[workOf(r)]||0)+1}});x.fam=Object.keys(c).sort((a,b)=>c[b]-c[a])[0]||'';
  x.name=(Object.keys(w).sort((a,b)=>w[b]-w[a])[0]||textShort(x.to)).replace(/\s*\([^)]*\)\s*$/,'')}).catch(()=>{})));
 meters();if(VIEW==='skeleton')skelView()}
// the maps whose source the filters show
const skOn=()=>SK.filter(x=>x.d&&st.src&&(!x.fam||st.fams[x.fam]));
const skLoc=l=>String(l||'').replace(/,\s*n\..*$/,'').trim();
// is the aligned place of a unit confirmed by a reuse row to that source within three sections?
function skRow(x,uid){const a=x.d.aligned[uid];if(!a)return null;const k=x.bi[a[0]];
 return (rowsBySec[uid]||[]).filter(r=>r.to===x.to&&r.status==='match').find(r=>{const j=x.bi[skLoc(r.locus)];return j!=null&&Math.abs(j-k)<=3})||null}
function skelMeters(){const on=skOn().slice(0,3);
 document.querySelectorAll('.rail a[data-ch] .skm').forEach(el=>{const c=CH.find(x=>x.key===el.closest('a').dataset.ch);if(!c){el.innerHTML='';return}
  el.innerHTML=on.map(x=>{const ids=c.secs.map(s=>s.id),inb=ids.filter(u=>x.d.aligned[u]),g=inb.filter(u=>skRow(x,u)).length,n=ids.length;if(!inb.length)return '';
   const js=inb.map(u=>x.bi[x.d.aligned[u][0]]).sort((a,b)=>a-b),b0=x.d.bOrder[js[0]],b1=x.d.bOrder[js[js.length-1]];
   const tip=`${x.name}: ${inb.length} of ${n} sections in the order of ${b0}${b1!==b0?' – '+b1:''}; ${g} confirmed by a reuse row. Click for the plot.`;
   return `<i class="sk" data-skto="${esc(x.to)}" data-skch="${esc(c.key)}" title="${esc(tip)}"${x.fam?` style="--c:var(--f${x.fam})"`:''}><b class="g" style="width:${100*g/n}%"></b><b class="o" style="width:${100*(inb.length-g)/n}%"></b></i>`}).join('')})}
// a note in the foot of each unit placed by a map with no reuse row at its aligned place
function skelNotes(){const on=skOn();document.querySelectorAll('#page .skn').forEach(el=>{const u=el.dataset.skn;
 el.innerHTML=on.map(x=>{const a=x.d.aligned[u];if(!a||skRow(x,u))return '';
  return `<span title="${esc('Skeleton map: this section stands in the order of the source here, but no reuse row ties it to that place. '+(x.d.bLabel[a[0]]||''))}">in order with ${esc(x.name)} ${a[1]==='i'?'≈ ':''}${esc(a[0])}</span>`}).join('')})}
// the plot of one chapter against one source: viewer/?ed=<id>&view=skeleton&ch=<chapter>&to=<source>
function skelView(){const c=CH.find(x=>x.key===LCH)||CH.find(x=>x.key===st.chap)||CH[0];LCH=c.key;
 const maps=SK.filter(x=>x.d),x=maps.find(m=>m.to===SKTO)||maps[0];
 const head=`<div class="chead">${esc(M.short)} · skeleton map</div><h1 class="ctitle">${esc(chLabel(c))}</h1>`;
 if(!x){$('page').innerHTML=head+'<p class="lsub">No skeleton map for this edition.</p>';return}
 SKTO=x.to;viewChrome();document.querySelectorAll('.rail a').forEach(a=>a.classList.toggle('on',a.dataset.ch===c.key));
 const A=c.secs.filter(s=>s.kind!=='heading');let idx=[];const nb_=[];A.forEach(s=>{const al=x.d.aligned[s.id],be=x.d.best[s.id];if(al)idx.push(x.bi[al[0]]);if(be)nb_.push(x.bi[be[0]]);(rowsBySec[s.id]||[]).filter(r=>r.to===x.to&&visRow(r)).forEach(r=>{const j=x.bi[skLoc(r.locus)];if(j!=null)idx.push(j)})});if(!idx.length)idx=nb_;
 const sel=`<select id="skto" class="edsel" aria-label="Source">${maps.map(m=>`<option value="${esc(m.to)}"${m===x?' selected':''}>${esc(m.name||m.to)}</option>`).join('')}</select>`;
 const back=`<a href="#${A.length?A[0].id:''}" data-skgo="${A.length?A[0].id:''}">Back to the text</a>`;
 if(!idx.length){$('page').innerHTML=head+`<div class="lbar">${sel}</div><p class="lsub">Nothing in this chapter is aligned with ${esc(x.name)}. ${back}</p>`;$('skto').onchange=e=>{SKTO=e.target.value;skelView()};return}
 idx.sort((a,b)=>a-b);let lo=Math.max(0,idx[0]-8),hi=Math.min(x.d.bOrder.length-1,idx[idx.length-1]+8);if(hi-lo>200){const md=idx[idx.length>>1];lo=Math.max(0,md-100);hi=Math.min(x.d.bOrder.length-1,md+100)}
 const W=Math.max(420,Math.min(980,$('page').clientWidth||700)),H=Math.max(260,Math.min(720,(hi-lo+1)*12+60)),L=110,T=20,R=10,B=30;
 const sx=i=>L+(A.length>1?i*(W-L-R)/(A.length-1):(W-L-R)/2),sy=j=>T+(hi>lo?(j-lo)*(H-T-B)/(hi-lo):(H-T-B)/2);
 const dot=(i,j,cls,r,tip,u)=>j<lo||j>hi?'':`<a href="#${esc(u)}" data-skgo="${esc(u)}"><circle class="${cls}" cx="${sx(i).toFixed(1)}" cy="${sy(j).toFixed(1)}" r="${r}"><title>${esc(tip)}</title></circle></a>`;
 let g='',ticks='';const step=Math.max(1,Math.ceil((hi-lo+1)/24));for(let j=lo;j<=hi;j+=step)ticks+=`<text x="${L-6}" y="${(sy(j)+4).toFixed(1)}" text-anchor="end">${esc(x.d.bOrder[j])}</text>`;
 const xs=Math.max(1,Math.ceil(A.length/16));A.forEach((s,i)=>{if(i%xs===0)ticks+=`<text x="${sx(i).toFixed(1)}" y="${H-10}" text-anchor="middle">${esc(s.para||s.id)}</text>`;
  const lab=s.margin||incipit(s),be=x.d.best[s.id],al=x.d.aligned[s.id];
  if(be)g+=dot(i,x.bi[be[0]],'kb',2.2,`${lbl(s.id)}: ${lab} | nearest by label: ${be[0]}: ${x.d.bLabel[be[0]]||''}`,s.id);
  (rowsBySec[s.id]||[]).filter(r=>r.to===x.to&&visRow(r)).forEach(r=>{const j=x.bi[skLoc(r.locus)];if(j==null)return;const near=al&&Math.abs(j-x.bi[al[0]])<=3;if(!near)g+=dot(i,j,'ko',2.6,`${lbl(s.id)}: reuse row to ${r.locus}, away from the aligned place`,s.id)});
  if(al)g+=dot(i,x.bi[al[0]],skRow(x,s.id)?'kg':'kl',3.4,`${lbl(s.id)}: ${lab} | ${al[1]==='i'?'≈ ':''}${al[0]}: ${x.d.bLabel[al[0]]||''}${skRow(x,s.id)?' (confirmed by a reuse row)':' (no reuse row here)'}`,s.id)});
 const leg=[['kb','nearest by label'],['kl','in a block, no reuse row'],['kg','in a block, confirmed by a reuse row'],['ko','reuse row away from the aligned place']].map(([k,t])=>`<span class="skl"><svg width="10" height="10"><circle class="${k}" cx="5" cy="5" r="4"/></svg> ${t}</span>`).join('');
 const nb=A.filter(s=>x.d.aligned[s.id]).length;
 $('page').innerHTML=head+`<div class="lbar">${sel}</div><p class="lsub">${nb} of ${A.length} sections of this chapter stand in the order of ${esc(x.name)} (${esc(x.d.bOrder[lo])} – ${esc(x.d.bOrder[hi])} shown). Labels only: the map compares the printed summaries and first sentences, not the reuse rows. Click a dot to read the section. ${back}</p><div class="skleg">${leg}</div><svg class="skplot" width="${W}" height="${H}" viewBox="0 0 ${W} ${H}" role="img" aria-label="Skeleton map">${ticks}${g}</svg>`;
 $('skto').onchange=e=>{SKTO=e.target.value;skelView()}}
// render chapter
function cite(s){const d=DIVS[s.book]||{},pg=s.pages[0];
 return fill(s.chap==='0'&&d.citeIntro||d.cite,{prefix:V.citePrefix,n:s.para,chap:s.chap,unnum:s.unnum?V.citeUnnumbered:'',page:pg?fill(V.citePage,{vol:((V.volumes||{})[pg.vol]||{}).label||pg.vol,printed:pg.printed||'?'}):''})}
function secHTML(s){const vars=s.vars||[];const unplaced=vars.filter(v=>!v.placed);const LC=LAY.comments||{};
 // the unit's pages, each a link to its scan where the edition has one
 const pages=s.pages.map(p=>{const t=`${p.vol?esc(((V.volumes||{})[p.vol]||{}).pageMark??p.vol)+' ':''}p. ${esc(p.printed||'s'+p.scan)}`;return p.z?`<a href="${p.z}" title="${esc(fill(V.pageLink&&V.pageLink.title,p))}">${t}</a>`:`<span>${t}</span>`}).join(' ');
 const cb=s.citedBy.length?`<span>cited at ${s.citedBy.map(x=>`<a href="#${x}">${lbl(x)}</a>`).join(', ')}</span>`:'';
 // the unit's items in each variants layer: a count under the unit (data-vl, the layer's index: varMarks shows it while the layer is on)
 const vt=VLAYS.map((l,i)=>{const n=vars.filter(v=>v.l===l).length;return n?`<span class="vt" data-vl="${i}">${esc(l.label)}: ${n}</span>`:''}).join('');
 const ri=IN[s.id]?`<span class="rin">${rinHTML(s)}</span>`:'';
 // a translation shown as the text (?focus=<lang>): its text, notes, margin and pages
 const F=FOC(),TT=F!=='orig'?TR(s,F):null,EF=!!TT,B=EF?trCompose(s,F):null,FL=tfList(s),TL=F!=='orig'?trLabel(F):'';
 const notes=EF?B.notes:frNotes(s);
 const gls=(s.gl||[]).length?`<div class="gls">${s.gl.map(g=>`<div class="gli" id="gl-${esc(g.id)}"><span class="gll">${esc(LANG[g.lang]||g.lang)}</span> <i lang="${esc(g.lang)}">${esc(glLead(g.text))}</i> → ${esc(g.translation)}${g.source?` <span class="gsrc">(${esc(g.source)})</span>`:''}${g.note?` <small class="gsrc">${esc(g.note)}</small>`:''}</div>`).join('')}</div>`:'';
 const dvs=(s.div||[]).length?`<div class="dvs">${s.div.map((d,i)=>`<details class="dv ${d.rel}" id="dv-${s.id}-${i}" data-di="${i}" data-fam="${esc(dvFam(d))}"${d.fam?` style="--cmt:var(--f${d.fam})"`:''}><summary><span class="wm">${esc(LC.chip)} ${esc(d.src)}</span><span class="q">${esc(d.q||'')}</span><span>${esc(d.w)}${d.rel==='partly'?' · partly':''}</span></summary><div class="dvb">${esc(d.c)}${d.lat?`<div class="q la"><small>${esc(d.src||LC.sourceTag)}</small>${esc(d.lat)}</div>`:''}${d.vp?`<div class="q fr"><small>${esc(LC.baseTag)}</small>${esc(d.vp)}</div>`:''}<div class="lk">${(d.link||[]).map(([t,u])=>`<a href="${u}">${esc(t)}</a>`).join(' ')}${d.conf?` · confidence ${Number(d.conf).toFixed(2)}`:''}</div></div></details>`).join('')}</div>`:'';
 const tfs=LAY.tflags&&FL.length?`<div class="tfs">${FL.map(f=>`<details class="dv tfd${f.sev>=3?'':' partly'}" data-tfi="${f.id}"><summary><span class="wm">${esc(tfTag(f)+tfType(f.type))}${f.sev>=3?' · major':''}</span><span class="q">${esc(f.fr||'')}</span><span>→ ${f.en?esc(f.en):'(not translated)'}</span></summary><div class="dvb">${esc(f.note||'')} <button class="lnk" data-tfk="${f.id}">Compare the passage</button></div></details>`).join('')}</div>`:'';
 // the items not placed in the text, each with its own layer's tags
 const delLa=v=>v.otherPassage?`<br>${esc(vLay(v).otherTag)}: <i>${esc(v.otherPassage)}</i>`:'',delEn=v=>{const LV=vLay(v);return v.en&&v.en.other?`<br><span lang="en">${esc(LV.enTag||LV.otherTag)}${v.en.by?` (${esc(v.en.by)})`:''}: ${esc(v.en.other).replace(/\n/g,'<br>')}</span>`:''};
 const del=unplaced.map(v=>`<div class="del" data-vl="${VLAYS.indexOf(v.l)}"><b style="font:12px var(--ui)">${esc(v.type)}</b> · ${esc(v.content)}${F==='en'?delEn(v)+delLa(v):delLa(v)+delEn(v)}${v.otherLink?` · <a href="${v.otherLink}">${esc(vLay(v).otherLinkLabel)}</a>`:''}</div>`).join('');
 // the section tools: in the original a button for each translation the unit has, in a translation a button for the original
 const tb=F!=='orig'?(EF?`<button data-en="${s.id}" data-tl="${esc(F)}">${esc(ORIG())}</button>`:''):trsOf(s).map(tl=>`<button data-en="${s.id}" data-tl="${esc(tl)}">${esc(trLabel(tl))}</button>`).join('');
 const mg=EF&&TT.m?TT.m:s.margin;
 return `<section class="sec" id="${s.id}"><div class="sh">${s.para&&s.para!='0'?`<span class="no">${esc((DIVS[s.book]||{}).unitMark||'')} ${s.para}</span>`:''}${s.unnum?`<span class="unn" title="${esc(V.unnumberedTitle)}">${esc(V.unnumberedLabel)}</span>`:''}${(s.div||[]).length?`<button class="dvc" data-dv="${s.id}" title="${esc(LC.chipTitle)}: ${s.div.length}">${esc(LC.chip)} ${s.div.length}</button>`:''}${tfs?`<button class="tfc" data-tfs="${s.id}" title="${esc(LAY.tflags.label)}: ${FL.length}">Tr ${FL.length}</button>`:''}<button class="dots" data-s="${s.id}" aria-label="Show sources for ${lbl(s.id)}">${famDots(s)}</button>
 ${F!=='orig'&&!EF?`<span class="unn" title="The translation has no text here">no ${esc(TL)}</span>`:''}<span class="tools">${tb}<button data-copy="${s.id}">Copy citation</button><button data-link="${s.id}">Link</button></span>${mg?`<span class="marg"${EF&&TT.m?` lang="${esc(F)}"`:''}>${esc(mg)}</span>`:''}</div>
 <div class="tx"${EF?` lang="${esc(F)}" data-tl="${esc(F)}"`:''}>${EF?B.html:s.html}</div>${notes}${gls}${dvs}${tfs}${del}<div class="foot">${pages}${EF&&TT.p?trFoot(s,F):''}${cb}${vt}${ri}<span class="skn" data-skn="${s.id}"></span></div></section>`}
// the pages of a translation under a unit: each a link to its scan where the layer has a page link
function trFoot(s,tl){const E=TR(s,tl),L=trLabel(tl),P=E.pg&&E.pg.length&&(TRL[tl].l.pageLink||{}).url?E.pg:null;
 if(!P)return `<span title="${esc(L)}">${esc(L)} p. ${esc(E.p)}</span>`;const T=TRL[tl].l.pageLink.title,vl=p=>trPage(tl,p).pageMark;
 const by=[];P.forEach(p=>{const g=by[by.length-1];if(g&&g.vol===p.vol)g.ps.push(p);else by.push({vol:p.vol,ps:[p]})});
 return `<span title="${esc(L)}">${esc(L)} ${by.map(g=>`${vl(g.ps[0])?esc(vl(g.ps[0]))+' ':''}${g.ps.length>1?'pp.':'p.'} ${g.ps.map(p=>`<a href="${esc(trPageLink(tl,p))}" title="${esc(fill(T,trPage(tl,p))||'Open the scan of this page')}">${esc(p.printed)}</a>`).join(', ')}`).join('; ')}</span>`}
// the units of other editions that reuse a unit, under the filters (applyFilters redraws it)
function rinHTML(s){const inc=[...new Set((IN[s.id]||[]).filter(visIn).map(r=>r.from+'#'+r.sec))];return inc.length?`reused in ${inc.map(x=>{const [e,u]=x.split('#');return xref(e,u)}).join(', ')}`:''}
// a unit's notes in the original, with their marks
const frNotes=s=>s.notes.length?`<div class="notes">${s.notes.map(n=>`<div class="note${n.added?' added':''}"${n.added&&n.vl>=0?` data-vl="${n.vl}"`:''}><span class="mk">${esc(n.mark)}</span>${n.html}</div>`).join('')}</div>`:'';
// headings (kind "heading"): the chapter's title, or a line above it for a book's heading. They are not §§: no meters, unit counts
// or search hits. One with something to show (a translation, notes, layer items, rows) opens its panel: the heading in full.
const hdHas=s=>!!(trsOf(s).length||s.notes.length||(s.div||[]).length||(s.gl||[]).length||s.vars.length||rowsBySec[s.id]||IN[s.id]);
// a heading in a translation: t, the sentences aligned with the original (the title); r, the others (Kennett's CONTENTS), one per line
const hdTR=(s,tl)=>{const E=TR(s,tl);if(!E)return null;const S=trSents(s,tl).S,a=new Set(E.g.filter(g=>g[0].length).flatMap(g=>g[1]));return {t:S.filter((x,j)=>a.has(j)).join(' '),r:S.filter((x,j)=>!a.has(j))}};
const hdName=s=>{const d=DIVS[s.book]||{};return String(d.label||s.book).split(' · ')[0]+(!d.chapters||d.chapterNumbers===false||!s.chap||s.chap==='0'?'':', '+(d.chapterWord||V.chapterWord||'ch.')+' '+s.chap)};
const hdTools=h=>{const n=tfList(h).length,F=FOC(),T=trsOf(h);return `<button class="dots" data-s="${h.id}" aria-label="Show sources for the heading">${famDots(h)}</button>${n&&LAY.tflags?`<button class="tfc" data-hd="${h.id}" title="${esc(LAY.tflags.label)}: ${n}">Tr ${n}</button>`:''}<span class="tools">${T.length?`<button data-hd="${h.id}">${esc(F!=='orig'&&TR(h,F)?ORIG():T.map(trLabel).join(' · '))}</button>`:h.notes.length?`<button data-hd="${h.id}">Notes</button>`:''}<button data-link="${h.id}">Link</button></span>`};
function hdPanel(s){const o=ORIG(),F=FOC(),T=trsOf(s).sort((a,b)=>(b===F)-(a===F)),P=(L,k)=>L.map(f=>({ph:f[k],sev:f.sev,type:tfType(f.type),note:f.note}));
 // the heading in each translation (the one shown as the text first): its title, its lines with no original, flags and notes
 const tr=T.map(tl=>{const E=hdTR(s,tl),X=TR(s,tl),L=trLabel(tl),Fl=X.f,N=X.n.filter(x=>x.trim());
  return (E&&E.t?`<div class="q en" lang="${esc(tl)}"><small>${esc(L)}${X.p?', p. '+esc(X.p):''}</small>${markPhrase(E.t,P(Fl,'en'))}</div>`:'')+
  (E&&E.r.length?`<div class="q en hdc" lang="${esc(tl)}"><small>${esc(L)}, with no ${esc(o)}</small>${E.r.map(x=>`<div>${esc(x)}</div>`).join('')}</div>`:'')+Fl.map(tflHTML).join('')+
  (N.length?`<h3 class="ph">${esc(L)} notes</h3><div class="notes" lang="${esc(tl)}">${N.map(x=>`<div class="note">${esc(x)}</div>`).join('')}</div>`:'')}).join('');
 return `<div class="q src"><small>${esc(o)}</small>${markPhrase(flatText(s),P(T.flatMap(tl=>TR(s,tl).f),'fr'))}</div>`+tr+
  (s.notes.length?`<h3 class="ph">Notes</h3><div class="notes">${s._u.notes.map(n=>`<div class="note"><span class="mk">${esc(n.mark)}</span>${esc(n.text)}</div>`).join('')}</div>`:'')+
  (s.div||[]).filter(visDiv).map(dvCard).join('')+(layerOn('glosses')?(s.gl||[]).map(g=>glCard(g)).join(''):'')}
function glLead(t){const w=t.split(/\s+/);return w.length>8?w.slice(0,6).join(' ')+' …':t}
// chg: a variants layer is on (index.html shows the marks of the layers on: varMarks); later: the edition has a variants layer whose
// other print is the later one (each mark of such a layer has the class lt)
function layerClasses(){const p=$('page');p.classList.toggle('nogl',!layerOn('glosses'));p.classList.toggle('chg',layerOn('variants'));p.classList.toggle('later',VLAYS.some(l=>l.otherLater));p.classList.toggle('nodiv',!layerOn('comments'));p.classList.toggle('noen',!layerOn('translation'));p.classList.toggle('notf',!layerOn('tflags'));varMarks()}
// the marks of the variants layers in the page, each by its own layer: voff while its layer is off, lt where the layer's other print
// is the later (otherLater), vl<i> on an other reading for its layer's tag (--old-tag, filters). A span that several layers mark
// (data-v "<id> <id>") shows the last of them that is on. With two layers or more a mark's title names its layer.
function varMarks(){if(!VLAYS.length)return;const P=$('page'),multi=VLAYS.length>1;
 P.querySelectorAll('.var[data-v]').forEach(e=>{const on=e.dataset.v.split(' ').filter(id=>vOn(VL[id])),id=on[on.length-1],l=id&&VL[id];
  e.classList.toggle('voff',!l);e.classList.toggle('lt',!!l&&!!l.otherLater);if(multi){if(l)e.title=l.label+(VIT[id]&&VIT[id].type?': '+VIT[id].type:'');else e.removeAttribute('title')}});
 P.querySelectorAll('.old[data-v]').forEach(e=>{const l=VL[e.dataset.v];if(!l)return;e.classList.toggle('voff',!vOn(l));e.classList.toggle('lt',!!l.otherLater);e.classList.add('vl'+VLAYS.indexOf(l))});
 P.querySelectorAll('.del[data-vl],.foot .vt[data-vl],.note.added[data-vl]').forEach(e=>{const l=VLAYS[e.dataset.vl];if(!l)return;e.classList.toggle('voff',!vOn(l));e.classList.toggle('lt',!!l.otherLater)})}
function show(chKey,target,keep){const c=CH.find(x=>x.key===chKey)||CH[0];st.chap=c.key;save();
 document.querySelectorAll('.rail a').forEach(a=>a.classList.toggle('on',a.dataset.ch===c.key));
 const d=DIVS[c.book]||{};const t=d.pageTitle||ctitle(c);
 const F=FOC(),hs=c.hds||[],th=hs.find(h=>keyOf(h)===c.base),ht=th&&hdHas(th),hT=h=>F!=='orig'&&(hdTR(h,F)||{}).t;
 const nr=[...hs,...c.secs].reduce((a,s)=>a+(rowsBySec[s.id]||[]).filter(visRow).length,0);
 const enNote=F!=='orig'?`<p class="lsub ennote">${esc(trLabel(F))}: ${esc(String(TRL[F].l.panelNote||'').replace(/,?\s*p\.\s*\{page\}/,''))} The marks of the original are carried over by that alignment and placed in proportion inside each aligned group of sentences: their ends are approximate.</p>`:'';
 // headings: a book's heading with something to show stands above the chapter's; the chapter's own is its title (with a translation shown as the text, its title there)
 const hA=h=>` id="${h.id}"${hdHas(h)?` data-hd="${h.id}" title="Open the heading in the side panel"`:''}${hT(h)?` lang="${esc(F)}"`:''}`,ch=`${esc(d.label)}${d.chapters&&d.chapterNumbers!==false?' · '+(c.chap==='0'?esc(d.introWord||''):esc(d.chapterWord||V.chapterWord)+' '+c.chap):''}`;
 const h=hs.filter(x=>x!==th&&hdHas(x)).map(x=>`<div class="sh hsh hb"><span class="bhd hd"${hA(x)}>${esc(hT(x)||flatText(x))}</span>${hdTools(x)}</div>`).join('')+(ht?`<div class="sh hsh"><span class="chead">${ch}</span>${hdTools(th)}</div>`:`<div class="chead">${ch}</div>`)+
  `<h1 class="ctitle${ht?' hd':''}"${th?hA(th):''}>${esc(th&&hT(th)||t)}</h1>${enNote}${nr?`<p class="lsub"><a href="?ed=${encodeURIComponent(ED)}&view=list&ch=${encodeURIComponent(c.key)}" data-chlist="${esc(c.key)}">${nr} reuse rows in this chapter, as a list</a></p>`:''}`+c.secs.map((s,i)=>{const tp=i?tpBefore(s.id):null;return (tp?tpHTML(tp):'')+secHTML(s)}).join('');
 const tp0=tpBefore(c.secs[0].id);
 $('page').innerHTML=(tp0?tpHTML(tp0):'')+h;layerClasses();applyFilters();pbLinks();
 const el=target&&$(target);if(el){el.scrollIntoView({block:'start'});el.classList.add('flash');setTimeout(()=>el.classList.remove('flash'),1300)}else $('read').scrollTop=0;if(target&&!keep&&byId[target])select(target);
 if(narrowR())$('rail').dataset.open='false'}
function applyFilters(){if(VIEW==='list')listView();document.querySelectorAll('#page .u').forEach(u=>{const ids=u.dataset.m.split(',').map(Number).filter(i=>visRow(ROWS[i]));u.classList.toggle('off',!ids.length);u.classList.toggle('multi',new Set(ids.map(i=>ROWS[i].fam)).size>1);u.classList.toggle('poss',ids.length>0&&ids.every(i=>ROWS[i].status!=='match'||ROWS[i].label==='commonplace'));u.classList.toggle('att',ids.length>0&&ids.every(i=>isAtt(ROWS[i])));if(ids.length)u.style.setProperty('--c',`var(--f${ROWS[ids[0]].fam})`)});
 document.querySelectorAll('#page .dots').forEach(b=>b.innerHTML=famDots(byId[b.dataset.s]));
 document.querySelectorAll('#page .foot .rin').forEach(x=>{const c=x.closest('.sec'),s=c&&byId[c.id];if(s)x.innerHTML=rinHTML(s)});
 document.querySelectorAll('#page details.onotes[data-auto]').forEach(d=>{if(!d.dataset.user)d.open=!!d.querySelector('.u:not(.off)')||(layerOn('variants')&&!!d.querySelector('.var:not(.voff),.old:not(.voff),.note.added:not(.voff)'))||(layerOn('glosses')&&!!d.querySelector('.gl'))});
 document.querySelectorAll('#page details.dv[data-di]').forEach(x=>{const s=byId[x.closest('.sec').id],d=s&&(s.div||[])[x.dataset.di];x.hidden=!!d&&!dvPass(d)});
 document.querySelectorAll('#page .dvc').forEach(b=>{const LC=LAY.comments||{};const n=(byId[b.dataset.dv].div||[]).filter(dvPass).length;b.hidden=!n;b.textContent=`${LC.chip||''} ${n}`;b.title=`${LC.chipTitle||''}: ${n}`});meters()}
// panel
function ewHTML(ew){const C=RU.earliest||{},w=ew.witness,wl=(C.witnessLabels||{})[w]??w;
 const loc=ew.locus&&!(C.hideLocusFor||[]).includes(w)&&(!C.locusNeedsLatin||ew.latin);
 let h=`<div class="ew"><b>Earliest witness:</b> ${esc(wl)}${loc?' · '+esc(ew.locus):''}`;
 if(ew.passage)h+=`<div class="q src"><small>earlier text</small>${esc(ew.passage)}</div>`;
 if(ew.latin&&ew.latin!==ew.passage)h+=`<div class="q src"><small>${esc(C.latinLabel||'Latin')}</small>${esc(ew.latin)}</div>`;
 if(C.nearestPrefix&&ew.nearest&&ew.nearest!=='n/a'){const nl=C.nearestLabels||{};h+=`<div class="why">${esc(C.nearestPrefix)}${esc(nl[ew.nearest]||nl['*']||ew.nearest)}</div>`}
 if(C.showReason&&ew.reason)h+=`<div class="why">${esc(ew.reason)}</div>`;
 return h+'</div>'}
// a card's header: a click folds the card to the header
const mhAttr=fold=>` role="button" tabindex="0" aria-expanded="${!fold}" title="Click to fold or unfold"`;
function rowHTML(r,hl,fold){const l=r.links.map(([t,u])=>`<a href="${u}">${esc(t)}</a>`).join('');const N=RU.nearer||{},P=RU.partLabels||{};
 const near=r.near&&N.title?`<div class="ew"><b>${esc(N.title)}</b> ${esc(N.prefix)}${esc((N.labels||{})[r.near]||(N.labels||{})['*']||r.near)}</div>`:'';
 return `<div class="m${hl?' hl':''}${fold?' fold':''}" style="--c:var(--f${r.fam})" id="r${r.id}"><div class="mh"${mhAttr(fold)}><span class="fam">${r.fam}</span><b${r.dating?` title="${esc(r.dating.note)}"`:''}>${esc(workOf(r))}</b>${r.locus?`<span>${esc(r.locus)}</span>`:''}${r.toUnit&&MAN[r.to]?xref(r.to,r.toUnit):''}${repLink(r)}${r.noteref?`<span>${esc(r.noteref)}</span>`:''}${r.note?`<span>${esc(RU.noteLabel||'(note)')}</span>`:''}${r.part&&P[r.part]?`<span>${esc(P[r.part])}</span>`:''}${r.qa?`<span>quoting ${esc(r.qa)}</span>`:''}<span class="lab">${esc(r.label)}</span>${r.attr?`<span class="att" title="${esc(r.attr.reason)}">${r.attr.form==='quotation'?'quoted from':'names'} ${esc(r.attr.cue.length>70?r.attr.cue.slice(0,68)+'…':r.attr.cue)}</span>`:''}<span style="color:var(--mut)">${r.conf.toFixed(2)}${r.status==='possible'?' · possible':''}</span></div>
 <div class="q"><small>${esc(RU.baseTag)}</small>${esc(r.vp)}</div>${enOf(r)}<div class="q src"><small>${esc(r.slab||(FAMI[r.fam]||{}).sourceLabel||RU.sourceLabel)}</small>${esc(r.sp)}</div>${r.fr?`<div class="q src"><small>${esc(RU.frenchLabel||'working French')}</small>${esc(r.fr)}</div>`:''}${r.ew?ewHTML(r.ew):''}${near}${r.dating?`<div class="why rv"><b>Dates:</b> ${esc(r.dating.note)}</div>`:''}<div class="why">${esc(r.reason)}</div>${r.audit?`<div class="why rv"><b>Audit:</b> ${esc(r.audit.verdict)}${r.audit.statusWas?` (was ${esc(r.audit.statusWas)})`:''}${r.audit.labelWas?` (label was ${esc(r.audit.labelWas)})`:''}. ${esc(r.audit.reason)}</div>`:''}${r.labelCheck?`<div class="why rv"><b>Label check:</b> was ${esc(r.labelCheck.was)}. ${esc(r.labelCheck.reason)}</div>`:''}${r.locusCheck?`<div class="why rv"><b>Locus corrected:</b> was ${esc(r.locusCheck.was)}, a reference the source passage cites.</div>`:''}${r.rev?`<div class="why rv"><b>Second judge:</b> ${esc(r.rev.verdict)}${r.rev.verdict==='keep'?` ${Number(r.rev.confidence).toFixed(2)}`:''}. ${esc(r.rev.reason)}</div>`:''}<div class="lk">${l}<span style="color:var(--mut)">${esc(r.page)}</span></div></div>`}
function dvCard(d){const LC=LAY.comments||{},f=dvFam(d);
 return `<div class="m"${f?` style="--c:var(--f${f})"`:''}><div class="mh"${mhAttr(false)}>${f?`<span class="fam">${esc(f)}</span>`:''}<b>${esc(d.src)}</b>${d.w?`<span>${esc(d.w)}</span>`:''}<span class="lab">${esc(LC.chip||'')} ${esc(d.rel||'')}</span>${d.conf?`<span style="color:var(--mut)">${Number(d.conf).toFixed(2)}</span>`:''}</div>
 ${d.q?`<div class="why" style="color:var(--fg)"><b>${esc(d.q)}</b></div>`:''}<div class="why" style="color:var(--fg)">${esc(d.c)}</div>${d.vp?`<div class="q"><small>${esc(LC.baseTag||RU.baseTag)}</small>${esc(d.vp)}</div>`:''}${d.lat?`<div class="q src"><small>${esc(d.src||LC.sourceTag)}</small>${esc(d.lat)}</div>`:''}<div class="lk">${(d.link||[]).map(([t,u])=>`<a href="${u}">${esc(t)}</a>`).join(' ')}</div></div>`}
// a variant's card: the base passage (where the layer has a baseTag), the other reading, and the item's English: the translation's
// words for the base passage, and an English of the other reading with its translator
const vcut=(t,n)=>t.length>n?t.slice(0,n).replace(/\s+\S*$/,'')+' …':t;
const varCard=v=>{const LV=vLay(v),E=v.en||{};return `<div class="m" style="--c:var(--add-line)"><div class="mh"${mhAttr(false)}><span class="fam" style="--c:var(--add-line)">${esc(LV.tag)}</span><b>${esc(v.type)}</b>${v.otherLink?`<a href="${v.otherLink}">${esc(LV.otherLinkLabel)}</a>`:''}</div><div class="why" style="color:var(--fg)">${esc(v.content)}</div>${LV.baseTag&&v.passage?`<div class="q"><small>${esc(LV.baseTag)}</small>${esc(vcut(v.passage,600))}</div>`:''}${v.otherPassage?`<div class="q src"><small>${esc(LV.otherTag)}</small>${esc(vcut(v.otherPassage,LV.baseTag?600:1e9))}</div>`:''}${E.base?`<div class="q en" lang="en"><small>${esc(trLabel('en'))}</small>${esc(E.base)}</div>`:''}${E.other?`<div class="q en" lang="en"><small>${esc(LV.enTag||LV.otherTag)}${E.by?`, ${esc(E.by)}`:''}</small>${esc(E.other).replace(/\n/g,'<br>')}</div>`:''}</div>`};
const glCard=(g,hl,fold)=>`<div class="m${hl?' hl':''}${fold?' fold':''}"><div class="mh"${mhAttr(fold)}><b>${esc(LANG[g.lang]||g.lang)}</b>${g.source?`<span>${esc(g.source)}</span>`:''}</div><div class="q"><small>${esc(LANG[g.lang]||g.lang)}</small><i lang="${esc(g.lang)}">${esc(g.text)}</i></div><div class="q src"><small>English</small>${esc(g.translation)}</div>${g.note?`<div class="why">${esc(g.note)}</div>`:''}</div>`;
// fold or unfold every card in the panel
const foldBar=n=>n>1?`<div class="pfold"><button class="lnk" data-fold="1">Fold all</button> · <button class="lnk" data-fold="0">Unfold all</button></div>`:'';
function select(sid,ids,gid,glAll){const s=byId[sid];if(!s)return;st.sel=sid;save();document.querySelectorAll('#page .sel').forEach(e=>e.classList.remove('sel'));const el=$(sid);if(el)el.classList.add('sel');
 const g=gid&&(s.gl||[]).find(x=>x.id===gid)||null,focus=(ids&&ids.length)||!!g;
 const all=(rowsBySec[sid]||[]).filter(visRow);
 const rs=(focus?all.filter(r=>(ids||[]).includes(r.id)):all).sort((a,b)=>b.conf-a.conf);
 const hidden=focus?0:(rowsBySec[sid]||[]).length-rs.length;
 const more=focus&&all.length>rs.length?`<p><button class="btn" data-all="${sid}">All ${all.length} sources for this section</button></p>`:'';
 const vs=(s.vars||[]).filter(varOn),vars=vs.map(varCard).join('');
 const ins=focus?[]:(IN[sid]||[]).filter(visIn);
 const insE=ins.filter(r=>r.earlier),insL=ins.filter(r=>!r.earlier);
 const inH=(insE.length?`<h3 class="ph">Taken from an earlier edition</h3>`+rowsTable('ine:'+sid,insE,['thence','label','conf','theirsE']):'')+
  (insL.length?`<h3 class="ph">Reused in other editions</h3>`+rowsTable('in:'+sid,insL,['there','label','conf','theirs']):'');
 // a whole section opens with the cards folded if the reader folded them last
 const fold=!focus&&!!st.fold,cards=rs.map(r=>rowHTML(r,false,fold)).join('');
 // a glossed passage: its gloss (with a button for all the glosses of the unit), before or after the reuse cards of the
 // underline clicked, the shorter passage first
 const GLL=(LAY.glosses||{}).label||'Translations',gn=(s.gl||[]).length,gs=g?(glAll?[g,...s.gl.filter(x=>x!==g)]:[g]):[];
 const gh=g?(rs.length?`<h3 class="ph">${esc(GLL)}</h3>`:'')+gs.map((x,i)=>glCard(x,glAll&&!i)).join('')+(!glAll&&gn>1?`<p><button class="btn" data-glall="${esc(g.id)}">All ${gn} ${esc(GLL.toLowerCase())} in this section</button></p>`:''):'';
 const span=at=>Math.min(...(at||[]).map(([,a,b])=>b-a)),gFirst=g&&(!rs.length||span(g.at)<=Math.min(...rs.map(r=>span(r.at))));
 // a heading: its text, translation, notes and layer items above its rows
 const H=s.kind==='heading',rh=(g||H)&&rs.length?'<h3 class="ph">Reuse</h3>':'';
 panel(`<h2>${H?esc(hdName(s)):lbl(s.id)}</h2><div class="sub">${H?'Heading':esc(s.margin)}</div>${H&&!focus?hdPanel(s):''}${foldBar(rs.length+gs.length+(focus?0:vs.length))}${gFirst?gh:''}${rs.length?rh+cards:g||H?'':'<p class="empty">No source shown for this section with the current filters.</p>'}${more}${hidden?`<p class="empty">${hidden} more hidden by filters (possible matches, commonplaces, attributed rows, or a source or layer switched off).</p>`:''}${g&&!gFirst?gh:''}${focus?'':vars}${inH}`);
 if(narrowP()&&(ids||g))$('panel').dataset.open='true'}
function panel(h){$('panel').innerHTML=`<button class="btn only-narrow" data-close style="float:right">Close</button>${h}${verLine()}`;$('panel').scrollTop=0}
// the edition's version, at the foot of every panel
const verLine=()=>`<p class="ver">${esc(M.short)} · version ${esc(M.version||'?')}${M.changed?' of '+esc(M.changed):''} · <a href="${BASE}CHANGELOG.md">changes</a></p>`;
function edInfo(){const n=SEC.filter(s=>s.kind!=='heading').length;
 panel(`<h2>${esc(M.short)}</h2><div class="sub">${esc(M.author)}, ${esc(M.title)}. ${esc(M.imprint)}.</div><p class="lsub">${n} units · ${ROWS.filter(Boolean).length} reuse rows${LAY.comments?` · ${SEC.reduce((a,s)=>a+(s.div||[]).length,0)} divergences`:''}${INROWS.length?` · ${INROWS.length} rows of other editions reuse it`:''}</p>`)}
// a sortable table of reuse rows; the list view and the panel's 'reused in' use it
const COLS={
 unit:{label:'Unit',key:r=>unitKey(M,r.sec),html:r=>`<a href="#${r.sec}" data-row="${r.id}">${esc(lbl(r.sec))}</a>`},
 source:{label:'Source',key:r=>workOf(r)+' '+r.locus,html:r=>`<span class="fam" style="--c:var(--f${r.fam})">${esc(r.fam)}</span> ${esc(workOf(r))}${r.locus?' · '+esc(r.locus):''}${r.toUnit&&MAN[r.to]?' '+xref(r.to,r.toUnit):''}${repLink(r)}`},
 label:{label:'Label',key:r=>r.label,html:r=>esc(r.label)+(r.attr?` <span class="poss" title="${esc(r.attr.cue)}">attributed</span>`:'')},
 conf:{label:'Conf.',key:r=>-r.conf,html:r=>r.conf.toFixed(2)+(r.status==='possible'?' <span class="poss">possible</span>':'')},
 passage:{label:'Passage',key:r=>r.vp,html:r=>`<span class="pas">${esc(r.vp)}</span>`},
 here:{label:'Unit',key:r=>unitKey(M,r.toUnit),html:r=>`<a href="#${r.toUnit}">${esc(lbl(r.toUnit))}</a>`},
 there:{label:'Reused in',key:r=>[r.from,...unitKey(MAN[r.from],r.sec)],html:r=>xref(r.from,r.sec)+(r.via?` <span class="via">through ${esc(r.via)}</span>`:'')},
 theirs:{label:'Passage reused',key:r=>r.sp,html:r=>`<span class="pas">${esc(r.sp)}</span>`},
 thence:{label:'Taken from',key:r=>[r.from,...unitKey(MAN[r.from],r.sec)],html:r=>xref(r.from,r.sec)},
 theirsE:{label:'Earlier passage',key:r=>r.sp,html:r=>`<span class="pas">${esc(r.sp)}</span>`},
 iunit:{label:'Unit',key:r=>unitKey(M,r.sec),html:r=>`<a href="#${r.sec}">${esc(lbl(r.sec))}</a>`},
 dvsrc:{label:'Source',key:r=>r.d.src+' '+(r.d.w||''),html:r=>`<span class="fam" style="--c:var(--f${r.d.fam||(LAY.comments||{}).family||''})">${esc(r.d.fam||(LAY.comments||{}).family||'')}</span> ${esc(r.d.src)}${r.d.w?' · '+esc(r.d.w):''}`},
 dvrel:{label:'Relation',key:r=>-(r.d.sev||0),html:r=>esc(r.d.rel||'')+(r.d.sev?` · ${r.d.sev}`:'')},
 dvtext:{label:'Divergence',key:r=>r.d.q||r.d.c,html:r=>(r.d.q?`<b>${esc(r.d.q)}</b> `:'')+`<span class="pas">${esc(r.d.c)}</span>`},
 vtype:{label:'Change',key:r=>r.v.type,html:r=>esc(r.v.type)},
 vtext:{label:'What changed',key:r=>r.v.content,html:r=>`<span class="pas">${esc(r.v.content)}</span>`},
 gllang:{label:'Language',key:r=>LANG[r.g.lang]||r.g.lang,html:r=>esc(LANG[r.g.lang]||r.g.lang)},
 gltext:{label:'Passage → English',key:r=>r.g.text,html:r=>`<i lang="${esc(r.g.lang)}">${esc(r.g.text)}</i> → “${esc(r.g.translation)}”${r.g.source?` <span class="gsrc">(${esc(r.g.source)})</span>`:''}${r.g.note?` <small class="gsrc">${esc(r.g.note)}</small>`:''}`},
 tftype:{label:'Problem',key:r=>[-(r.f.sev||0),r.f.type],html:r=>esc(tfTag(r.f)+r.f.type)+(r.f.sev>=3?' · major':r.f.sev?` · ${r.f.sev}`:'')},
 tftext:{label:'French → English',key:r=>r.f.fr,html:r=>`<i>${esc(r.f.fr)}</i>${r.f.en?` → “${esc(r.f.en)}”`:' → (not translated)'}. <span class="pas">${esc(r.f.note)}</span>`},
};
// the items of the layers other than reuse, one list per kind (variants: one per layer, by its id), for the list view
function layerItems(inCh){const out={comments:[],variants:{},translation:[],glosses:[]};VLAYS.forEach(l=>out.variants[l.id]=[]);let k=0;
 SEC.forEach(s=>{if(!inCh(s.id))return;(s.div||[]).filter(visDiv).forEach(d=>out.comments.push({id:k++,sec:s.id,d}));
  (s.vars||[]).forEach(v=>{if(varOn(v))out.variants[v.l.id].push({id:k++,sec:s.id,v})});
  if(layerOn('tflags'))trsOf(s).forEach(tl=>TR(s,tl).f.forEach(f=>out.translation.push({id:k++,sec:s.id,f})));
  if(layerOn('glosses'))(s.gl||[]).forEach(g=>out.glosses.push({id:k++,sec:s.id,g}))});
 return out}
const TBL={};
function rowsTable(id,rows,cols){const t=TBL[id]=TBL[id]||{sort:cols[0],dir:1};t.rows=rows;t.cols=cols;
 const K=COLS[t.sort].key,v=rows.map(r=>[K(r),r]),ix=new Map(rows.map((r,i)=>[r,i]));
 v.sort((a,b)=>{const x=a[0],y=b[0];const c=Array.isArray(x)?cmpKey(x,y):x<y?-1:x>y?1:0;return c*t.dir||a[1].id-b[1].id});
 return `<div class="rtw"><table class="rt" data-t="${esc(id)}"><thead><tr>${cols.map(c=>`<th data-sort="${c}" aria-sort="${t.sort===c?(t.dir>0?'ascending':'descending'):'none'}">${COLS[c].label}</th>`).join('')}</tr></thead>
 <tbody>${v.map(([,r])=>`<tr data-i="${ix.get(r)}">${cols.map(c=>`<td class="c-${c}">${COLS[c].html(r)}</td>`).join('')}</tr>`).join('')}</tbody></table></div>`}
// list view: viewer/?ed=<id>&view=list
function viewChrome(){const q=new URLSearchParams(location.search),v=VIEW;if(v!=='text')q.set('view',v);else q.delete('view');if(FOC()!=='orig')q.set('focus',FOC());else q.delete('focus');if(v!=='text'&&LCH)q.set('ch',LCH);else q.delete('ch');if(v==='skeleton'&&SKTO)q.set('to',SKTO);else q.delete('to');
 history.replaceState(null,'','?'+q.toString()+(v==='text'&&st.sel?'#'+st.sel:''));$('vText').setAttribute('aria-pressed',v==='text');$('vList').setAttribute('aria-pressed',v==='list');
 document.querySelectorAll('#focW [data-foc]').forEach(b=>b.setAttribute('aria-pressed',FOC()===b.dataset.foc));
 document.body.classList.toggle('listing',v!=='text')}
function setFocus(f){if(f===FOC())return;st.focus=f;save();viewChrome();$('enPop').hidden=true;
 if(VIEW!=='text')return;
 const rd=$('read'),top=rd.getBoundingClientRect().top,sl=st.sel&&$(st.sel),inV=sl&&sl.getBoundingClientRect().top>=top&&sl.getBoundingClientRect().top<innerHeight-40;
 const el=inV?sl:[...document.querySelectorAll('#page .sec')].find(x=>x.getBoundingClientRect().bottom>top+12),id=el&&el.id,off=el?el.getBoundingClientRect().top:0;
 show(st.chap);if(id&&$(id))rd.scrollTop+=$(id).getBoundingClientRect().top-off;if(st.sel&&byId[st.sel]){select(st.sel)}}
function setView(v){VIEW=v;viewChrome();if(v==='list')listView();else if(v==='skeleton')skelView();else go(st.sel&&byId[st.sel]?st.sel:V.start||CH[0].secs[0].id)}
// a chapter's label for menus: division, chapter, title
const chLabel=c=>{const d=DIVS[c.book]||{};return (d.chapters?`${d.label.split(' · ')[0]}${d.chapterNumbers===false?'':c.chap==='0'?(d.introWord?', '+d.introWord:''):', ch. '+c.chap}: `:'')+ctitle(c)};
function listView(){const C=CH.find(c=>c.key===LCH);if(!C)LCH='';
 const inCh=u=>!LCH||(chOf[u]&&chOf[u].key===LCH);
 const all=ROWS.filter(r=>r&&inCh(r.sec)),out=all.filter(visRow),inA=INROWS.filter(r=>inCh(r.toUnit)),inc=inA.filter(visIn),I=layerItems(inCh);
 // one tab per list: the reuse rows, the rows of other editions that reuse this one, and the items of each layer that is on
 if(HSEL&&!out.some(r=>r.to===HSEL))HSEL='';const outS=HSEL?out.filter(r=>r.to===HSEL):out;
 const T=[['out','Sources used',out.length,`${out.length} of ${all.length} rows`,()=>heritage(out)+(HSEL?`<p class="lsub">${outS.length} rows of ${esc(textShort(HSEL))} only. <button class="lnk" data-hsel="${esc(HSEL)}">Show all sources</button></p>`:'')+rowsTable('list:out',outS,['unit','source','label','conf','passage'])]];
 if(INROWS.length)T.push(['in','Reused in other editions',inc.length,`${inc.length} of ${inA.length} rows`,()=>rowsTable('list:in',inc,['here','there','label','conf','theirs'])]);
 if(layerOn('comments'))T.push(['dv',(LAY.comments||{}).label||'Divergences',I.comments.length,`${I.comments.length} items`,()=>rowsTable('list:dv',I.comments,['iunit','dvsrc','dvrel','dvtext'])]);
 // a tab for each variants layer that is on: var for the first, var-<layer id> for the others
 VLAYS.forEach((l,i)=>{if(!vOn(l))return;const V_=I.variants[l.id],t=i?'var-'+l.id:'var';T.push([t,l.label||'Variants',V_.length,`${V_.length} items`,()=>rowsTable('list:'+t,V_,['iunit','vtype','vtext'])])});
 if(layerOn('glosses'))T.push(['gl',(LAY.glosses||{}).label||'Translations',I.glosses.length,`${I.glosses.length} passages`,()=>rowsTable('list:gl',I.glosses,['iunit','gllang','gltext'])]);
 if(layerOn('tflags'))T.push(['tf',LAY.tflags.label,I.translation.length,`${I.translation.length} places`,()=>rowsTable('list:tf',I.translation,['iunit','tftype','tftext'])]);
 const cur=T.find(t=>t[0]===LTAB)||T[0];
 const tabs=T.length>1?`<div class="seg ltabs" role="group">${T.map(t=>`<button data-ltab="${esc(t[0])}" aria-pressed="${t===cur}">${esc(t[1])} (${t[2]})</button>`).join('')}</div>`:'';
 const sel=`<select id="lch" class="edsel lch" aria-label="Chapter"><option value="">All chapters</option>${CH.map(c=>`<option value="${esc(c.key)}"${c.key===LCH?' selected':''}>${esc(chLabel(c))}</option>`).join('')}</select>`;
 $('page').innerHTML=`<div class="chead">${esc(M.short)}</div><h1 class="ctitle">${C?esc(ctitle(C)):'All items, as a list'}</h1><div class="lbar">${sel}${tabs}</div><p class="lsub">${cur[3]} shown${C?' in this chapter':''}. The filters in the top bar apply: switch a layer on to list its items. Click a row to see it on the right, a column head to sort, a unit to read it. The contents list picks a chapter.</p>`+cur[4]();
 $('lch').onchange=e=>{LCH=e.target.value;viewChrome();listView()};
 document.querySelectorAll('.rail a').forEach(a=>a.classList.toggle('on',!!LCH&&a.dataset.ch===LCH))}
// heritage: the texts an edition's rows draw on, by year of first printing, and the relations between them that the data
// record. Reuse rows of this edition (and of another edition between two of these texts); translations (catalogue
// "original"); earlier witnesses of a source's passage (rows' "earliest", and "quoting"); repeats; skeleton maps.
let HSEL='',HOPEN=true;
function heritage(rows){
 const yr=v=>{const m=String(v||'').match(/\d{4}/);return m?+m[0]:null},T=id=>(CAT.texts||[]).find(x=>x.id===id)||edEntry(id)||{};
 const sur=a=>{const w=String(a||'').split(/ and |,/)[0].trim().split(' ');return /^(Le|La)$/.test(w[w.length-2])?w.slice(-2).join(' '):w.pop()},cut=(t,n)=>t.length>n?t.slice(0,n-1).replace(/\s+\S*$/,'')+' …':t;
 const N=new Map(),E=new Map();
 const node=(id,o)=>{if(!N.has(id))N.set(id,Object.assign({id,n:0,tip:{}},o));return N.get(id)};
 const edge=(a,b,kind,k,o)=>{if(!a||!b||a===b)return;const key=a+'|'+b+'|'+kind,e=E.get(key)||Object.assign({a,b,kind,n:0,tip:{}},o||{});e.n+=k;E.set(key,e);return e};
 // a text's label: author's surname, the title to its first comma, the translator
 const tnode=id=>{if(N.has(id))return N.get(id);const t=T(id),e=edEntry(id),tr=(String(t.title||'').match(/trad\.\s+(.+)$/)||[])[1];
  const label=`${t.authorShort||sur(t.author)}, ${cut(String(t.title||id).split(/,| ou /)[0],30)}${tr?' ('+sur(tr)+')':''}`;
  return node(id,{label,year:yr(t.first||t.date),printed:yr(t.date),kind:id===ED?'me':e?'ed':'text',t})};
 const onode=id=>{const t=T(id);if(!t.original)return null;const o=t.original;return node('orig:'+id,{label:`${sur(t.author)}, ${cut(o.title.split(';')[0],34)}`,year:yr(o.date),kind:'orig',lang:o.lang})};
 // an earliest-witness label: "Grotius 1625" (an original in the catalogue), "Barbeyrac note", "ancient: Livy", "modern: Locke"
 const wnode=(w,to)=>{if(!w||/^(intermediate|not found|n\/a)$/i.test(w))return null;let m=w.match(/^(.+?)\s+(\d{4})$/);
  if(m){const t=(CAT.texts||[]).find(x=>x.original&&yr(x.original.date)===+m[2]&&sur(x.author)===m[1]);return t?onode(t.id):node('w:'+w,{label:m[1],year:+m[2],kind:'other'})}
  if(/^Barbeyrac note/i.test(w))return /Barbeyrac/.test(T(to).title||'')?null:node('w:barbeyrac',{label:"Barbeyrac's notes",year:1706,kind:'other',note:'Barbeyrac’s notes to his translations of Pufendorf (from 1706) and Grotius (1724)'});
  if((m=w.match(/^ancient:\s*(.+)/i)))return Object.assign(node('anc',{label:'Ancient authors',year:null,kind:'anc'}),{});
  if((m=w.match(/^modern:\s*(.+)/i))){const t=(CAT.texts||[]).find(x=>sur(x.author)===m[1].trim());if(t)return onode(t.id)||tnode(t.id);const o=node('mod',{label:'Other modern authors',year:null,kind:'anc'});o.tip[m[1].trim()]=(o.tip[m[1].trim()]||0)+1;return o}
  return null};
 const me=tnode(ED);me.year=yr((edEntry(ED)||{}).date);
 // a table whose text is a later translation of what the edition drew on (dating.via "original"): its rows come from the original
 rows.forEach(r=>{const o=r.dating&&r.dating.via==='original'?onode(r.to):null,k=o?o.id:r.to,s=o||tnode(r.to);if(o)o.src=r.to;s.n++;s.fam=s.fam||r.fam;const e=edge(k,ED,'reuse',1,{fam:r.fam});e.tip[r.label]=(e.tip[r.label]||0)+1;
  if(r.ew){const w=wnode(r.ew.witness,r.to);if(w){const tr=w.id==='orig:'+r.to;const x=edge(w.id,k,tr?'trans':'witness',1);if(x)if(w.id==='anc'){const nm=r.ew.witness.replace(/^ancient:\s*/i,'');x.tip[nm]=(x.tip[nm]||0)+1;w.tip[nm]=(w.tip[nm]||0)+1}}}
  if(r.qa){const a=node('anc',{label:'Ancient authors',year:null,kind:'anc'}),x=edge('anc',k,'witness',1),nm='quoting '+r.qa.split(',')[0];x.tip[nm]=(x.tip[nm]||0)+1;a.tip[r.qa.split(',')[0]]=(a.tip[r.qa.split(',')[0]]||0)+1}
  if(r.rep&&r.rep.edition){tnode(r.rep.edition);edge(r.rep.edition,k,'repeats',1)}});
 // translations of the texts in the graph, whether or not a row reaches back to the original
 [...N.values()].filter(n=>n.kind==='text'||n.kind==='ed').forEach(n=>{const o=onode(n.id);if(o)edge(o.id,n.id,'trans',0)});
 (CAT.reuse||[]).forEach(t=>{if(t.from!==ED&&N.has(t.from)&&N.has(t.to))edge(t.to,t.from,'table',t.rows||0)});
 (CAT.skeletons||[]).forEach(k=>{if(k.from===ED&&k.blocks&&N.has(k.to))edge(k.to,ED,'order',k.sectionsInBlocks||0,{fam:N.get(k.to).fam})});
 const V_=[...N.values()];if(V_.length<2)return '';
 // layout: one lane per text, its label in a column on the left; a timeline on the right, undated texts in its first column
 const und=V_.filter(n=>n.year==null).sort((a,b)=>a.label.localeCompare(b.label)),dat=V_.filter(n=>n.year!=null).sort((a,b)=>a.year-b.year||(a.kind==='orig'?-1:0)-(b.kind==='orig'?-1:0)||a.label.localeCompare(b.label));
 const W=Math.max(340,Math.min(1060,($('page').clientWidth||800))),LH=22,TOP=8,H=TOP+(und.length+dat.length)*LH+30,LW=W<600?Math.round(W*.5):Math.min(300,Math.round(W*.4)),UC=und.length?54:0,X0=LW+UC+18,X1=W-12;
 const y0=Math.min(...dat.map(n=>n.year)),y1=Math.max(...dat.map(n=>n.year)),sx=y=>X0+(y1>y0?(y-y0)*(X1-X0)/(y1-y0):(X1-X0)/2);
 [...und,...dat].forEach((n,i)=>{n.y=TOP+i*LH+LH/2;n.x=n.year==null?LW+8+UC/2:sx(n.year)});
 const maxN=Math.max(1,...V_.map(n=>n.n)),es=[...E.values()],maxE=k=>Math.max(1,...es.filter(e=>e.kind===k).map(e=>e.n));
 const rad=n=>n.kind==='me'?7:n.n?3+5*Math.sqrt(n.n/maxN):3.2;
 const KT={reuse:'reuse rows of this edition',trans:'translated as',witness:'the source’s passage stands earlier in',table:'reuse rows of that text’s own edition',repeats:'repeated in',order:'sections in the same order (skeleton map)'};
 let g='';const tipOf=o=>Object.entries(o).sort((a,b)=>b[1]-a[1]).slice(0,8).map(([k,v])=>`${k} ${v}`).join(', ');
 es.sort((a,b)=>(a.kind==='reuse')-(b.kind==='reuse')).forEach(e=>{let A=N.get(e.a),B=N.get(e.b);if(!A||!B)return;if((A.year??-1e4)>(B.year??-1e4)){[A,B]=[B,A]}
  const w=e.kind==='reuse'?1+6*Math.sqrt(e.n/maxE('reuse')):e.kind==='table'?.8+3*Math.sqrt(e.n/maxE('table')):e.kind==='order'?1.6:1.1+2.4*Math.sqrt(e.n/Math.max(1,maxE(e.kind)));
  const dx=Math.max(10,Math.abs(B.x-A.x)/2);
  const d=`M${A.x.toFixed(1)},${A.y.toFixed(1)} C${(A.x+dx).toFixed(1)},${A.y.toFixed(1)} ${(B.x-dx).toFixed(1)},${B.y.toFixed(1)} ${B.x.toFixed(1)},${B.y.toFixed(1)}`;
  const tip=`${A.label}${A.year?' '+A.year:''} → ${B.label}${B.year?' '+B.year:''}: ${KT[e.kind]}${e.n?' · '+e.n:''}${Object.keys(e.tip).length?' ('+tipOf(e.tip)+')':''}`;e.tt=tip;
  g+=`<path class="he ${e.kind}" d="${d}" stroke-width="${w.toFixed(2)}"${e.fam&&(e.kind==='reuse'||e.kind==='order')?` style="stroke:var(--f${e.fam})"`:''}><title>${esc(tip)}</title></path>`});
 let ax='';const span=y1-y0,step=span*(X1-X0)/Math.max(1,X1-X0)>120&&X1-X0<500?50:span>120?25:span>50?10:5;for(let y=Math.ceil(y0/step)*step;y<=y1;y+=step)ax+=`<line class="hg" x1="${sx(y).toFixed(1)}" x2="${sx(y).toFixed(1)}" y1="${TOP}" y2="${H-24}"/><text class="hy" x="${sx(y).toFixed(1)}" y="${H-8}" text-anchor="middle">${y}</text>`;
 if(UC)ax+=`<line class="hg" x1="${LW+8+UC}" x2="${LW+8+UC}" y1="${TOP}" y2="${H-24}" stroke-dasharray="2 3"/><text class="hy" x="${LW+8+UC/2}" y="${H-8}" text-anchor="middle">undated</text>`;
 const fit=(t,yr)=>{const m=Math.floor((LW-6)/6.4)-(yr?5:0);return t.length>m?t.slice(0,m-1)+'…':t};
 const nodes=[...und,...dat].map(n=>{const r=rad(n);
  const all=ROWS.filter(x=>x&&x.to===(n.src||n.id)).length,t=n.t||{};
  const tip=n.kind==='me'?`${n.label} (${n.year}): this edition`:n.kind==='orig'?(n.src?`${n.label} (${n.year}), read in ${T(n.src).title||n.src} (${T(n.src).date||''})${all?`: ${n.n} rows shown of ${all}`:''}`:`${n.label} (${n.year}), the original of a translation the edition’s sources include`):n.kind==='anc'?`${n.label} behind the sources’ passages: ${tipOf(n.tip)}`:
   `${n.label}${t.imprint?' ('+t.imprint+')':n.year?' ('+n.year+')':''}${n.printed&&n.year&&n.printed!==n.year?`, first printed ${n.year}, read in the ${n.printed} printing`:''}${all?`: ${n.n} rows shown of ${all}`:''}${n.note?'. '+n.note:''}`;
  const pick=n.n&&n.kind!=='me',lk=es.filter(e=>e.tt&&(e.a===n.id||e.b===n.id)).sort((a,b)=>b.n-a.n).map(e=>e.tt),lks=lk.length?'\n'+lk.slice(0,8).join('\n')+(lk.length>8?`\n… and ${lk.length-8} more`:''):'';
  return `<g class="hn ${n.kind}${HSEL===(n.src||n.id)?' on':''}"${pick?` data-hsel="${esc(n.src||n.id)}" tabindex="0" role="button"`:''}><title>${esc(tip+(pick?'. Click to list its rows.':'')+lks)}</title><rect class="hr" x="0" y="${(n.y-LH/2).toFixed(1)}" width="${W}" height="${LH}"/><line class="hl" x1="${LW+4}" x2="${(n.x-r-2).toFixed(1)}" y1="${n.y.toFixed(1)}" y2="${n.y.toFixed(1)}"/><text x="${LW}" y="${(n.y+4).toFixed(1)}" text-anchor="end">${esc(fit(n.label,n.year))}${n.year?` <tspan class="hy">${n.year}</tspan>`:''}</text><circle cx="${n.x.toFixed(1)}" cy="${n.y.toFixed(1)}" r="${r.toFixed(1)}"${n.fam?` style="fill:var(--f${n.fam})"`:''}/></g>`}).join('');
 const leg=[['reuse','reuse rows of this edition (width: count)'],['trans','translation from the original'],['witness','the source’s passage stands earlier there'],['table','rows of that text’s own edition'],['repeats','repeated in a later text'],['order','same order of topics (skeleton map)']].filter(([k])=>es.some(e=>e.kind===k)).map(([k,t])=>`<span><svg width="26" height="8"><path class="he ${k}" d="M1,4 L25,4" stroke-width="2"/></svg>${t}</span>`).join('');
 return `<details class="her"${HOPEN?' open':''}><summary>Heritage: the texts these rows draw on, and how they relate</summary><svg class="hplot" viewBox="0 0 ${W} ${H}" width="${W}" height="${H}" role="img" aria-label="Heritage of ${esc(M.short)}">${ax}${nodes.replace(/<circle[^>]*\/>/g,'')}${g}${[...und,...dat].map(n=>`<circle class="hc ${n.kind}" cx="${n.x.toFixed(1)}" cy="${n.y.toFixed(1)}" r="${rad(n).toFixed(1)}"${n.fam?` style="fill:var(--f${n.fam})"`:''}/>`).join('')}</svg><div class="hleg">${leg}</div><p class="lsub">Texts are placed by year of first printing. The rows shown follow the filters${LCH?' and the chapter':''}. Click a text to list its rows below; click it again for all.</p></details>`}
// the panel for a row of the list view: the item in full, with a link to its unit in the text
function itemPanel(tab,x){const read=u=>`<a href="#${u}">Read ${esc(lbl(u))} in the text</a>`;let h;
 if(tab==='list:tf'){const E=TR(byId[x.sec],x.f.tl),g=E&&E.g[x.f.k];if(g){showEN(x.sec,g[0],'',x.f.tl);return}h=''}
 if(tab==='list:out')h=`<h2>${lbl(x.sec)}</h2><div class="sub">${read(x.sec)}</div>${rowHTML(x,false)}`;
 else if(tab==='list:in')h=`<h2>${lbl(x.toUnit)}</h2><div class="sub">Reused in ${xref(x.from,x.sec)} · ${read(x.toUnit)}</div>${rowHTML(x,false)}`;
 else if(tab==='list:dv')h=`<h2>${lbl(x.sec)}</h2><div class="sub">${read(x.sec)}</div>${dvCard(x.d)}`;
 else if(tab==='list:var'||tab.startsWith('list:var-'))h=`<h2>${lbl(x.sec)}</h2><div class="sub">${read(x.sec)}</div>${varCard(x.v)}`;
 else if(tab==='list:gl')h=`<h2>${lbl(x.sec)}</h2><div class="sub">${read(x.sec)}</div>${glCard(x.g)}`;
 if(h===undefined)return;panel(h);$('panel').dataset.open='true'}
function resort(th){const tb=th.closest('table'),id=tb.dataset.t,t=TBL[id],c=th.dataset.sort;if(t.sort===c)t.dir=-t.dir;else{t.sort=c;t.dir=1}tb.outerHTML=rowsTable(id,t.rows,t.cols)}
// translation layer
const tfType=t=>({mistranslation:'Mistranslation',shift:'Shift',omission:'Omission',addition:'Addition',terminology:'Term','false friend':'False friend'}[t]||String(t||'').replace(/^./,c=>c.toUpperCase()));
const tflHTML=f=>`<div class="tfl"><b>${tfType(f.type)}${f.sev>=3?' · major':''}</b> · <i>${esc(f.fr)}</i>${f.en?` → “${esc(f.en)}”`:' → (not translated)'}. ${esc(f.note)}</div>`;
let enMode='tr';try{enMode=localStorage.getItem('nleEnMode')||'tr'}catch(e){}
function txOffset(tx,node,off){const w=document.createTreeWalker(tx,NodeFilter.SHOW_TEXT,{acceptNode:n=>n.parentElement.closest('.old,.pb')?NodeFilter.FILTER_REJECT:NodeFilter.FILTER_ACCEPT});let pos=0,n;
 if(node.nodeType!==3){const r=document.createRange();r.setStart(tx,0);r.setEnd(node,off);const f=r.cloneContents();const d=document.createElement('div');d.appendChild(f);d.querySelectorAll('.old,.pb').forEach(x=>x.remove());return d.textContent.length}
 while(n=w.nextNode()){if(n===node)return pos+off;pos+=n.data.length}return pos}
// a selection in a unit's text: the original sentences it covers, for each translation the unit has ({sid, idx: {lang: [..]}, rect})
function selIdx(){if(!layerOn('translation'))return null;const sel=getSelection();if(!sel.rangeCount||sel.isCollapsed)return null;const r=sel.getRangeAt(0);const tx=r.commonAncestorContainer.nodeType===1?r.commonAncestorContainer.closest('.tx'):r.commonAncestorContainer.parentElement.closest('.tx');
 if(!tx)return null;const sec=tx.closest('.sec');const s=byId[sec.id];if(!s||!trsOf(s).length)return null;
 const a=txOffset(tx,r.startContainer,r.startOffset),b=txOffset(tx,r.endContainer,r.endOffset),out={};
 // a translation shown as the text: the selected sentences of that translation, then the original sentences aligned with them
 const tl=tx.dataset.tl;if(tl&&TR(s,tl)){const {es}=trGroups(s,tl),ej=es.map((sp,j)=>sp[0]<b&&sp[1]>a?j:-1).filter(j=>j>=0);
  const idx=[...new Set(TR(s,tl).g.filter(g=>g[1].some(j=>ej.includes(j))).flatMap(g=>g[0]))].sort((x,y)=>x-y);if(idx.length)out[tl]=idx}
 else trsOf(s).forEach(tl=>{const idx=TR(s,tl).fs.map((sp,i)=>sp[0]<b&&sp[1]>a?i:-1).filter(i=>i>=0);if(idx.length)out[tl]=idx});
 return Object.keys(out).length?{sid:sec.id,idx:out,rect:r.getBoundingClientRect()}:null}
function markPhrase(text,phrases){let h=esc(text);phrases.forEach(f=>{if(!f.ph)return;const e=esc(f.ph);const i=h.indexOf(e);if(i>=0)h=h.slice(0,i)+`<mark class="tf s${f.sev}" title="${esc(f.type+': '+f.note)}">${e}</mark>`+h.slice(i+e.length)});return h}
// the panel of a unit's translation tl (default: the one shown as the text, else the unit's first): the groups with idx, or all
function showEN(sid,idx,extra,tl){const s=byId[sid];if(!s)return;tl=tl||(FOC()!=='orig'?FOC():trsOf(s)[0]);const E=TR(s,tl);if(!E)return;const L=TRL[tl].l;const frT=i=>{const sp=E.fs[i];return plainOf(s).slice(sp[0],sp[1])};
 const gs=E.g.map((g,k)=>({k,f:g[0],e:g[1]})).filter(g=>!idx||g.f.some(i=>idx.includes(i)));
 const fl=k=>(E.f||[]).filter(f=>f.k===k);
 const tt=tfType;
 const flagHTML=k=>fl(k).map(tflHTML).join('');
 let body='';
 const OF=FOC()===tl,ES=trSents(s,tl).S;
 if(enMode==='tr'){body=OF?`<div class="ent" lang="${esc((edEntry(ED)||{}).lang||'')}">${gs.map(g=>markPhrase(g.f.map(frT).join(' '),fl(g.k).map(f=>({ph:f.fr,sev:f.sev,type:tt(f.type),note:f.note})))).join(' ')}</div>`
  :`<div class="ent" lang="${esc(tl)}">${gs.map(g=>markPhrase(g.e.map(j=>ES[j]).join(' '),fl(g.k).map(f=>({ph:f.en,sev:f.sev,type:tt(f.type),note:f.note})))).join(' ')}</div>`;const n=gs.reduce((a,g)=>a+fl(g.k).length,0);if(n)body+=`<p class="enhd">${n} translation ${n>1?'problems':'problem'} in this passage. Underlined; see Compare.</p>`}
 else body=gs.map(g=>`<div class="cmp"><div class="fr">${markPhrase(g.f.map(frT).join(' '),fl(g.k).map(f=>({ph:f.fr,sev:f.sev,type:tt(f.type),note:f.note})))}</div><div class="en" lang="${esc(tl)}">${markPhrase(g.e.map(j=>ES[j]).join(' ')||'—',fl(g.k).map(f=>({ph:f.en,sev:f.sev,type:tt(f.type),note:f.note})))}</div>${flagHTML(g.k)}</div>`).join('');
 const all=idx&&gs.length<E.g.length?`<button class="btn" data-enall="${sid}" data-tl="${esc(tl)}">Whole section</button>`:'';
 panel(`<h2>${lbl(s.id)} · ${esc(OF?ORIG():L.label)}</h2><div class="sub">${esc(fill(E.p||E.p===0?L.panelNote:String(L.panelNote||'').replace(/,?\s*p\.\s*\{page\}[^.;]*/,''),{page:E.p}))}</div>
 <div class="seg" role="group"><button data-enmode="tr" aria-pressed="${enMode==='tr'}">${OF?esc(ORIG()):'Translation'}</button><button data-enmode="cmp" aria-pressed="${enMode==='cmp'}">Compare</button></div> ${all}${body}${extra||''}`);
 $('panel').dataset.open='true';enState={sid,idx,tl}}
let enState=null;const plainCache={};
// A translation shown as the text (?focus=<lang>). The original's marks (reuse, variants, glosses) are carried over by the
// sentence alignment: a position inside an aligned group of original sentences goes to the same proportion of the group's
// translation, moved to the nearest word boundary. Cross-references are found by their number inside the group; translation
// problems by their words in the translation.
const trCache={},TF=[];
// a translation's sentences, with the page numbers of the printed translation (<412>; with the unit's pages, any printed page
// they list, <xlvj>) taken out as page breaks
function trSents(s,tl){const c=s._ts||Object.defineProperty(s,'_ts',{value:{},enumerable:false})._ts;if(c[tl])return c[tl];const E=TR(s,tl),pb=[],S=[];let p=0;
 const PG=new Set((E.pg||[]).map(x=>String(x.printed)));
 E.s.forEach(t=>{let o='',i=0,m;const re=/ ?<([^<>\s]{1,12})> ?/g;while((m=re.exec(t))){if(!/^\d+$/.test(m[1])&&!PG.has(m[1]))continue;o+=t.slice(i,m.index);const sp=m[0].startsWith(' ')&&m[0].endsWith(' ')&&o.length?' ':'';pb.push([p+o.length+sp.length,m[1]]);o+=sp;i=m.index+m[0].length}o+=t.slice(i);S.push(o);p+=o.length+1});
 return c[tl]={S,pb}}
// the first translation (s.en) under the earlier names, which tools/viewer_audit.js calls
const enSents=s=>trSents(s,TRS[0].tl),enGroups=s=>trGroups(s,TRS[0].tl),enCompose=s=>trCompose(s,TRS[0].tl),hdEN=s=>hdTR(s,TRS[0].tl),enLabel=()=>trLabel((TRS[0]||{}).tl);
function trGroups(s,tl){const E=TR(s,tl),fs=E.fs,es=[],{S,pb}=trSents(s,tl);let p=0;S.forEach(t=>{es.push([p,p+t.length]);p+=t.length+1});
 const G=E.g.map((g,k)=>g[0].length&&g[1].length?{k,f0:fs[Math.min(...g[0])][0],f1:fs[Math.max(...g[0])][1],e0:es[Math.min(...g[1])][0],e1:es[Math.max(...g[1])][1]}:null).filter(Boolean).sort((a,b)=>a.f0-b.f0);
 return {G,es,pb,text:S.join(' ')}}
function trCompose(s,tl){const ck=tl+'|'+s.id;if(trCache[ck])return trCache[ck];
 const {G,es,pb,text}=trGroups(s,tl),n=text.length,u=s._u,mk=s._mk||{},E=TR(s,tl),TLB=trLabel(tl),EV=tl==='en';
 const mapX=(x,end)=>{for(let i=0;i<G.length;i++){const q=G[i];if(x<q.f0)return end&&i?G[i-1].e1:q.e0;if(x<=q.f1)return Math.round(q.e0+(x-q.f0)*(q.e1-q.e0)/Math.max(1,q.f1-q.f0))}return G.length?G[G.length-1].e1:0};
 const isW=c=>c!==undefined&&/\S/.test(c);
 const snapA=x=>{if(!isW(text[x])){while(x<n&&!isW(text[x]))x++;return x}let l=x;while(l>0&&isW(text[l-1]))l--;let r=x;while(r<n&&isW(text[r]))r++;while(r<n&&!isW(text[r]))r++;return x-l<=r-x?l:r};
 const snapB=x=>{if(x>0&&!isW(text[x-1])){while(x>0&&!isW(text[x-1]))x--;return x}let r=x;while(r<n&&isW(text[r]))r++;let l=x;while(l>0&&isW(text[l-1]))l--;while(l>0&&!isW(text[l-1]))l--;return r-x<=x-l?r:l};
 const mapR=L=>(L||[]).map(([a,b,id])=>{const A=snapA(mapX(a,false));let B=snapB(mapX(b,true));if(B<=A){B=A;while(B<n&&isW(text[B]))B++}return B>A?[A,B,id]:null}).filter(Boolean);
 // paragraph breaks: at the sentence of the translation that starts nearest the carried-over position
 const para=[...new Set((u.para||[]).map(k=>{const X=mapX(k,false);let best=0;es.forEach(([a])=>{if(Math.abs(a-X)<Math.abs(best-X))best=a});return best}))].filter(k=>k>0);
 const grp=x=>G.find(q=>x>=q.f0&&x<=q.f1),used=new Set(),xr=[];
 (u.xr||[]).forEach(([a,b,t])=>{const q=grp(a);if(!q)return;const num=String(t).split('.').pop();if(!/^\d+$/.test(num))return;
  const re=new RegExp('(§+\\.?\\s*)?\\b'+num+'\\b','g'),seg=text.slice(q.e0,q.e1);let m;while((m=re.exec(seg))){const A=q.e0+m.index;if(!used.has(A)){used.add(A);xr.push([A,A+m[0].length,t]);break}}});
 // translation problems: their words inside the aligned group; failing that, the nearest in the unit's translation, then in its notes
 const en=(E.n||[]).filter(x=>x.trim().length>2),flag=[],nflag=en.map(()=>[]);
 (E.f||[]).forEach(f=>{if(!f.en)return;const q=G.find(x=>x.k===f.k),L=f.en.length;
  if(q){const i=text.slice(q.e0,q.e1).indexOf(f.en);if(i>=0){flag.push([q.e0+i,q.e0+i+L,f.id]);return}}
  let b=-1;for(let i=text.indexOf(f.en);i>=0;i=q?text.indexOf(f.en,i+1):-1)if(b<0||Math.abs(i-q.e0)<Math.abs(b-q.e0))b=i;
  if(b>=0){flag.push([b,b+L,f.id]);return}
  const k=en.findIndex(x=>x.includes(f.en));if(k>=0){const i=en[k].indexOf(f.en);nflag[k].push([i,i+L,f.id])}});
 // variants: an item that gives the English words for its base passage (en.base, parts joined by " … ") has those words marked
 // in the English, found with any spacing nearest the carried-over place; failing that (and in another translation), its marks
 // are carried over like the others
 const VI={};(s.vars||[]).forEach(v=>{VI[v.id]=v});const vt=(mk.vars||{}).t||[],vM=[],vHit=[],vEnd={},vAt={};
 vt.forEach(r=>{(vAt[r[2]]=vAt[r[2]]||[]).push(r)});
 const enFind=(part,near)=>{const tk=part.match(/\w+|[^\w\s]/g);if(!tk)return null;const re=new RegExp(tk.map(t=>t==='-'?'-?':t.replace(/[.*+?^${}()|[\]\\]/g,'\\$&')).join('\\s*'),'g');let b=null,m;
  while((m=re.exec(text))){if(!b||Math.abs(m.index-near)<Math.abs(b[0]-near))b=[m.index,m.index+m[0].length];if(!m[0].length)re.lastIndex++}return b};
 const vPos=v=>{const r=vAt[v.id];return r?r[0][0]:v.orT.length?v.orT[0]:null};
 (s.vars||[]).forEach(v=>{const B=EV&&v.en&&v.en.base,p=vPos(v);if(!B||p===null)return;const near=mapX(p,false),hits=B.split(' … ').map(x=>enFind(x,near)).filter(Boolean);
  if(hits.length){hits.forEach(([a,b])=>vHit.push([a,b,v.id]));vEnd[v.id]=Math.max(...hits.map(h=>h[1]))}});
 vt.forEach(r=>{if(!(r[2] in vEnd))vM.push(...mapR([r]))});vM.push(...vHit);   // the words found last: they win where marks overlap
 // the other readings (struck through in the original, or shown as additions where they are the later text), at the carried-over
 // place; an item's English of the other reading (en.other) stands in place of the original's, after the base words when found
 const old={},hasEn=v=>EV&&v&&v.en&&v.en.other&&v.placed!==false;
 const sp=(X,h)=>/[\w(“‘"']/.test(text[X]||'')?h.replace(/<\/span>$/,' </span>'):h;
 Object.entries((mk.old||{}).t||{}).forEach(([p,h])=>{const X=snapA(mapX(Number(p),false));h.forEach(x=>{if(!hasEn(VI[(x.match(/data-v="([^"]*)"/)||[])[1]]))(old[X]=old[X]||[]).push(sp(X,x))})});
 (s.vars||[]).filter(hasEn).forEach(v=>{const r=vAt[v.id],LV=vLay(v);
  const X=v.id in vEnd?vEnd[v.id]:v.orT.length?snapA(mapX(v.orT[0],false)):r?snapB(mapX(r[r.length-1][1],true)):null;if(X===null)return;
  (old[X]=old[X]||[]).push(sp(X,`<span class="old" data-v="${esc(v.id)}" title="${esc((LV.enTag||LV.otherTag||'')+(v.en.by?', '+v.en.by:''))}">${esc(' '+v.en.other)}</span>`))});
 const c=Compose.composeUnit({text,i:[],xr,para,notes:[],pb:pb.map(([at,pg])=>[at,tl,0,pg])},{reuse:{t:mapR((mk.reuse||{}).t)},vars:{t:vMerge(vM)},gloss:{t:mapR((mk.gloss||{}).t)},flag:{t:flag},old:{t:old}},id=>ROWS[id].fam,`<span class="pb pbe"${E.pg&&TRL[tl].l.pageLink?' data-tp="{vol}|{printed}"':''} title="Page of the ${esc(TLB)} edition">p. {printed}</span>`);
 // notes: the translation's notes, not aligned; the original's notes after them when they carry marks
 // the original's notes, under the translation's notes, open when a layer that is on marks them (applyFilters)
 const inN=k=>Object.entries(mk[k]||{}).some(([p,v])=>p!=='t'&&Object.keys(v).length),marked=['reuse','vars','gloss','old'].some(inN)||s.notes.some(n=>n.added);
 let notes=en.length?`<div class="notes" lang="${esc(tl)}">${en.map((x,k)=>`<div class="note">${nflag[k].length?Compose.renderPart({text:x},[],[],{},null,[],nflag[k]):esc(x)}</div>`).join('')}</div>`:'';
 if(s.notes.length&&(!en.length||marked))notes+=`<details class="onotes"${en.length?' data-auto="1"':' open'}><summary>${en.length?`Notes of the ${esc(ORIG())} text, with their marks`:`Notes of the ${esc(ORIG())} text (the ${esc(TLB)} has none here)`}</summary>${frNotes(s)}</details>`;
 return trCache[ck]={html:c.html,notes}}
// the sentences of the translation shown as the text that are aligned with a reuse row's passage, for its card
function enOf(r){const F=FOC();if(F==='orig'||r.from)return '';const s=byId[r.sec],E=TR(s,F);if(!E)return '';const P=r.at.filter(x=>x[0]==='t');if(!P.length)return '';
 const fi=E.fs.map((sp,i)=>P.some(([,a,b])=>sp[0]<b&&sp[1]>a)?i:-1).filter(i=>i>=0);
 const ej=[...new Set(E.g.filter(g=>g[0].some(i=>fi.includes(i))).flatMap(g=>g[1]))].sort((a,b)=>a-b);
 return ej.length?`<div class="q en" lang="${esc(F)}"><small>${esc(trLabel(F))}, the aligned sentences</small>${esc(ej.map(j=>trSents(s,F).S[j]).join(' '))}</div>`:''}
function plainOf(s){if(!plainCache[s.id]){const d=document.createElement('div');d.innerHTML=s.html;d.querySelectorAll('.old,.pb').forEach(x=>x.remove());plainCache[s.id]=d.textContent}return plainCache[s.id]}
// the button on selected text: in the original one for each translation of the unit, in a translation one for the original
const onSelEnd=e=>{if(e.target.closest('#enPop'))return;if(hid('sel')){$('enPop').hidden=true;return}setTimeout(()=>{const r=selIdx();const pop=$('enPop');if(!r){pop.hidden=true;return}
 const F=FOC();pop.innerHTML=Object.keys(r.idx).map(tl=>`<button data-pop="${esc(tl)}">${esc(F!=='orig'?ORIG():trLabel(tl))}</button>`).join('');pop.hidden=false;
 pop.style.left=Math.max(4,Math.min(innerWidth-pop.offsetWidth-6,r.rect.right+6))+'px';pop.style.top=Math.max(4,r.rect.top-30)+'px';
 pop.onclick=ev=>{ev.stopPropagation();const b=ev.target.closest('[data-pop]')||pop.querySelector('[data-pop]');pop.hidden=true;if(b)showEN(r.sid,r.idx[b.dataset.pop],'',b.dataset.pop)}},10)};
document.addEventListener('mouseup',onSelEnd);
document.addEventListener('mouseover',e=>{const t=e.target.closest&&e.target.closest('mark.tf[data-tf]');if(t)t.title='';if(t&&layerOn('tflags')){const f=TF[t.dataset.tf-1];if(f)t.title=`${LAY.tflags.label.replace(/s$/,'')}: ${tfTag(f)}${tfType(f.type)}${f.sev>=3?' (major)':''}. ${f.fr} → ${f.en||'(not translated)'}. ${f.note}`}
 const g=e.target.closest&&e.target.closest('.gl');if(!g)return;const x=GL[g.dataset.g];g.title=x&&layerOn('glosses')?(LANG[x.lang]||x.lang)+': '+x.translation:''});document.addEventListener('touchend',e=>setTimeout(()=>onSelEnd(e),250));
$('read').addEventListener('scroll',()=>{$('enPop').hidden=true},{passive:true});
// search, and go to a unit by the patterns in the manifest
const plain={};
let lastQ='';
// what the reader types: a unit's id or the label the viewer shows for it, as written (letter case and spaces aside);
// then the edition's patterns (viewer.goto); then the id or label without its dots, commas, § and ¶
let GOK=null;
const gkey=q=>String(q).normalize('NFC').toLowerCase().replace(/\s+/g,' ').trim(),gloose=q=>gkey(String(q).replace(/[§¶.,:;]/g,' '));
function gotoKeys(){if(GOK)return GOK;const ex={},lo={},put=(o,k,id)=>{if(k&&!(k in o))o[k]=id};const U=SEC.filter(s=>chOf[s.id]&&s.kind!=='heading');
 U.forEach(s=>put(ex,gkey(s.id),s.id));Object.keys(M.aliases||{}).forEach(a=>put(ex,gkey(a),a));U.forEach(s=>put(ex,gkey(lbl(s.id)),s.id));
 U.forEach(s=>put(lo,gloose(s.id),s.id));U.forEach(s=>put(lo,gloose(lbl(s.id)),s.id));return GOK={ex,lo}}
function gotoId(q){q=String(q).trim();if(!q)return null;const K=gotoKeys();if(K.ex[gkey(q)])return K.ex[gkey(q)];let first=null;
 for(const g of V.goto||[]){const m=q.match(new RegExp(g.re,'i'));if(!m)continue;const id=g.id.replace(/\{(\d)\}/g,(x,k)=>g.upper?m[k].toUpperCase():m[k]);if(resolve(id))return id;if(first===null)first=id}
 return K.lo[gloose(q)]||first}
function doSearch(q){q=q.trim();if(!q){return}lastQ=q;
 let id=gotoId(q);if(id&&M.aliases&&M.aliases[id]&&!byId[id])id=M.aliases[id];if(id&&resolve(id)){go(id);return}
 const f=FOC();if(!plain[f]){const d=document.createElement('div');plain[f]=SEC.map(s=>{d.innerHTML=f!=='orig'&&TR(s,f)?trCompose(s,f).html+' '+(TR(s,f).n||[]).map(esc).join(' '):s.html+' '+s.notes.map(n=>n.html).join(' ');return d.textContent})}
 const ql=q.toLowerCase();const res=[];SEC.forEach((s,i)=>{const t=plain[f][i];const j=t.toLowerCase().indexOf(ql);if(j>=0&&s.kind!=='heading')res.push([s,t.slice(Math.max(0,j-60),j+q.length+80),j])});
 panel(`<h2>Search</h2><div class="sub">${res.length} sections contain “${esc(q)}”${res.length>300?' (first 300 shown)':''}</div><div class="res">${res.slice(0,300).map(([s,t])=>`<a href="#${s.id}" data-hit="${s.id}"><b>${lbl(s.id)}</b>${esc(t).replace(new RegExp(esc(q).replace(/[.*+?^${}()|[\]\\]/g,'\\$&'),'ig'),x=>`<mark>${x}</mark>`)}</a>`).join('')}</div>`);
 $('panel').dataset.open='true'}
function resolve(id){if(!byId[id]&&M.aliases&&M.aliases[id])id=M.aliases[id];if(!byId[id]){const k=CH.find(x=>x.key===id);if(k)id=k.secs[0].id}return chOf[id]?id:null}
function go(id,keep){const tp=/^title-/.test(id)&&((TP&&TP.pages)||[]).find(p=>'title-'+p.vol===id);
 if(tp){if(VIEW==='list'){VIEW='text';viewChrome()}const c=chOf[tp.before];if(!c)return;if(st.chap!==c.key||!$(id))show(c.key);const el=$(id);if(el)el.scrollIntoView({block:'start'});if(location.hash.slice(1)!==id)history.replaceState(null,'','#'+id);return}
 id=resolve(id);if(!id)return;if(VIEW==='list'){VIEW='text';viewChrome()}const c=chOf[id];if(st.chap===c.key&&$(id)){const el=$(id);el.scrollIntoView({block:'start'});el.classList.add('flash');setTimeout(()=>el.classList.remove('flash'),1300);if(!keep)select(id)}else show(c.key,id,keep);if(location.hash.slice(1)!==id)history.replaceState(null,'','#'+id)}
function hitRanges(root,q){const ranges=[];if(!root||!q)return ranges;const w=document.createTreeWalker(root,NodeFilter.SHOW_TEXT,{acceptNode:n=>n.parentElement.closest('.old,.pb,.mk')?NodeFilter.FILTER_REJECT:NodeFilter.FILTER_ACCEPT});const nodes=[];let txt='',n;while(n=w.nextNode()){nodes.push([n,txt.length]);txt+=n.data}
 const low=txt.toLowerCase(),ql=q.toLowerCase();let i=low.indexOf(ql);
 const at=pos=>{let k=nodes.length-1;while(k>0&&nodes[k][1]>pos)k--;return [nodes[k][0],pos-nodes[k][1]]};
 while(i>=0&&ranges.length<50){const r=document.createRange();const [a,ao]=at(i),[b,bo]=at(i+ql.length-1);r.setStart(a,ao);r.setEnd(b,bo+1);ranges.push(r);i=low.indexOf(ql,i+ql.length)}
 return ranges}
function markHits(id,q){if(window.CSS&&CSS.highlights)CSS.highlights.delete('shl');const rs=hitRanges($(id),q);if(!rs.length)return;
 if(window.CSS&&CSS.highlights&&window.Highlight)CSS.highlights.set('shl',new Highlight(...rs));
 const sel=getSelection();sel.removeAllRanges();sel.addRange(rs[0].cloneRange());
 const r=rs[0].getBoundingClientRect(),rd=$('read');rd.scrollTop+=r.top-rd.getBoundingClientRect().top-rd.clientHeight/3}
function toast(t){const e=document.createElement('div');e.className='toast';e.textContent=t;document.body.appendChild(e);setTimeout(()=>e.remove(),1600)}
function copy(t){(navigator.clipboard?navigator.clipboard.writeText(t):Promise.reject()).then(()=>toast('Copied')).catch(()=>{const ta=document.createElement('textarea');ta.value=t;document.body.appendChild(ta);ta.select();try{document.execCommand('copy');toast('Copied')}catch(e){toast(t)}ta.remove()})}
// marks in the text that a click opens: a translation divergence (its passage compared), a gloss, a page break's scan
function tfMark(t){const m=layerOn('tflags')&&t.closest('#page .sec mark.tf[data-tf]');if(!m)return null;const f=TF[m.dataset.tf-1],sec=m.closest('.sec'),s=sec&&byId[sec.id],E=f&&TR(s,f.tl);return E&&E.g[f.k]?{s,f,E}:null}
const glMark=t=>{const g=layerOn('glosses')&&t.closest('#page .sec .gl[data-g]');return g&&GL[g.dataset.g]?g:null};
// the pages of the units by "<vol>:<scan>" and by "<scan>", the keys a page break carries (data-pg), with their scan links
let PGL=null;
const pgOf=k=>{if(!PGL){PGL={};SEC.forEach(s=>s.pages.forEach(p=>{if(p.z)for(const x of [(p.vol||'')+':'+p.scan,String(p.scan)])if(!PGL[x])PGL[x]=p}))}return PGL[k]||null};
// page breaks with a scan link: a pointer and a title; the click handler opens the scan
function pbLinks(){const T=V.pageLink&&V.pageLink.title;document.querySelectorAll('#page .tx .pb[data-pg]').forEach(b=>{const p=pgOf(b.dataset.pg);if(!p)return;b.classList.add('pbl');b.title=fill(T,p)||'Open the scan of this page'});
 // the page breaks of a translation shown as the text (data-tp "<lang>|<printed>"): the scan of that page of the translation
 document.querySelectorAll('#page .tx .pb[data-tp]').forEach(b=>{const [tl,pg]=b.dataset.tp.split('|'),sec=b.closest('.sec'),E=sec&&TR(byId[sec.id],tl),p=E&&(E.pg||[]).find(x=>String(x.printed)===pg),z=p&&trPageLink(tl,p);
  if(!z)return;b.classList.add('pbl');b.dataset.href=z;b.title=fill(((TRL[tl].l.pageLink||{}).title),trPage(tl,p))||'Open the scan of this page'})}
// events
document.addEventListener('click',e=>{if(e.target.closest('[data-close]')){$('panel').dataset.open='false';return}
 const os=e.target.closest('#page details.onotes>summary');if(os)os.parentElement.dataset.user='1';
 const mh=e.target.closest('.m>.mh');if(mh&&!e.target.closest('a,button,input,select')){const m=mh.parentElement;m.classList.toggle('fold');mh.setAttribute('aria-expanded',!m.classList.contains('fold'));return}
 const fa=e.target.closest('[data-fold]');if(fa){st.fold=fa.dataset.fold==='1';save();document.querySelectorAll('#panel .m').forEach(m=>{m.classList.toggle('fold',st.fold);const h=m.querySelector('.mh');if(h)h.setAttribute('aria-expanded',!st.fold)});return}
 const tr=e.target.closest('#page table.rt tbody tr');if(tr&&!e.target.closest('a,button')){const tb=tr.closest('table'),t=TBL[tb.dataset.t];if(t&&tb.dataset.t.startsWith('list:')){tb.querySelectorAll('tr.on').forEach(x=>x.classList.remove('on'));tr.classList.add('on');itemPanel(tb.dataset.t,t.rows[Number(tr.dataset.i)])}return}
 // the marks of a passage, the innermost first: a cross-reference (the link handler below), a translation divergence, then a
 // reuse underline, with the gloss of a glossed passage above its cards
 const inA=e.target.closest('a[href]'),tm=!inA&&tfMark(e.target);if(tm){const g=glMark(e.target);showEN(tm.s.id,tm.E.g[tm.f.k][0],g?`<h3 class="ph">${esc((LAY.glosses||{}).label||'Translations')}</h3>${glCard(GL[g.dataset.g])}`:'',tm.f.tl);return}
 const u=!inA&&e.target.closest('.u:not(.off)');if(u){e.preventDefault();document.querySelectorAll('#page .hit').forEach(x=>x.classList.remove('hit'));u.classList.add('hit');const sec=u.closest('.sec'),g=glMark(e.target);select(sec.id,u.dataset.m.split(',').map(Number).filter(i=>visRow(ROWS[i])),g&&g.dataset.g);return}
 const th=e.target.closest('th[data-sort]');if(th){resort(th);return}
 const lt=e.target.closest('[data-ltab]');if(lt){LTAB=lt.dataset.ltab;listView();return}
 const hs=e.target.closest('[data-hsel]');if(hs){HSEL=HSEL===hs.dataset.hsel?'':hs.dataset.hsel;listView();return}
 const cl=e.target.closest('[data-chlist]');if(cl){e.preventDefault();LCH=cl.dataset.chlist;setView('list');edInfo();return}
 const sk=e.target.closest('[data-skto]');if(sk){e.preventDefault();e.stopPropagation();LCH=sk.dataset.skch;SKTO=sk.dataset.skto;setView('skeleton');if(narrowR())$('rail').dataset.open='false';return}
 const sg=e.target.closest('[data-skgo]');if(sg){e.preventDefault();VIEW='text';viewChrome();go(sg.dataset.skgo);return}
 const rc=e.target.closest('.rail a[data-ch]');if(rc&&VIEW==='skeleton'){e.preventDefault();LCH=rc.dataset.ch;viewChrome();skelView();return}
 if(rc&&VIEW==='list'){e.preventDefault();LCH=rc.dataset.ch;viewChrome();listView();if(narrowR())$('rail').dataset.open='false';return}
 const rl=e.target.closest('a[data-row]');if(rl){e.preventDefault();const id=rl.getAttribute('href').slice(1);go(id,true);select(id,[Number(rl.dataset.row)]);$('panel').dataset.open='true';return}
 const al=e.target.closest('[data-all]');if(al){select(al.dataset.all);return}
 const ga=e.target.closest('[data-glall]');if(ga){const g=GL[ga.dataset.glall];if(g)select(g.unit,null,g.id,true);return}
 const en=e.target.closest('[data-en]');if(en){showEN(en.dataset.en,null,'',en.dataset.tl);return}
 const hd=e.target.closest('#page [data-hd]');if(hd){if(getSelection().toString().trim())return;select(hd.dataset.hd);$('panel').dataset.open='true';return}
 const ea=e.target.closest('[data-enall]');if(ea){showEN(ea.dataset.enall,null,'',ea.dataset.tl);return}
 const em=e.target.closest('[data-enmode]');if(em){enMode=em.dataset.enmode;try{localStorage.setItem('nleEnMode',enMode)}catch(x){}if(enState)showEN(enState.sid,enState.idx,'',enState.tl);return}
 const tk=e.target.closest('[data-tfk]');if(tk){const f=TF[tk.dataset.tfk-1],sec=tk.closest('.sec'),s=sec&&byId[sec.id],E=f&&TR(s,f.tl);if(E&&E.g[f.k])showEN(s.id,E.g[f.k][0],'',f.tl);return}
 const tc=e.target.closest('[data-tfs]');if(tc){document.querySelectorAll(`#${CSS.escape(tc.dataset.tfs)} details.tfd`).forEach((x,i)=>{x.open=true;if(!i)x.scrollIntoView({block:'nearest'})});return}
 const d=e.target.closest('.dots');if(d){select(d.dataset.s);if(narrowP())$('panel').dataset.open='true';return}
 const dv=e.target.closest('[data-dv]');if(dv){if(!layerOn('comments')){setLayer(LAY.comments,true)}document.querySelectorAll(`#${CSS.escape(dv.dataset.dv)} details.dv[data-di]:not([hidden])`).forEach((x,i)=>{x.open=true;if(!i)x.scrollIntoView({block:'nearest'})});return}
 const c=e.target.closest('[data-copy]');if(c){copy(cite(byId[c.dataset.copy]));return}
 const l=e.target.closest('[data-link]');if(l){copy(location.href.split('#')[0]+'#'+l.dataset.link);return}
 const hit=e.target.closest('[data-hit]');if(hit){e.preventDefault();document.querySelectorAll('.res a.on').forEach(x=>x.classList.remove('on'));hit.classList.add('on');go(hit.dataset.hit,true);markHits(hit.dataset.hit,lastQ);if(narrowP())$('panel').dataset.open='false';return}
 const a=e.target.closest('a[href^="#"]');if(a){e.preventDefault();go(a.getAttribute('href').slice(1));return}
 const pb=e.target.closest('#page .tx .pb.pbl');if(pb){const z=pb.dataset.href||(pgOf(pb.dataset.pg)||{}).z;if(z){if(/^https?:/i.test(z))window.open(z,'_blank','noopener');else location.href=z}return}
 const gm=!inA&&glMark(e.target);if(gm){if(getSelection().toString().trim())return;document.querySelectorAll('#page .hit').forEach(x=>x.classList.remove('hit'));gm.classList.add('hit');select(gm.closest('.sec').id,null,gm.dataset.g);return}
 const sec=e.target.closest('.sec');if(sec&&!e.target.closest('a')){if(getSelection().toString().trim())return;if(window.CSS&&CSS.highlights)CSS.highlights.delete('shl');select(sec.id)}});
$('q').addEventListener('keydown',e=>{if(e.key==='Enter')doSearch(e.target.value)});
document.addEventListener('keydown',e=>{if((e.key==='Enter'||e.key===' ')&&e.target.matches&&e.target.matches('.m>.mh,.hn[data-hsel]')){e.preventDefault();e.target.dispatchEvent(new MouseEvent('click',{bubbles:true}))}});
document.addEventListener('toggle',e=>{if(e.target.classList&&e.target.classList.contains('her'))HOPEN=e.target.open},true);
// filters: the Authors menu (source families; applies to reuse rows and divergence notes) and the Layers menu
// (reuse with its options, divergences, variants)
function redraw(){save();applyFilters();if(st.sel&&VIEW==='text')select(st.sel);srcPop();layPop()}
function setLayer(l,on){if(l.kind==='reuse'){setFams({[l.family]:on});return}
 st.layers[l.id]=on;layerClasses();applyFilters();if(l.kind==='translation'&&!on)$('enPop').hidden=true;save();srcPop();layPop()}
// families: switch some on or off, then redraw everything that shows them
function setFams(ch){Object.assign(st.fams,ch);redraw()}
// the Authors menu: one line per family with its colour, what it shows under the current layers, a bar, and "only"; under
// each family its books (the work labels of its rows and divergence notes), each with its own box when there are two or more
let SRCQ='';
const famBooks=k=>Object.keys(FB[k]||{});
function srcPop(){const n={},nb={},cnt=(f,b)=>{n[f]=(n[f]||0)+1;const k=bkey(f,b);nb[k]=(nb[k]||0)+1};
 ROWS.forEach(r=>{if(r&&st.src&&shown(r))cnt(r.fam,r.book)});
 if(layerOn('comments'))SEC.forEach(s=>(s.div||[]).forEach(d=>{const f=dvFam(d);if(f)cnt(f,d.book)}));
 const fs=FAMS.map(([k,l])=>({k,l,n:n[k]||0,books:famBooks(k).sort((a,b)=>(nb[bkey(k,b)]||0)-(nb[bkey(k,a)]||0)||a.localeCompare(b))})).sort((a,b)=>b.n-a.n),max=Math.max(1,...fs.map(f=>f.n)),on=fs.filter(f=>st.fams[f.k]);
 $('srcDots').innerHTML=on.slice(0,12).map(f=>`<i style="--c:var(--f${f.k})"></i>`).join('');const boffN=Object.keys(st.boff).filter(k=>st.boff[k]).length;$('srcN').textContent=`${on.length}/${fs.length}${boffN?` · ${boffN} book${boffN>1?'s':''} off`:''}`;
 const what=[st.src?'reuse rows'+(st.pos?' (possible matches included)':'')+(st.att?'':' (attributed rows left out)'):'',layerOn('comments')?'divergence notes':''].filter(Boolean);
 // a book's name under its author: without the author's name when the family's label has it
 const bname=(f,b)=>{const p=b.split(',')[0].trim();return p&&p!==b&&f.l.includes(p.split('-')[0])?b.slice(b.indexOf(',')+1).trim():b};
 const nBooks=fs.reduce((a,f)=>a+f.books.length,0);
 $('srcPop').innerHTML=`<div class="sph"><b>Authors and books</b><span class="spa"><button class="btn" data-fa="all">All</button><button class="btn" data-fa="none">None</button></span></div>
 ${fs.length>6||nBooks>8?`<input type="search" class="srcq" placeholder="Find an author or a book" aria-label="Find an author or a book" value="${esc(SRCQ)}">`:''}
 <ul>${fs.map(f=>`<li class="fl${st.fams[f.k]?'':' off'}" style="--c:var(--f${f.k})" data-q="${esc((f.l+' '+f.books.join(' ')).toLowerCase())}"><label title="${esc(f.l)}"><input type="checkbox" data-f="${f.k}"${st.fams[f.k]?' checked':''}><i></i><span>${esc(f.l)}</span></label><span class="mb"><b style="width:${Math.round(100*f.n/max)}%"></b></span><span class="n">${f.n}</span><button class="only" data-only="${f.k}">only</button>
  ${f.books.length>1?`<ul class="bks">${f.books.map(b=>{const k=bkey(f.k,b),c=st.fams[f.k]&&!st.boff[k],x=nb[k]||0;return `<li class="${c?'':'off'}" data-q="${esc(b.toLowerCase())}"><label title="${esc(b)}"><input type="checkbox" data-b="${esc(k)}"${c?' checked':''}><span>${esc(bname(f,b))}</span></label><span class="mb"><b style="width:${Math.round(100*x/max)}%"></b></span><span class="n">${x}</span><button class="only" data-bonly="${esc(k)}">only</button></li>`}).join('')}</ul>`
   :f.books.length===1?`<div class="bk1" title="${esc(f.books[0])}">${esc(bname(f,f.books[0]))}</div>`:''}</li>`).join('')}</ul>
 <p class="spn">${what.length?'Counts: '+what.join(' and ')+'. The Layers menu sets which.':'No layer that shows sources is on. Turn on Reuse or Divergences in the Layers menu.'}</p>${ROWS.length?'<p class="spn"><a href="#" data-her="1">Heritage: how these texts relate</a></p>':''}`;
 document.querySelectorAll('#srcPop [data-f]').forEach(c=>{const k=c.dataset.f;c.indeterminate=!!st.fams[k]&&famBooks(k).some(b=>st.boff[bkey(k,b)])});srcFind()}
// the find box of the Authors menu: hide the lines that do not match
function srcFind(){const q=SRCQ.trim().toLowerCase();document.querySelectorAll('#srcPop li.fl').forEach(li=>{const fm=!q||li.querySelector('label').textContent.toLowerCase().includes(q);
 let any=fm;li.querySelectorAll('.bks li').forEach(b=>{const m=!q||fm||b.dataset.q.includes(q);b.hidden=!m;any=any||m});li.hidden=!any})}
// switch a family on or off (its books all on again), or one book
function setFam(k,on){st.fams[k]=on;famBooks(k).forEach(b=>delete st.boff[bkey(k,b)]);redraw()}
function setBook(key,on){const i=key.indexOf('|'),f=key.slice(0,i),bs=famBooks(f);
 if(on){if(!st.fams[f]){st.fams[f]=true;bs.forEach(b=>st.boff[bkey(f,b)]=true)}delete st.boff[key]}
 else{st.boff[key]=true;if(bs.every(b=>st.boff[bkey(f,b)])){st.fams[f]=false;bs.forEach(b=>delete st.boff[bkey(f,b)])}}
 redraw()}
// the Layers menu: Reuse (with possible matches, attributed rows and the edition's reuse layers), then every other layer
const KORD={comments:0,tflags:1,variants:2,glosses:3};
// the boxes of the Layers menu: only those with something to switch in this edition
let LHAS=null;
function layHas(){if(LHAS)return LHAS;const R=[...ROWS,...INROWS].filter(r=>r&&r.status!=='rejected'),fam=new Set([...ROWS.filter(Boolean).map(r=>r.fam),...SEC.flatMap(s=>(s.div||[]).map(dvFam))]);
 return LHAS={pos:R.some(r=>!(r.status==='match'&&r.label!=='commonplace')),att:R.some(isAtt),fam:f=>fam.has(f),
  kind:{comments:SEC.some(s=>(s.div||[]).length),variants:SEC.some(s=>(s.vars||[]).length),glosses:SEC.some(s=>(s.gl||[]).length),tflags:TF.length>0},
  vl:Object.fromEntries(VLAYS.map(l=>[l.id,SEC.some(s=>(s.vars||[]).some(v=>v.l===l))]))}}
function layPop(){const H=layHas(),RL=LAYS.filter(l=>l.kind==='reuse'&&l.toggle!==false&&H.fam(l.family)),OL=LAYS.filter(l=>l.kind!=='reuse'&&l.toggle!==false&&l.kind!=='translation'&&H.kind[l.kind]!==false&&(l.kind!=='variants'||H.vl[l.id])).sort((a,b)=>(KORD[a.kind]??3)-(KORD[b.kind]??3)),hasRows=ROWS.length>0;
 const cb=(attrs,on,label,tip,cls)=>`<label class="tg${cls?' '+cls:''}"${tip?` title="${esc(tip)}"`:''}><input type="checkbox" ${attrs}${on?' checked':''}> ${label}</label>`;
 const sub=[H.pos?cb('id="tPos"',st.pos,'<span class="dash">Possible matches</span>','Rows the judge rated below 0.5, and commonplaces'):'',
  H.att?cb('id="tAtt"',st.att!==false,'<span class="dotu">Attributed</span>','Rows where the author names the source for the passage: attributed quotations and paraphrases, and citations. Untick to see only unattributed reuse.'):'',
  ...RL.map(l=>cb(`data-l="${esc(l.id)}"`,st.fams[l.family],esc(l.label),l.tooltip))].join('');
 $('layPop').innerHTML=(hasRows?`<div class="lg">${cb('id="tSrc"',st.src,'<b>Reuse</b>','Underline the passages a source reuses, and list the rows in the panel')}${sub?`<div class="lsub${st.src?'':' dis'}">${sub}</div>`:''}</div>`:'')+
  OL.map(l=>`<div class="lg">${cb(`data-l="${esc(l.id)}"`,!!st.layers[l.id],`<b>${esc(l.label)}</b>`,l.tooltip)}${l.tooltip?`<p class="ld">${esc(l.tooltip)}</p>`:''}</div>`).join('');
 const act=(hasRows&&st.src?1:0)+OL.filter(l=>st.layers[l.id]).length,tot=(hasRows?1:0)+OL.length;$('layN').textContent=`${act}/${tot}`;$('layW').hidden=!tot}
// the Options menu: what the interface shows
function optList(){return [
 ['Reading',[['marg','Marginal summaries',1],['notes','Notes',1],['pb','Page breaks in the text',1],['tools','Section tools (citation, link, translation)',1],['dots','Source counts beside section numbers',ROWS.length||LAY.comments],
  ['foot','Pages and links under each section',1],['skn','Skeleton notes under sections',SK.length],['col','Author colours on underlines',ROWS.length],
  ['sel','Translation button on selected text',LAY.translation],['tp','Title pages',TP&&TP.pages&&TP.pages.length]]],
 ['Contents',[['rail','Contents column (off: a Contents button opens it)',1],['meter','Reuse meters',ROWS.length],['skm','Skeleton stripes',SK.length],['ru','Sections listed under chapters',Object.values(DIVS).some(d=>d.railUnits)]]],
 ['Panel',[['panel','Side panel always open (off: it opens on a click)',1]]]].map(([g,L])=>[g,L.filter(x=>x[2])]).filter(g=>g[1].length)}
function optPop(){const seg=(k,v,L)=>`<div class="seg" role="group">${L.map(([x,t])=>`<button data-ui="${k}" data-v="${x}" aria-pressed="${(UI[k]||v)===x}">${t}</button>`).join('')}</div>`;
 const all=optList().flatMap(g=>g[1]),n=all.filter(x=>!hid(x[0])).length;
 $('optPop').innerHTML=`<div class="sph"><b>Options</b><span class="spa"><button class="btn" data-oall="1">Show all</button></span></div>`+optList().map(([g,L])=>`<div class="lg"><div class="ogh">${esc(g)}</div>${L.map(([k,t])=>`<label class="tg"><input type="checkbox" data-o="${k}"${hid(k)?'':' checked'}> ${esc(t)}</label>`).join('')}</div>`).join('')+
  `<div class="lg"><div class="ogh">Display</div><div class="orow"><span>Theme</span>${seg('theme','auto',[['auto','Auto'],['light','Light'],['dark','Dark']])}</div><div class="orow"><span>Text size</span>${seg('size','m',[['s','Small'],['m','Normal'],['l','Large']])}</div></div>`+
  `<p class="spn">These settings hold for every edition in this browser.</p>`;
 $('optN').textContent=`${n}/${all.length}`}
function setOpt(k,show){UI.hide=UI.hide.filter(x=>x!==k);if(!show)UI.hide.push(k);saveUI();applyUI();
 if(k==='rail'){$('rail').dataset.open='false';$('app').classList.remove('rshut')}if(k==='panel')$('panel').dataset.open=narrowP()?'false':'true';if(k==='sel'&&!show)$('enPop').hidden=true;optPop()}
function openHeritage(){LTAB='out';HSEL='';HOPEN=true;document.querySelectorAll('.srcpop').forEach(x=>x.hidden=true);document.body.classList.remove('popopen');$('srcBtn').setAttribute('aria-expanded','false');
 if(VIEW!=='list'){setView('list');edInfo()}else listView();$('read').scrollTop=0}
function filters(){const hasRows=ROWS.length>0;$('srcW').hidden=!hasRows&&!LAY.comments;
 // the tag before an other reading: the first variants layer's otherTag, and each layer's on its own readings (class vl<i>, varMarks)
 const LV=VLAYS[0];if(LV){document.documentElement.style.setProperty('--old-tag',JSON.stringify((LV.otherTag||'')+' '));
  const vs=document.createElement('style');vs.textContent=VLAYS.map((l,i)=>`.old.vl${i}{--old-tag:${JSON.stringify((l.otherTag||'')+' ')}}`).join('\n');document.head.appendChild(vs)}
 if(LAY.comments&&LAY.comments.family)document.documentElement.style.setProperty('--cmt',`var(--f${LAY.comments.family})`);
 srcPop();layPop();optPop();
 const pops=[['srcW','srcBtn','srcPop'],['layW','layBtn','layPop'],['optW','optBtn','optPop']];
 const open=(i,o)=>{pops.forEach(([w,b,p],k)=>{const on=k===i&&o;$(p).hidden=!on;$(b).setAttribute('aria-expanded',on)});document.body.classList.toggle('popopen',i>=0&&!!o)};
 pops.forEach(([w,b,p],i)=>{$(b).onclick=e=>{e.stopPropagation();open(i,$(p).hidden)};$(p).onclick=e=>e.stopPropagation()});
 $('srcPop').addEventListener('click',e=>{const o=e.target.closest('[data-only]'),a=e.target.closest('[data-fa]'),bo=e.target.closest('[data-bonly]');if(e.target.closest('[data-her]')){e.preventDefault();openHeritage();return}
  if(o){famBooks(o.dataset.only).forEach(b=>delete st.boff[bkey(o.dataset.only,b)]);setFams(Object.fromEntries(FAMS.map(([k])=>[k,k===o.dataset.only])))}
  if(bo){const k=bo.dataset.bonly,f=k.slice(0,k.indexOf('|'));famBooks(f).forEach(b=>{if(bkey(f,b)===k)delete st.boff[k];else st.boff[bkey(f,b)]=true});setFams(Object.fromEntries(FAMS.map(([x])=>[x,x===f])))}
  if(a){if(a.dataset.fa==='all')st.boff={};setFams(Object.fromEntries(FAMS.map(([k])=>[k,a.dataset.fa==='all'])))}});
 $('srcPop').addEventListener('input',e=>{if(e.target.classList.contains('srcq')){SRCQ=e.target.value;srcFind()}});
 $('srcPop').onchange=e=>{const c=e.target;if(c.dataset.f)setFam(c.dataset.f,c.checked);else if(c.dataset.b)setBook(c.dataset.b,c.checked)};
 $('layPop').onchange=e=>{const c=e.target;
  if(c.id==='tSrc'){st.src=c.checked;redraw();return}
  if(c.id==='tPos'){st.pos=c.checked;redraw();return}
  if(c.id==='tAtt'){st.att=c.checked;redraw();return}
  const l=LAYS.find(x=>x.id===c.dataset.l);if(l)setLayer(l,c.checked)};
 $('optPop').onchange=e=>{const c=e.target;if(c.dataset.o)setOpt(c.dataset.o,c.checked)};
 $('optPop').addEventListener('click',e=>{const b=e.target.closest('[data-ui]');if(b){UI[b.dataset.ui]=b.dataset.v;saveUI();applyUI();optPop();return}
  if(e.target.closest('[data-oall]')){UI.hide=[];saveUI();applyUI();$('panel').dataset.open=narrowP()?'false':'true';optPop()}});
 document.addEventListener('click',e=>{if(!e.target.closest('#srcW,#layW,#optW'))open(-1,false)});
 document.addEventListener('keydown',e=>{if(e.key==='Escape'){const k=pops.findIndex(([w,b,p])=>!$(p).hidden);if(k>=0){open(-1,false);$(pops[k][1]).focus()}}})}
function init(){
 document.title=(M.short||M.title)+' · '+(CAT.title||'');$('q').placeholder=V.searchPlaceholder||'Search';
 // the switch of the text shown: the original and each translation (ids fOrig, fEn for the English, f-<lang> for the others)
 if(TRS.length){const w=$('focW');w.innerHTML=[['orig',ORIG(),`Show the ${ORIG()} text`],...TRS.map(t=>[t.tl,trLabel(t.tl),`Show the ${trLabel(t.tl)} translation as the text, with the marks of the ${ORIG()} carried over`])]
   .map(([f,t,ti])=>`<button id="${f==='orig'?'fOrig':f==='en'?'fEn':'f-'+esc(f)}" data-foc="${esc(f)}" title="${esc(ti)}" aria-pressed="${FOC()===f}">${esc(t)}</button>`).join('');
  w.hidden=false;w.onclick=e=>{const b=e.target.closest('[data-foc]');if(b)setFocus(b.dataset.foc)}}
 filters();
 $('filtBtn').onclick=()=>{$('filt').dataset.open=$('filt').dataset.open==='true'?'false':'true'};
 // the Contents button: a sheet on phones (and with the contents column hidden in Options); on tablets it folds the column away and back
 $('railBtn').onclick=()=>{if(!narrowR()&&innerWidth<=1100){const sh=$('app').classList.toggle('rshut');$('railBtn').setAttribute('aria-expanded',!sh);return}$('rail').dataset.open=$('rail').dataset.open==='true'?'false':'true';$('railBtn').setAttribute('aria-expanded',$('rail').dataset.open==='true')};
 $('panelBtn').onclick=()=>{$('panel').dataset.open=$('panel').dataset.open==='true'?'false':'true'};
 addEventListener('hashchange',()=>{const h=decodeURIComponent(location.hash.slice(1));if(h)go(h)});
 $('vText').onclick=()=>{if(VIEW!=='text')setView('text')};$('vList').onclick=()=>{if(VIEW!=='list'){setView('list');edInfo()}};
 applyW();rail();
 const hr=decodeURIComponent(location.hash.slice(1)),h0=resolve(hr);
 if(VIEW==='skeleton'){if(h0)st.sel=h0;viewChrome();$('page').innerHTML='<div class="msg">Loading the skeleton map…</div>'}
 else if(VIEW==='list'){if(h0)st.sel=h0;setView('list');edInfo()}
 else if(/^title-/.test(hr))go(hr);
 else if(h0)go(h0);else if(st.sel&&byId[st.sel])go(st.sel);else go(V.start||CH[0].secs[0].id);
 loadSk();
 if(!narrowP()){$('panel').dataset.open='true'}barH()}
// resizable frames
// the top bar's height, for the contents and panel sheets that open below it
const barH=()=>document.documentElement.style.setProperty('--barh',document.querySelector('.bar').offsetHeight+'px');addEventListener('resize',barH);
function applyW(){const a=$('app');if(st.widths){if(st.widths.r)a.style.setProperty('--wr',st.widths.r+'px');if(st.widths.p)a.style.setProperty('--wp',st.widths.p+'px')}}
document.querySelectorAll('.gut').forEach(g=>g.addEventListener('pointerdown',e=>{e.preventDefault();g.setPointerCapture(e.pointerId);g.classList.add('drag');document.body.classList.add('resizing');
 const side=g.dataset.g;const mv=ev=>{st.widths=st.widths||{};if(side==='r')st.widths.r=Math.max(150,Math.min(520,ev.clientX));else st.widths.p=Math.max(260,Math.min(innerWidth*0.6,innerWidth-ev.clientX));applyW()};
 const up=()=>{g.classList.remove('drag');document.body.classList.remove('resizing');g.removeEventListener('pointermove',mv);g.removeEventListener('pointerup',up);save()};
 g.addEventListener('pointermove',mv);g.addEventListener('pointerup',up)}));
document.querySelectorAll('.gut').forEach(g=>g.addEventListener('dblclick',()=>{st.widths={};$('app').style.removeProperty('--wr');$('app').style.removeProperty('--wp');save()}));
load().then(ok=>{if(ok)init()}).catch(e=>fail(`Could not load the edition: ${esc(e.message)}`));
