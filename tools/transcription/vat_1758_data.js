// A stand-in for the working edition's data.json of vattel-1773, which is not in this repository: the sections and reuse rows as
// the viewer builds them from the collection files (?asbuilt=1), with the names of the working edition (spans v73 and d58; the
// fields p1773, p1758, pages1758, link1758 of the variants). tools/check_edition.js compares the viewer with it. The note moves of
// corrections.json are already made in it, so check_edition must run on a copy of the repository whose corrections.json has no
// noteMoves (tools/transcription/vat_1758.py check does this).
// Usage: node tools/transcription/vat_1758_data.js <viewer base URL> <output data.json>
const fs = require('fs');
const { chromium } = require('playwright');
const [base, out] = process.argv.slice(2);
const ADDED = ['to', 'toUnit', 'relation', 'rep', 'attr'];
// divergence items of later passes are not in the working edition (check_edition leaves them out of the comparison)
const pd = __dirname + '/../../editions/vattel-1773/passes/';
const PASS_DIV_IDS = new Set(fs.readdirSync(pd).filter(f => f.endsWith('.json'))
  .flatMap(f => JSON.parse(fs.readFileSync(pd + f, 'utf8')).items || []).map(d => d.unit + '|' + d.sourceId));
const denorm = h => h.replace(/class="var"/g, 'class="v73"').replace(/class="old"/g, 'class="d58"');
(async () => {
  const browser = await chromium.launch();
  const page = await browser.newPage();
  const errors = [];
  page.on('pageerror', e => errors.push(String(e)));
  await page.goto(base + 'viewer/?ed=vattel-1773&asbuilt=1');
  await page.waitForFunction(() => typeof SEC !== 'undefined' && SEC.length > 0 && document.querySelector('#page .sec'), null, { timeout: 120000 });
  const got = await page.evaluate(() => ({
    sec: SEC.map(s => ({ id: s.id, fs: s.fs, book: s.book, chap: s.chap, para: s.para, margin: s.margin, html: s.html, notes: s.notes,
                         pages: s.pages, vars: s.vars, unnum: s.unnum, citedBy: s.citedBy, en: s.en, div: s.div })),
    rows: ROWS.map(r => r),
  }));
  await browser.close();
  if (errors.length) { console.error('page errors:', errors.join(' | ')); process.exit(1); }
  const sections = got.sec.map(s => {
    const o = { id: s.id, book: s.book, chap: s.chap, para: s.para, margin: s.margin, html: denorm(s.html),
                notes: (s.notes || []).map(n => Object.assign({ mark: n.mark, html: denorm(n.html) }, n.added ? { added: true } : {})),
                pages: s.pages, citedBy: s.citedBy };
    if (s.vars && s.vars.length) o.vars = s.vars.map(v => ({ id: v.id, type: v.type, content: v.content, placed: v.placed,
      p1773: v.passage, p1758: v.otherPassage, pages1758: v.otherPages, link1758: v.otherLink }));
    if (s.unnum !== undefined) o.unnum = s.unnum;
    if (s.en !== undefined) { o.en = s.en; o.fs = s.fs; }
    const div = (s.div || []).filter(d => !PASS_DIV_IDS.has(s.id + '|' + d.wid));
    if (div.length) o.div = div;
    return o;
  });
  const rows = got.rows.filter(Boolean).map(r => { const o = {}; for (const k of Object.keys(r)) if (!ADDED.includes(k)) o[k] = r[k]; return o; });
  fs.writeFileSync(out, JSON.stringify({ sections, rows }, null, 1));
  console.log(`${sections.length} sections, ${rows.length} rows -> ${out}`);
})();
