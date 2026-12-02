# early_reverse.py [--write]: rows that tie the Dialogue (Amusemens 1765 = Mélanges 1760, pp. 20-48) to Vattel's Droit des
# gens, taken from the existing table reuse/vattel-1773__vattel-amusemens-1765.json (Vattel 1773 rows whose source page is a
# page of the Dialogue, PDF pages 30-58) and turned round: editions/vattel-essai-1747/passes/vattel-1773.json, the Dialogue's unit as the unit,
# Vattel's passage as the source. The rows keep their label, confidence, status and reason; step X. The Dialogue's passage
# is placed on the new transcription (texts/vattel-amusemens-1765/AMU65.json) by merge_find; a row that cannot be placed is
# reported and left out. Vattel's passage keeps the page of its unit (vol and scan) for tools/link_editions.py.
import sys, os, re, json
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from paths import ROOT
from merge_find import find
ED = 'vattel-essai-1747'
T = {u['id']: u for u in json.load(open(os.path.join(ROOT, 'editions', ED, 'text.json')))['units']}
V = {u['id']: u for u in json.load(open(os.path.join(ROOT, 'editions', 'vattel-1773', 'text.json')))['units']}
VM = json.load(open(os.path.join(ROOT, 'editions', 'vattel-1773', 'edition.json')))
DIV = {d['key']: d for d in VM['divisions']}
def vlabel(uid):
    p = uid.split('.'); d = DIV.get(p[0], {})
    return (d.get('unitLabel') or uid).replace('{n}', p[-1]).replace('{chap}', p[1] if len(p) > 2 else '')
import unicodedata
def letters(t):
    # the letters of t, folded (accents, long s and f, case), with the offset of each in t
    out, ix = [], []
    for i, ch in enumerate(t):
        if ch == '&': out += ['e', 't']; ix += [i, i]; continue   # the old text layer spells out "et"
        c = unicodedata.normalize('NFD', ch.lower())[0]
        if c in 'ſf': c = 's'
        if c.isalpha(): out.append(c); ix.append(i)
    return ''.join(out), ix
def find_letters(h, q, k=30):
    # the old OCR's spacing and punctuation differ: match the first and last k letters of q in h, in order
    H, ix = letters(h); Q, _ = letters(q)
    if len(Q) < 2 * k: k = len(Q) // 2
    a = H.find(Q[:k])
    if a < 0: return None
    b = H.find(Q[-k:], a)
    if b < 0 or b + k - a > 1.3 * len(Q): return None
    return ix[a], ix[b + k - 1] + 1
src = json.load(open(os.path.join(ROOT, 'reuse', 'vattel-1773__vattel-amusemens-1765.json')))
rows, fails = [], []
for r in src['rows']:
    m = re.match(r'AMU65\.p(\d+)$', r['page'])
    # the old table's page ids are PDF pages of the same Google Books copy: printed page = PDF page - 10
    if not m or not 30 <= int(m.group(1)) <= 58 or r.get('status') == 'rejected': continue
    pg_ = int(m.group(1)) - 10; hit = None
    # the page, then its neighbours (the old text layer's page can be off by one)
    for uid in ['Dial.%d' % x for x in (pg_, pg_ + 1, pg_ - 1) if 'Dial.%d' % x in T]:
        u = T[uid]
        for part, h in [('t', u['text'])] + [('n%d' % i, n['text']) for i, n in enumerate(u.get('notes', []))]:
            f = find(h, r['source']) or find_letters(h, r['source'])
            if f:
                a_, b_ = f[0], f[1]
                while a_ < b_ and h[a_].isspace(): a_ += 1
                while b_ > a_ and h[b_ - 1].isspace(): b_ -= 1
                hit = (part, a_, b_, h[a_:b_]); break
        if hit: break
    if not hit: fails.append(('Dial.%d' % pg_, r['source'][:60])); continue
    vu = V[r['unit']]; pg = vu['pages'][0]
    rows.append({'id': 9000 + len(rows), 'unit': uid, 'at': [[hit[0], hit[1], hit[2]]], 'family': 'V',
                 'work': 'Vattel, Le droit des gens (1773 text; the passage stands in 1758)', 'locus': vlabel(r['unit']),
                 'page': '%s.s%d' % (pg.get('vol', 'T1'), pg['scan']), 'inNote': hit[0] != 't', 'label': r['label'],
                 'confidence': r['confidence'], 'status': r['status'], 'step': 'X', 'passage': hit[3], 'source': r['passage'],
                 'reason': (r.get('reason') or '') + ' (From the Vattel 1773 table, turned round: Le droit des gens appeared at the end of 1757, before the Dialogue.)',
                 'links': []})
print(len(rows), 'rows;', 'not placed:', fails)
if '--write' in sys.argv:
    P = {'format': 'nle-pass/1', 'edition': ED, 'text': 'vattel-1773', 'date': '2026-12-02',
         'textLayer': "The vattel-1773 edition's transcription (editions/vattel-1773/text.json).",
         'table': {'pass': 'editions/%s/passes/vattel-1773.json' % ED,
                   'steps': {'X': 'Rows of the table reuse/vattel-1773__vattel-amusemens-1765.json whose source page is a page of the Dialogue, turned round'},
                   'description': "Vattel's Dialogue (Mélanges 1760, reissued as Amusemens 1765) and his own Droit des gens: rows found for the Vattel 1773 edition "
                                  "(retrieval over the Amusemens pages, judged by a language model) and turned round, since Le droit des gens (1758) precedes the Dialogue. "
                                  "status match: confidence >= 0.5; possible: 0.3-0.5.",
                   'sourceLabel': 'Vattel, Le droit des gens'},
         'rows': rows}
    json.dump(P, open(os.path.join(ROOT, 'editions', ED, 'passes', 'vattel-1773.json'), 'w'), ensure_ascii=False, indent=1)
    print('written')
