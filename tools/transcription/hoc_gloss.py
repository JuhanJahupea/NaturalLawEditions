# hoc_gloss.py: the gloss batches of the four editions of Hutcheson's occasional writings (tools/transcription/hoc_common.py), in the
# format of sys_gloss.py batches. Usage: python3 tools/transcription/hoc_gloss.py [batches | sources]
# sys_gloss.py batches work/hutcheson_occasional/gloss/<key> --ed <id> found 12 runs (lau), 9 (fab), 0 (bur) and 1 (pat). Read against the
# italic runs of the four texts (2026-12-23), they cut most mottoes at a comma or an English-looking word ("Quis enim bonus" apart from
# "Ulla aliena sibi credat mala"), took in the heading before two mottoes ("Dublin Journal. / Humano ...", "Saturday, February 4 ...
# Nunquam ..."), and missed short phrases ("Summum Bonum", "Apage Vulgus", "Si licet Exemplis", "Ingenium par Materiae") and the Cicero
# motto of the Burnet title page. The runs below replace them: each is a passage of the text, found by its exact words. The English
# "or" between "vita secundum naturam" and "secundum rectam rationem" is left outside. Not glossed: "per annum", "vice versa", "i. e.",
# "viz.", the reference "Nicomach. Ethic.", and "Decorum" (an English word by 1725).
# Writes work/hutcheson_occasional/gloss/<key>/in/g000.json and g000.txt; the readings go to .../out/g000.json (GLOSS_PROMPT_HOC.md);
# then: python3 tools/transcription/sys_gloss.py merge work/hutcheson_occasional/gloss/<key> <date> --ed <id>.
# sources (after the merge): the merge keeps a reader's `source` only where its test finds the name in the context; it drops "Horace"
# where the text has "HOR." or "Hor." and "Juvenal" where it has "JUV." (2026-12-23: lau 3, fab 3). This mode puts them back into
# editions/<id>/layers/glosses.json: a gloss with no source takes the reader's source when it is one of ABBR's names and the run's
# context (150 characters before, 300 after) holds that name's abbreviation as a word. It also names this script in the layer's
# description, where the merge names sys_gloss.py as the finder of the runs.
import json, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from hoc_common import ROOT, W, BYKEY

RUNS = {
    'lau': [('N.10.1', 'la', 'Rapias in jus malis ridentem alienis'),
            ('N.10.2', 'grc', 'Ἁμάρτημα τι ϗ αἶσχος ἀνώδυνον ϗ οὐ φθαρτικόν'),
            ('N.10.5', 'la', 'Sensus communis'),
            ('N.10.5', 'la', 'Honestum'),
            ('N.10.14', 'la', 'Quibus ipse malis liber es, quia cernere suave'),
            ('N.10.15', 'la', 'Naturæ imperio gemimus cum funus adultæ Virginis occurrit, vel terra clauditur Infans. ———Quis enim bonus——— Ulla aliena sibi credat mala'),
            ('N.11.1', 'la', 'Humano capiti cervicem, pictor equinam Jungere si velit, & varias inducere plumas Undique collatis membris, ut turpiter atrum Desinat in piscem mulier formosa superne, Spectatum admissi, Risum teneatis amici'),
            ('N.12.1', 'la', 'Ridiculum acri Fortius & melius magnas plerumque secat res'),
            ('N.12.4', 'grc', 'Ἔλλαβε πορφύρεος θάνατος καὶ μοῖρα κραταιή'),
            ('N.12.15', 'la', 'Discit enim citius, meminitque libentius illud, Quod quis deridet, quam quod probat & veneratur')],
    'fab': [('N.45.1', 'la', 'Nunquam aliud natura aliud sapientia dicit'),
            ('N.45.15', 'la', 'vita secundum naturam'),
            ('N.45.15', 'la', 'secundum rectam rationem'),
            ('N.46.1', 'la', 'Cui non conveniet sua res, ut calceus olim, Si pede major erit, subvertet; si minor, uret'),
            ('N.47.1', 'la', 'Cujus velut ægri somnia, vanæ Finguntur species, ut nec pes nec caput uni Reddatur formæ'),
            ('N.47.2', 'la', 'Hic murus aheneus esto'),
            ('N.47.3', 'la', 'Summum Bonum'),
            ('N.47.3', 'la', 'Apage Vulgus'),
            ('N.47.5', 'la', 'Si licet Exemplis'),
            ('N.47.5', 'la', 'Trahat sua quemque Voluptas'),
            ('N.47.5', 'la', 'Ira furor brevis est'),
            ('N.47.5', 'la', 'O Fortunatam'),
            ('N.47.6', 'la', 'Ingenium par Materiæ'),
            ('N.47.15', 'la', 'Si licet Exemplis')],
    'bur': [('Tit', 'la', 'Ita fiet, ut Animi Virtus Corporis Virtuti anteponatur; AnimiqueVirtutes non voluntarias vincant Virtutes voluntariæ; quæ quidemproprie '
                          'Virtutes appellantur, multumque excellunt, propterea quodex Ratione gignuntur, qua nihil est in Homine divinius.In Homine autem summa '
                          'omnis Animi est; &, in Animo Rationis;ex qua Virtus est, quæ Rationis Absolutio definitur; quam etiamatque etiam explicandam putant')],
    'pat': [('E.17', 'la', 'Beneficia Populi')],
}

ABBR = {'Horace': r'\bHor\.', 'Juvenal': r'\bJuv\.'}
MODE = sys.argv[1] if len(sys.argv) > 1 else 'batches'

if MODE == 'sources':
    import re
    for key in RUNS:
        ed = BYKEY[key]; D = os.path.join(W, 'gloss', key)
        R = {(r['unit'], r['part'], r['at'][0], r['at'][1]): r for r in json.load(open(D + '/in/g000.json', encoding='utf-8'))}
        O = {g['id']: g for g in json.load(open(D + '/out/g000.json', encoding='utf-8'))['glosses']}
        f = os.path.join(ROOT, 'editions', ed, 'layers', 'glosses.json'); L = json.load(open(f, encoding='utf-8')); n = 0
        for g in L['items']:
            (part, a, b), = g['at']; r = R[(g['unit'], part, a, b)]; src = (O[r['id']].get('source') or '').strip()
            if 'source' not in g and src in ABBR and re.search(ABBR[src], r['before'] + r['text'] + r['after'], re.I):
                g['source'] = src; n += 1
        L['description'] = L['description'].replace('Found by script (tools/transcription/sys_gloss.py)',
                                                    'Runs taken from the italic passages of the text (tools/transcription/hoc_gloss.py)')
        json.dump(L, open(f, 'w', encoding='utf-8'), ensure_ascii=False, separators=(',', ':'))
        print(key, ed, 'sources restored', n)
    sys.exit()

for key, runs in RUNS.items():
    ed = BYKEY[key]
    U = {u['id']: u for u in json.load(open(os.path.join(ROOT, 'editions', ed, 'text.json'), encoding='utf-8'))['units']}
    out = []
    for uid, lang, s in runs:
        t = U[uid]['text']; a = t.find(s)
        assert a >= 0, (key, uid, s)
        assert t.find(s, a + 1) < 0, (key, uid, s)
        out.append({'id': 'r%d' % len(out), 'unit': uid, 'part': 't', 'at': [a, a + len(s)], 'lang': lang, 'text': s,
                    'before': t[max(0, a - 150):a], 'after': t[a + len(s):a + len(s) + 300]})
    def slash(r, t, off):
        # a paragraph, verse-line or title-page line break joins two words with no space in `text`: shown as " / " in the batch
        for p in sorted((p for p in U[r['unit']].get('para') or [] if off < p < off + len(t)), reverse=True): t = t[:p - off] + ' / ' + t[p - off:]
        return t
    txt = ['RUN %s | %s %s | %s\nBEFORE: ...%s\n%s: %s\nAFTER: %s...\n' % (
        r['id'], r['unit'], 'text', 'Latin' if r['lang'] == 'la' else 'Greek', slash(r, r['before'], r['at'][0] - len(r['before'])),
        'LATIN' if r['lang'] == 'la' else 'GREEK', slash(r, r['text'], r['at'][0]), slash(r, r['after'], r['at'][1])) for r in out]
    D = os.path.join(W, 'gloss', key)
    os.makedirs(D + '/in', exist_ok=True); os.makedirs(D + '/out', exist_ok=True)
    for f in os.listdir(D + '/in'): os.remove(os.path.join(D, 'in', f))
    open(D + '/in/g000.txt', 'w', encoding='utf-8').write('\n'.join(txt))
    json.dump(out, open(D + '/in/g000.json', 'w', encoding='utf-8'), ensure_ascii=False)
    print(key, ed, len(out), 'runs', D + '/in/g000.txt')
