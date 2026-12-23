# tel_gloss.py [key ...]: the gloss batches of the eight Education for Life editions (tools/transcription/tel_common.py), from the runs
# of Latin and Greek that tools/transcription/sys_gloss.py finds. First run, per edition:
#   python3 tools/transcription/sys_gloss.py batches work/turnbull_life/gloss/found/<key> --ed <id>
# The finder cuts a long quotation into pieces wherever a word stands also in the English texts of the collection. This script
#  - joins the Latin runs of one unit and part where the words between them are Latin too (no figure, no English word, no "&c.",
#    no Greek letter between them), and extends a run back and forward over the Latin words next to it;
#  - then applies EDITS, read by hand (Claude Opus, 2026-12-22): drop a run that is English, a name or a book title only; set a run
#    to the passage it should cover; join runs; add a run the finder missed.
# It writes work/turnbull_life/gloss/<key>/in/gNNN.json and .txt in the format of sys_gloss.py, ready for the readers (prompt
# tools/transcription/GLOSS_PROMPT_TEL.md; their answers go to work/turnbull_life/gloss/<key>/out/gNNN.json). The merge is
#   python3 tools/transcription/sys_gloss.py merge work/turnbull_life/gloss/<key> <date> --ed <id>
# --refresh [key ...]: after slips of the XML are corrected (FIX in tel_data.py), place the runs of the existing in/ files again on the
# current text.json, keeping their ids, so that the readers' answers still match. A run whose text no longer stands at its offsets is
# found again with the corrections applied to it and its context (work/turnbull_life/report.json lists them).
import sys, os, re, json, glob, collections, unicodedata
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from paths import ROOT, WORK
from tel_common import EDS, SHORTKEY

BYKEY = {v: k for k, v in SHORTKEY.items()}
G = re.compile(r'[Ͱ-Ͽἀ-῿]')


def fold(w):
    w = unicodedata.normalize('NFD', w.lower().replace('æ', 'ae').replace('œ', 'oe'))
    return ''.join(c for c in w if not unicodedata.combining(c)).replace('j', 'i').replace('v', 'u')


def words(t): return [fold(w) for w in re.findall(r'[A-Za-zÀ-ÿæœ]+', t)]


def vocab():   # as sys_gloss.py: Latin = the Latin texts of the collection, English = the English layers of its Latin editions
    lat, en = collections.Counter(), collections.Counter()
    for s in json.load(open(os.path.join(WORK, 'latlib', 'segments.json'))): lat.update(words(s['text']))
    for ed in ('pufendorf-de-officio-1673', 'carmichael-supplementa-1724', 'hutcheson-institutio-1745', 'grotius-de-jure-belli-1646', 'heineccius-elementa-1738'):
        for u in json.load(open(os.path.join(ROOT, 'editions', ed, 'text.json')))['units']:
            lat.update(words(u.get('text', ''))); [lat.update(words(n['text'])) for n in u.get('notes', [])]
        e = json.load(open(os.path.join(ROOT, 'editions', ed, 'layers', 'english.json')))['units']
        for v in e.values():
            en.update(words(' '.join(v.get('sents', [])))); en.update(words(' '.join(n for n in v.get('notes', []) if isinstance(n, str))))
    return lat, en


LAT, EN = vocab()
ENGLISH = set('the and of to see compare so says said again same book with this he that which are be by as on for from was were '
              'it its upon also where whole design passage passages chapter what how when then whose their them they or'.split())


def english(w):
    f = fold(w)
    return w.lower() in ENGLISH or (EN[f] >= 2 and LAT[f] < 2)


def stop_gap(g):
    """True where the text between two Latin runs is not Latin: a figure, an English word, "&c.", a Greek letter."""
    return bool(re.search(r'\d|&c\b|' + G.pattern, g)) or any(english(w) for w in re.findall(r'[A-Za-zÀ-ÿæœ]+', g))


def extend(t, a, b):
    """Extend [a, b) back and forward over the Latin words next to it, up to a stop."""
    while True:
        m = re.search(r'([A-Za-zÀ-ÿæœ]+)([^A-Za-zÀ-ÿæœ]*)$', t[:a])
        if not m or stop_gap(m.group(2)) or english(m.group(1)) or re.search(r'[.;:?!—“”"()]', m.group(2)): break
        a = m.start(1)
    while True:
        m = re.match(r'([^A-Za-zÀ-ÿæœ]*)([A-Za-zÀ-ÿæœ]+)', t[b:])
        if not m or stop_gap(m.group(1)) or english(m.group(2)) or re.search(r'[.;:?!—“”"()]', m.group(1)) or t[b + m.end():b + m.end() + 1] == '.' and m.group(2) == 'c': break
        b += m.end()
    return a, b


EDITS = {}   # key -> [(op, ...)]: ('drop', id, why), ('set', id, passage), ('join', [ids], passage or None), ('add', unit, part, passage, lang)
exec(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'tel_gloss_edits.py'), encoding='utf-8').read()) \
    if os.path.exists(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'tel_gloss_edits.py')) else None


def parts(ed):
    P = {}
    for u in json.load(open(os.path.join(ROOT, 'editions', ed, 'text.json')))['units']:
        P[(u['id'], 't')] = u.get('text', '')
        for i, n in enumerate(u.get('notes', [])): P[(u['id'], 'n%d' % i)] = n['text']
        if u.get('margin'): P[(u['id'], 'm')] = u['margin']
    return P


def build(key):
    ed = BYKEY[key]; P = parts(ed)
    R = [r for f in sorted(glob.glob(os.path.join(WORK, 'turnbull_life', 'gloss', 'found', key, 'in', 'g*.json'))) for r in json.load(open(f))]
    R.sort(key=lambda r: int(r['id'][1:]))
    order = {u: i for i, u in enumerate(dict.fromkeys(u for u, _ in P))}
    R.sort(key=lambda r: (order[r['unit']], r['part'] != 't', r['part'], r['at'][0]))
    out = []
    for r in R:   # join and extend the Latin runs
        t = P[(r['unit'], r['part'])]; a, b = r['at']
        if r['lang'] == 'la': a, b = extend(t, a, b)
        prev = out[-1] if out else None
        if prev and r['lang'] == 'la' and prev['lang'] == 'la' and (prev['unit'], prev['part']) == (r['unit'], r['part']) and \
                (a <= prev['at'][1] or not stop_gap(t[prev['at'][1]:a]) and not re.search(r'[“”"()]', t[prev['at'][1]:a])):
            prev['at'][1] = max(prev['at'][1], b); prev['joined'] = prev.get('joined', [prev['id']]) + [r['id']]; continue
        out.append({'id': r['id'], 'unit': r['unit'], 'part': r['part'], 'at': [a, b], 'lang': r['lang']})
    byid = {r['id']: r for r in out}
    for e in EDITS.get(key, []):
        if e[0] == 'drop': out.remove(byid[e[1]])
        elif e[0] in ('set', 'join'):
            ids = [e[1]] if e[0] == 'set' else e[1]; r = byid[ids[0]]
            for x in ids[1:]: out.remove(byid[x]); r['joined'] = r.get('joined', [r['id']]) + [x]
            t = P[(r['unit'], r['part'])]
            if e[2]:
                k = [m.start() for m in re.finditer(re.escape(e[2]), t)]
                assert k, (key, e)
                a = min(k, key=lambda x: abs(x - r['at'][0])); r['at'] = [a, a + len(e[2])]
            else: r['at'] = [r['at'][0], max(byid[x]['at'][1] for x in ids)]
        elif e[0] == 'add':
            t = P[(e[1], e[2])]; assert t.count(e[3]) == 1, (key, e); a = t.index(e[3])
            r = {'id': 'a%d' % len([x for x in out if x['id'].startswith('a')]), 'unit': e[1], 'part': e[2], 'at': [a, a + len(e[3])], 'lang': e[4]}
            out.append(r); byid[r['id']] = r
    out.sort(key=lambda r: (order[r['unit']], r['part'] != 't', r['part'], r['at'][0]))
    for r in out:
        t = P[(r['unit'], r['part'])]; a, b = r['at']
        r['text'] = t[a:b]; r['before'] = t[max(0, a - 150):a]; r['after'] = t[b:b + 300]
    D = os.path.join(WORK, 'turnbull_life', 'gloss', key)
    os.makedirs(D + '/in', exist_ok=True); os.makedirs(D + '/out', exist_ok=True)
    for f in glob.glob(D + '/in/g*'): os.remove(f)
    B = [[]]; size = 0
    for r in out:
        if len(B[-1]) >= 100 or size > 45000: B.append([]); size = 0
        B[-1].append(r); size += len(r['text']) + 450
    for k, part in enumerate(B):
        if part: write_batch(D, k, part)
    return out, len([b for b in B if b])


def write_batch(D, k, part):
    txt = ['RUN %s | %s %s | %s\nBEFORE: ...%s\n%s: %s\nAFTER: %s...\n' % (r['id'], r['unit'], 'text' if r['part'] == 't' else ('side-note' if r['part'] == 'm' else 'note'),
           'Latin' if r['lang'] == 'la' else 'Greek', r['before'], 'LATIN' if r['lang'] == 'la' else 'GREEK', r['text'], r['after']) for r in part]
    open('%s/in/g%03d.txt' % (D, k), 'w').write('\n'.join(txt))
    json.dump([{x: r[x] for x in ('id', 'unit', 'part', 'at', 'lang', 'text', 'before', 'after')} for r in part], open('%s/in/g%03d.json' % (D, k), 'w'), ensure_ascii=False)


def refresh(key):
    """Place the runs of the existing in/ files on the current text; returns the ids of the runs moved or changed."""
    import html as H
    ed = BYKEY[key]; P = parts(ed); D = os.path.join(WORK, 'turnbull_life', 'gloss', key)
    fix = [(u, H.unescape(re.sub(r'<[^>]+>', '', o)), H.unescape(re.sub(r'<[^>]+>', '', n)))
           for k_, u, o, n in json.load(open(os.path.join(WORK, 'turnbull_life', 'report.json')))['slip of the XML corrected'] if k_ == key]
    moved = []
    for f in sorted(glob.glob(D + '/in/g*.json')):
        part = json.load(open(f))
        for r in part:
            t = P[(r['unit'], r['part'])]; a, b = r['at']
            if t[a:b] == r['text']: continue
            S = r['before'] + '\x01' + r['text'] + '\x02' + r['after']
            for u, o, n in fix:
                if u == r['unit']: S = S.replace(o, n)
            new = S[S.index('\x01') + 1:S.index('\x02')]
            k = [m.start() for m in re.finditer(re.escape(new), t)]
            assert k, (key, r['id'], new)
            a = min(k, key=lambda x: abs(x - a)); b = a + len(new)
            r['at'] = [a, b]; r['text'] = t[a:b]; r['before'] = t[max(0, a - 150):a]; r['after'] = t[b:b + 300]
            moved.append(r['id'])
        write_batch(D, int(os.path.basename(f)[1:4]), part)
    return moved


if __name__ == '__main__':
    for key in ([a for a in sys.argv[1:] if not a.startswith('--')] or [SHORTKEY[e] for e in EDS]):
        if '--refresh' in sys.argv:
            print(key, 'runs placed again:', refresh(key)); continue
        out, nb = build(key)
        print(key, len(out), 'runs', dict(collections.Counter(r['lang'] for r in out)), nb, 'batches')
        if '--show' in sys.argv or os.environ.get('TEL_SHOW'):
            for r in out: print(' ', r['id'], r['unit'], r['part'], r['at'], r['lang'], '|', r['before'][-40:].replace('\n', ' '), '[[', r['text'], ']]', r['after'][:50].replace('\n', ' '))
