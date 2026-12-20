# inq_gloss.py batches <dir>: the Latin and Greek passages of Hutcheson's Inquiry (1726), listed by hand (the runs of
# tools/transcription/sys_gloss.py --ed hutcheson-inquiry-1726, joined where they cut a quotation: the Cicero motto, the Horace
# mottoes), in the batch format of sys_gloss.py. Prompt: GLOSS_PROMPT_INQ.md. Merge with
# sys_gloss.py merge <dir> <date> --ed hutcheson-inquiry-1726, then inq_gloss.py fix <dir>: the sources, checked by hand
# (SOURCE below), replace the reader's; where Hutcheson does not name the source, the note says so.
import sys, os, json
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from paths import ROOT
ED = 'hutcheson-inquiry-1726'
U = {u['id']: u for u in json.load(open(os.path.join(ROOT, 'editions', ED, 'text.json')))['units']}
P = [  # unit, language, first words, last words
    ('Tit', 'la', 'Itaque eorum ipsorum', 'naturâ est laudabile'), ('Tit', 'la', 'Formam quidem ipsam', 'excitaret sapientiae'),
    ('Pref.10', 'la', 'Id cinerem', 'curare sepultos'), ('I.2.5', 'la', 'Molliter austerum', 'fallente laborem'),
    ('I.3.5', 'la', 'Cogito, ergo', 'ergo sum'), ('I.3.5', 'la', 'Impossibile est idem', '& non esse'),
    ('I.3.5', 'la', 'Principium humanae', 'absolutè primum'), ('I.4.2', 'la', 'Moratae Fabulae', 'Moratae Fabulae'), ('I.4.2', 'grc', 'ἢθη', 'ἢθη'),
    ('I.5.1', 'la', 'Conatus ad motum', 'Conatus ad motum'), ('I.5.16', 'la', 'Conatus ad Motum', 'Conatus ad Motum'),
    ('I.5.16', 'la', 'Clinamen Principiorum', 'Clinamen Principiorum'),
    ('II.0.0', 'la', 'Quod magis ad nos', 'summumque quid ejus'), ('II.1.6', 'la', 'Nil intra est', 'in nuce duri'),
    ('II.4.4', 'la', 'Insani sapiens', 'Virtutem si petat ipsam'), ('II.6.1', 'la', 'O si urnam', 'mihi monstret'),
    ('II.6.3', 'grc', 'Ἑλένης', 'σοναχάς τε'), ('II.6.7', 'grc', 'μελαινάων', 'ὀδυνᾴων'), ('II.6.7', 'la', 'Scribendi recte', 'principium & fons'),
    ('II.6.7', 'la', 'Qui didicit Patriae', 'convenientia cuique'), ('II.6.7', 'la', 'Cornu-copia', 'Cornu-copia')]
SOURCE = {  # first words: source, named by Hutcheson, translation (None: keep the reader's), note (None: keep the reader's)
    'Itaque eorum': ('Cicero, De officiis I.14', True, None, ''), 'Formam quidem': ('Cicero, De officiis I.15', True, None, ''),
    'Id cinerem': ('Virgil, Aeneid IV.34', False, None, "Virgil: 'id cinerem aut manis credis curare sepultos?'"),
    'Moratae': ('Horace, Ars poetica 319-320', False, None, "Horace: 'morataque recte fabula'."), 'ἢθη': ('Aristotle, Poetics 6', True, 'Characters, manners.', 'The print has ἢθη for ἤθη.'),
    'Molliter austerum': ('Horace, Satires II.2.12', False, None, ''), 'Clinamen': ('Lucretius, De rerum natura II.292', False, None, ''),
    'Quod magis': ('Horace, Satires II.6.72-76', True, None, ''), 'Nil intra': ('Horace, Epistles II.1.31', False, None, ''),
    'Insani sapiens': ('Horace, Epistles I.6.15-16', False, None, ''), 'O si urnam': ('Horace, Satires II.6.10-11', False, None, ''),
    'Ἑλένης': ('Homer, Iliad II.356', False, 'The strivings and groans over Helen.', 'The print has σοναχάς for στοναχάς.'),
    'μελαινάων': ('Homer, Iliad IV.117', False, 'The stay of black pains.', "Hutcheson gives the English after it: 'The Source of blackest Woes'."),
    'Scribendi': ('Horace, Ars poetica 309', True, None, ''), 'Qui didicit': ('Horace, Ars poetica 312-316', True, None, '')}
if sys.argv[1] == 'fix':
    f = os.path.join(ROOT, 'editions', ED, 'layers', 'glosses.json'); L = json.load(open(f, encoding='utf-8')); n = 0
    for g in L['items']:
        g.pop('source', None)
        for k, (src, named, tr, note) in SOURCE.items():
            if g['text'].startswith(k):
                g['source'] = src; n += 1
                if tr: g['translation'] = tr
                if note is not None:
                    note = ' '.join(x for x in (note, '' if named else 'Hutcheson does not name the source.') if x)
                    if note: g['note'] = note
                    else: g.pop('note', None)
    L['description'] = L['description'].replace('source: the author and work, where Hutcheson names them', 'source: the author and work, named by Hutcheson or found by the editors (the note says which)')
    json.dump(L, open(f, 'w', encoding='utf-8'), ensure_ascii=False, separators=(',', ':')); print(n, 'sources of', len(L['items'])); sys.exit()
D = sys.argv[2]; os.makedirs(D + '/in', exist_ok=True); os.makedirs(D + '/out', exist_ok=True); R = []
for uid, lang, a, b in P:
    u = U[uid]; parts = [('t', u['text'])] + [('n%d' % k, n['text']) for k, n in enumerate(u.get('notes', []))]
    hits = [(p, t, t.find(a)) for p, t in parts if a in t]
    assert len(hits) >= 1, (uid, a)
    p, t, i = hits[0]; j = t.find(b, i); assert j >= 0, (uid, b); j += len(b)
    R.append({'id': 'r%d' % len(R), 'unit': uid, 'part': p, 'at': [i, j], 'lang': lang, 'text': t[i:j], 'before': t[max(0, i - 150):i], 'after': t[j:j + 300]})
txt = ['RUN %s | %s %s | %s\nBEFORE: ...%s\n%s: %s\nAFTER: %s...\n' % (r['id'], r['unit'], 'text' if r['part'] == 't' else 'note', 'Latin' if r['lang'] == 'la' else 'Greek',
       r['before'], 'LATIN' if r['lang'] == 'la' else 'GREEK', r['text'], r['after']) for r in R]
open(D + '/in/g000.txt', 'w').write('\n'.join(txt)); json.dump(R, open(D + '/in/g000.json', 'w'), ensure_ascii=False)
for r in R: print(r['id'], r['unit'], r['part'], r['lang'], r['text'][:70])
