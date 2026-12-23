# psi_en_align.py: the English layer of Pufendorf's De statu imperii Germanici (1667) from Edmund Bohun's translation, The Present
# State of Germany (London 1690, reissued 1696), as Liberty Fund prints it (ed. Michael J. Seidler, 2007): Bohun's units in
# editions/pufendorf-de-statu-imperii-1667/provenance/english_bohun.json (tools/transcription/psi_english.py).
# Usage: python3 tools/transcription/psi_en_align.py
#  - Bohun's sections I.1 ... VIII.10 go with the Latin §§ of the same number. Seidler numbered the first section of each chapter and
#    corrected Bohun's misnumbering of IV.4-9; the Latin and the English have the same §§ in every chapter.
#  - The English sentences carry the page breaks of the 1696 print as <N>. page: the 1696 page where the unit starts.
#  - notes: Bohun's shoulder headings, in order, and his six notes (marked "*"), where they stand in the unit.
#  - Without English: Tit, Ep (Bohun does not translate the letter to Laelius), Index (Bohun's contents are his own table of his
#    section headings, not the Index). Bohun's address To the Reader and his contents have no Latin counterpart: not in the layer.
#  - Sentences aligned by length (praedae_align.align, Gale-Church costs), one unit at a time.
import collections, json, os, re, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from praedae_align import align, tidy, la_sentences, en_sentences
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
ED = 'pufendorf-de-statu-imperii-1667'
T = json.load(open(os.path.join(ROOT, 'editions', ED, 'text.json')))
B = json.load(open(os.path.join(ROOT, 'editions', ED, 'provenance', 'english_bohun.json')))
st = collections.Counter()
EN = {u['id']: u for u in B['units'] if u.get('section')}
FR = {u['id']: la_sentences(u['text']) for u in T['units']}

def with_pages(u):
    """the unit's English with the 1696 page breaks put in as <N> (at the word they fall before)"""
    t = u['text']; out = []; k = 0
    for o, lab in sorted(u.get('pages1696', [])):
        out.append(t[k:o]); out.append('<%s>' % lab); k = o
    out.append(t[k:])
    return ''.join(out)

def ensents(t):
    S = []
    for para in t.split('\n'):
        for x, y in en_sentences(para):
            s = para[x:y].strip()
            if s: S.append(s)
    return S

def notes_of(u):
    items = [(o, 'm', m) for o, m in u.get('margins', [])] + [(n['at'], 'n', '* ' + n['text']) for n in u.get('notes', [])]
    return [x[2] for x in sorted(items, key=lambda x: (x[0], x[1]))]

# ALIGN: groups kept as the translation check read them, where psi_english.py later set Bohun's English back to EEBO-TCP
# (RESTORE there) and the aligner would regroup the unit. II.10: one sentence loses "for that reason alone". IV.1: Seidler's
# sentence "And from that time on hereditary succession gradually ceased" is gone; Bohun does not translate the Latin sentence 18
# ("Et ex illo tempore hæreditaria successio paulatim exolevit"), which has no English.
ALIGN = {'II.10': [[[0], [0]], [[1, 2, 3, 4], [1]], [[5, 6], [2]], [[7], [3]], [[8], [4]], [[9], [5]], [[10], [6]], [[11, 12, 13, 14], [7, 8]]],
         'IV.1': [[[0, 1, 2], [0]], [[3, 4, 5, 6], [1]], [[7, 8, 9, 10, 11], [2]], [[12], [3]], [[13, 14], [4]], [[15, 16, 17], [5, 6]], [[18], []]]}
order = [u['id'] for u in T['units']]
pairs = [(uid, EN[uid]) for uid in order if uid in EN]
# C: English characters per Latin character, over all units (1.33996 when the layer was first aligned and the translation check
# read it). Fixed, so that a change to one unit's English does not move the alignment, and the flags, of the others.
C = 1.33996
layer = {}; page = '1'
for uid, e in pairs:
    S = ensents(with_pages(e))
    labs = [l for o, l in sorted(e.get('pages1696', []))]
    start = page if not (e.get('pages1696') and sorted(e['pages1696'])[0][0] == 0) else labs[0]
    if labs: page = labs[-1]
    F = FR[uid]
    g = ALIGN.get(uid) or tidy(align([y - x for x, y in F], [len(re.sub(r'<\d+>', '', s)) for s in S], C))
    assert sorted(i for x in g for i in x[0]) == list(range(len(F))) and sorted(j for x in g for j in x[1]) == list(range(len(S))), uid
    layer[uid] = {'page': int(start) if start.isdigit() else start, 'sents': S, 'notes': notes_of(e), 'fr': [[x, y] for x, y in F],
                  'align': g, 'flags': []}
    st['units'] += 1; st['groups'] += len(g); st['1-1'] += sum(1 for a, b in g if len(a) == 1 and len(b) == 1)
    st['la sents'] += len(F); st['en sents'] += len(S); st['notes'] += len(layer[uid]['notes'])
    st['groups with no English'] += sum(1 for a, b in g if not b); st['groups with no Latin'] += sum(1 for a, b in g if not a)
p = os.path.join(ROOT, 'editions', ED, 'layers', 'english.json')
old = json.load(open(p))['units'] if os.path.exists(p) else {}
for k, u in layer.items():
    o = old.get(k)
    if o and o.get('flags') and o['sents'] == u['sents'] and o['fr'] == u['fr']: u['flags'] = o['flags']; st['flags kept'] += len(o['flags'])
L = {'format': 'nle-layer/1', 'edition': ED, 'layer': 'english', 'kind': 'translation',
     'source': "Samuel Pufendorf, The Present State of Germany, translated by Edmund Bohun (London: Richard Chiswell, 1696; first issued "
               "1690), the text Liberty Fund prints: ed. Michael J. Seidler (Indianapolis: Liberty Fund, 2007), Online Library of Liberty "
               "XML (title 1890). Seidler's notes, his bracketed corrections and glosses and his translations of the editio posthuma's "
               "changes are left out; his paragraphs, spelling corrections and punctuation are kept; four changes he made to Bohun's words "
               "without a mark are set back (tools/transcription/psi_english.py, RESTORE; "
               "checked word by word against EEBO-TCP A55717, Bohun's 1690 issue). page: the page of the 1696 print where the English "
               "unit starts; <N> in a sentence: a page break of the 1696 print. Notes: Bohun's shoulder headings and his six notes (*). "
               "Bohun does not translate the letter to Laelius; his address To the Reader and his contents are left out.",
     'description': 'page: page of the 1696 print where the English unit starts. sents: English sentences. notes: shoulder headings and notes. '
                    'fr: spans of the Latin sentences in the unit text. align: groups [[Latin sentence indices], [English sentence indices]], '
                    'by sentence length. flags: translation problems.',
     'units': layer}
os.makedirs(os.path.dirname(p), exist_ok=True)
with open(p, 'w', encoding='utf-8') as f: json.dump(L, f, ensure_ascii=False, separators=(',', ':')); f.write('\n')
print(dict(st), 'chars en/la %.2f' % C)
print('Latin units without English:', [u['id'] for u in T['units'] if u['id'] not in layer])
print('English sections without a Latin unit:', [k for k in EN if k not in layer])
