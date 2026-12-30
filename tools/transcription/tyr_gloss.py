# tyr_gloss.py prep|merge <work dir> [<date>]: English glosses of the Latin, French and Greek in tyrrell-patriarcha-1681 (James
# Tyrrell, Patriarcha non monarcha, London 1681).
#  prep   after `python3 tools/transcription/sys_gloss.py batches <work>/gloss --ed tyrrell-patriarcha-1681`, which finds Latin
#         runs (it cuts a quotation at words it cannot tell from English and takes book titles and names for quotations): runs of
#         one unit and part are joined where the text between them is short (60 characters or less) and holds at most one English
#         word; English words at the ends of a run go ("Selden in his Mare Clausum" -> "Mare Clausum"); runs that are names or titles
#         used as names only go (DROP); the two French passages (Commines on Louis XI, C4.37; the Mirror of Justices in Law French,
#         C4.56) are added by their first and last words (SPANS); with --greek, every run of Greek letters (after the readings of the
#         Greek) is added. Rewrites <work>/gloss/in/gNNN.txt and .json in sys_gloss.py's form. Prompt: GLOSS_PROMPT_TYR.md.
#  merge  the translations (<work>/gloss/out/gNNN.json) -> editions/tyrrell-patriarcha-1681/layers/glosses.json. Each run is placed
#         again by its text in its unit (the readings of the page images change the offsets after the batches were made); where the
#         reader gives an extent (the first and last words of the whole quotation a run was cut from), the gloss covers it.
# The Greek is not keyed in the TCP text and is read on the page images first; its glosses are a later batch (prep --greek, into
# <work>/gloss_grc/).
import collections, glob, json, os, re, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from paths import ROOT

CMD, W = sys.argv[1], sys.argv[2]
ED = 'tyrrell-patriarcha-1681'
D = os.path.join(W, 'gloss')
T = json.load(open(os.path.join(ROOT, 'editions', ED, 'text.json'), encoding='utf-8'))
U = {u['id']: u for u in T['units']}
ENG = set('the of and to is was says which that see by as he it his her their this these those or are be been with from an also ibid '
          'called who whom said but we our they them have has had not thus may shall would could should us me my mr lord book vol '
          'page p tom ed lond for onely only here in a intituled refers latine provisors lyons mercians selden'.split())
DROP = {'Magna Charta', 'Magna charta', 'Medina Coeli', 'Anno Regni', 'decem Scriptores', 'Mariana de Rebus, Hisp', 'circa finem',
        'Mare Clausum', 'Mare clausum', 'Primum Mobile', 'Nobiles Minores', 'barones or nobiles', 'PENSECAROLUS SECUNDUS Dei Gratia, Angl, Scotiae',
        'Franciae Et Hiberniae, Rex, Fide Defensor', 'Anno Domini', 'priscis Anglorum'}
# French (and the frontispiece's Latin title of the king, whole), by first and last words: (unit, part, first, last, lang)
SPANS = [('C4.37', 't', 'metre les Roys', 'du France', 'fr'), ('C4.37', 't', 'hors du Page', 'hors du Page', 'fr'),
         ('C4.37', 't', 'les mettredu', 'de la raison', 'fr'),
         ('C4.56', 't', 'En cest Peche', 'les biens sont', 'fr'),
         ('Fr', 't', 'HONI SOIT', 'MAL Y PENSE', 'fr'), ('Fr', 't', 'CAROLUS SECUNDUS', 'Fide Defensor', 'la')]
G = r'[Ͱ-Ͽἀ-῿]'
GRUN = re.compile(r'(?:' + G + r'[Ͱ-Ͽἀ-῿̀-ͯ’᾽\'·;:,.\s]*)+')


def part_text(uid, part): return U[uid]['text'] if part == 't' else U[uid]['notes'][int(part[1:])]['text']


def toks(t): return [(m.group(), m.start(), m.end()) for m in re.finditer(r"[A-Za-zÀ-ÿæœ']+", t)]


if CMD == 'prep':
    R = [] if '--greek' in sys.argv else [r for f in sorted(glob.glob(D + '/in/g*.json')) for r in json.load(open(f, encoding='utf-8'))]
    if any(r['lang'] != 'la' for r in R): sys.exit('the batches are already edited: run sys_gloss.py batches first')
    R.sort(key=lambda r: (list(U).index(r['unit']), r['part'], r['at'][0]))
    out = []
    for r in R:
        t = part_text(r['unit'], r['part'])
        if out and out[-1]['unit'] == r['unit'] and out[-1]['part'] == r['part']:
            gap = t[out[-1]['at'][1]:r['at'][0]]
            if len(gap) <= 60 and sum(1 for w, a, b in toks(gap) if w.lower() in ENG) <= 1 and not re.search(r'[()]', gap):
                out[-1]['at'][1] = r['at'][1]; continue
        out.append({'unit': r['unit'], 'part': r['part'], 'at': list(r['at']), 'lang': 'la'})
    runs = []
    for r in out:
        t = part_text(r['unit'], r['part']); a, b = r['at']
        ws = [x for x in toks(t[a:b])]
        while ws and ws[0][0].lower() in ENG: ws = ws[1:]
        while ws and ws[-1][0].lower() in ENG: ws = ws[:-1]
        if not ws: continue
        a, b = a + ws[0][1], a + ws[-1][2]
        if t[a:b] in DROP or len(ws) < 2: continue
        if r['unit'] == 'Fr': continue
        runs.append({'unit': r['unit'], 'part': r['part'], 'at': [a, b], 'lang': 'la', 'text': t[a:b]})
    for uid, part, f, l, lang in SPANS:
        t = part_text(uid, part); a = t.find(f); b = t.find(l, a) + len(l)
        assert a >= 0 and b > a, (uid, f, l)
        runs = [r for r in runs if not (r['unit'] == uid and r['part'] == part and r['at'][0] < b and r['at'][1] > a)]
        runs.append({'unit': uid, 'part': part, 'at': [a, b], 'lang': lang, 'text': t[a:b]})
    if '--greek' in sys.argv:
        # the Greek is not keyed in the TCP text: one run for each place of Greek the readers read on the page images (keyed by its
        # gap); where the Claude Opus check is still to come, the reading of the Claude Opus first reader stands in (marked
        # provisional); merge places each gloss on the gap's span in the corrections layer, whatever the final letters
        D = os.path.join(W, 'gloss_grc'); os.makedirs(D + '/in', exist_ok=True); os.makedirs(D + '/out', exist_ok=True); runs = []
        RD = os.path.join(W, 'read'); items = json.load(open(os.path.join(RD, 'items.json'), encoding='utf-8'))
        first = {}
        for f in sorted(glob.glob(RD + '/out_o/*.json')):
            for r in json.load(open(f, encoding='utf-8')).get('items', []): first[r['id']] = r
        CORR = {c['id']: c for c in json.load(open(os.path.join(ROOT, 'editions', ED, 'layers', 'corrections.json'), encoding='utf-8'))['items']}
        for q, it in items.items():
            if not it['greek']: continue
            gid = it['gaps'][0]; c = CORR.get(gid)
            if c and c['type'].startswith('Greek'):
                part, a, b = c['at'][0]; text = c['passage']; prov = False
            else:
                # not yet in the text: its place is the gap's mark (◊) in the unit, the reading the first reader's
                part = it['part']; t = part_text(it['unit'], part); a = it['at'][0]; b = a; text = first[q]['print']; prov = True
            runs.append({'unit': it['unit'], 'part': part, 'at': [a, b], 'lang': 'grc', 'text': text, 'gap': gid, 'provisional': prov})
    order = {u: i for i, u in enumerate(U)}
    runs.sort(key=lambda r: (order[r['unit']], r['part'] != 't', r['part'], r['at'][0]))
    for f in glob.glob(D + '/in/g*'): os.remove(f)
    for i, r in enumerate(runs):
        t = part_text(r['unit'], r['part']); a, b = r['at']
        if r.get('provisional'):
            m = re.search(r'◊', t[max(0, a - 40):a + 40]); a = b = (max(0, a - 40) + m.start() + 1) if m else a
        r.update({'id': 'r%d' % i, 'before': t[max(0, a - 200):a].rstrip('◊'), 'after': t[b:b + 300]})
    B = [runs[i:i + 60] for i in range(0, len(runs), 60)]
    NAME = {'la': 'Latin', 'fr': 'French', 'grc': 'Greek'}
    for k, part in enumerate(B):
        txt = ['RUN %s | %s %s | %s\nBEFORE: ...%s\n%s: %s\nAFTER: %s...\n' % (r['id'], r['unit'], 'text' if r['part'] == 't' else 'side-note',
               NAME[r['lang']], r['before'], NAME[r['lang']].upper(), r['text'], r['after']) for r in part]
        open('%s/in/g%03d.txt' % (D, k), 'w', encoding='utf-8').write('\n'.join(txt))
        json.dump(part, open('%s/in/g%03d.json' % (D, k), 'w', encoding='utf-8'), ensure_ascii=False)
    print(len(runs), 'runs', dict(collections.Counter(r['lang'] for r in runs)), len(B), 'batches')
    sys.exit()

if CMD == 'merge':
    DATE = sys.argv[3]
    order = {u: i for i, u in enumerate(U)}; items = []; st = collections.Counter()
    CORR = {c['id']: c for c in json.load(open(os.path.join(ROOT, 'editions', ED, 'layers', 'corrections.json'), encoding='utf-8'))['items']}
    for DD in (D, os.path.join(W, 'gloss_grc')):
      R = {r['id']: r for f in glob.glob(DD + '/in/g*.json') for r in json.load(open(f, encoding='utf-8'))}
      for f in sorted(glob.glob(DD + '/out/g*.json')):
        for x in json.load(open(f, encoding='utf-8')).get('glosses', []):
            r = R.get(x.get('id'))
            if not r or not (x.get('translation') or '').strip() or x.get('skip'): st['dropped'] += 1; continue
            t = part_text(r['unit'], r['part'])
            if r.get('gap'):
                # the Greek: on the span of its gap's reading in the corrections layer (absent while the reading is open)
                c = CORR.get(r['gap'])
                if not c or not c['type'].startswith('Greek'): st['Greek not yet read'] += 1; continue
                part, a, b = c['at'][0]; t = part_text(r['unit'], part)
                g = {'unit': r['unit'], 'at': [[part, a, b]], 'lang': 'grc', 'text': t[a:b], 'translation': x['translation'].strip()}
                if (x.get('source') or '').strip(): g['source'] = x['source'].strip()
                if x.get('note'): g['note'] = x['note']
                items.append(g); st['kept grc'] += 1; continue
            # placed again by its text, nearest to where it stood
            cands = [m.start() for m in re.finditer(re.escape(r['text']), t)]
            if cands: a = min(cands, key=lambda c: abs(c - r['at'][0])); b = a + len(r['text'])
            else:
                # a reading of the page images changed a letter inside it: by its first and last 15 letters, near where it stood
                h, k = r['text'][:15], r['text'][-15:]; lo = max(0, r['at'][0] - 300)
                a = t.find(h, lo, r['at'][0] + 300); b = t.find(k, max(a, 0), r['at'][1] + 320) if a >= 0 else -1
                if a >= 0 and b >= 0 and abs((b + 15 - a) - len(r['text'])) <= 10: b += 15; st['placed by its ends'] += 1
                else:
                    # one end only (a reading changed a letter in the other): the same length from it, if the stretch is close
                    import difflib
                    k0 = t.find(k, lo, r['at'][1] + 320); a0 = t.find(h, lo, r['at'][0] + 300)
                    if a0 >= 0: a, b = a0, a0 + len(r['text'])
                    elif k0 >= 0: a, b = k0 + 15 - len(r['text']), k0 + 15
                    else: st['not found'] += 1; continue
                    if a < 0 or difflib.SequenceMatcher(None, t[a:b], r['text'], autojunk=False).ratio() < 0.9: st['not found'] += 1; continue
                    while a > 0 and t[a - 1].isalpha(): a -= 1
                    while b < len(t) and t[b].isalpha(): b += 1
                    st['placed by one end'] += 1
            # the reader may carry a run cut short to the whole quotation: its first and last words
            ext = x.get('extent') or {}
            if ext.get('first') and ext.get('last'):
                F, L = ext['first'], ext['last']
                a2 = t.rfind(F, max(0, a - 400), a + len(F)); b2 = t.find(L, max(a2, b - len(L)), b + 600); eL = b2 + len(L)
                # a reading changed a letter in the first or last words: without the word that changed, then over it
                if a2 < 0 and ' ' in F:
                    F2 = F.split(' ', 1)[1]; y = t.rfind(F2, max(0, a - 400), a + len(F) + 8)
                    if y > 0: a2 = t.rfind(' ', 0, y - 1) + 1
                if b2 < 0 and ' ' in L:
                    L2 = L.rsplit(' ', 1)[0]; y = t.find(L2, max(a2, b - len(L)), b + 600)
                    if y >= 0:
                        e = t.find(' ', y + len(L2) + 1); b2 = y; eL = e if e > 0 else len(t)
                if 0 <= a2 <= a and b2 >= 0 and eL >= b: a, b = a2, eL; st['extended'] += 1
                else: st['extent not found'] += 1
            g = {'unit': r['unit'], 'at': [[r['part'], a, b]], 'lang': r['lang'], 'text': t[a:b],
                 'translation': x['translation'].strip()}
            src = (x.get('source') or '').strip()
            if src: g['source'] = src
            if x.get('note'): g['note'] = x['note']
            items.append(g); st['kept ' + r['lang']] += 1
    items.sort(key=lambda g: (order[g['unit']], g['at'][0][0] != 't', g['at'][0][0], g['at'][0][1]))
    items = [dict({'id': 'g%d' % (i + 1)}, **g) for i, g in enumerate(items)]
    names = [n for c, n in (('la', 'Latin'), ('fr', 'French'), ('grc', 'Greek')) if any(g['lang'] == c for g in items)]
    L = {'format': 'nle-layer/1', 'edition': ED, 'layer': 'glosses', 'kind': 'glosses', 'date': DATE,
         'description': 'English translations of the %s in the text and the side-notes. at: the passage in the unit (part, start, end); '
                        'lang: ISO 639 code; text: the passage; translation: English; source: the author and work, where Tyrrell names '
                        'them; note: a doubtful reading. Found by script (tools/transcription/sys_gloss.py, tyr_gloss.py); translated by '
                        'Claude Sonnet. The Greek is placed on the readings of the page images (layers/corrections.json).' % (' and '.join(names) if len(names) < 3 else ', '.join(names[:-1]) + ' and ' + names[-1]),
         'items': items}
    json.dump(L, open(os.path.join(ROOT, 'editions', ED, 'layers', 'glosses.json'), 'w', encoding='utf-8'), ensure_ascii=False, separators=(',', ':'))
    print(dict(st))
