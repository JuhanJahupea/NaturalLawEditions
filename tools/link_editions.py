# Give each row of a reuse table whose `to` text is an edition the unit of that edition that holds the source passage.
# Usage: python tools/link_editions.py   (after the converters; rewrites the tables in reuse/ in place)
#        python tools/link_editions.py --to <text> [--to <text> ...]   (only the tables whose `to` is one of these texts, and their
#        catalogue entries; every step below is limited to them. Example: --to pufendorf-barbeyrac-1734)
# Method: the row's page id gives the scan; the candidate units are those printed on that scan or the next; the passage
# picks among them by shared 5-letter sequences (accents folded, long s and f read as one letter, as in the OCR). A page id
# with no scan number, or no unit on that scan, is matched against every unit of the edition.
import argparse, collections, json, os, re, sys, unicodedata
from nle import ROOT, load

MIN_SCORE = 0.5


def key(s):
    out = []
    for ch in s.lower():
        if ch in 'æ': out.append('ae'); continue
        if ch in 'œ': out.append('oe'); continue
        c = unicodedata.normalize('NFD', ch)[0]
        if c in 'ſf': c = 's'
        if 'a' <= c <= 'z': out.append(c)
    return ''.join(out)


def grams(k, n=5): return {k[i:i + n] for i in range(len(k) - n + 1)}


def unit_text(u): return ' '.join([u['text'], u.get('margin', '')] + [n['text'] for n in u.get('notes', [])])


def save(path, tb):
    """Write a table, rows last; a table whose content is unchanged is left as it is (key order included)."""
    if load(path) == tb: return
    tb = {k: v for k, v in tb.items() if k != 'rows'} | {'rows': tb['rows']}
    with open(path, 'w', encoding='utf-8') as f:
        json.dump(tb, f, ensure_ascii=False, separators=(',', ':')); f.write('\n')


ap = argparse.ArgumentParser(); ap.add_argument('--to', action='append', default=[]); ONLY = set(ap.parse_args().to)
cat = load(os.path.join(ROOT, 'catalogue.json'))
editions = {e['id']: e for e in cat['editions']}
if ONLY - {e['to'] for e in cat['reuse']}: sys.exit('no table points to %s' % ', '.join(sorted(ONLY - {e['to'] for e in cat['reuse']})))
def chosen(entry): return not ONLY or entry['to'] in ONLY
sys.path.insert(0, os.path.join(ROOT, 'tools', 'transcription'))
import off_map, jbp_map, djn_map
# Texts that translate an edition § by §, with the rule that gives a row's unit (step 3 below): (edition, map of a unit to the
# translation's loci, rule(path, row, inv) -> (unit or None, extra fields of `repeats`)); inv maps a locus to its unit.
def by_locus(parts): return lambda path, r, inv: ((inv.get(r['locus']) if r.get('sourcePart', 'text') in parts else None), {})
TRANSLATED = {'pufendorf-devoirs-barbeyrac-1756': ('pufendorf-de-officio-1673', off_map.dev56, by_locus(('text', 'pufendorf_text', 'pufendorf_preface'))),
              'grotius-barbeyrac-1724': ('grotius-de-jure-belli-1646', jbp_map.gro24, by_locus(('text', None))),
              'pufendorf-barbeyrac-1734': ('pufendorf-de-jure-naturae-1688', djn_map.puf34, djn_map.row)}
report = []
for entry in cat['reuse']:
    if entry['to'] not in editions or not chosen(entry): continue
    T = load(os.path.join(ROOT, editions[entry['to']]['path'], 'text.json'))
    on_scan = collections.defaultdict(list); G = {}
    for u in T['units']:
        scans = {p['scan'] for p in u.get('pages', [])} | {b[2] for b in u.get('pb', [])}
        for s in scans: on_scan[s].append(u['id'])
        G[u['id']] = grams(key(unit_text(u)))
    path = os.path.join(ROOT, entry['path']); tb = load(path)
    scores = []; rows = []
    for r in tb['rows']:
        r = {k: v for k, v in r.items() if k not in ('toUnit', 'toScore')}
        m = re.search(r'\.(?:pdf|p|s)(\d+)$', r['page'])
        link = {}; q = grams(key(r['source'])); cand = []
        if m:
            scan = int(m.group(1))
            cand = [(sum(1 for g in q if g in G[uid]) / max(1, len(q)), d == 0, uid)
                    for d in (0, 1, -1) for uid in on_scan.get(scan + d, [])]
        if not cand:   # a page id with no scan number (e.g. a unit id of an older pass): every unit of the edition
            cand = [(sum(1 for g in q if g in G[uid]) / max(1, len(q)), False, uid) for uid in G]
        if True:
            if cand:
                best = max(cand); scores.append(best[0])
                if best[0] >= MIN_SCORE: link = {'toUnit': best[2], 'toScore': round(best[0], 2)}
        # the new fields go after `source`
        rows.append(dict(sum(([(k, v)] + (list(link.items()) if k == 'source' else []) for k, v in r.items()), [])))
    head = {k: v for k, v in tb.items() if k not in ('rows', 'toUnits')}
    head['toUnits'] = ('toUnit: the unit of %s that holds the source passage, found from the page id and the passage '
                       '(share of its 5-letter sequences found in the unit, toScore >= %.1f).' % (entry['to'], MIN_SCORE))
    head['rows'] = rows; tb = head
    save(path, tb)
    n = sum('toUnit' in r for r in tb['rows'])
    report.append((entry['path'], len(tb['rows']), n, sorted(scores)[:5]))
for p, total, n, low in report: print(p, 'rows', total, 'linked', n, 'lowest scores', [round(x, 2) for x in low])

# A later text that repeats an edition (Burlamaqui's PDP 1751 repeats his 1747 text) carries reuse into that edition.
# For a row whose source is such a text, `repeats` names the unit of the edition the source passage repeats:
#   route "table": the edition's own table for the later text has a row on the same page whose passage overlaps (>= 0.5);
#   route "text":  else, the source passage's wording stands in one unit of the edition (>= 0.7, passage of 25 sequences or more).
TABLE_MIN, TEXT_MIN, MIN_GRAMS = 0.5, 0.7, 25
def page_key(p):
    m = re.search(r'(T\d)?\.(?:pdf|p|s)(\d+)$', p); return (m.group(1) or '', int(m.group(2))) if m else None
# A translation of an edition (TRANSLATED) is not such a text: Bayle's table against Barbeyrac's Pufendorf is derivative because
# Barbeyrac quotes Bayle, but the rows on PUF34 and GRO24 get their `repeats` from the translation step.
derived = {}
for entry in cat['reuse']:
    if entry['to'] in editions or entry['to'] in TRANSLATED: continue
    t = load(os.path.join(ROOT, entry['path']))
    if t.get('direction') == 'derivative' and entry['from'] in editions: derived[entry['to']] = (entry['from'], t['rows'])
for entry in cat['reuse']:
    if not chosen(entry): continue
    entry.pop('repeats', None)
    if entry['to'] not in derived or entry['from'] == derived[entry['to']][0]: continue
    ed, drows = derived[entry['to']]
    T = load(os.path.join(ROOT, editions[ed]['path'], 'text.json'))
    UG = {u['id']: grams(key(unit_text(u))) for u in T['units'] if u['kind'] != 'heading'}
    by_page = collections.defaultdict(list)
    for d in drows: by_page[page_key(d['page'])].append(d)
    path = os.path.join(ROOT, entry['path']); tb = load(path); n = collections.Counter()
    for r in tb['rows']:
        r.pop('repeats', None)
        q = grams(key(r['source'])); best = None
        for d in by_page.get(page_key(r['page']), []):
            g = grams(key(d['source'])); o = len(q & g) / max(1, min(len(q), len(g)))
            if o >= TABLE_MIN and d['unit'] in UG and (best is None or o > best[1]): best = (d['unit'], o, 'table')
        if best is None and len(q) >= MIN_GRAMS:
            s, uid = max((len(q & g) / len(q), uid) for uid, g in UG.items())
            if s >= TEXT_MIN: best = (uid, s, 'text')
        if best:
            r['repeats'] = {'edition': ed, 'unit': best[0], 'route': best[2], 'score': round(best[1], 2)}; n[best[2]] += 1
    tb['repeatsNote'] = ('repeats: the unit of %s that the source passage repeats. Route "table": a row of %s on the same page '
                         'with an overlapping passage (>= %.1f). Route "text": the passage stands in that unit (>= %.1f).') % (ed, ed, TABLE_MIN, TEXT_MIN)
    save(path, tb)
    if n: entry['repeats'] = ed
    print(entry['path'], 'rows', len(tb['rows']), 'repeat', ed, dict(n))
# A text that translates an edition (Barbeyrac's Devoirs, DEV56, translates Pufendorf's De officio 1673 § by §) carries reuse into
# that edition too: a row whose source passage is the translated author's text gets `repeats` with route "translation" and the
# unit of the edition its locus translates (tools/transcription/off_map.py). Rows on Barbeyrac's notes, prefaces and discourses,
# and on the §§ his French adds (I.5 §§ 3-9), get none. DEV56 marks only §§ 1-5 of I.13: its § 5 goes to I.13.5.
# Barbeyrac's Grotius (GRO24) translates Grotius's De iure belli ac pacis (1646) the same way (tools/transcription/jbp_map.py);
# rows on Barbeyrac's notes (a locus with "n.") and on his preface get none.
# Barbeyrac's Pufendorf (PUF34) translates De jure naturae et gentium (the Latin of 1688) the same way (tools/transcription/djn_map.py).
# Rows on his notes and preface, on the chapter titles, on a heading unit of their own edition and on the passages he took from
# De officio get none. Where the page shows the passage in another § than the row's locus, `repeats.locus` names that §; the
# row's own locus is kept.
NOTE = {'djn_map': ' Rows on the chapter titles, on a heading unit of their own edition and on the passages the translator took from De officio have none either. '
                   'repeats.locus: the § of the translation where the passage stands, where the row\'s locus names another.'}
for tid, (ed, tomap, rule) in TRANSLATED.items():
    if ed not in editions or (ONLY and tid not in ONLY): continue
    T = load(os.path.join(ROOT, editions[ed]['path'], 'text.json')); inv = {}
    for u in T['units']:
        for loc in tomap(u['id']): inv.setdefault(loc, u['id'])
    for entry in cat['reuse']:
        if entry['to'] != tid: continue
        path = os.path.join(ROOT, entry['path']); tb = load(path); n = 0
        for r in tb['rows']:
            r.pop('repeats', None)
            uid, extra = rule(entry['path'], r, inv)
            if uid:
                r['repeats'] = {'edition': ed, 'unit': uid, 'route': 'translation', 'score': 1.0} | extra; n += 1
        if n or tomap.__module__ not in NOTE:   # (DEV56, GRO24: the note is written also on a table with no row linked)
            tb['repeatsNote'] = ('repeats: the unit of %s that the source passage translates (route "translation": the locus of the '
                                 "translation's §, tools/transcription/%s). Rows on the translator's notes, prefaces and additions have none.") % (ed, tomap.__module__ + '.py') + NOTE.get(tomap.__module__, '')
        else: tb.pop('repeatsNote', None)
        save(path, tb)
        if n: entry['repeats'] = ed
        print(entry['path'], 'rows', len(tb['rows']), 'translate', ed, n)
# Barbeyrac's Cumberland (CUM44, 1744) has no § marks in its text layer: its rows are placed by hand (tools/transcription/cum44_map.py).
import cum44_map
for path_rel, rows in cum44_map.ROWS.items():
    ed = 'cumberland-de-legibus-1672'
    if ed not in editions: continue
    entry = next(e for e in cat['reuse'] if e['path'] == path_rel); path = os.path.join(ROOT, path_rel); tb = load(path); n = 0
    if not chosen(entry): continue
    for r in tb['rows']:
        r.pop('repeats', None); uid = rows.get(str(r['id']))
        if uid: r['repeats'] = {'edition': ed, 'unit': uid, 'route': 'translation', 'score': 1.0}; n += 1
    tb['repeatsNote'] = ('repeats: the unit of %s that the source passage translates (route "translation": placed by hand, '
                         "tools/transcription/cum44_map.py). Rows on the translator's preliminary discourse and notes have none.") % ed
    save(path, tb)
    if n: entry['repeats'] = ed
    print(path_rel, 'rows', len(tb['rows']), 'translate', ed, n)
# Tables whose source text is dated after the edition: the `dating` header (tools/source_dating.py).
import source_dating
for entry in cat['reuse']:
    if not chosen(entry): continue
    path = os.path.join(ROOT, entry['path']); tb = load(path)
    if not source_dating.apply(tb): continue
    save(path, tb)
    print(entry['path'], 'dating', 'set' if 'dating' in tb else 'removed')
with open(os.path.join(ROOT, 'catalogue.json'), 'w', encoding='utf-8') as f:
    json.dump(cat, f, ensure_ascii=False, indent=2); f.write('\n')
