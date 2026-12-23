# pei_gloss.py batches | merge <date>: English glosses of the Latin and French in Pufendorf's Einleitung zu der Historie (1682).
#  - The runs: the print sets Latin, French and other foreign words in roman type (Antiqua) among the Fraktur; the Deutsches
#    Textarchiv marks it (<hi rendition="#aq">, work/pufendorf_einleitung/dta/pufendorf_einleitung_1682.TEI-P5.xml). A roman
#    passage in the main text becomes a run when it holds at least two lower-case words of three letters or more that stand in
#    the Latin texts of the collection (Cicero and Seneca, work/latlib/segments.json; the Latin editions) or in its French texts
#    (work/corpus/GRO24, PUF34, DEV56) and not in the German of the Einleitung outside roman type, or at least two words of which
#    one is such a word ("Tribuni plebis", "en souverain"). Names, single terms ("Monarchiam", "Interesse") and roman passages with
#    a German loan verb ("succession disputir") are not runs. Side notes, the Register and the Errata are left out.
#  - Each run is placed in the unit of the edition (editions/pufendorf-einleitung-1682/text.json) by its words; a run not found
#    there is reported.
#  - batches: work/pufendorf_einleitung/gloss/in/gNNN.txt and .json in the format of tools/transcription/sys_gloss.py (at most 80
#    runs a batch), for the prompt tools/transcription/GLOSS_PROMPT_PEI.md.
#  - merge <date>: work/pufendorf_einleitung/gloss/out/gNNN.json -> editions/pufendorf-einleitung-1682/layers/glosses.json.
import sys, os, re, json, glob, html, collections, unicodedata
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
W = os.path.join(ROOT, 'work', 'pufendorf_einleitung'); D = os.path.join(W, 'gloss')
ED = 'pufendorf-einleitung-1682'
T = json.load(open(os.path.join(ROOT, 'editions', ED, 'text.json')))
UNITS = [u for u in T['units'] if u['div'] not in ('Tit', 'Reg', 'Err')]
def fold(w):
    w = unicodedata.normalize('NFD', w.lower().replace('æ', 'ae').replace('œ', 'oe').replace('ſ', 's'))
    return ''.join(c for c in w if not unicodedata.combining(c)).replace('j', 'i').replace('v', 'u')
def words(t): return re.findall(r'[A-Za-zÀ-ÿæœÆŒſ]+', t)
def reading(s):
    s = s.replace('ſ', 's')
    s = re.sub('([aouAOU])\u0364', lambda m: {'a': 'ä', 'o': 'ö', 'u': 'ü', 'A': 'Ä', 'O': 'Ö', 'U': 'Ü'}[m.group(1)], s)
    s = re.sub(r'(\w)[-=]\s*<lb/>\s*(?=[a-zäöüæœ])', r'\1', s)
    s = re.sub(r'<lb/>', ' ', s)
    s = re.sub(r'<[^>]+>', '', s)
    s = html.unescape(s)
    s = re.sub(r'\s+', ' ', s).strip()
    s = re.sub(r' +([,:;?!])', r'\1', s)
    return unicodedata.normalize('NFC', s)
def dta_runs():
    x = open(os.path.join(W, 'dta', 'pufendorf_einleitung_1682.TEI-P5.xml'), encoding='utf-8').read()
    x = x[x.index('<text'):]
    x = re.sub(r'<fw\b[^>]*>.*?</fw>', '', x, flags=re.S)
    notes = [(m.start(), m.end()) for m in re.finditer(r'<note\b.*?</note>', x, re.S)]
    pbs = [(m.start(), int(m.group(1))) for m in re.finditer(r'<pb\b[^>]*facs="#f(\d+)"', x)]
    aq = []   # the roman passages, (start, end of the content, end of the element); <hi> elements nest ("#aq" around "#i")
    for m in re.finditer(r'<hi rendition="#aq">', x):
        d = 1
        for t in re.finditer(r'<hi\b[^>]*>|</hi>', x[m.end():]):
            d += 1 if t.group(0) != '</hi>' else -1
            if not d: aq.append((m.end(), m.end() + t.start(), m.end() + t.end())); break
    german = collections.Counter(); plain = []; k = 0
    for a, b, c in aq: plain.append(x[k:a]); k = c
    plain = re.sub(r'<note\b.*?</note>', ' ', ' '.join(plain + [x[k:]]), flags=re.S)
    for w in words(reading(plain)): german[fold(w)] += 1
    out = []
    for a, b, c in aq:
        if any(p <= a < q for p, q in notes): continue
        scan = max((s for p, s in pbs if p < a), default=0)
        out.append((scan, reading(x[a:b])))
    return out, german
def vocab():
    lat, fr = collections.Counter(), collections.Counter()
    for s in json.load(open(os.path.join(ROOT, 'work', 'latlib', 'segments.json'))): lat.update(fold(w) for w in words(s['text']))
    for e in ('pufendorf-de-officio-1673', 'grotius-de-jure-belli-1646', 'heineccius-elementa-1738', 'pufendorf-elementorum-1672'):
        for u in json.load(open(os.path.join(ROOT, 'editions', e, 'text.json')))['units']:
            lat.update(fold(w) for w in words(u.get('text', '')))
    for sig in ('GRO24', 'PUF34', 'DEV56'):
        for p in json.load(open(os.path.join(ROOT, 'work', 'corpus', sig + '.json')))['pages']: fr.update(fold(w) for w in words(p['text']))
    return lat, fr
FUNC = set('cum per pro sur des les lib cap pag vid ibid etc sic'.split())   # function words and abbreviations: not enough alone
def find(run, scan):
    """the run in the units whose pages include the scan (or the one before): (unit, a, b) or None"""
    cand = [u for u in UNITS if any(p['scan'] in (scan, scan + 1) for p in u.get('pages', []))]
    pat = r'\s*'.join(re.escape(w) for w in run.split())
    for u in cand:
        m = re.search(pat, u['text'])
        if m: return u['id'], m.start(), m.end()
    return None
def runs():
    R, german = dta_runs(); lat, fr = vocab(); out = []; st = collections.Counter(); miss = []
    for scan, t in R:
        ww = [w for w in words(t) if not re.fullmatch(r'[IVXLCDM]+', w)]
        lw = [w for w in ww if w[0].islower() and len(w) >= 3 and fold(w) not in FUNC]
        L = [w for w in lw if lat[fold(w)] >= 2 and german[fold(w)] < 2]
        F = [w for w in lw if fr[fold(w)] >= 2 and german[fold(w)] < 2]
        if any(re.search(r'ir(?:t|te|et|en|ter)?$', w) for w in lw if not lat[fold(w)] and not fr[fold(w)]): st['German verb'] += 1; continue
        if not (len(L) >= 2 or len(F) >= 2 or (len(ww) >= 2 and (L or F))): st['not a run'] += 1; continue
        lang = 'fr' if len(F) > len(L) or (F and L and len(F) == len(L) and any(w in t for w in (' de ', ' la ', ' le ', ' du ', ' des ', 'd’'))) else 'la'
        f = find(t.rstrip('.,;:'), scan)
        if not f: miss.append((scan, t)); continue
        uid, a, b = f; u = next(x for x in UNITS if x['id'] == uid); s = u['text']
        out.append({'id': 'r%d' % len(out), 'unit': uid, 'part': 't', 'at': [a, b], 'lang': lang, 'text': s[a:b],
                    'before': s[max(0, a - 150):a], 'after': s[b:b + 300]}); st[lang] += 1
    return out, st, miss
mode = sys.argv[1]
if mode == 'batches':
    R, st, miss = runs()
    for sub in ('in', 'out'): os.makedirs(os.path.join(D, sub), exist_ok=True)
    for f in glob.glob(os.path.join(D, 'in', 'g*.*')): os.remove(f)
    per = -(-len(R) // -(-len(R) // 80))   # batches of at most 80 runs, of equal size
    B = [R[i:i + per] for i in range(0, len(R), per)]
    LANG = {'la': 'Latin', 'fr': 'French'}
    for k, part in enumerate(B):
        txt = ['RUN %s | %s text | %s\nBEFORE: ...%s\n%s: %s\nAFTER: %s...\n' % (r['id'], r['unit'], LANG[r['lang']], r['before'],
               LANG[r['lang']].upper(), r['text'], r['after']) for r in part]
        open(os.path.join(D, 'in', 'g%03d.txt' % k), 'w', encoding='utf-8').write('\n'.join(txt))
        json.dump(part, open(os.path.join(D, 'in', 'g%03d.json' % k), 'w', encoding='utf-8'), ensure_ascii=False)
    print(len(R), 'runs', dict(st), len(B), 'batches; not placed', len(miss), '(scans 926-944 are the Register, left out)')
    for m in miss: print('  not placed: scan %d: %s' % m)
elif mode == 'merge':
    DATE = sys.argv[2]
    # Corrections to the translator's output, read against the page images and the context (2026-12-22, Claude Opus)
    FIX = {'r16': {'note': "The print has \"quin\" for Portuguese \"quis\" (\"fez quanto quis\", did all he wished), as Pufendorf's German renders it."},
           'r79': {'source': 'Tacitus, Annals 6.8', 'note': "Tacitus has \"principis\" (the emperor's); Pufendorf puts \"Numinis\" (the deity's)."},
           'r81': {'note': "The print sets \"lis contesti\" in roman type and the German ending \"ret\" in Fraktur: \"lis contestiret\", from the legal term litis contestatio."}}
    R = {r['id']: r for f in glob.glob(os.path.join(D, 'in', 'g*.json')) for r in json.load(open(f))}
    order = {u['id']: i for i, u in enumerate(T['units'])}; text = {u['id']: u['text'] for u in T['units']}
    items = []; st = collections.Counter()
    for f in sorted(glob.glob(os.path.join(D, 'out', 'g*.json'))):
        for x in json.load(open(f)).get('glosses', []):
            r = R.get(x.get('id'))
            if not r: st['unknown id'] += 1; continue
            if x.get('skip') or not (x.get('translation') or '').strip(): st['skipped'] += 1; continue
            x = dict(x, **FIX.get(r['id'], {}))
            a, b = r['at']; t = text[r['unit']]
            if t[a:b] != r['text']: st['text changed: ' + r['id']] += 1; continue
            while a > 0 and t[a - 1].isalpha(): a -= 1   # a run cut inside a word (roman stem, German ending) takes the whole word
            while b < len(t) and t[b].isalpha(): b += 1
            if (a, b) != tuple(r['at']): st['span widened to whole words'] += 1
            lang = x.get('lang') if x.get('lang') in ('la', 'fr', 'it', 'es', 'pt', 'nl') else r['lang']   # the translator may correct it
            g = {'unit': r['unit'], 'at': [['t', a, b]], 'lang': lang, 'text': t[a:b], 'translation': x['translation'].strip()}
            src = (x.get('source') or '').strip()
            if src and re.sub(r'[^a-z]', '', src.split()[0].lower())[:5] in (r['before'] + r['text'] + r['after']).lower(): g['source'] = src
            elif src: st['source not in context'] += 1
            if x.get('note'): g['note'] = x['note']
            items.append(g); st['kept ' + lang] += 1
    items.sort(key=lambda g: (order[g['unit']], g['at'][0][1]))
    items = [dict({'id': 'g%d' % (i + 1)}, **g) for i, g in enumerate(items)]
    L = {'format': 'nle-layer/1', 'edition': ED, 'layer': 'glosses', 'kind': 'glosses', 'date': DATE,
         'description': 'English translations of the Latin and French passages that the print sets in roman type among the German. '
                        'at: the passage in the unit (part, start, end); lang: ISO 639 code; text: the passage; translation: English; '
                        'source: the author or speaker, where Pufendorf names them; note: a doubtful reading or a remark. Found by script from '
                        'the Deutsches Textarchiv\'s marking of roman type (tools/transcription/pei_gloss.py); translated by Claude Sonnet; '
                        'read by Claude Opus, three notes corrected; names, place lists and German loanwords left out.', 'items': items}
    with open(os.path.join(ROOT, 'editions', ED, 'layers', 'glosses.json'), 'w', encoding='utf-8') as f:
        json.dump(L, f, ensure_ascii=False, separators=(',', ':')); f.write('\n')
    print(dict(st), 'items', len(items), 'missing', len(set(R) - {x.get('id') for f in glob.glob(os.path.join(D, 'out', 'g*.json')) for x in json.load(open(f)).get('glosses', [])}))
