// Audit the viewer's controls in every edition: load the text, work every button, menu, link and toggle, and record
// what fails (uncaught exceptions, console errors, failed requests, controls that change nothing, panels left empty,
// layers that show nothing in the Original or the English text).
// Usage: node tools/viewer_audit.js [edition ids...] [--base http://localhost:8000/] [--out audit.json]
//        [--phone all|none|id,id] [--tablet all|none|id,id] [--timeout seconds per edition] [--only step,step]
// Default: every edition of catalogue.json that has an edition.json, at 1400x1000; a few at 390x844 and 1000x800.
// Steps (--only): bar,rail,authors,layers,tools,select,options,links,en,list,skeleton,menu. Serve the repository first
// (python3 -m http.server 8000). Needs Playwright with Chromium.
'use strict';
const fs = require('fs'), path = require('path'), crypto = require('crypto');
const { chromium } = require('playwright');

const ROOT = path.join(__dirname, '..');
const opt = { base: 'http://localhost:8000/', out: null, phone: null, tablet: null, timeout: 420, only: null };
const ids = [];
for (let i = 2; i < process.argv.length; i++) {
  const a = process.argv[i];
  if (a === '--base') opt.base = process.argv[++i];
  else if (a === '--out') opt.out = process.argv[++i];
  else if (a === '--phone') opt.phone = process.argv[++i];
  else if (a === '--tablet') opt.tablet = process.argv[++i];
  else if (a === '--timeout') opt.timeout = +process.argv[++i];
  else if (a === '--only') opt.only = process.argv[++i].split(',');
  else if (a === '-h' || a === '--help') { console.log(fs.readFileSync(__filename, 'utf8').split('\n').slice(0, 7).join('\n')); process.exit(0) }
  else ids.push(a);
}
if (!opt.base.endsWith('/')) opt.base += '/';
const CAT = JSON.parse(fs.readFileSync(path.join(ROOT, 'catalogue.json'), 'utf8'));
const ALL = CAT.editions.filter(e => fs.existsSync(path.join(ROOT, e.path, 'edition.json'))).map(e => e.id);
const EDS = ids.length ? ids : ALL;
const pick = (v, def) => v === 'all' ? EDS : v === 'none' ? [] : v ? v.split(',') : EDS.filter(id => def.includes(id));
const PHONE = pick(opt.phone, ['vattel-1773', 'grotius-de-jure-belli-1646', 'hutcheson-system-1755', 'pufendorf-de-habitu-1687', 'bellarmine-de-potestate-1610', 'suarez-de-legibus-1612']);
const TABLET = pick(opt.tablet, ['vattel-1773', 'burlamaqui-1747']);
const step = s => !opt.only || opt.only.includes(s);
const APPMD5 = crypto.createHash('md5').update(fs.readFileSync(path.join(ROOT, 'viewer/app.js'))).digest('hex').slice(0, 10);
const first = s => String(s || '').split('\n')[0].slice(0, 300);

// helpers in the page: visibility, counts of what each layer shows, a signature of the page to compare before and after
const HELPERS = `window.__A=(()=>{
 const vis=e=>{if(!e||!e.isConnected||!e.getClientRects().length)return false;const c=getComputedStyle(e);if(c.visibility==='hidden'||c.display==='none')return false;
  for(let d=e.parentElement&&e.parentElement.closest('details');d;d=d.parentElement&&d.parentElement.closest('details')){if(!d.open){const sm=e.closest('summary');if(!sm||sm.parentElement!==d)return false}}return true};
 const all=(s,r)=>[...(r||document).querySelectorAll(s)];
 const cnt=(s,r)=>all(s,r).filter(vis).length;
 const hash=s=>{let h=0;for(let i=0;i<s.length;i++)h=(h*31+s.charCodeAt(i))|0;return h};
 const clean=h=>h.replace(/ data-audit="[^"]*"/g,'');
 const bg=e=>{const c=getComputedStyle(e);return (c.backgroundColor!=='rgba(0, 0, 0, 0)'&&c.backgroundColor!=='transparent')||c.backgroundImage!=='none'};
 const line=e=>{const c=getComputedStyle(e);return (c.borderBottomStyle!=='none'&&parseFloat(c.borderBottomWidth)>0)||c.textDecorationLine!=='none'};
 const sig=()=>{const P=document.getElementById('page')||document.body,pn=document.getElementById('panel');
  const u=all('.u:not(.off)',P).filter(vis);
  return {secs:cnt('.sec',P),u:u.length,uTx:u.filter(e=>e.closest('.tx')).length,uNotes:u.filter(e=>e.closest('.notes')).length,
   uPoss:u.filter(e=>e.classList.contains('poss')).length,uAtt:u.filter(e=>e.classList.contains('att')).length,
   uCol:new Set(u.map(e=>getComputedStyle(e).textDecorationColor)).size,
   dv:cnt('.dvs details.dv',P),dvc:cnt('.dvc',P),tfl:cnt('.tfs details, .tfs li',P),
   varHl:all('.var',P).filter(e=>vis(e)&&bg(e)).length,old:cnt('.old',P),del:cnt('.del',P),added:all('.note.added',P).filter(e=>vis(e)&&bg(e)).length,
   glU:all('.gl',P).filter(e=>vis(e)&&getComputedStyle(e).borderBottomStyle!=='none').length,gls:cnt('.gls',P),
   tf:all('mark.tf,.tf',P).filter(e=>vis(e)&&(bg(e)||line(e))).length,tfAll:cnt('mark.tf,.tf,[data-tf]',P),
   enBtn:cnt('[data-en]',P),txEn:cnt('.tx[lang=en]',P),notes:cnt('.notes',P),dots:cnt('.dots span',P),rin:cnt('.rin',P),rinA:cnt('.rin a',P),skn:cnt('.foot .skn',P),
   pageH:hash(clean(P.innerHTML)),pageCls:P.className,panelH:pn?hash(clean(pn.innerHTML)):0,
   htmlCls:document.documentElement.className,bodyCls:document.body.className,
   meters:hash(all('.rail .meter b').map(b=>b.style.width).join(',')),
   srcN:(document.getElementById('srcN')||{}).textContent||'',layN:(document.getElementById('layN')||{}).textContent||'',url:location.search+location.hash}};
 const bad=()=>{const sels='.sh,.foot,.chead,.ctitle,.lsub,.rail,#panel h2,#panel .sub,#panel .mh,#panel small,#panel .ver,#panel .lk,#panel .seg,#srcPop,#layPop,#optPop,.rt th,.ltabs,.lbar,.bar';
  const out=[];all(sels).forEach(e=>{if(!vis(e))return;const c=e.cloneNode(true);c.querySelectorAll('.marg,a.ru span:not(.n),a[data-ch] span:not(.n),.q,.pas').forEach(x=>x.remove());const t=c.textContent||'';const m=t.match(/\\bundefined\\b|\\bNaN\\b|\\[object Object\\]|\\{[a-z]\\w*\\}/);if(m)out.push((e.id?'#'+e.id:e.className?'.'+String(e.className).split(' ')[0]:e.tagName.toLowerCase())+': '+JSON.stringify(t.slice(Math.max(0,m.index-40),m.index+40)))});return [...new Set(out)].slice(0,5)};
 const covered=el=>{if(!el)return 'missing';const r=el.getBoundingClientRect();if(r.bottom<0||r.top>innerHeight)return 'offscreen';const x=Math.min(innerWidth-2,Math.max(1,r.left+Math.min(20,r.width/2))),y=Math.min(innerHeight-2,Math.max(1,r.top+Math.min(10,r.height/2)));
  const t=document.elementFromPoint(x,y);if(!t)return 'nothing';if(el.contains(t)||t.contains(el))return '';const c=t.closest('#panel,#rail,.bar,.srcpop,.toast');return c?(c.id||c.className):t.tagName.toLowerCase()};
 const inView=el=>{if(!el)return false;const rd=document.getElementById('read');const a=rd.getBoundingClientRect(),r=el.getBoundingClientRect();return r.bottom>a.top+4&&r.top<a.bottom-20};
 const tag=(el,k)=>{if(!el)return null;el.setAttribute('data-audit',k);return '[data-audit="'+k+'"]'};
 const clip=[];
 try{const w=navigator.clipboard&&navigator.clipboard.writeText.bind(navigator.clipboard);if(w)navigator.clipboard.writeText=t=>{clip.push(t);return w(t)}}catch(e){}
 const ex=document.execCommand.bind(document);document.execCommand=(c,...a)=>{if(c==='copy'){const x=document.activeElement;clip.push(x&&'value' in x?x.value:String(getSelection()))}return ex(c,...a)};
 return {vis,cnt,all,hash,sig,bad,covered,inView,tag,clip}})();`;

// what each layer shows, as signature keys; the data each layer has, as keys of the per-chapter counts
const LAYERKEYS = { tSrc: ['u'], tPos: ['u', 'uPoss', 'rinA'], tAtt: ['u', 'uAtt', 'rinA'], reuse: ['u'], comments: ['dv', 'dvc'], variants: ['varHl', 'old', 'added', 'del'],
  glosses: ['glU', 'gls'], tflags: ['tf', 'tfl'], translation: ['enBtn', 'txEn'] };
const VISKEYS = ['secs', 'u', 'uTx', 'uNotes', 'uPoss', 'uAtt', 'dv', 'dvc', 'tfl', 'varHl', 'old', 'del', 'added', 'glU', 'gls', 'tf', 'enBtn', 'txEn', 'notes', 'dots', 'rin', 'rinA', 'skn'];
const OPTSEL = { marg: '.sh .marg', notes: '#page .notes, #page .onotes', pb: '#page .tx .pb', tools: '.sh .tools', dots: '.sh .dots span, .sh .dvc', foot: '#page .foot',
  skn: '.foot .skn', tp: '#page .tp, .rail a.tpl', meter: '.rail .meter', skm: '.rail .skm', ru: '.rail a.ru' };
const diff = (a, b, keys) => (keys || VISKEYS).filter(k => a[k] !== b[k]).map(k => `${k} ${a[k]}→${b[k]}`);

// counts of each layer's items, per chapter, from the viewer's own data
function pageData() {
  const D = { per: {}, chFirst: {}, chOrder: [] };
  D.lays = LAYS.map(l => ({ id: l.id, kind: l.kind, label: l.label, toggle: l.toggle, family: l.family || '', def: l.default }));
  D.fams = FAMS.map(f => f[0]); D.rows = ROWS.filter(Boolean).length; D.inrows = INROWS.length; D.secs = SEC.length; D.chs = CH.length;
  D.en = SEC.filter(s => s.en).length; D.conf = ROWS.filter(r => r && r.status === 'match' && r.label !== 'commonplace').length; D.hasTr = !!LAY.translation; D.sk = SK.length; D.tp = !!(TP && TP.pages && TP.pages.length);
  D.items = { reuse: D.rows, comments: SEC.reduce((a, s) => a + (s.div || []).length, 0), variants: SEC.reduce((a, s) => a + (s.vars || []).length, 0),
    glosses: SEC.reduce((a, s) => a + (s.gl || []).length, 0), tflags: SEC.reduce((a, s) => a + ((s.en && s.en.f) || []).length, 0), translation: D.en, incoming: D.inrows };
  const add = (kind, c, s, n) => { if (!n) return; const k = D.per[kind] = D.per[kind] || {}; const o = k[c.key] = k[c.key] || { n: 0, nEn: 0, sec: null, secEn: null };
    o.n += n; if (!o.sec) o.sec = s.id; if (s.en) { o.nEn += n; if (!o.secEn) o.secEn = s.id } };
  CH.forEach(c => { D.chFirst[c.key] = c.secs[0].id; D.chOrder.push(c.key); c.secs.forEach(s => {
    const rows = (rowsBySec[s.id] || []).filter(r => r.status !== 'rejected'), conf = rows.filter(r => r.status === 'match' && r.label !== 'commonplace');
    add('reuse', c, s, conf.length); add('reuseT', c, s, conf.filter(r => r.at.some(x => x[0] === 't')).length);
    const inc = (IN[s.id] || []).filter(r => r.status !== 'rejected'), possib = r => r.status !== 'match' || r.label === 'commonplace', attr = r => !!r.attr || r.label === 'citation';
    add('pos', c, s, rows.filter(possib).length); add('posIn', c, s, inc.filter(possib).length);
    add('att', c, s, conf.filter(attr).length); add('attIn', c, s, inc.filter(r => !possib(r) && attr(r)).length);
    FAMS.forEach(([f]) => add('fam:' + f, c, s, conf.filter(r => r.fam === f).length + (s.div || []).filter(d => dvFam(d) === f).length));
    if (typeof bkey === 'function') { const B = {}; conf.forEach(r => { const k = bkey(r.fam, r.book); B[k] = (B[k] || 0) + 1 }); (s.div || []).forEach(d => { const k = bkey(dvFam(d), d.book); B[k] = (B[k] || 0) + 1 }); Object.entries(B).forEach(([k, n]) => add('book:' + k, c, s, n)) }
    add('comments', c, s, (s.div || []).length); add('variants', c, s, (s.vars || []).length); add('glosses', c, s, (s.gl || []).length);
    add('tflags', c, s, ((s.en && s.en.f) || []).length); add('translation', c, s, s.en ? 1 : 0); add('in', c, s, (IN[s.id] || []).length);
    add('pb', c, s, (s.html.match(/class="pb/g) || []).length); add('xr', c, s, (s.html.match(/class="xr"/g) || []).length);
    const mk = s._mk || {}, inT = o => (o && o.t || []).length, inN = o => Object.keys(o || {}).filter(p => p !== 't').reduce((a, p) => a + o[p].length, 0);
    add('reuseN', c, s, conf.filter(r => r.at.some(x => x[0] !== 't')).length);
    add('old', c, s, Object.values(mk.old || {}).reduce((a, o) => a + Object.values(o).reduce((x, y) => x + y.length, 0), 0));
    add('varT', c, s, inT(mk.vars)); add('varN', c, s, inN(mk.vars)); add('varU', c, s, (s.vars || []).filter(v => !v.placed).length);
    add('glT', c, s, inT(mk.gloss)); add('glN', c, s, inN(mk.gloss)); add('flagT', c, s, inT(mk.flag));
    add('dvHere', c, s, (s.div || []).length); add('inHere', c, s, (IN[s.id] || []).filter(r => visIn(r)).length);
  }) });
  return D;
}

class Audit {
  constructor(browser, ed, vp) {
    this.browser = browser; this.ed = ed; this.vp = vp; this.ev = []; this.seen = 0;
    this.R = { ed, vp: vp.name, app: APPMD5, failures: [], notes: [], layers: [], options: [], controls: {}, info: {}, ms: 0 };
  }
  fail(control, steps, error, extra) { this.R.failures.push(Object.assign({ control, steps: [].concat(steps), error: String(error) }, extra || {})) }
  note(control, text) { this.R.notes.push({ control, text }) }
  async open() {
    const v = this.vp;
    this.ctx = await this.browser.newContext({ viewport: { width: v.w, height: v.h }, isMobile: !!v.mobile, hasTouch: !!v.mobile, deviceScaleFactor: v.mobile ? 2 : 1 });
    try { await this.ctx.grantPermissions(['clipboard-read', 'clipboard-write'], { origin: new URL(opt.base).origin }) } catch (e) {}
    // fonts and anything else off this server: answered empty, so that the audit needs no network
    await this.ctx.route(u => !u.href.startsWith(opt.base), r => r.fulfill({ status: 200, contentType: 'text/css', body: '' }));
    await this.ctx.addInitScript(HELPERS);
    const p = this.page = await this.ctx.newPage(); p.setDefaultTimeout(8000);
    p.on('pageerror', e => this.ev.push({ t: 'pageerror', msg: first(e.message), at: (String(e.stack || '').split('\n').find(l => /app\.js|compose\.js/.test(l)) || '').trim() }));
    p.on('console', m => { if (m.type() === 'error' && !/Failed to load resource/.test(m.text())) this.ev.push({ t: 'console', msg: first(m.text()), at: (m.location() || {}).url + ':' + ((m.location() || {}).lineNumber + 1) }) });
    p.on('response', r => { if (r.status() >= 400 && r.url().startsWith(opt.base)) this.ev.push({ t: 'http ' + r.status(), msg: r.url().slice(opt.base.length) }) });
    p.on('requestfailed', r => { const f = (r.failure() || {}).errorText || ''; if (r.url().startsWith(opt.base) && !/ERR_ABORTED/.test(f)) this.ev.push({ t: 'request failed', msg: r.url().slice(opt.base.length) + ' ' + f }) });
  }
  async close() { try { await this.ctx.close() } catch (e) {} }
  async settle(ms) { try { await this.page.evaluate(t => new Promise(r => requestAnimationFrame(() => setTimeout(r, t))), ms || 30) } catch (e) {} }
  // run one control; exceptions of the audit itself and errors of the page during it become failures of that control
  async act(control, steps, fn) {
    let out; this.R.ran = this.R.ran || []; if (!this.R.ran.includes(control)) this.R.ran.push(control);
    try { out = await fn() } catch (e) { this.fail(control, steps, 'step did not complete: ' + first(e.message).replace(/\s+/g, ' ').slice(0, 200)) }
    await this.settle();
    const evs = this.ev.slice(this.seen); this.seen = this.ev.length;
    evs.forEach(x => this.fail(control, steps, `${x.t}: ${x.msg}`, x.at ? { at: x.at } : {}));
    return out;
  }
  sig() { return this.page.evaluate(() => __A.sig()) }
  ev_(fn, arg) { return this.page.evaluate(fn, arg) }
  async visible(sel) { try { return await this.page.locator(sel).first().isVisible() } catch (e) { return false } }
  async bad(control, steps) { const b = await this.ev_(() => __A.bad()).catch(() => []); this.badSeen = this.badSeen || new Set(); b.filter(x => !this.badSeen.has(x)).forEach(x => { this.badSeen.add(x); this.fail(control, steps, 'interface text shows a missing value: ' + x) }) }
  async click(sel, o) { await this.page.locator(sel).first().click(Object.assign({ timeout: 5000 }, o || {})); await this.settle() }
  // close any open popover by clicking outside it
  async closePops() { await this.ev_(() => { if (document.querySelector('.srcpop:not([hidden])')) document.querySelector('.ctitle,.chead,#page').dispatchEvent(new MouseEvent('click', { bubbles: true })) }); await this.settle() }
  async waitSecs() { await this.page.waitForSelector('#page .sec', { timeout: 20000 }) }
  async load(q) {
    // through a blank page, so that a link that differs only in its hash loads the viewer afresh
    if (this.page.url() !== 'about:blank') await this.page.goto('about:blank');
    await this.page.goto(opt.base + 'viewer/?ed=' + encodeURIComponent(this.ed) + (q || ''), { waitUntil: 'domcontentloaded' });
    await this.page.waitForSelector('#page .sec, #page .msg', { timeout: 30000 });
    await this.page.waitForFunction(() => !document.querySelector('#page .msg') || !/Loading/.test(document.querySelector('#page .msg').textContent), null, { timeout: 30000 });
  }
  // the chapter with most items of a kind, preferring those with a translation when the English is wanted
  best(kind, en) {
    const P = this.D.per[kind] || {}; let k = null, n = 0;
    for (const c of this.D.chOrder) { const o = P[c]; if (!o) continue; const v = en ? o.nEn : o.n; if (v > n) { n = v; k = c } }
    return k;
  }
  async gotoChapter(key) {
    if (!key) return false;
    const id = this.D.chFirst[key], sel = `.rail a[data-ch="${key}"]`;
    const cur = await this.ev_(() => st.chap);
    if (cur === key) return true;
    if (await this.visible(sel)) await this.click(sel); else await this.ev_(i => { location.hash = '#' + i }, id);
    await this.page.waitForFunction(i => !!document.getElementById(i), id, { timeout: 10000 });
    await this.settle(); return true;
  }
  async focus(f) {
    if (!this.D.hasTr) return;
    const cur = await this.ev_(() => FOC());
    if (cur !== f) { await this.click(f === 'en' ? '#fEn' : '#fOrig'); await this.settle(50) }
  }
  async openPop(btn, pop) { if (!(await this.visible('#' + pop))) { if (!(await this.visible('#' + btn)) && await this.visible('#filtBtn')) await this.click('#filtBtn'); await this.click('#' + btn) } return this.visible('#' + pop) }

  async run() {
    const t0 = Date.now();
    await this.open();
    try {
      if (this.vp.name === 'desktop') await this.desktop(); else if (this.vp.name === 'phone') await this.phone(); else await this.tablet();
    } finally { this.R.ms = Date.now() - t0; await this.close() }
    return this.R;
  }

  // ---------- desktop ----------
  async desktop() {
    const ok = await this.act('load', ['open the text view'], async () => { await this.load(); return true });
    const msg = await this.ev_(() => (document.querySelector('#page .msg') || {}).textContent || '').catch(() => '');
    if (!ok || msg) { this.fail('load', ['open the text view'], 'the text does not render' + (msg ? ': ' + msg : '')); return }
    this.D = await this.ev_(pageData);
    const D = this.D;
    Object.assign(this.R.info, { secs: D.secs, chapters: D.chs, rows: D.rows, incoming: D.inrows, families: D.fams, en: D.en, items: D.items,
      layers: D.lays.map(l => `${l.id} (${l.kind}${l.toggle === false ? ', no toggle' : ''}${l.def === false ? ', off by default' : ''})`), skeleton: D.sk, titlePages: D.tp });
    await this.bad('load', ['open the text view']);
    // how many items of each layer are placed in the original text and in the English
    this.R.info.placed = await this.ev_(() => { const ids = h => new Set((h.match(/data-tf="(\d+)"/g) || [])).size, o = { flags: 0, flagsOrig: 0, flagsEn: 0, glosses: 0, glossesInText: 0, variants: 0, variantsPlaced: 0 };
      SEC.forEach(s => { if (s.en) { o.flags += (s.en.f || []).length; o.flagsOrig += ids(s.html + s.notes.map(n => n.html).join('')); try { o.flagsEn += ids(enCompose(s).html) } catch (e) { o.enError = e.message } }
        o.glosses += (s.gl || []).length; o.glossesInText += (s.gl || []).filter(g => (g.at || []).length).length; o.variants += (s.vars || []).length; o.variantsPlaced += (s.vars || []).filter(v => v.placed).length });
      return o }).catch(e => ({ error: e.message }));
    if (this.R.info.placed.enError) this.fail('English text', ['compose the English of every unit'], 'enCompose throws: ' + this.R.info.placed.enError);
    if (step('bar')) await this.bar();
    if (step('rail')) await this.rail();
    if (step('authors')) await this.authors('orig');
    if (step('layers')) { await this.layers('orig'); await this.coverage('orig') }
    if (step('tools')) await this.tools('orig');
    if (step('select') && D.hasTr) await this.selection('orig');
    if (step('options')) await this.options('orig');
    if (step('links')) await this.links();
    if (step('en') && D.hasTr) {
      await this.act('focus English', ['click English in the top bar'], async () => {
        await this.focus('orig'); await this.gotoChapter(this.best('translation', true)); const s0 = await this.sig();
        await this.focus('en'); const s1 = await this.sig();
        const f = await this.ev_(() => ({ foc: FOC(), pressed: document.getElementById('fEn').getAttribute('aria-pressed'), url: location.search, note: !!document.querySelector('.ennote') }));
        if (f.foc !== 'en' || f.pressed !== 'true') this.fail('focus English', ['click English'], `focus did not change (FOC ${f.foc}, aria-pressed ${f.pressed})`);
        if (!s1.txEn) this.fail('focus English', ['go to a chapter with a translation', 'click English'], 'no English text (.tx[lang=en]) shown');
        if (!/focus=en/.test(f.url)) this.fail('focus English', ['click English'], 'URL does not carry focus=en');
        this.R.controls.focusEn = { txEn: s1.txEn, secs: s1.secs };
      });
      await this.bad('focus English', ['click English']);
      if (step('layers')) { await this.layers('en'); await this.coverage('en') }
      if (step('tools')) await this.tools('en');
      if (step('select')) await this.selection('en');
      if (step('options')) await this.options('en');
      if (step('bar')) await this.search('en');
      if (step('list')) await this.list('en');
      await this.act('focus Original', ['click the original language in the top bar'], async () => { await this.focus('orig'); const t = await this.ev_(() => FOC()); if (t !== 'orig') this.fail('focus Original', ['click Original'], 'focus stays ' + t) });
    } else if (step('en')) {
      const shown = await this.visible('#focW');
      if (shown) this.fail('focus toggle', ['load'], 'Original/English toggle shown but the edition has no translation layer');
    }
    if (step('list')) await this.list('orig');
    if (step('skeleton')) await this.skeleton();
    if (step('menu')) await this.menu();
  }

  // top bar: view toggle, search, go to a unit
  async bar() {
    await this.act('view toggle', ['click List', 'click Text'], async () => {
      await this.click('#vList'); await this.page.waitForSelector('#page .lbar, #page table.rt', { timeout: 15000 });
      const a = await this.ev_(() => ({ listing: document.body.classList.contains('listing'), pressed: document.getElementById('vList').getAttribute('aria-pressed'), url: location.search }));
      if (!a.listing || a.pressed !== 'true' || !/view=list/.test(a.url)) this.fail('view toggle', ['click List'], `list view not set (body.listing ${a.listing}, aria-pressed ${a.pressed}, url ${a.url})`);
      await this.click('#vText'); await this.waitSecs();
      const b = await this.ev_(() => ({ listing: document.body.classList.contains('listing'), secs: document.querySelectorAll('#page .sec').length }));
      if (b.listing || !b.secs) this.fail('view toggle', ['click List', 'click Text'], 'text view not restored');
    });
    await this.search('orig');
    // go to a unit by typing its id or label
    await this.act('search: go to a unit', ['type a unit id in the search box', 'press Enter'], async () => {
      const r = await this.ev_(() => {
        const cand = id => { const L = lbl(id); return [id, L, L.replace(/[§¶]/g, ' ').replace(/\s+/g, ' ').trim(), id.replace(/\./g, ' ')] };
        const works = (q, id) => { let r = gotoId(q); if (r && M.aliases && M.aliases[r] && !byId[r]) r = M.aliases[r]; return r === id };
        const secs = SEC.filter(s => s.kind !== 'heading' && chOf[s.id]);
        const miss = secs.filter(s => !cand(s.id).some(q => works(q, s.id)));
        const t = secs[Math.floor(secs.length * 0.7)], q = t && cand(t.id).find(x => works(x, t.id));
        return { target: t && t.id, q, miss: miss.length, n: secs.length, ex: miss.slice(0, 4).map(s => s.id + ' (' + lbl(s.id) + ')') };
      });
      if (r.miss) this.note('search: go to a unit', `${r.miss} of ${r.n} units cannot be reached by typing their id or label; e.g. ${r.ex.join(', ')}`);
      this.R.controls.gotoMiss = r.miss;
      if (!r.q) { if (r.target) this.fail('search: go to a unit', ['type the id or label of ' + r.target], 'neither the id nor the label goes to the unit'); return }
      await this.page.fill('#q', r.q); await this.page.press('#q', 'Enter'); await this.settle(80);
      const s = await this.ev_(t => ({ sel: (document.querySelector('.sec.sel') || {}).id, inv: __A.inView(document.getElementById(t)) }), r.target);
      if (s.sel !== r.target || !s.inv) this.fail('search: go to a unit', [`type "${r.q}"`, 'press Enter'], `unit ${r.target} not selected and shown (selected ${s.sel}, in view ${s.inv})`);
    });
  }
  async search(f) {
    const c = 'search' + (f === 'en' ? ' (English)' : '');
    await this.act(c, ['type a common word of the chapter', 'press Enter', 'click the first result'], async () => {
      if (f === 'en') await this.gotoChapter(this.best('translation', true));
      const w = await this.ev_(() => { const t = [...document.querySelectorAll('#page .sec .tx')].map(e => e.textContent).join(' ').toLowerCase(); const c = {};
        (t.match(/\p{L}{6,}/gu) || []).forEach(w => c[w] = (c[w] || 0) + 1); const e = Object.entries(c).sort((a, b) => b[1] - a[1])[0]; return e ? e[0] : '' });
      if (!w) { this.note(c, 'no word of six letters in the chapter'); return }
      await this.page.fill('#q', w); await this.page.press('#q', 'Enter'); await this.settle(80);
      const r = await this.ev_(() => ({ h: (document.querySelector('#panel h2') || {}).textContent, n: document.querySelectorAll('#panel .res a').length, vis: __A.vis(document.getElementById('panel')) }));
      if (r.h !== 'Search' || !r.n) { this.fail(c, [`type "${w}"`, 'press Enter'], `no results in the panel (heading ${r.h}, ${r.n} results)`); return }
      if (!r.vis) this.fail(c, [`type "${w}"`, 'press Enter'], 'the panel with the results is not visible');
      await this.click('#panel .res a');
      const h = await this.ev_(w => { const a = document.querySelector('#panel .res a.on'), id = a && a.dataset.hit, el = id && document.getElementById(id);
        const sl = getSelection(), rg = sl.rangeCount && sl.getRangeAt(0), rr = rg && rg.getBoundingClientRect();
        let cov = el ? __A.covered(el) : 'missing';
        if (rr && rr.width) { const t = document.elementFromPoint(rr.left + Math.min(4, rr.width / 2), rr.top + rr.height / 2); cov = !t ? 'offscreen' : el.contains(t) ? '' : ((t.closest('#panel,#rail,.bar,.srcpop') || t).id || t.tagName.toLowerCase()) }
        return { on: !!a, id, shown: !!el && __A.inView(el), cov, sel: String(sl).toLowerCase().includes(w), hl: !!(window.CSS && CSS.highlights && CSS.highlights.has('shl')) } }, w);
      if (!h.on || !h.shown) this.fail(c, [`type "${w}"`, 'press Enter', 'click the first result'], `result ${h.id} not shown in the text (marked ${h.on}, in view ${h.shown})`);
      else if (h.cov) this.fail(c, [`type "${w}"`, 'press Enter', 'click the first result'], `the word found is hidden under ${h.cov}`);
      if (!h.sel && !h.hl) this.fail(c, [`type "${w}"`, 'press Enter', 'click the first result'], 'the word is not highlighted in the unit');
      this.R.controls['search' + f] = { word: w, results: r.n };
    });
    await this.page.fill('#q', '').catch(() => {});
  }

  // contents rail: chapter links, unit links, title page links
  async rail() {
    const L = await this.ev_(() => ({ ch: [...document.querySelectorAll('.rail a[data-ch]')].map(a => a.dataset.ch), ru: [...document.querySelectorAll('.rail a.ru')].map(a => a.dataset.u),
      tpl: [...document.querySelectorAll('.rail a.tpl')].map(a => a.getAttribute('href')), meters: [...document.querySelectorAll('.rail .meter b')].filter(b => parseFloat(b.style.width) > 0).length }));
    this.R.controls.rail = { chapters: L.ch.length, units: L.ru.length, titlePages: L.tpl.length, metersOn: L.meters };
    if (L.ch.length !== this.D.chs) this.fail('rail', ['load'], `${L.ch.length} chapter links for ${this.D.chs} chapters`);
    if (this.D.conf && !L.meters) this.fail('rail meters', ['load'], 'no meter shows any reuse although the edition has reuse rows');
    const pickN = (a, n) => a.length <= n ? a : [...new Set([0, Math.floor(a.length / 3), Math.floor(2 * a.length / 3), a.length - 1])].map(i => a[i]);
    for (const k of pickN(L.ch, 4)) await this.act('rail: chapter link', ['click chapter ' + k + ' in the contents'], async () => {
      await this.click(`.rail a[data-ch="${k}"]`); await this.settle(60);
      const id = this.D.chFirst[k];
      const r = await this.ev_(([k, id]) => ({ el: !!document.getElementById(id), sel: (document.querySelector('.sec.sel') || {}).id, inv: __A.inView(document.getElementById(id)), on: !!document.querySelector(`.rail a.on[data-ch="${k}"]`), chap: st.chap }), [k, id]);
      if (!r.el) this.fail('rail: chapter link', ['click chapter ' + k], `first unit ${id} not rendered`);
      else { if (r.sel !== id) this.fail('rail: chapter link', ['click chapter ' + k], `unit ${id} not selected (selected: ${r.sel})`); if (!r.inv) this.fail('rail: chapter link', ['click chapter ' + k], `unit ${id} not scrolled into view`) }
      if (!r.on) this.fail('rail: chapter link', ['click chapter ' + k], 'the contents link is not marked as current');
    });
    for (const u of pickN(L.ru, 3)) await this.act('rail: unit link', ['click unit ' + u + ' in the contents'], async () => {
      await this.click(`.rail a.ru[data-u="${u}"]`); await this.settle(60);
      const r = await this.ev_(u => ({ sel: (document.querySelector('.sec.sel') || {}).id, inv: __A.inView(document.getElementById(u)) }), u);
      if (r.sel !== u || !r.inv) this.fail('rail: unit link', ['click unit ' + u], `unit not selected and shown (selected ${r.sel}, in view ${r.inv})`);
    });
    for (const h of L.tpl.slice(0, 2)) await this.act('rail: title page link', ['click ' + h + ' in the contents'], async () => {
      await this.click(`.rail a.tpl[href="${h}"]`); await this.settle(60);
      const inv = await this.ev_(h => __A.inView(document.getElementById(h.slice(1))), h);
      if (!inv) this.fail('rail: title page link', ['click ' + h], 'the title page is not shown');
    });
    await this.gotoChapter(L.ch[0]);
  }

  // Authors menu: every family (and any other checkbox it holds) off and on, "only", All and None
  async authors(f) {
    const C = 'Authors menu';
    if (!(await this.visible('#srcBtn'))) {
      if (this.D.rows || this.D.items.comments) this.fail(C, ['load'], 'Authors button hidden although the edition has reuse rows or divergence notes');
      return;
    }
    await this.gotoChapter(this.best('reuse') || this.best('comments'));
    const opened = await this.act(C, ['click Authors'], () => this.openPop('srcBtn', 'srcPop'));
    if (!opened) { this.fail(C, ['click Authors'], 'the menu does not open'); return }
    const base = await this.sig();
    const boxes = await this.ev_(() => [...document.querySelectorAll('#srcPop input[type=checkbox]')].map((c, i) => {
      const li = c.closest('li'), attrs = [...c.attributes].filter(a => a.name.startsWith('data-')).map(a => `[${a.name}="${CSS.escape(a.value)}"]`).join('');
      return { i, sel: '#srcPop input' + attrs, attrs, label: (c.closest('label') || li || c.parentElement).textContent.trim().slice(0, 60), n: li && li.querySelector('.n') ? +li.querySelector('.n').textContent || 0 : null, checked: c.checked, f: c.dataset.f || '', b: c.dataset.b || '' } }));
    this.R.controls.authors = { boxes: boxes.length, families: boxes.filter(b => b.f).length, other: boxes.filter(b => !b.f).map(b => b.attrs).slice(0, 3) };
    if (boxes.filter(b => b.f).length !== this.D.fams.length) this.fail(C, ['click Authors'], `${boxes.filter(b => b.f).length} family boxes for ${this.D.fams.length} families`);
    // families, then books (or any other box) with something to show, the 25 with most items
    const fams = boxes.filter(b => b.f), other = boxes.filter(b => !b.f && b.n !== 0).sort((a, b) => (b.n || 0) - (a.n || 0)).slice(0, 25);
    const expOf = (kind, k) => this.ev_(([kind, k]) => {
      const key = r => kind === 'f' ? r.fam : bkey(r.fam, r.book), dkey = x => kind === 'f' ? dvFam(x) : bkey(dvFam(x), x.book);
      const u = __A.all('#page .u:not(.off)').filter(e => __A.vis(e) && e.dataset.m.split(',').map(Number).filter(i => visRow(ROWS[i])).every(i => key(ROWS[i]) === k)).length;
      const dv = __A.all('#page .dvs details.dv[data-di]').filter(d => { if (!__A.vis(d)) return false; const s = byId[d.closest('.sec').id], x = s && (s.div || [])[d.dataset.di]; return !!x && dkey(x) === k }).length;
      return { u, dv } }, [kind, k]).catch(() => ({ u: 0, dv: 0 }));
    for (const b of [...fams, ...other]) await this.act(C + ': ' + (b.f ? 'family' : 'book') + ' box', [`click Authors`, `untick "${b.label}"`, 'tick it again'], async () => {
      const kind = b.f ? 'f' : b.b ? 'b' : '', key = b.f || b.b || '', dk = kind === 'f' ? 'fam:' + key : kind === 'b' ? 'book:' + key : null;
      if (dk && this.best(dk)) await this.gotoChapter(this.best(dk));
      await this.openPop('srcBtn', 'srcPop');
      const s0 = await this.sig(), exp = kind ? await expOf(kind, key) : { u: 0, dv: 0 }, ne = exp.u + exp.dv;
      if (!(await this.visible(b.sel))) { this.fail(C, ['click Authors', `find "${b.label}"`], 'the box is not visible'); return }
      await this.click(b.sel); const s1 = await this.sig();
      const off = await this.ev_(sel => { const c = document.querySelector(sel); return c ? c.checked : null }, b.sel);
      if (off === b.checked) this.fail(C, [`untick "${b.label}"`], 'the box does not change state');
      const d = diff(s0, s1), any = d.length || s0.meters !== s1.meters || s0.srcN !== s1.srcN;
      const where = dk && this.best(dk) ? `go to chapter ${this.best(dk)}` : 'stay in the chapter';
      if (ne && (s1.u > s0.u - exp.u || s1.dv > s0.dv - exp.dv)) this.fail(C + ': ' + (b.f ? 'family' : 'book') + ' box', ['click Authors', where, `untick "${b.label}"`], `of ${exp.u} underlines and ${exp.dv} divergence notes that are this ${b.f ? 'family' : 'book'}'s alone, some stay shown (${diff(s0, s1, ['u', 'dv']).join(', ') || 'no change'})`);
      if (!any && (b.n || ne)) this.fail(C + ': ' + (b.f ? 'family' : 'book') + ' box', ['click Authors', where, `untick "${b.label}"`], `nothing changes in the text, the meters or the count although the menu counts ${b.n} items`);
      this.R.controls.authorBoxes = (this.R.controls.authorBoxes || 0) + 1;
      await this.click(b.sel); const s2 = await this.sig();
      const back = diff(s0, s2);
      if (back.length) this.fail(C + ': ' + (b.f ? 'family' : 'book') + ' box', [`untick "${b.label}"`, 'tick it again'], 'ticking again does not restore the text: ' + back.join(', '));
    });
    // the find box
    if (await this.visible('#srcPop .srcq')) await this.act(C + ': find box', ['click Authors', 'type part of a book title in the find box', 'clear it'], async () => {
      const q = await this.ev_(() => { const b = __A.all('#srcPop .bks li[data-q], #srcPop li.fl[data-q]').map(li => li.dataset.q).filter(Boolean); const w = (b[b.length - 1] || '').split(/[\s,()]+/).filter(x => x.length > 4); return w[w.length > 1 ? 1 : 0] || '' });
      if (!q) return;
      const n0 = await this.ev_(() => __A.cnt('#srcPop li.fl'));
      await this.page.fill('#srcPop .srcq', q); await this.settle(60);
      const r = await this.ev_(q => ({ n: __A.cnt('#srcPop li.fl'), bad: __A.all('#srcPop li.fl').filter(li => __A.vis(li) && !li.textContent.toLowerCase().includes(q) && !(li.dataset.q || '').includes(q)).length, focus: document.activeElement && document.activeElement.classList.contains('srcq') }), q);
      if (r.n === n0 && n0 > 1) this.note(C + ': find box', `typing "${q}" leaves all ${n0} authors listed`);
      if (r.bad) this.fail(C + ': find box', [`type "${q}"`], `${r.bad} lines that do not match stay listed`);
      if (!r.focus) this.fail(C + ': find box', [`type "${q}"`], 'the find box loses the focus while typing');
      await this.page.fill('#srcPop .srcq', ''); await this.settle(60);
      const z = await this.ev_(() => __A.cnt('#srcPop li.fl'));
      if (z !== n0) this.fail(C + ': find box', [`type "${q}"`, 'clear the box'], `${z} authors listed, ${n0} before`);
    });
    // a book's "only"
    const bo = await this.ev_(() => { const b = [...document.querySelectorAll('#srcPop [data-bonly]')].find(x => { const n = x.closest('li').querySelector('.n'); return n && +n.textContent > 0 }); return b ? b.dataset.bonly : null }).catch(() => null);
    if (bo) await this.act(C + ': book only', ['click Authors', `click "only" on the book ${bo}`, 'click All'], async () => {
      if (this.best('book:' + bo)) await this.gotoChapter(this.best('book:' + bo));
      await this.openPop('srcBtn', 'srcPop');
      await this.click(`#srcPop [data-bonly="${bo.replace(/"/g, '\\"')}"]`);
      const r = await this.ev_(k => ({ wrong: __A.all('#page .u:not(.off)').filter(u => __A.vis(u) && !u.dataset.m.split(',').map(Number).some(i => visRow(ROWS[i]) && bkey(ROWS[i].fam, ROWS[i].book) === k)).length, u: __A.sig().u }), bo);
      if (r.wrong) this.fail(C + ': book only', [`click "only" on ${bo}`], `${r.wrong} underlines of other books stay shown`);
      if (!r.u && this.best('book:' + bo)) this.fail(C + ': book only', [`go to chapter ${this.best('book:' + bo)}`, `click "only" on ${bo}`], 'no underline left');
      await this.click('#srcPop [data-fa="all"]');
    });
    await this.gotoChapter(this.best('reuse') || this.best('comments'));
    await this.act(C + ': only', ['click Authors', 'click "only" on the family with most rows'], async () => {
      await this.openPop('srcBtn', 'srcPop');
      const k = await this.ev_(() => { const b = [...document.querySelectorAll('#srcPop [data-only]')].find(x => { const n = x.closest('li').querySelector('.n'); return n && +n.textContent > 0 }); return b ? b.dataset.only : null });
      if (!k) { this.note(C, 'no family with rows: "only" not tried'); return }
      const s0 = await this.sig();
      await this.click(`#srcPop [data-only="${k}"]`);
      const r = await this.ev_(k => ({ wrong: __A.all('#page .u:not(.off)').filter(u => __A.vis(u) && !u.dataset.f.split(' ').includes(k)).length, on: Object.entries(st.fams).filter(x => x[1]).map(x => x[0]), n: document.getElementById('srcN').textContent }), k);
      if (r.on.length !== 1 || r.on[0] !== k) this.fail(C + ': only', [`click "only" on ${k}`], `families on: ${r.on.join(',')}`);
      if (r.wrong) this.fail(C + ': only', [`click "only" on ${k}`], `${r.wrong} underlines of other families stay shown`);
      if (!/^1\//.test(r.n)) this.fail(C + ': only', [`click "only" on ${k}`], `the count reads ${r.n}`);
      await this.click('#srcPop [data-fa="none"]'); const s1 = await this.sig();
      if (s1.u || s1.dv) this.fail(C + ': None', ['click None'], `${s1.u} underlines and ${s1.dv} divergence notes stay shown`);
      if (!/^0\//.test(s1.srcN)) this.fail(C + ': None', ['click None'], 'the count reads ' + s1.srcN);
      await this.click('#srcPop [data-fa="all"]'); const s2 = await this.sig();
      if (s2.u !== base.u && s2.u !== s0.u) this.fail(C + ': All', ['click None', 'click All'], `underlines ${s2.u}, before ${s0.u}`);
    });
    const her = await this.visible('#srcPop [data-her]');
    if (her) await this.act(C + ': Heritage link', ['click Authors', 'click "Heritage: how these texts relate"'], async () => {
      await this.click('#srcPop [data-her]'); await this.settle(100);
      const r = await this.ev_(() => ({ list: document.body.classList.contains('listing'), her: !!document.querySelector('#page details.her'), pop: !document.getElementById('srcPop').hidden }));
      if (!r.list) this.fail(C + ': Heritage link', ['click the Heritage link'], 'the list view does not open');
      else if (!r.her && this.D.conf) this.fail(C + ': Heritage link', ['click the Heritage link'], 'no heritage graph in the list view');
      if (r.pop) this.fail(C + ': Heritage link', ['click the Heritage link'], 'the menu stays open');
      await this.click('#vText'); await this.waitSecs();
    });
    await this.closePops();
    if (await this.visible('#srcPop')) this.fail(C, ['click Authors', 'click outside the menu'], 'the menu does not close');
  }

  // Layers menu: every box off and on; what each layer shows, in the chapter with most of its items
  async layers(f) {
    const C = 'Layers menu' + (f === 'en' ? ' (English)' : '');
    const en = f === 'en';
    if (await this.ev_(() => document.getElementById('layW').hidden)) {
      const I = this.D.items;
      if (this.D.rows || I.comments || I.variants || I.glosses || I.tflags) this.fail(C, ['look for Layers'], 'no Layers menu although the edition has layers with items');
      return;
    }
    const opened = await this.act(C, ['click Layers'], () => this.openPop('layBtn', 'layPop'));
    if (!opened) { this.fail(C, ['click Layers'], 'the menu does not open'); return }
    const boxes = await this.ev_(() => [...document.querySelectorAll('#layPop input[type=checkbox]')].map(c => {
      const l = c.dataset.l ? LAYS.find(x => x.id === c.dataset.l) : null;
      return { sel: c.id ? '#layPop #' + c.id : `#layPop input[data-l="${CSS.escape(c.dataset.l || '')}"]`, id: c.id, l: c.dataset.l || '', kind: c.id || (l ? l.kind : '?'), fam: l && l.family || '',
        label: (c.closest('label') || c.parentElement).textContent.trim().slice(0, 50), checked: c.checked } }));
    // layers with no box
    const listed = new Set(boxes.map(b => b.l));
    this.D.lays.filter(l => l.kind !== 'reuse' && !listed.has(l.id)).forEach(l => { if (f === 'orig') this.note('Layers menu', `layer "${l.label}" (${l.kind}) has no box in the Layers menu${l.toggle === false ? ' (toggle: false)' : ''}`) });
    if (f === 'orig' && this.D.rows && !boxes.some(b => b.id === 'tSrc')) this.fail('Layers menu', ['click Layers'], 'no Reuse box although the edition has reuse rows');
    if (f === 'orig') this.R.controls.layers = boxes.map(b => b.id || b.l);
    for (const b of boxes) {
      const dk = { tSrc: 'reuse', tPos: 'pos', tAtt: 'att' }[b.id] || (b.kind === 'reuse' ? 'fam:' + b.fam : b.kind);
      const keys = LAYERKEYS[b.id] || LAYERKEYS[b.kind] || VISKEYS;
      await this.act(C + ': ' + b.label, ['click Layers', `${b.checked ? 'untick' : 'tick'} "${b.label}"`, `${b.checked ? 'tick' : 'untick'} it again`], async () => {
        const ch = this.best(dk === 'reuse' && en ? 'reuseT' : dk, en) || this.best(dk, false);
        if (ch) await this.gotoChapter(ch);
        const items = ch ? ((this.D.per[dk] || {})[ch] || {})[en ? 'nEn' : 'n'] || 0 : 0;
        await this.openPop('layBtn', 'layPop');
        const s0 = await this.sig(); await this.click(b.sel); const s1 = await this.sig();
        const st1 = await this.ev_(sel => { const c = document.querySelector(sel); return c ? c.checked : null }, b.sel);
        if (st1 === b.checked) this.fail(C, [`click "${b.label}"`], 'the box does not change state');
        await this.click(b.sel); const s2 = await this.sig();
        const on = b.checked ? s0 : s1, off = b.checked ? s1 : s0;
        const vis = diff(off, on), exp = diff(off, on, keys);
        const rec = { focus: f, layer: b.label, kind: b.id || b.kind, chapter: ch, items, on: Object.fromEntries(keys.map(k => [k, on[k]])), off: Object.fromEntries(keys.map(k => [k, off[k]])), effect: vis.join(', ') };
        this.R.layers.push(rec);
        // Possible matches and Attributed also switch the rows of other editions that reuse this one
        const inN = Object.values(this.D.per[dk + 'In'] || {}).reduce((a, o) => a + o.n, 0);
        if (!ch && f === 'orig') this.note('Layers menu: ' + b.label, inN ? `the box switches only rows of other editions that reuse this one (${inN} rows: the "reused in" links and the panel's list)` : 'the box is shown but the edition has nothing it switches (' + dk + ': 0 items)');
        const notesOnly = en && ch && dk === 'reuse' && !this.best('reuseT', true);
        if (notesOnly && !exp.length) this.note(C + ': ' + b.label, `every reuse row of the edition lies in the notes, and the English shows the original notes folded: in chapter ${ch} the box changes no underline (${vis.join(', ') || 'no change'})`);
        else if (items && !vis.length) this.fail(C + ': ' + b.label, [`go to chapter ${ch} (${items} items)`, `${b.checked ? 'untick' : 'tick'} "${b.label}"`], `no visible change in the ${en ? 'English' : 'original'} text` + (on.pageH !== off.pageH || on.pageCls !== off.pageCls ? ' (the page HTML or its classes change)' : ''));
        else if (items && !exp.length && ['tPos', 'tAtt'].includes(b.id)) this.note(C + ': ' + b.label, `in chapter ${ch} (${items} rows) the box changes no underline, only: ${vis.join(', ')} (its rows lie under other rows' underlines)`);
        else if (items && !exp.length) this.fail(C + ': ' + b.label, [`go to chapter ${ch}`, `toggle "${b.label}"`], `what the layer shows (${keys.join(', ')}) does not change; other changes: ${vis.join(', ')}`);
        // a layer switched off must show none of its marks
        const left = { comments: ['dv', 'dvc'], variants: ['varHl', 'old', 'added', 'del'], glosses: ['glU', 'gls'], tflags: ['tf', 'tfl'], tSrc: ['u'] }[b.id || b.kind] || [];
        const still = left.filter(k => off[k] > 0);
        if (still.length) this.fail(C + ': ' + b.label, [`go to chapter ${ch}`, `untick "${b.label}"`], 'still shown with the layer off: ' + still.map(k => `${k} ${off[k]}`).join(', '));
        const back = diff(s0, s2);
        if (back.length) this.fail(C + ': ' + b.label, [`toggle "${b.label}"`, 'toggle it back'], 'toggling back does not restore the text: ' + back.join(', '));
      });
    }
    await this.closePops();
  }

  // Options menu: every option off and on, theme, text size, Show all
  async options(f) {
    const C = 'Options menu' + (f === 'en' ? ' (English)' : '');
    const opened = await this.act(C, ['click Options'], () => this.openPop('optBtn', 'optPop'));
    if (!opened) { this.fail(C, ['click Options'], 'the menu does not open'); return }
    const keys = await this.ev_(() => [...document.querySelectorAll('#optPop input[data-o]')].map(c => ({ k: c.dataset.o, label: c.closest('label').textContent.trim(), checked: c.checked })));
    const want = f === 'en' ? keys.filter(x => ['tf', 'sel', 'notes', 'pb', 'col'].includes(x.k)) : keys;
    for (const o of want) {
      await this.act(C + ': ' + o.k, ['click Options', `untick "${o.label}"`, 'tick it again'], async () => {
        // a chapter that has what the option hides
        const ch = o.k === 'tp' ? this.D.chOrder[0] : o.k === 'tf' ? this.best('tflags', true) : o.k === 'pb' ? this.best('pb', f === 'en') : o.k === 'col' ? this.best('reuse', f === 'en') : o.k === 'skn' ? null : this.best('reuse', f === 'en') || this.best('translation', f === 'en');
        if (ch) await this.gotoChapter(ch);
        await this.openPop('optBtn', 'optPop');
        const sel = OPTSEL[o.k], cnt = s => s ? this.ev_(s => __A.cnt(s), s) : null;
        const s0 = await this.sig(), c0 = await cnt(sel);
        await this.click(`#optPop input[data-o="${o.k}"]`); const s1 = await this.sig(), c1 = await cnt(sel);
        const cls = s1.htmlCls.split(' ').includes('nx-' + o.k);
        if (!cls) this.fail(C + ': ' + o.k, [`untick "${o.label}"`], `html has no class nx-${o.k}`);
        const rec = { focus: f, option: o.k, label: o.label, before: c0, after: c1 };
        if (sel) { if (c0 === 0) rec.untested = 'nothing of it in this view'; else if (c1 > 0) this.fail(C + ': ' + o.k, [`go to chapter ${ch}`, `untick "${o.label}"`], `${c1} of ${c0} elements (${sel}) stay visible`) }
        else if (o.k === 'col') { rec.before = s0.uCol; rec.after = s1.uCol; if (s0.uCol > 1 && s1.uCol !== 1) this.fail(C + ': col', ['untick "' + o.label + '"'], `underlines keep ${s1.uCol} colours`); if (s0.uCol <= 1) rec.untested = 'one colour only in this view' }
        else if (o.k === 'tf') { rec.before = s0.tf; rec.after = s1.tf; if (!s0.tf) rec.untested = 'no translation problem marked in this view'; else if (s1.tf) this.fail(C + ': tf', [`go to chapter ${ch}`, 'untick "' + o.label + '"'], `${s1.tf} marks stay`) }
        else if (o.k === 'rail' && this.vp.name === 'desktop') {
          const r = await this.ev_(() => ({ rail: __A.vis(document.getElementById('rail')), btn: __A.vis(document.getElementById('railBtn')) }));
          if (r.rail || !r.btn) this.fail(C + ': rail', ['untick "' + o.label + '"'], `contents column still shown ${r.rail}, Contents button shown ${r.btn}`);
          else { await this.closePops(); await this.click('#railBtn'); const v = await this.ev_(() => __A.vis(document.getElementById('rail'))); if (!v) this.fail(C + ': rail', ['untick "' + o.label + '"', 'click Contents'], 'the contents sheet does not open');
            await this.click('#railBtn'); await this.openPop('optBtn', 'optPop') }
        } else if (o.k === 'panel' && this.vp.name === 'desktop') {
          const r = await this.ev_(() => ({ panel: __A.vis(document.getElementById('panel')), btn: __A.vis(document.getElementById('panelBtn')) }));
          if (r.panel || !r.btn) this.fail(C + ': panel', ['untick "' + o.label + '"'], `panel still shown ${r.panel}, Panel button shown ${r.btn}`);
          else { await this.closePops(); await this.click('#panelBtn'); const v = await this.ev_(() => __A.vis(document.getElementById('panel'))); if (!v) this.fail(C + ': panel', ['untick', 'click Panel'], 'the panel does not open');
            else if (await this.visible('#panel [data-close]')) { await this.click('#panel [data-close]'); if (await this.ev_(() => __A.vis(document.getElementById('panel')))) this.fail(C + ': panel', ['untick', 'click Panel', 'click Close'], 'the panel does not close') }
            else this.fail(C + ': panel', ['untick', 'click Panel'], 'no Close button in the panel');
            await this.openPop('optBtn', 'optPop') }
        } else if (o.k === 'sel') {
          rec.untested = 'see the selection test';
          const r = await this.selectText(f); rec.after = r.pop ? 'popup' : 'no popup';
          if (r.pop) this.fail(C + ': sel', ['untick "' + o.label + '"', 'select words of the text'], 'the translation button still appears on the selection');
          await this.openPop('optBtn', 'optPop');
        }
        this.R.options.push(rec);
        await this.click(`#optPop input[data-o="${o.k}"]`); const s2 = await this.sig(), c2 = await cnt(sel);
        if (s2.htmlCls.split(' ').includes('nx-' + o.k)) this.fail(C + ': ' + o.k, [`untick "${o.label}"`, 'tick it again'], `html keeps the class nx-${o.k}`);
        if (sel && c2 !== c0) this.fail(C + ': ' + o.k, [`untick "${o.label}"`, 'tick it again'], `${c2} elements shown, ${c0} before`);
      });
    }
    if (f !== 'orig') { await this.closePops(); return }
    await this.act(C + ': theme and size', ['click Options', 'click Dark, Light, Auto', 'click Small, Large, Normal'], async () => {
      await this.openPop('optBtn', 'optPop');
      for (const [k, v, test] of [['theme', 'dark', h => h.theme === 'dark'], ['theme', 'light', h => h.theme === 'light'], ['theme', 'auto', h => !h.theme], ['size', 's', h => h.cls.includes('sz-s')], ['size', 'l', h => h.cls.includes('sz-l')], ['size', 'm', h => !/sz-/.test(h.cls)]]) {
        await this.click(`#optPop [data-ui="${k}"][data-v="${v}"]`);
        const h = await this.ev_(() => ({ theme: document.documentElement.dataset.theme || '', cls: document.documentElement.className }));
        if (!test(h)) this.fail(C + ': ' + k, [`click ${v}`], `html: data-theme "${h.theme}", class "${h.cls}"`);
        const p = await this.ev_(([k, v]) => { const b = document.querySelector(`#optPop [data-ui="${k}"][data-v="${v}"]`); return b && b.getAttribute('aria-pressed') }, [k, v]);
        if (p !== 'true') this.fail(C + ': ' + k, [`click ${v}`], 'the button is not shown as pressed');
      }
    });
    await this.act(C + ': Show all', ['click Options', 'untick two options', 'click Show all'], async () => {
      await this.openPop('optBtn', 'optPop');
      for (const k of keys.slice(0, 2)) await this.click(`#optPop input[data-o="${k.k}"]`);
      await this.click('#optPop [data-oall]');
      const h = await this.ev_(() => ({ cls: document.documentElement.className, n: document.getElementById('optN').textContent, un: document.querySelectorAll('#optPop input[data-o]:not(:checked)').length }));
      if (/nx-/.test(h.cls) || h.un) this.fail(C + ': Show all', ['click Show all'], `html class "${h.cls}", ${h.un} boxes unticked`);
    });
    await this.closePops();
  }

  // section tools, badges, underlines, page breaks, glosses, cross-references, panel cards
  async tools(f) {
    const en = f === 'en', F = en ? ' (English)' : '';
    const ch = this.best(en ? 'reuseT' : 'reuse', en) || this.best('comments', en) || this.best('translation', en) || this.D.chOrder[0];
    await this.gotoChapter(ch);
    const panelOk = async (c, steps, want) => {
      const p = await this.ev_(() => { const P = document.getElementById('panel'); const t = P.innerText.replace(/[^\n]*version[^\n]*$/, '').trim(); return { h: (P.querySelector('h2') || {}).textContent || '', len: t.length, cards: P.querySelectorAll('.m').length, vis: __A.vis(P) } });
      if (!p.h || p.len < 15) this.fail(c, steps, `the panel is empty (heading "${p.h}", ${p.len} characters)`);
      if (want && p.h !== want) this.fail(c, steps, `the panel heading reads "${p.h}", not "${want}"`);
      await this.bad(c, steps);
      return p;
    };
    // copy citation, link
    await this.act('section tools: Copy citation' + F, ['click "Copy citation" beside a unit'], async () => {
      const id = await this.ev_(() => { const b = __A.all('#page .sh [data-copy]').find(__A.vis); return b && b.dataset.copy });
      if (!id) { this.fail('section tools: Copy citation' + F, ['look for Copy citation'], 'no visible Copy citation button'); return }
      const n0 = await this.ev_(() => __A.clip.length);
      await this.click(`#page [data-copy="${id}"]`);
      const r = await this.ev_(n0 => ({ t: __A.clip.slice(n0).pop(), toast: (document.querySelector('.toast') || {}).textContent }), n0);
      if (!r.toast) this.fail('section tools: Copy citation' + F, ['click Copy citation of ' + id], 'no "Copied" message');
      if (!r.t || /undefined|\{\w+\}|NaN/.test(r.t) || r.t.trim().length < 4) this.fail('section tools: Copy citation' + F, ['click Copy citation of ' + id], 'citation copied: ' + JSON.stringify(r.t));
      this.R.controls.citation = r.t;
    });
    await this.act('section tools: Link' + F, ['click "Link" beside a unit'], async () => {
      const id = await this.ev_(() => { const b = __A.all('#page .sh [data-link]').find(__A.vis); return b && b.dataset.link });
      if (!id) { this.fail('section tools: Link' + F, ['look for Link'], 'no visible Link button'); return }
      const n0 = await this.ev_(() => __A.clip.length);
      await this.click(`#page [data-link="${id}"]`);
      const t = await this.ev_(n0 => __A.clip.slice(n0).pop(), n0);
      if (!t || !t.endsWith('#' + id) || !/[?&]ed=/.test(t)) this.fail('section tools: Link' + F, ['click Link of ' + id], 'link copied: ' + JSON.stringify(t));
    });
    // translation button of a unit
    if (this.D.hasTr) await this.act('section tools: translation button' + F, ['click the translation button beside a unit', 'click Compare', 'click the first button'], async () => {
      await this.gotoChapter(this.best('translation', true));
      const id = await this.ev_(() => { const b = __A.all('#page .sh [data-en]').find(__A.vis); return b && b.dataset.en });
      if (!id) { this.fail('section tools: translation button' + F, ['go to a chapter with a translation'], 'no visible translation button'); return }
      await this.click(`#page [data-en="${id}"]`);
      const p = await panelOk('section tools: translation button' + F, ['click the translation button of ' + id]);
      const n = await this.ev_(() => (document.querySelector('#panel .ent') || {}).textContent || '');
      if (n.trim().length < 5) this.fail('section tools: translation button' + F, ['click the translation button of ' + id], 'no text in the panel (.ent empty)');
      if (await this.visible('#panel [data-enmode="cmp"]')) {
        await this.click('#panel [data-enmode="cmp"]');
        const c = await this.ev_(() => document.querySelectorAll('#panel .cmp').length);
        if (!c) this.fail('section tools: translation button' + F, ['click Compare'], 'no aligned pairs (.cmp) in the panel');
        await this.click('#panel [data-enmode="tr"]');
        const t = await this.ev_(() => document.querySelectorAll('#panel .ent').length);
        if (!t) this.fail('section tools: translation button' + F, ['click Compare', 'click the first button'], 'the running text does not come back');
      } else this.fail('section tools: translation button' + F, ['click the translation button of ' + id], 'no Compare button');
    });
    await this.gotoChapter(ch);
    // badges: source dots, divergence chip
    await this.act('source dots' + F, ['click the source dots beside a unit number'], async () => {
      const r = await this.ev_(() => { const b = __A.all('#page .sh .dots').find(x => __A.vis(x) && x.children.length); if (!b) return null; const id = b.dataset.s;
        return { id, sel: __A.tag(b, 'dots'), n: (rowsBySec[id] || []).filter(visRow).length, L: lbl(id) } });
      if (!r) { if (await this.ev_(() => (rowsBySec[st.sel] || []).length)) this.note('source dots' + F, 'no dots in the chapter'); return }
      await this.click(r.sel);
      const p = await panelOk('source dots' + F, ['click the dots of ' + r.id], r.L);
      if (p.cards < r.n) this.fail('source dots' + F, ['click the dots of ' + r.id], `${p.cards} cards for ${r.n} rows shown`);
      // fold a card, fold all, unfold all
      if (p.cards) {
        await this.click('#panel .m > .mh'); const fd = await this.ev_(() => !!document.querySelector('#panel .m.fold'));
        if (!fd) this.fail('panel: card header' + F, ['click the dots of ' + r.id, 'click a card header'], 'the card does not fold');
        if (await this.visible('#panel [data-fold="1"]')) { await this.click('#panel [data-fold="1"]'); const a = await this.ev_(() => [...document.querySelectorAll('#panel .m')].every(m => m.classList.contains('fold')));
          if (!a) this.fail('panel: Fold all' + F, ['click Fold all'], 'some cards stay open');
          await this.click('#panel [data-fold="0"]'); const z = await this.ev_(() => document.querySelectorAll('#panel .m.fold').length); if (z) this.fail('panel: Unfold all' + F, ['click Unfold all'], z + ' cards stay folded') }
      }
    });
    if (this.D.items.comments) await this.act('divergence chip' + F, ['click the divergence chip beside a unit number'], async () => {
      await this.gotoChapter(this.best('comments', en) || this.best('comments'));
      const r = await this.ev_(() => { const b = __A.all('#page .sh .dvc').find(__A.vis); if (!b) return null; return { id: b.dataset.dv, sel: __A.tag(b, 'dvc') } });
      if (!r) { this.fail('divergence chip' + F, ['go to a chapter with divergence notes'], 'no visible chip'); return }
      await this.click(r.sel);
      const o = await this.ev_(id => ({ dv: __A.all(`#${CSS.escape(id)} .dvs details.dv`).filter(d => d.open && __A.vis(d)).length, tf: __A.all(`#${CSS.escape(id)} .tfs details`).filter(d => d.open).length }), r.id);
      if (!o.dv) this.fail('divergence chip' + F, ['click the chip of ' + r.id], 'no divergence note opens');
      if (o.tf) this.fail('divergence chip' + F, ['click the divergence chip of ' + r.id], `it also opens the ${o.tf} translation divergences of the unit`);
      // a note's summary
      const s = await this.ev_(() => { const d = __A.all('#page details.dv').find(x => __A.vis(x) && !x.open); return d ? __A.tag(d.querySelector('summary'), 'dvs') : null });
      if (s) { await this.click(s); const op = await this.ev_(() => { const x = document.querySelector('[data-audit="dvs"]'); return x && x.parentElement.open }); if (!op) this.fail('divergence note' + F, ['click a note summary'], 'the note does not open') }
    });
    // the translation divergences: the chip beside a unit number, "Compare the passage"
    if (this.D.items.tflags) await this.act('translation divergence chip' + F, ['click the translation divergence chip beside a unit number', 'click "Compare the passage"'], async () => {
      await this.gotoChapter(this.best('tflags', true));
      const r = await this.ev_(() => { const b = __A.all('#page .sh .tfc').find(__A.vis); return b ? { sel: __A.tag(b, 'tfc'), id: b.closest('.sec').id } : null });
      if (!r) { this.fail('translation divergence chip' + F, ['go to chapter ' + this.best('tflags', true)], 'no visible chip'); return }
      await this.click(r.sel);
      const o = await this.ev_(id => ({ tf: __A.all(`#${CSS.escape(id)} .tfs details`).filter(d => d.open && __A.vis(d)).length, dv: __A.all(`#${CSS.escape(id)} .dvs details.dv`).filter(d => d.open).length }), r.id);
      if (!o.tf) this.fail('translation divergence chip' + F, ['click the chip of ' + r.id], 'no translation divergence opens');
      const k = await this.ev_(id => { const b = __A.all(`#${CSS.escape(id)} [data-tfk]`).find(__A.vis); return b ? __A.tag(b, 'tfk') : null }, r.id);
      if (!k) { this.fail('translation divergence: Compare the passage' + F, ['open a translation divergence'], 'no "Compare the passage" button'); return }
      await this.click(k);
      const p = await this.ev_(() => ({ n: document.querySelectorAll('#panel .ent mark.tf, #panel .cmp mark.tf, #panel .tfl').length, hd: document.querySelectorAll('#panel .enhd').length, h: (document.querySelector('#panel h2') || {}).textContent }));
      if (!p.n && p.hd) this.note('translation divergence: Compare the passage' + F, `"${p.h}": the panel marks nothing in the running text and only names the problem in a line under it (the flag has no phrase in the language shown: an omission or an addition)`);
      else if (!p.n) this.fail('translation divergence: Compare the passage' + F, ['open a translation divergence', 'click "Compare the passage"'], `the panel does not mark the divergence ("${p.h}")`);
    });
    await this.gotoChapter(ch);
    // a reuse underline
    await this.act('reuse underline' + F, ['click a reuse underline'], async () => {
      const r = await this.ev_(() => { const u = __A.all('#page .tx .u:not(.off)').find(__A.vis) || __A.all('#page .notes .u:not(.off)').find(__A.vis); if (!u) return null; const sec = u.closest('.sec').id;
        return { sel: __A.tag(u, 'u'), sec, n: u.dataset.m.split(',').map(Number).filter(i => visRow(ROWS[i])).length, L: lbl(sec) } });
      if (!r) { if (this.D.rows) this.note('reuse underline' + F, 'no visible underline in chapter ' + ch); return }
      await this.click(r.sel);
      const p = await panelOk('reuse underline' + F, ['click an underline in ' + r.sec], r.L);
      const h = await this.ev_(() => ({ hit: !!document.querySelector('#page .u.hit'), en: document.querySelectorAll('#panel .q.en').length }));
      // the reuse cards (id r<row>); a glossed passage under the underline adds its gloss card
      const rc = await this.ev_(() => document.querySelectorAll('#panel .m[id^="r"]').length);
      if (rc !== r.n) this.fail('reuse underline' + F, ['click an underline in ' + r.sec], `${rc} cards for the ${r.n} rows under it`);
      if (!h.hit) this.fail('reuse underline' + F, ['click an underline in ' + r.sec], 'the underline is not marked');
      if (en && !h.en) this.note('reuse underline (English)', 'the card has no aligned English sentences');
      if (await this.visible('#panel [data-all]')) { await this.click('#panel [data-all]'); await panelOk('panel: All sources' + F, ['click an underline', 'click "All n sources"'], r.L) }
    });
    // a page break, a gloss, a cross-reference, the units that cite this one
    await this.act('page break' + F, ['click a page break in the text'], async () => {
      await this.gotoChapter(this.best('pb', en) || ch);
      const r = await this.ev_(() => { const P = __A.all('#page .tx .pb').filter(__A.vis), b = P.find(x => getComputedStyle(x).cursor === 'pointer') || P[0]; if (!b) return null; return { sel: __A.tag(b, 'pb'), html: b.outerHTML.slice(0, 120), link: !!b.closest('a') || !!b.querySelector('a'), ptr: getComputedStyle(b).cursor === 'pointer', n: P.length, nPtr: P.filter(x => getComputedStyle(x).cursor === 'pointer').length } });
      if (!r) return;
      const s0 = await this.sig(); let popup = null, req = null;
      const onReq = q => { if (!q.url().startsWith(opt.base)) req = q.url() }; this.page.on('request', onReq);
      const w = this.page.waitForEvent('popup', { timeout: 800 }).then(p => { popup = p; return p.close() }).catch(() => {});
      await this.click(r.sel); await w; this.page.off('request', onReq); const s1 = await this.sig();
      this.R.controls.pageBreak = { link: r.link, popup: !!popup, req, pointer: `${r.nPtr} of ${r.n}`, panelChanged: s0.panelH !== s1.panelH };
      if (r.ptr && !r.link && !popup && !req) this.note('page break' + F, 'a page break in the text has no action of its own (it looks clickable, cursor: pointer; a click only selects the unit): ' + r.html);
      else if (!r.ptr && (popup || req)) this.note('page break' + F, 'a page break opens a page but does not look clickable: ' + r.html);
    });
    if (this.D.items.glosses) await this.act('gloss' + F, ['click a glossed passage'], async () => {
      await this.gotoChapter(this.best('glosses', en) || this.best('glosses'));
      const r = await this.ev_(() => { const g = __A.all('#page .tx .gl').find(__A.vis); if (!g) return null; return { sel: __A.tag(g, 'gl'), g: g.dataset.g, title: g.title } });
      if (!r) { this.note('gloss' + F, 'no glossed passage in the text of the chapter (glosses only in the box under the unit)'); return }
      await this.page.hover(r.sel); const title = await this.ev_(s => document.querySelector(s).title, r.sel);
      if (!title) this.fail('gloss' + F, ['hover over a glossed passage'], 'no translation shown on hover');
      await this.click(r.sel);
      const p = await this.ev_(g => ({ card: !!document.querySelector('#panel .q i[lang]'), text: (document.querySelector('#panel h2') || {}).textContent, box: !!document.getElementById('gl-' + g) && __A.vis(document.getElementById('gl-' + g)) }), r.g);
      this.R.controls.glossClick = p;
      if (!p.card) this.note('gloss' + F, `a click on a glossed passage shows the unit's sources ("${p.text}"), not the gloss`);
    });
    await this.act('cross-reference' + F, ['click a cross-reference in the text'], async () => {
      await this.gotoChapter(this.best('xr', en) || ch);
      for (const inside of [false, true]) {
        const r = await this.ev_(inside => { const a = __A.all('#page .tx a.xr, #page .notes a.xr').filter(__A.vis).find(a => !!a.closest('.u:not(.off)') === inside); if (!a) return null; a.scrollIntoView({ block: 'center' }); return { sel: __A.tag(a, 'xr' + inside), href: a.getAttribute('href') } }, inside);
        if (!r) continue;
        const where = inside ? ' inside a reuse underline' : '';
        await this.click(r.sel); await this.settle(60);
        const t = await this.ev_(h => { const id = decodeURIComponent(h.slice(1)), r = resolve(id); const el = r && document.getElementById(r); return { r, inv: el && __A.inView(el), sel: (document.querySelector('.sec.sel') || {}).id, card: document.querySelectorAll('#panel .m').length } }, r.href);
        if (!t.r) this.fail('cross-reference' + F, ['click a cross-reference ' + r.href + where], 'the target is not a unit of the edition');
        else if (!t.inv || t.sel !== t.r) this.fail('cross-reference' + F, ['click a cross-reference ' + r.href + where], `target ${t.r} not selected and shown (selected ${t.sel}${inside ? ', the panel shows the reuse card' : ''})`);
        await this.gotoChapter(this.best('xr', en) || ch);
      }
    });
    // links under units with no address
    const empty = await this.ev_(() => __A.all('#page .foot a, #page .sh a').filter(a => !a.getAttribute('href')).length);
    if (empty) this.fail('unit foot links' + F, ['look at the page links under a unit'], `${empty} links with an empty href (a click reloads the viewer)`);
    // a unit: click its text
    await this.act('unit click' + F, ['click the text of a unit'], async () => {
      const r = await this.ev_(() => { const s = __A.all('#page .sec').filter(__A.vis)[1] || document.querySelector('#page .sec'); if (!s) return null; const t = s.querySelector('.tx'); return { sel: __A.tag(t, 'tx'), id: s.id, L: lbl(s.id) } });
      if (!r) return;
      await this.click(r.sel, { position: { x: 5, y: 5 } });
      const sel = await this.ev_(() => (document.querySelector('.sec.sel') || {}).id);
      if (sel !== r.id) this.fail('unit click' + F, ['click the text of ' + r.id], 'the unit is not selected (selected: ' + sel + ')');
      await panelOk('unit click' + F, ['click the text of ' + r.id], r.L);
    });
    // a translation problem marked in the text
    if (this.D.items.tflags) await this.act('translation problem mark' + F, ['click a translation problem marked in the text'], async () => {
      await this.gotoChapter(this.best('tflags', true));
      const M = await this.ev_(() => { const all = __A.all('#page .tx mark.tf, #page .tx .tf').filter(__A.vis), inU = m => !!(m.closest('.u:not(.off)') || m.querySelector('.u:not(.off)'));
        const a = all.find(m => !inU(m)), b = all.find(inU); return { n: all.length, plain: a ? __A.tag(a, 'tf1') : null, inu: b ? __A.tag(b, 'tf2') : null } });
      if (!M.n) { this.note('translation problem mark' + F, `no translation problem marked in the ${en ? 'English' : 'original'} text of chapter ${this.best('tflags', true)} (${((this.D.per.tflags || {})[this.best('tflags', true)] || {}).nEn} flags there)`); return }
      for (const [sel, where] of [[M.plain, 'outside reuse underlines'], [M.inu, 'inside a reuse underline']]) {
        if (!sel) continue;
        await this.click(sel);
        const p = await this.ev_(() => ({ ent: document.querySelectorAll('#panel .ent mark.tf, #panel .cmp mark.tf, #panel .tfl').length, hd: document.querySelectorAll('#panel .enhd').length, h: (document.querySelector('#panel h2') || {}).textContent }));
        if (!p.ent && p.hd) this.note('translation problem mark' + F, `"${p.h}": the panel marks nothing in the running text and only names the problem in a line under it (the flag has no phrase in the language shown: an omission or an addition)`);
        else if (!p.ent) this.fail('translation problem mark' + F, ['click a translation problem marked ' + where], `the panel does not show the problem (it shows "${p.h}"${where.startsWith('inside') ? ', the reuse card' : ''})`);
      }
    });
    // the header link to the chapter's rows as a list
    await this.act('chapter rows link' + F, ['click "n reuse rows in this chapter, as a list"'], async () => {
      await this.gotoChapter(ch);
      if (!(await this.visible('#page [data-chlist]'))) return;
      await this.click('#page [data-chlist]'); await this.settle(80);
      const r = await this.ev_(() => ({ list: document.body.classList.contains('listing'), ch: LCH, url: location.search, rows: document.querySelectorAll('#page table.rt tbody tr').length }));
      if (!r.list || !r.ch || !r.rows) this.fail('chapter rows link' + F, ['click the chapter rows link'], `list view ${r.list}, chapter ${r.ch}, ${r.rows} rows`);
      await this.click('#vText'); await this.waitSecs();
      const foc = await this.ev_(() => FOC());
      if (foc !== f && this.D.hasTr) this.fail('chapter rows link' + F, ['click the chapter rows link', 'click Text'], 'focus changed to ' + foc);
    });
  }

  // what each part of a layer shows: the layer off and on in the chapter with most of that part
  async coverage(f) {
    const en = f === 'en';
    const box = kind => this.ev_(k => { const c = k.startsWith('#') ? document.querySelector('#layPop ' + k) : [...document.querySelectorAll('#layPop input[data-l]')].find(x => (LAYS.find(l => l.id === x.dataset.l) || {}).kind === k); return c ? (c.id ? '#layPop #' + c.id : `#layPop input[data-l="${CSS.escape(c.dataset.l)}"]`) : null }, kind);
    const parts = [['reuse in notes', '#tSrc', 'reuseN', ['uNotes']], ['variants in the text', 'variants', 'varT', ['varHl']], ['variants in notes', 'variants', 'varN', ['varHl', 'added']],
      ['other readings (struck through)', 'variants', 'old', ['old']], ['unplaced variants', 'variants', 'varU', ['del']], ['glosses in the text', 'glosses', 'glT', ['glU']], ['glosses in notes', 'glosses', 'glN', ['glU']],
      ['gloss boxes under units', 'glosses', 'glosses', ['gls']], ['translation divergences in the text', 'tflags', 'flagT', ['tf']], ['translation divergence lists', 'tflags', 'tflags', ['tfl']]];
    for (const [label, k, dk, keys] of parts) {
      const ch = this.best(dk, en); if (!ch) continue;
      await this.act('layer coverage: ' + label + (en ? ' (English)' : ''), [`go to chapter ${ch}`, 'toggle the layer off and on'], async () => {
        await this.gotoChapter(ch); await this.openPop('layBtn', 'layPop');
        const sel = await box(k); if (!sel) return;
        const items = this.D.per[dk][ch][en ? 'nEn' : 'n'];
        const c0 = await this.ev_(s => document.querySelector(s).checked, sel);
        const s0 = await this.sig(); await this.click(sel); const s1 = await this.sig(); await this.click(sel);
        const on = c0 ? s0 : s1, off = c0 ? s1 : s0;
        this.R.layers.push({ focus: f, layer: label, kind: 'part:' + dk, chapter: ch, items, on: Object.fromEntries(keys.map(x => [x, on[x]])), off: Object.fromEntries(keys.map(x => [x, off[x]])), effect: diff(off, on, keys).join(', ') });
      });
    }
    await this.closePops();
  }

  // links into the viewer: a unit, the list view, the English, a skeleton map; the resizable columns; Escape
  async links() {
    const D = this.D, u = D.chFirst[D.chOrder[Math.floor(D.chOrder.length / 2)]];
    const tests = [['#' + u, 'unit', () => this.ev_(u => ({ ok: (document.querySelector('.sec.sel') || {}).id === u && __A.inView(document.getElementById(u)), got: (document.querySelector('.sec.sel') || {}).id }), u)],
      ['&view=list', 'list view', () => this.ev_(() => ({ ok: document.body.classList.contains('listing') && !!document.querySelector('#page table.rt'), got: VIEW }))]];
    if (D.hasTr) tests.push(['&focus=en#' + u, 'English', () => this.ev_(() => ({ ok: FOC() === 'en' && document.querySelectorAll('#page .tx[lang=en]').length > 0, got: FOC() }))]);
    if (D.sk) tests.push([`&view=skeleton&ch=${encodeURIComponent(D.chOrder[1] || D.chOrder[0])}`, 'skeleton map', () => this.ev_(() => ({ ok: VIEW === 'skeleton' && !!document.querySelector('#page .ctitle'), got: VIEW + ': ' + ((document.querySelector('#page .lsub, #page .msg') || {}).textContent || '').slice(0, 60) }))]);
    for (const [q, what, check] of tests) await this.act('link into the viewer: ' + what, ['open viewer/?ed=' + this.ed + q], async () => {
      await this.load(q); await this.page.waitForTimeout(what === 'skeleton map' ? 1500 : 200);
      const r = await check(); if (!r.ok) this.fail('link into the viewer: ' + what, ['open viewer/?ed=' + this.ed + q], 'not shown (got ' + r.got + ')');
    });
    await this.load(); await this.waitSecs(); await this.focus('orig');
    await this.act('column resize', ['drag the gutter left of the panel', 'double-click it'], async () => {
      const g = await this.page.locator('.gut[data-g="p"]').boundingBox(); if (!g) return;
      const w0 = await this.ev_(() => document.getElementById('panel').getBoundingClientRect().width);
      await this.page.mouse.move(g.x + g.width / 2, g.y + 200); await this.page.mouse.down(); await this.page.mouse.move(g.x - 120, g.y + 200, { steps: 6 }); await this.page.mouse.up(); await this.settle(40);
      const w1 = await this.ev_(() => document.getElementById('panel').getBoundingClientRect().width);
      if (Math.abs(w1 - w0) < 60) this.fail('column resize', ['drag the panel gutter 120 px left'], `the panel width stays ${Math.round(w0)}→${Math.round(w1)}`);
      const g2 = await this.page.locator('.gut[data-g="p"]').boundingBox();
      await this.page.mouse.dblclick(g2.x + g2.width / 2, g2.y + 200); await this.settle(40);
      const w2 = await this.ev_(() => document.getElementById('panel').getBoundingClientRect().width);
      if (Math.abs(w2 - w0) > 2) this.fail('column resize', ['drag the panel gutter', 'double-click it'], `the width does not go back (${Math.round(w2)}, was ${Math.round(w0)})`);
    });
    await this.act('Escape', ['open Layers', 'press Escape'], async () => {
      // the Layers menu, or Options where the edition has no layer to switch (the Layers menu is hidden)
      const [b, p] = (await this.ev_(() => document.getElementById('layW').hidden)) ? ['optBtn', 'optPop'] : ['layBtn', 'layPop'];
      await this.openPop(b, p); await this.page.keyboard.press('Escape'); await this.settle();
      if (await this.visible('#' + p)) this.fail('Escape', ['open ' + (p === 'layPop' ? 'Layers' : 'Options'), 'press Escape'], 'the menu stays open');
    });
    // a table of rows in the panel (the units of other editions that reuse a unit): sort it
    const sid = this.best('inHere');
    if (sid) await this.act('panel table: sort', ['click the dots of a unit reused elsewhere', 'click a column head of the table in the panel'], async () => {
      await this.gotoChapter(sid);
      const id = await this.ev_(() => { const s = SEC.find(x => chOf[x.id] && chOf[x.id].key === st.chap && (IN[x.id] || []).some(visIn)); return s && s.id });
      if (!id) return;
      await this.ev_(id => select(id), id); await this.settle();
      const th = await this.ev_(() => { const t = document.querySelector('#panel table.rt th[data-sort]:nth-child(2)') || document.querySelector('#panel table.rt th[data-sort]'); return t ? { sel: __A.tag(t, 'pth'), c: t.dataset.sort, s: t.getAttribute('aria-sort') } : null });
      if (!th) { this.fail('panel table: sort', ['select ' + id], 'no table of the units that reuse it in the panel'); return }
      await this.click(th.sel);
      const s2 = await this.ev_(c => { const t = document.querySelector(`#panel table.rt th[data-sort="${c}"]`); return t && t.getAttribute('aria-sort') }, th.c);
      if (s2 === th.s) this.fail('panel table: sort', ['select ' + id, 'click the column head ' + th.c], 'aria-sort stays ' + s2);
    });
  }

  // select words: the translation button (#enPop) and its panel
  async selectText(f) {
    await this.closePops();
    await this.gotoChapter(this.best('translation', true));
    const box = await this.ev_(() => { const t = __A.all('#page .sec .tx').find(x => __A.vis(x) && byId[x.closest('.sec').id].en && x.textContent.length > 80); if (!t) return null;
      const r = document.createRange(); const w = document.createTreeWalker(t, NodeFilter.SHOW_TEXT); let n; while ((n = w.nextNode()) && n.data.trim().length < 30); if (!n) return null;
      r.setStart(n, 2); r.setEnd(n, Math.min(n.data.length, 28));
      const rd = document.getElementById('read'); rd.scrollTop += r.getClientRects()[0].top - rd.getBoundingClientRect().top - 200;
      const b = r.getClientRects()[0]; return { x0: b.left + 1, x1: b.right - 1, y: b.top + b.height / 2, id: t.closest('.sec').id } });
    if (!box) return { none: true };
    const m = this.page.mouse; await m.move(box.x0, box.y); await m.down(); await m.move((box.x0 + box.x1) / 2, box.y, { steps: 3 }); await m.move(box.x1, box.y, { steps: 3 }); await m.up();
    await this.page.waitForTimeout(120);
    const r = await this.ev_(() => ({ pop: __A.vis(document.getElementById('enPop')), txt: document.getElementById('enPop').textContent, sel: String(getSelection()).length }));
    return Object.assign(r, { id: box.id });
  }
  async selection(f) {
    const C = 'selected text: translation button' + (f === 'en' ? ' (English)' : '');
    await this.act(C, ['select words in a unit that has a translation', 'click the button that appears', ], async () => {
      const r = await this.selectText(f);
      if (r.none) { this.note(C, 'no unit with a translation and enough text'); return }
      if (!r.sel) { this.fail(C, ['select words in ' + r.id], 'the mouse did not select text'); return }
      if (!r.pop) { this.fail(C, ['select words in ' + r.id], 'no translation button appears on the selection'); return }
      await this.click('#enPop'); await this.settle(60);
      const p = await this.ev_(() => ({ h: (document.querySelector('#panel h2') || {}).textContent || '', ent: ((document.querySelector('#panel .ent') || {}).textContent || '').trim().length, cmp: document.querySelectorAll('#panel .cmp').length, vis: __A.vis(document.getElementById('enPop')) }));
      if (!p.ent && !p.cmp) this.fail(C, ['select words in ' + r.id, 'click ' + r.txt], `the panel shows no translation ("${p.h}")`);
      if (p.vis) this.fail(C, ['select words', 'click the button'], 'the button stays after the click');
      await this.ev_(() => getSelection().removeAllRanges());
    });
  }

  // list view: every tab, every column head, a row, the unit link, the chapter menu, the heritage graph
  async list(f) {
    const F = f === 'en' ? ' (English)' : '';
    const ok = await this.act('list view' + F, ['click List'], async () => { await this.click('#vList'); await this.page.waitForSelector('#page .lbar', { timeout: 20000 }); return true });
    if (!ok) return;
    await this.bad('list view' + F, ['click List']);
    const tabs = await this.ev_(() => [...document.querySelectorAll('#page [data-ltab]')].map(b => ({ t: b.dataset.ltab, label: b.textContent })));
    this.R.controls['listTabs' + f] = tabs.map(t => t.label);
    const doTab = async (t, label) => {
      const C = 'list view: ' + label.replace(/\s*\(\d+\)$/, '') + F;
      await this.act(C, ['click List', 'click the tab ' + label], async () => {
        if (t) await this.click(`#page [data-ltab="${t}"]`);
        const r = await this.ev_(() => { const tb = document.querySelector('#page table.rt'); const b = document.querySelector('#page [data-ltab][aria-pressed=true]');
          return { id: tb && tb.dataset.t, rows: tb ? tb.querySelectorAll('tbody tr').length : 0, cols: tb ? [...tb.querySelectorAll('th[data-sort]')].map(th => th.dataset.sort) : [], pressed: b && b.dataset.ltab, n: b ? +(b.textContent.match(/\((\d+)\)\s*$/) || [])[1] : null } });
        if (t && r.pressed !== t) this.fail(C, ['click the tab'], 'the tab is not shown as pressed');
        if (!r.id) { this.fail(C, ['click the tab'], 'no table'); return }
        if (r.n != null && r.n !== r.rows) this.fail(C, ['click the tab'], `the tab counts ${r.n}, the table has ${r.rows} rows`);
        if (!r.rows) return;
        // sort by each column, twice
        for (const c of r.cols) {
          const a = await this.ev_(c => { const th = document.querySelector(`#page table.rt th[data-sort="${c}"]`); return { s: th.getAttribute('aria-sort'), first: (document.querySelector('#page table.rt tbody tr') || {}).textContent } }, c);
          await this.click(`#page table.rt th[data-sort="${c}"]`);
          const b = await this.ev_(c => { const th = document.querySelector(`#page table.rt th[data-sort="${c}"]`); return { s: th && th.getAttribute('aria-sort'), first: (document.querySelector('#page table.rt tbody tr') || {}).textContent } }, c);
          if (!b.s || b.s === a.s) this.fail(C + ': sort', [`click the column head "${c}"`], `aria-sort stays ${a.s}`);
          if (b.s === 'descending' || a.s === 'none') { /* order may legitimately stay when all keys are equal */ }
        }
        // a row: the panel shows it
        const s0 = await this.sig();
        await this.click('#page table.rt tbody tr td:last-child', { position: { x: 3, y: 3 } });
        const s1 = await this.sig();
        const p = await this.ev_(() => { const P = document.getElementById('panel'); return { on: !!document.querySelector('#page table.rt tr.on'), h: (P.querySelector('h2') || {}).textContent || '', len: P.innerText.length, open: P.dataset.open } });
        if (s0.panelH === s1.panelH) this.fail(C + ': row', ['click a row'], 'the panel does not change');
        else if (!p.h || p.len < 40) this.fail(C + ': row', ['click a row'], `the panel is empty (heading "${p.h}")`);
        if (!p.on && r.id !== 'list:tf') this.fail(C + ': row', ['click a row'], 'the row is not marked');
        await this.bad(C + ': row', ['click a row']);
        // the unit link of a row
        const ul = await this.ev_(() => { const a = document.querySelector('#page table.rt tbody td a[href^="#"]'); return a ? { sel: __A.tag(a, 'ul'), id: decodeURIComponent(a.getAttribute('href').slice(1)) } : null });
        if (ul) {
          await this.click(ul.sel); await this.settle(80);
          const g = await this.ev_(id => { const r = resolve(id); const el = r && document.getElementById(r); return { r, text: !document.body.classList.contains('listing'), inv: el && __A.inView(el), sel: (document.querySelector('.sec.sel') || {}).id } }, ul.id);
          if (!g.text || !g.inv) this.fail(C + ': unit link', ['click the unit of a row'], `unit ${ul.id} not shown in the text (text view ${g.text}, in view ${g.inv})`);
          await this.click('#vList'); await this.page.waitForSelector('#page .lbar');
          if (t) await this.click(`#page [data-ltab="${t}"]`);
        }
      });
    };
    if (tabs.length) for (const t of tabs) await doTab(t.t, t.label); else await doTab(null, 'Sources used');
    // the chapter menu
    await this.act('list view: chapter menu' + F, ['click List', 'choose a chapter in the chapter menu', 'choose All chapters'], async () => {
      if (tabs.length) await this.click(`#page [data-ltab="${tabs[0].t}"]`);
      const ch = this.best('reuse') || this.D.chOrder[0];
      await this.page.selectOption('#lch', ''); await this.settle(60);
      const n0 = await this.ev_(() => document.querySelectorAll('#page table.rt tbody tr').length);
      await this.page.selectOption('#lch', ch); await this.settle(60);
      const r = await this.ev_(() => ({ ch: LCH, url: location.search, n: document.querySelectorAll('#page table.rt tbody tr').length, rail: !!document.querySelector('.rail a.on') }));
      if (r.ch !== ch || !/[?&]ch=/.test(r.url)) this.fail('list view: chapter menu' + F, ['choose chapter ' + ch], `chapter not set (LCH ${r.ch}, url ${r.url})`);
      if (r.n > n0) this.fail('list view: chapter menu' + F, ['choose chapter ' + ch], `${r.n} rows, more than the ${n0} of all chapters`);
      await this.page.selectOption('#lch', ''); await this.settle(60);
      const z = await this.ev_(() => document.querySelectorAll('#page table.rt tbody tr').length);
      if (z !== n0) this.fail('list view: chapter menu' + F, ['choose chapter ' + ch, 'choose All chapters'], `${z} rows, ${n0} before`);
    });
    // the rail picks a chapter in the list view
    await this.act('list view: contents link' + F, ['click List', 'click a chapter in the contents'], async () => {
      const ch = this.D.chOrder[Math.min(1, this.D.chOrder.length - 1)];
      if (!(await this.visible(`.rail a[data-ch="${ch}"]`))) return;
      await this.click(`.rail a[data-ch="${ch}"]`); await this.settle(60);
      const r = await this.ev_(() => ({ list: document.body.classList.contains('listing'), ch: LCH }));
      if (!r.list || r.ch !== ch) this.fail('list view: contents link' + F, ['click chapter ' + ch + ' in the contents'], `list view ${r.list}, chapter ${r.ch}`);
      await this.page.selectOption('#lch', ''); await this.settle(40);
    });
    // heritage graph
    if (f === 'orig') await this.act('heritage graph', ['click List', 'click a text in the heritage graph', 'click it again'], async () => {
      if (tabs.length) await this.click(`#page [data-ltab="${tabs[0].t}"]`);
      const h = await this.ev_(() => ({ her: !!document.querySelector('#page details.her'), nodes: document.querySelectorAll('#page .hn[data-hsel]').length, first: (document.querySelector('#page .hn[data-hsel]') || { dataset: {} }).dataset.hsel }));
      this.R.controls.heritage = h;
      if (!h.her) { if (this.D.conf) this.note('heritage graph', 'no heritage graph although the edition has reuse rows'); return }
      if (!h.nodes) { this.note('heritage graph', 'no text in the graph can be clicked'); return }
      const n0 = await this.ev_(() => document.querySelectorAll('#page table.rt tbody tr').length);
      await this.click(`#page .hn[data-hsel="${h.first}"] text`);
      const r = await this.ev_(k => ({ on: !!document.querySelector(`#page .hn.on[data-hsel="${k}"]`), n: document.querySelectorAll('#page table.rt tbody tr').length, wrong: [...document.querySelectorAll('#page table.rt tbody tr')].length, H: HSEL }), h.first);
      if (!r.on || r.H !== h.first) this.fail('heritage graph', ['click the text ' + h.first], `the text is not picked (HSEL "${r.H}")`);
      if (r.n >= n0 && h.nodes > 1) this.fail('heritage graph', ['click the text ' + h.first], `the table keeps ${r.n} of ${n0} rows`);
      await this.click(`#page .hn[data-hsel="${h.first}"] text`);
      const z = await this.ev_(() => ({ n: document.querySelectorAll('#page table.rt tbody tr').length, H: HSEL }));
      if (z.H || z.n !== n0) this.fail('heritage graph', ['click the text ' + h.first, 'click it again'], `all rows not back (${z.n} of ${n0})`);
      // the lines of the graph drawn over the rows of the texts take the clicks meant for them
      const cov = await this.ev_(() => { let n = 0, m = 0; __A.all('#page .hn[data-hsel]').forEach(g => { const r = g.querySelector('rect.hr').getBoundingClientRect(); for (const fx of [0.2, 0.5, 0.8]) { m++; const el = document.elementFromPoint(r.left + r.width * fx, r.top + r.height / 2); if (el && el.closest('path.he')) n++ } }); return [n, m] });
      if (cov[0]) this.fail('heritage graph', ['click the row of a text in the graph, away from its label'], `${cov[0]} of ${cov[1]} points tried on the rows hit a line of the graph drawn over the row, and the click does nothing`);
      // the graph folds
      await this.click('#page details.her > summary'); const o = await this.ev_(() => document.querySelector('#page details.her').open);
      if (o) this.fail('heritage graph', ['click the heritage summary'], 'the graph does not fold');
      await this.click('#page details.her > summary');
    });
    // links to other editions in the tables: their units exist
    if (f === 'orig') await this.act('cross-edition links', ['click List', 'read the links to other editions in every tab'], async () => {
      const hrefs = new Set();
      for (const t of tabs.length ? tabs : [{ t: null }]) { if (t.t) await this.click(`#page [data-ltab="${t.t}"]`); (await this.ev_(() => [...document.querySelectorAll('#page a.xed')].map(a => a.getAttribute('href')))).forEach(h => hrefs.add(h)) }
      const bad = [];
      for (const h of hrefs) { const m = h.match(/\?ed=([^#]+)#(.+)$/); if (!m) { bad.push(h); continue } if (!unitExists(decodeURIComponent(m[1]), decodeURIComponent(m[2]))) bad.push(h) }
      this.R.controls.xedLinks = hrefs.size;
      if (bad.length) this.fail('cross-edition links', ['click List', 'click a link to another edition'], `${bad.length} of ${hrefs.size} links lead to no unit: ${bad.slice(0, 4).join(', ')}`);
    });
    await this.act('view toggle', ['click List', 'click Text'], async () => { await this.click('#vText'); await this.waitSecs() });
  }

  // skeleton maps: the stripes in the rail, the plot, its menu, a dot
  async skeleton() {
    const n = await this.ev_(() => document.querySelectorAll('.rail .sk[data-skto]').length);
    this.R.controls.skeletonStripes = n;
    if (!n) { if (this.D.sk) this.note('skeleton stripes', `${this.D.sk} skeleton maps but no stripe in the rail`); return }
    await this.act('skeleton stripe', ['click a skeleton stripe in the contents', 'change the source menu', 'click a dot'], async () => {
      await this.click('.rail .sk[data-skto]'); await this.settle(100);
      const r = await this.ev_(() => ({ view: VIEW, plot: !!document.querySelector('#page svg.skplot'), msg: (document.querySelector('#page .lsub') || {}).textContent || '', opts: document.querySelectorAll('#skto option').length, dots: document.querySelectorAll('#page [data-skgo] circle').length }));
      if (r.view !== 'skeleton') { this.fail('skeleton stripe', ['click a stripe'], 'the skeleton view does not open'); return }
      if (!r.plot) this.note('skeleton stripe', 'no plot: ' + r.msg.slice(0, 100));
      if (r.opts > 1) { const v = await this.ev_(() => document.querySelectorAll('#skto option')[1].value); await this.page.selectOption('#skto', v); await this.settle(60);
        const t = await this.ev_(() => SKTO); if (t !== v) this.fail('skeleton menu', ['click a stripe', 'choose another source'], 'source not changed') }
      const d = await this.ev_(() => { const a = document.querySelector('#page a[data-skgo] circle'); return a ? { sel: __A.tag(a, 'skd'), id: a.closest('a').dataset.skgo } : null });
      if (d) { await this.click(d.sel, { force: true }); await this.settle(80); const g = await this.ev_(id => ({ v: VIEW, inv: __A.inView(document.getElementById(id)) }), d.id); if (g.v !== 'text' || !g.inv) this.fail('skeleton dot', ['click a dot of the plot'], `unit ${d.id} not shown (view ${g.v})`) }
      else { await this.click('#vText'); }
      await this.waitSecs();
    });
  }

  // the edition menu: choose another edition
  async menu() {
    if (!(await this.ev_(() => !!document.getElementById('edSel')))) {
      this.note('edition menu', 'no edition menu in the top bar (index.html has no #edSel, so edMenu() returns at once); the brand link to ../ is the way to another edition');
      await this.act('brand link', ['click "Natural Law Editions" in the top bar'], async () => {
        await Promise.all([this.page.waitForNavigation({ timeout: 15000 }), this.click('#brand')]);
        await this.page.waitForSelector(`a[href*="ed=${encodeURIComponent(this.ed)}"]`, { timeout: 10000 }).catch(() => {});
        const r = await this.page.evaluate(ed => ({ url: location.pathname, link: [...document.querySelectorAll('a[href]')].some(a => a.getAttribute('href').includes('ed=' + encodeURIComponent(ed))) }), this.ed);
        if (!r.link) this.fail('brand link', ['click the brand link'], `the page ${r.url} has no link back to this edition`);
      });
      return;
    }
    await this.act('edition menu', ['choose another edition in the edition menu'], async () => {
      const r = await this.ev_(() => ({ n: document.querySelectorAll('#edSel option').length, v: document.getElementById('edSel').value }));
      if (r.n !== CAT.editions.length) this.fail('edition menu', ['open the edition menu'], `${r.n} editions in the menu, ${CAT.editions.length} in the catalogue`);
      if (r.v !== this.ed) this.fail('edition menu', ['open the edition menu'], `the menu shows ${r.v}`);
      const other = ALL.find(x => x !== this.ed);
      await Promise.all([this.page.waitForURL(u => u.search.includes('ed=' + other), { timeout: 15000 }), this.page.selectOption('#edSel', other)]);
      await this.waitSecs();
    });
  }

  // ---------- phone, 390x844 ----------
  async phone() {
    const C = 'phone';
    const ok = await this.act(C + ': load', ['open the text view at 390x844'], async () => { await this.load(); await this.waitSecs(); return true });
    if (!ok) return;
    this.D = await this.ev_(pageData);
    const wide = await this.ev_(() => { const W = innerWidth; if (document.documentElement.scrollWidth <= W + 1) return null;
      const w = __A.all('body *').filter(e => __A.vis(e) && e.getBoundingClientRect().right > W + 1).slice(0, 3).map(e => e.tagName.toLowerCase() + (e.id ? '#' + e.id : '') + (e.className && typeof e.className === 'string' ? '.' + e.className.split(' ')[0] : ''));
      return document.documentElement.scrollWidth + 'px: ' + w.join(', ') });
    if (wide) this.fail(C + ': layout', ['open the text view at 390x844'], 'the page is wider than the screen, ' + wide);
    await this.act(C + ': Contents', ['tap Contents', 'tap a chapter'], async () => {
      if (!(await this.visible('#railBtn'))) { this.fail(C + ': Contents', ['look for Contents'], 'no Contents button'); return }
      await this.click('#railBtn'); const v = await this.ev_(() => __A.vis(document.getElementById('rail')));
      if (!v) { this.fail(C + ': Contents', ['tap Contents'], 'the contents sheet does not open'); return }
      const k = this.D.chOrder[Math.floor(this.D.chOrder.length / 2)];
      await this.click(`.rail a[data-ch="${k}"]`); await this.settle(80);
      const r = await this.ev_(id => ({ rail: __A.vis(document.getElementById('rail')), el: !!document.getElementById(id), cov: __A.covered(document.getElementById(id)) }), this.D.chFirst[k]);
      if (r.rail) this.fail(C + ': Contents', ['tap Contents', 'tap a chapter'], 'the contents sheet stays open over the text');
      if (!r.el) this.fail(C + ': Contents', ['tap Contents', 'tap a chapter'], 'the chapter is not shown');
      else if (r.cov) this.fail(C + ': Contents', ['tap Contents', 'tap chapter ' + k], 'the unit is shown under ' + r.cov);
    });
    await this.act(C + ': Filters', ['tap Filters'], async () => {
      if (!(await this.visible('#filtBtn'))) { this.fail(C + ': Filters', ['look for Filters'], 'no Filters button'); return }
      await this.click('#filtBtn');
      const v = await this.ev_(() => ['srcBtn', 'layBtn', 'optBtn'].map(i => __A.vis(document.getElementById(i))));
      if (!v[1] || !v[2]) this.fail(C + ': Filters', ['tap Filters'], 'the Authors, Layers and Options buttons do not appear: ' + v.join(','));
      for (const [b, p] of [['srcBtn', 'srcPop'], ['layBtn', 'layPop'], ['optBtn', 'optPop']]) {
        if (!(await this.visible('#' + b))) continue;
        await this.click('#' + b);
        const r = await this.ev_(p => { const e = document.getElementById(p); if (!__A.vis(e)) return null; const r = e.getBoundingClientRect(); return { l: Math.round(r.left), r: Math.round(r.right), t: Math.round(r.top), b: Math.round(r.bottom), W: innerWidth, H: innerHeight } }, p);
        if (!r) { this.fail(C + ': ' + b, ['tap Filters', 'tap ' + b], 'the menu does not open'); continue }
        if (r.l < 0 || r.r > r.W) this.fail(C + ': ' + b, ['tap Filters', 'tap ' + b], `the menu runs off the screen (${r.l}–${r.r} of ${r.W})`);
        const box = await this.ev_(p => { const c = document.querySelector('#' + p + ' input[type=checkbox]'); return c ? __A.tag(c, 'pb' + p) : null }, p);
        if (box) { const s0 = await this.sig(); await this.click(box); await this.click(`#${p} input[type=checkbox]`); const s1 = await this.sig(); const d = diff(s0, s1); if (d.length) this.fail(C + ': ' + b, ['tap a box twice'], 'the text does not come back: ' + d.join(', ')) }
        await this.closePops();
      }
    });
    await this.act(C + ': Panel', ['tap Panel', 'tap Close'], async () => {
      if (!(await this.visible('#panelBtn'))) { this.fail(C + ': Panel', ['look for Panel'], 'no Panel button'); return }
      await this.click('#panelBtn'); const v = await this.ev_(() => __A.vis(document.getElementById('panel')));
      if (!v) { this.fail(C + ': Panel', ['tap Panel'], 'the panel does not open'); return }
      if (!(await this.visible('#panel [data-close]'))) { this.fail(C + ': Panel', ['tap Panel'], 'no Close button'); await this.click('#panelBtn'); return }
      await this.click('#panel [data-close]'); const z = await this.ev_(() => __A.vis(document.getElementById('panel')));
      if (z) this.fail(C + ': Panel', ['tap Panel', 'tap Close'], 'the panel stays open');
    });
    await this.act(C + ': reuse underline', ['tap a reuse underline', 'tap Close'], async () => {
      await this.gotoChapter(this.best('reuse'));
      const r = await this.ev_(() => { const u = __A.all('#page .tx .u:not(.off)').find(__A.vis); return u ? __A.tag(u, 'u') : null });
      if (!r) return;
      await this.click(r);
      const p = await this.ev_(() => ({ vis: __A.vis(document.getElementById('panel')), cards: document.querySelectorAll('#panel .m').length }));
      if (!p.vis) this.fail(C + ': reuse underline', ['tap an underline'], 'the panel does not open');
      else if (!p.cards) this.fail(C + ': reuse underline', ['tap an underline'], 'the panel shows no card');
      if (p.vis && await this.visible('#panel [data-close]')) await this.click('#panel [data-close]');
    });
    await this.act(C + ': source dots', ['tap the dots beside a unit number'], async () => {
      const r = await this.ev_(() => { const b = __A.all('#page .sh .dots').find(x => __A.vis(x) && x.children.length); return b ? __A.tag(b, 'dots') : null });
      if (!r) return;
      await this.click(r); const v = await this.ev_(() => __A.vis(document.getElementById('panel')));
      if (!v) this.fail(C + ': source dots', ['tap the dots'], 'the panel does not open');
      else if (await this.visible('#panel [data-close]')) await this.click('#panel [data-close]');
    });
    await this.act(C + ': search', ['type a word', 'press Enter', 'tap the first result'], async () => {
      const w = await this.ev_(() => { const t = [...document.querySelectorAll('#page .sec .tx')].map(e => e.textContent).join(' ').toLowerCase(); const c = {}; (t.match(/\p{L}{6,}/gu) || []).forEach(w => c[w] = (c[w] || 0) + 1); const e = Object.entries(c).sort((a, b) => b[1] - a[1])[0]; return e ? e[0] : '' });
      if (!w) return;
      await this.page.fill('#q', w); await this.page.press('#q', 'Enter'); await this.settle(80);
      const v = await this.ev_(() => __A.vis(document.getElementById('panel')) && document.querySelectorAll('#panel .res a').length);
      if (!v) { this.fail(C + ': search', [`type "${w}"`, 'press Enter'], 'no results shown'); return }
      await this.click('#panel .res a'); await this.settle(80);
      // the word found (the selection the viewer makes), else the unit: is it under the panel, the bar or a sheet?
      const r = await this.ev_(() => { const a = document.querySelector('#panel .res a.on'); const el = a && document.getElementById(a.dataset.hit);
        const sl = getSelection(), rg = sl.rangeCount && sl.getRangeAt(0), rr = rg && rg.getBoundingClientRect(); let cov = __A.covered(el), what = 'unit';
        if (el && rr && rr.width && el.contains(rg.startContainer)) { what = 'word'; const t = document.elementFromPoint(Math.min(innerWidth - 2, rr.left + Math.min(4, rr.width / 2)), rr.top + rr.height / 2); cov = !t ? 'offscreen' : el.contains(t) ? '' : ((t.closest('#panel,#rail,.bar,.srcpop') || t).id || t.className || t.tagName.toLowerCase()) }
        return { id: a && a.dataset.hit, cov, what } });
      if (r.cov) this.fail(C + ': search', [`type "${w}"`, 'press Enter', 'tap the first result'], `the ${r.what === 'word' ? 'word found in' : ''} unit ${r.id} is shown under ${r.cov}: the reader must close the panel to see it`.replace('the  unit', 'unit'));
      if (await this.visible('#panel [data-close]')) await this.click('#panel [data-close]');
    });
    if (this.D.hasTr) await this.act(C + ': English', ['tap English', 'tap the original language'], async () => {
      await this.gotoChapter(this.best('translation', true));
      await this.click('#fEn'); const n = await this.ev_(() => document.querySelectorAll('#page .tx[lang=en]').length);
      if (!n) this.fail(C + ': English', ['tap English'], 'no English text');
      await this.click('#fOrig');
    });
    await this.act(C + ': list view', ['tap List', 'tap a row', 'tap Close', 'tap Text'], async () => {
      await this.click('#vList'); await this.page.waitForSelector('#page .lbar', { timeout: 20000 });
      const wide = await this.ev_(() => document.documentElement.scrollWidth > innerWidth + 1 ? document.documentElement.scrollWidth : 0);
      if (wide) this.fail(C + ': list view', ['tap List'], `the page is ${wide}px wide (the table should scroll in its box)`);
      if (await this.visible('#page table.rt tbody tr')) {
        await this.click('#page table.rt tbody tr td:last-child', { position: { x: 3, y: 3 } });
        const v = await this.ev_(() => __A.vis(document.getElementById('panel')));
        if (!v) this.fail(C + ': list view', ['tap List', 'tap a row'], 'the panel does not open');
        else if (await this.visible('#panel [data-close]')) await this.click('#panel [data-close]');
      }
      await this.click('#vText'); await this.waitSecs();
    });
  }

  // ---------- tablet, 1000x800: the Contents and Panel buttons ----------
  async tablet() {
    const C = 'tablet';
    const ok = await this.act(C + ': load', ['open the text view at 1000x800'], async () => { await this.load(); await this.waitSecs(); return true });
    if (!ok) return;
    await this.act(C + ': Contents', ['tap Contents', 'tap Contents again'], async () => {
      if (!(await this.visible('#railBtn'))) return;
      const v0 = await this.ev_(() => ({ vis: __A.vis(document.getElementById('rail')), w: document.getElementById('rail').getBoundingClientRect().width, open: document.getElementById('rail').dataset.open }));
      await this.click('#railBtn');
      const v1 = await this.ev_(() => ({ vis: __A.vis(document.getElementById('rail')), w: document.getElementById('rail').getBoundingClientRect().width, open: document.getElementById('rail').dataset.open }));
      await this.click('#railBtn');
      const v2 = await this.ev_(() => ({ vis: __A.vis(document.getElementById('rail')), open: document.getElementById('rail').dataset.open }));
      if (v0.vis === v1.vis && v1.vis === v2.vis) this.fail(C + ': Contents', ['tap Contents', 'tap Contents again'], `the button is shown but changes nothing: the contents column stays ${v0.vis ? 'visible' : 'hidden'} (data-open ${v0.open}→${v1.open}→${v2.open})`);
    });
    await this.act(C + ': Panel', ['tap Panel', 'tap Close'], async () => {
      if (!(await this.visible('#panelBtn'))) { this.fail(C + ': Panel', ['look for Panel'], 'no Panel button'); return }
      const v0 = await this.ev_(() => __A.vis(document.getElementById('panel')));
      await this.click('#panelBtn'); const v1 = await this.ev_(() => __A.vis(document.getElementById('panel')));
      if (v0 === v1) this.fail(C + ': Panel', ['tap Panel'], 'the panel does not open or close');
      if (v1 && await this.visible('#panel [data-close]')) { await this.click('#panel [data-close]'); if (await this.ev_(() => __A.vis(document.getElementById('panel')))) this.fail(C + ': Panel', ['tap Panel', 'tap Close'], 'the panel stays open') }
    });
  }
}

// units of other editions, for the links between editions
const UNITS = {};
function unitExists(ed, id) {
  if (/^title-/.test(id)) return true;
  if (!UNITS[ed]) {
    const e = CAT.editions.find(x => x.id === ed); if (!e) return false;
    try { const m = JSON.parse(fs.readFileSync(path.join(ROOT, e.path, 'edition.json'), 'utf8')), t = JSON.parse(fs.readFileSync(path.join(ROOT, e.path, m.text), 'utf8'));
      const S = new Set(t.units.map(u => u.id)); t.units.forEach(u => { S.add(u.div); if (u.chap != null) S.add(u.div + '.' + u.chap) }); Object.keys(m.aliases || {}).forEach(a => S.add(a)); UNITS[ed] = S } catch (x) { return false }
  }
  return UNITS[ed].has(id);
}

(async () => {
  const browser = await chromium.launch();
  const out = [];
  const jobs = [];
  EDS.forEach(id => { jobs.push([id, { name: 'desktop', w: 1400, h: 1000 }]); if (PHONE.includes(id)) jobs.push([id, { name: 'phone', w: 390, h: 844, mobile: true }]); if (TABLET.includes(id)) jobs.push([id, { name: 'tablet', w: 1000, h: 800 }]) });
  for (const [id, vp] of jobs) {
    const a = new Audit(browser, id, vp);
    let timer;
    const r = await Promise.race([a.run(), new Promise(res => { timer = setTimeout(() => { a.fail('audit', ['run'], `the audit of this edition did not finish in ${opt.timeout} s`); a.close(); res(a.R) }, opt.timeout * 1000) })])
      .catch(e => { a.fail('audit', ['run'], 'audit crashed: ' + first(e.message)); return a.R });
    clearTimeout(timer);
    out.push(r);
    console.log(`${id} ${vp.name}: ${r.failures.length} failures, ${r.notes.length} notes, ${Math.round(r.ms / 1000)} s`);
    r.failures.forEach(f => console.log(`  ✗ ${f.control}: ${f.error}${f.at ? ' @ ' + f.at : ''}`));
    if (opt.out) fs.writeFileSync(opt.out, JSON.stringify({ app: APPMD5, when: new Date().toISOString(), results: out }, null, 1));
  }
  await browser.close();
  const nf = out.reduce((a, r) => a + r.failures.length, 0);
  console.log(`\n${out.length} runs, ${nf} failures (app.js ${APPMD5})`);
})();
