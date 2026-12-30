# lok_gloss.py batches | merge <date>: English glosses of the Latin, French, Greek and Hebrew in Locke's Two Treatises (locke-two-treatises-1764),
# as tools/transcription/sys_gloss.py makes them for the models (same batch format; prompt GLOSS_PROMPT_LOK.md).
#  - The runs: chosen by hand from the runs sys_gloss.py finds (python3 -I tools/transcription/sys_gloss.py batches <dir> --ed
#    locke-two-treatises-1764: 58 runs, most of them pieces of Barclay's Latin cut at stops) and from a search of the text for
#    Latin phrases it misses (the motto of the title page, "jure divino", "Bestiam Reptantem", Juvenal in II § 235).
#  - Left out: Barclay's Latin in II §§ 232, 235 and 236, which Locke gives in English in §§ 233, 237 and 238; Latin phrases of
#    English law and use ("de facto", "ipso facto", "i. e."). The Greek and Hebrew of I §§ 6 and 25-27 wait for the reading of
#    the print (lok_read.py, GLYPH_PROMPT_LOK.md): the XML gives them in wrong letters.
#  - merge: each run is placed by its words in the current text (the text may be corrected after the batches), the first match at
#    or after the offset of the batch; editions/locke-two-treatises-1764/layers/glosses.json.
import collections, glob, json, os, re, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import lok_shared as S

MODE = sys.argv[1] if len(sys.argv) > 1 else ''
D = os.path.join(S.W, 'gloss')
TP = os.path.join(S.ROOT, 'editions', S.ED, 'text.json')
RUNS = [('Tit', 't', 'SALUS POPULI SUPREMA LEX ESTO', 'la'), ('I.4', 't', 'jure divino', 'la'),
        ('I.6', 't', 'en passant', 'fr'), ('I.6', 't', 'arcana imperii', 'la'), ('I.6', 't', 'caput inter nubila', 'la'),
        ('I.18', 't', 'generatione jus acquiritur parentibus in liberos', 'la'),
        ('I.25', 't', 'Bestiam Reptantem', 'la'),
        ('I.50', 't', 'generatione jus acquiritur parentibus in liberos', 'la'), ('I.51', 't', 'jus in liberos', 'la'),
        ('I.51', 't', 'ratione voluntas', 'la'), ('I.51', 't', 'jure divino', 'la'), ('I.137', 't', 'Risum teneatis', 'la'),
        ('II.20', 't', 'bona fide', 'la'), ('II.105', 't', 'cæteris paribus', 'la'), ('II.111', 't', 'amor sceleratus habendi', 'la'),
        ('II.112', 't', 'Jure Divino', 'la'), ('II.121', 't', 'vacuis locis', 'la'), ('II.158', 't', 'Salus populi suprema lex', 'la'),
        ('II.235', 't', 'ubi tu pulsas, ego vapulo tantum', 'la'),
        ('II.235', 't', 'Libertas pauperis hæc est:Pulsatus rogat, & pugnis concisus, adorat,Ut liceat paucis cum dentibus inde reverti', 'la')]


def units(): return {u['id']: u for u in S.load(TP)['units']}


def ptext(u, part): return u['text'] if part == 't' else u['notes'][int(part[1:])]['text']


def place(U, unit, part, text, start=0):
    t = ptext(U[unit], part); a = t.find(text, start)
    if a < 0: a = t.find(text)
    if a < 0:   # the text was corrected inside the run: the run's first and last words
        ws = text.split(); m = re.search(re.escape(ws[0]) + r'.{0,%d}?' % (len(text) + 20) + re.escape(ws[-1]), t[start:], re.S)
        if not m: return None
        return start + m.start(), start + m.end()
    return a, a + len(text)


if MODE == 'batches':
    U = units(); os.makedirs(D + '/in', exist_ok=True); os.makedirs(D + '/out', exist_ok=True)
    out = []; prev = {}
    for k, (unit, part, text, lang) in enumerate(RUNS):
        a, b = place(U, unit, part, text, prev.get((unit, part), 0)); prev[(unit, part)] = b
        t = ptext(U[unit], part)
        out.append({'id': 'r%d' % k, 'unit': unit, 'part': part, 'at': [a, b], 'lang': lang, 'text': t[a:b], 'before': t[max(0, a - 150):a],
                    'after': t[b:b + 300]})
    N = {'la': ('Latin', 'LATIN'), 'grc': ('Greek', 'GREEK'), 'he': ('Hebrew', 'HEBREW'), 'fr': ('French', 'FRENCH')}
    txt = ['RUN %s | %s %s | %s\nBEFORE: ...%s\n%s: %s\nAFTER: %s...\n' % (r['id'], r['unit'], 'text' if r['part'] == 't' else 'note',
           N[r['lang']][0], r['before'], N[r['lang']][1], r['text'], r['after']) for r in out]
    open(D + '/in/g001.txt', 'w').write('\n'.join(txt)); S.dump(out, D + '/in/g001.json')
    print(len(out), 'runs', dict(collections.Counter(r['lang'] for r in out)))
    sys.exit()

# The Greek and Hebrew as printed (lok_data.py GLYPHS), translated by Claude Opus from the readings of the page images; the source
# where Locke names the verse. (unit, part, text, lang, translation, source, note)
HAND = [
    ('I.6', 't', 'Ἀνθρωπίνη κτίσις', 'grc', 'a human ordinance; literally, a human creation', '1 Peter 2.13', None),
    ('I.25', 't', 'חיה הרמשת', 'he', 'living thing that creeps', 'Genesis 1.28', None),
    ('I.25', 't', 'חיה', 'he', 'living creature; here, wild beast', 'Genesis 1.24-25', None),
    ('I.25', 't', 'θηρία', 'grc', 'wild beasts', 'Genesis 1.24-25, Septuagint', None),
    ('I.25', 't', 'חרמשת', 'he', 'that creeps', 'Genesis 1.24-25', 'Misprinted with ח for ה: the intended word is הרמשת, as at the head of the section.'),
    ('I.25', 't', 'ἑρπετά', 'grc', 'creeping things, reptiles', 'Genesis 1.24-28, Septuagint', None),
    ('I.26', 't', 'חיה', 'he', 'living creature; here, wild beast', 'Genesis 1.26', None),
    ('I.27', 't', 'חיה', 'he', 'living creature; here, wild beast', 'Genesis 9.2', None),
    ('I.27', 't', 'דרמש', 'he', 'creeping thing', 'Genesis 9.2', 'Misprinted with a fourth letter: the intended word is רמש, as later in the section.'),
    ('I.27', 't', 'רמש', 'he', 'creeping thing, moving thing', 'Genesis 9.3', None),
    ('I.27', 't', 'רמש', 'he', 'creeping thing, moving thing', None, None),
]
# Changes to the first reading at the merge: r9 takes the "pro" the XML ran into the word before (lok_data.py FIX, I.51).
EDIT = {'r9': {'text': 'pro ratione voluntas', 'translation': 'will in place of reason', 'note': None}}


def no_lines(src):
    """The source without the book, chapter and line numbers the reader gave from memory: author and work only."""
    return re.sub(r'\s+[\d.]+$', '', src.strip()) if src else src


if MODE == 'merge':
    DATE = sys.argv[2]; U = units(); order = {uid: i for i, uid in enumerate(U)}
    R = {r['id']: r for f in glob.glob(D + '/in/g*.json') for r in S.load(f)}
    items = []; st = collections.Counter(); prev = {}
    for f in sorted(glob.glob(D + '/out/g*.json')):
        for x in S.load(f).get('glosses', []):
            r = R.get(x.get('id'))
            if not r or not (x.get('translation') or '').strip() or x.get('skip'): st['dropped'] += 1; continue
            if x['id'] in EDIT: r = dict(r, text=EDIT[x['id']]['text']); x = dict(x, **EDIT[x['id']])
            x['source'] = no_lines(x.get('source'))
            p = place(U, r['unit'], r['part'], r['text'], prev.get((r['unit'], r['part']), 0))
            if not p: st['not placed'] += 1; print('not placed', r['id'], r['text']); continue
            prev[(r['unit'], r['part'])] = p[1]
            g = {'unit': r['unit'], 'at': [[r['part'], p[0], p[1]]], 'lang': r['lang'], 'text': ptext(U[r['unit']], r['part'])[p[0]:p[1]],
                 'translation': x['translation'].strip()}
            if (x.get('source') or '').strip(): g['source'] = x['source'].strip()
            if x.get('note'): g['note'] = x['note']
            items.append(g); st['kept ' + r['lang']] += 1
    for unit, part, text, lang, tr, src, note in HAND:
        p = place(U, unit, part, text, prev.get((unit, part, 'h'), 0))
        if not p: st['not placed'] += 1; print('not placed', unit, text); continue
        prev[(unit, part, 'h')] = p[1]
        g = {'unit': unit, 'at': [[part, p[0], p[1]]], 'lang': lang, 'text': ptext(U[unit], part)[p[0]:p[1]], 'translation': tr}
        if src: g['source'] = src
        if note: g['note'] = note
        items.append(g); st['kept ' + lang] += 1
    items.sort(key=lambda g: (order[g['unit']], g['at'][0][0] != 't', g['at'][0][0], g['at'][0][1]))
    items = [dict({'id': 'g%d' % (i + 1)}, **g) for i, g in enumerate(items)]
    names = [n for c, n in (('la', 'Latin'), ('fr', 'French'), ('grc', 'Greek'), ('he', 'Hebrew')) if any(g['lang'] == c for g in items)]
    L = {'format': 'nle-layer/1', 'edition': S.ED, 'layer': 'glosses', 'kind': 'glosses', 'date': DATE,
         'description': 'English translations of the %s in the text and the notes. at: the passage in the unit (part, start, end); lang: '
                        'ISO 639 code; text: the passage; translation: English; source: the author and work, where Locke names them or the '
                        'passage is a known quotation; note: a doubtful reading. Passages chosen by script and by hand '
                        '(tools/transcription/lok_gloss.py). The Latin and French translated by Claude Sonnet, its sources reduced to author and work; the Greek and '
                        'Hebrew, read letter by letter on the page images, translated by Claude Opus. Not checked by hand. Barclay\'s Latin (II §§ 232, '
                        '235, 236) has no gloss: Locke gives it in English (§§ 233, 237, 238).' % (' and '.join(names) if len(names) < 3 else ', '.join(names[:-1]) + ' and ' + names[-1]), 'items': items}
    S.dump(L, os.path.join(S.ROOT, 'editions', S.ED, 'layers', 'glosses.json'))
    print(dict(st))
