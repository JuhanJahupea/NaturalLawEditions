# pei_en.py: the English layer of pufendorf-einleitung-1682 (editions/pufendorf-einleitung-1682/layers/english.json) from
# Jodocus Crull's translation, An Introduction to the History of the Principal Kingdoms and States of Europe (London 1695), in
# the text of Michael J. Seidler's edition (Indianapolis: Liberty Fund, 2013): work/pufendorf_einleitung/english.json, written by
# tools/transcription/pei_english.py from the Online Library of Liberty XML (title 2594).
#  - Units: Crull's title page -> Tit; his Preface -> Vorr; chapter c, § n -> C.c.n (chapters 1-12; Crull's § numbers follow the
#    German sequence). Crull's dedication to the Duke of Shrewsbury and his chapter XIII (Sweden) have no German counterpart and
#    are left out of the layer; Knoch's dedication, the Register and the Errata have no English.
#  - sents: Crull's sentences, his paragraphs run on; the 1695 page breaks as <n> before the word that begins the page (a
#    repeated page number of 1695, "r275", as <275>). notes: Crull's shoulder notes and marginal dates in the order of the text.
#  - fr: the German sentences of the unit (split at . ? ! before a capital, German abbreviations kept); align: groups by
#    sentence length (tools/transcription/praedae_align.py). page: the 1695 page where the English unit begins.
import collections, json, os, re, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import praedae_align as PA
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
ED = 'pufendorf-einleitung-1682'
T = json.load(open(os.path.join(ROOT, 'editions', ED, 'text.json')))
EN = json.load(open(os.path.join(ROOT, 'work', 'pufendorf_einleitung', 'english.json')))
DE_ABBR = (r'(?:Ew|Durchl|Hochfürstl|Hoch-Fürstl|Fürstl|Königl|Kön|Churfürstl|Chur-Fürstl|Kayserl|Käyserl|Keyserl|Sächs|Hr|Hn|St|'
           r'Cap|cap|lib|Lib|p|pag|vid|sc|ꝛc|etc|Jtem|An|Ann|Herr|Hertz|Graf|Gr|Mons|Monsieur|Sr|Dr|D|M|[A-ZÄÖÜ])')
st = collections.Counter()
def de_sents(t): return PA.sentences(t, DE_ABBR)
def en_unit(u):
    """Crull's sentences with the 1695 page marks, and his notes."""
    text = u['text']; S = []
    marks = sorted((p['at'], re.sub(r'\D', '', p['page'])) for p in u.get('pages', []))
    for para in re.finditer(r'[^\n]+', text):
        a0 = para.start()
        for x, y in PA.en_sentences(para.group(0)):
            a, b = a0 + x, a0 + y
            s = text[a:b]
            ins = [(at - a, n) for at, n in marks if a <= at < b]
            for off, n in sorted(ins, reverse=True):
                if off == 0: s = '<%s> ' % n + s
                elif s[off - 1].isalnum() and off < len(s) and s[off].isalnum(): s = s[:off] + '<%s>' % n + s[off:]   # inside a word
                else:
                    k = off
                    while k > 0 and s[k - 1] == ' ': k -= 1
                    s = s[:k] + ' <%s> ' % n + s[off:].lstrip()
            st['page marks'] += len(ins)
            S.append(re.sub(r'\s+', ' ', s).strip())
    notes = [m['text'] for m in sorted(u.get('margin', []) + u.get('dates', []), key=lambda m: m['at'])]
    return S, notes
MAP = {'Tit': 'Tit', 'Pref': 'Vorr'}
units = {u['id']: u for u in T['units']}
layer = {}
C = None
pairs = []
for e in EN['units']:
    if e['kind'] == 'section' and e['chapter'] <= 12: k = 'C.%d.%d' % (e['chapter'], e['section'])
    else: k = MAP.get(e['id'])
    if not k: st['English without German: ' + (e['id'] if e['kind'] != 'section' else 'chapter %d' % e['chapter'])] += 1; continue
    if k not in units: st['no German unit ' + k] += 1; continue
    pairs.append((k, e))
FR = {k: de_sents(units[k]['text']) for k, _ in pairs}
ES = {k: en_unit(e) for k, e in pairs}
C = sum(len(' '.join(ES[k][0])) for k, _ in pairs) / max(1, sum(y - x for k, _ in pairs for x, y in FR[k]))
for k, e in pairs:
    E, notes = ES[k]; F = FR[k]
    if not E or not F: st['units without sentences'] += 1; continue
    lens = [len(re.sub(r' ?<\d+> ?', ' ', x)) for x in E]
    g = PA.tidy(PA.align([y - x for x, y in F], lens, C))
    pg = e.get('page_start') or (e['pages'][0]['page'] if e.get('pages') else None)
    pg = re.sub(r'\D', '', pg) if pg else None
    layer[k] = {'page': int(pg) if pg else 'unpaged', 'sents': E, 'notes': notes, 'fr': [[x, y] for x, y in F], 'align': g, 'flags': []}
    st['units'] += 1; st['groups'] += len(g); st['1-1'] += sum(1 for a, b in g if len(a) == 1 and len(b) == 1)
    st['German sents'] += len(F); st['English sents'] += len(E); st['notes'] += len(notes)
p = os.path.join(ROOT, 'editions', ED, 'layers', 'english.json')
old = json.load(open(p))['units'] if os.path.exists(p) else {}
for k, u in layer.items():
    o = old.get(k)
    if o and o.get('flags') and o['sents'] == u['sents'] and o['fr'] == u['fr']: u['flags'] = o['flags']
L = {'format': 'nle-layer/1', 'edition': ED, 'layer': 'english', 'kind': 'translation',
     'source': "Samuel Pufendorf, An Introduction to the History of the Principal Kingdoms and States of Europe, translated by Jodocus "
               "Crull (London: M. Gilliflower and T. Newborough, 1695), in the text of the edition by Michael J. Seidler (Indianapolis: "
               "Liberty Fund, 2013), from the Online Library of Liberty (title 2594). Seidler's notes, bracketed insertions and "
               "restorations of words Crull left out are left out; Crull's additions and changes are kept without Seidler's marks. "
               "Checked against the 1695 print as keyed by EEBO-TCP (A56253): 99 per cent or more of the words agree in every chapter. "
               "Crull's dedication and his chapter XIII (Sweden), which have no German counterpart, are not in the layer "
               "(work/pufendorf_einleitung/english.json keeps them).",
     'description': 'page: page of the 1695 translation where the English unit starts. sents: English sentences, with the 1695 page '
                    'breaks as <n>. notes: Crull\'s shoulder notes and marginal dates. fr: spans of the German sentences in the unit '
                    'text. align: groups [[German sentence indices], [English sentence indices]], by sentence length. flags: translation '
                    'problems.',
     'units': layer}
os.makedirs(os.path.dirname(p), exist_ok=True)
with open(p, 'w', encoding='utf-8') as f: json.dump(L, f, ensure_ascii=False, separators=(',', ':')); f.write('\n')
print(dict(st), 'chars en/de %.2f' % C)
print('German units without English:', [u for u in units if u not in layer])
