# sid_gloss_merge.py <date>: the glosses of Sidney's Discourses (1698) -> editions/sidney-discourses-1698/layers/glosses.json.
# Input: the runs (work/sidney/gloss/in/gNNN.json, tools/transcription/sid_gloss_prep.py) and Claude Sonnet's translations
# (work/sidney/gloss/out/gNNN.json, GLOSS_PROMPT_SID.md). The runs were cut in the text the readers of stop 1 saw; each is placed in
# the text of the edition by tools/transcription/sid_remap.py (the keying slips corrected since) and grown to whole words.
#  - A run the reader marked skip (names, titles, English) has no gloss.
#  - The source is kept where the context names it (the first word cut to five letters, or a capitalized word cut to four), as in
#    tools/transcription/sys_gloss.py; otherwise it is dropped.
#  - TRIM: translations that took in words after the run. They are cut back to the run; a word the sense needs is in square
#    brackets, as the readers did for runs cut short (r174, r177, r179).
# Run after the converter has written text.json; the converter does not touch the layer.
import os, re, sys, json, glob, collections
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from paths import ROOT, WORK
from sid_remap import NEW, part_text, remap, widen
ED = 'sidney-discourses-1698'; DATE = sys.argv[1]
D = os.path.join(WORK, 'sidney', 'gloss')
TRIM = {
    'r13': ('For a kingdom I would [give] my country, my household gods, my wife to the flames', None),
    'r183': ('Sons of peace, enemies of none; and Christ, by disarming Peter, [ungirded] every Christian soldier for ever', None),
    'r189': ('But the king himself ought not to be under man, but under God and under the law, because the law makes the king. Let the '
             'king therefore attribute to the law what the law attributes to him, namely dominion and power: for there is no king where '
             'will rules', "Bracton's sentence goes on after the passage (\"& non Lex\": and not law)."),
    'r202': ('I appoint no one heir of the English kingdom, for so great an honour [I did not possess] by hereditary [right]', None),
    'r298': ('Exempt from burdens and levies, and set apart only for use in battle, like weapons and arms, for wars [they are reserved]', None),
    'r307': ('A king [stripped] of his kingdom', None),
    'r309': ('For [the protection] of your liberty', None),
    'r315': ('An equal has no [power] over an equal', '"Pat" stands for "Par" (the TCP\'s reading; the note is not read on the page image).'),
}
BR = 'The words in square brackets stand just after the passage.'
R = {r['id']: r for f in glob.glob(D + '/in/g*.json') for r in json.load(open(f))}
order = {u: i for i, u in enumerate(NEW)}; items = []; st = collections.Counter()
for f in sorted(glob.glob(D + '/out/g*.json')):
    for x in json.load(open(f)).get('glosses', []):
        r = R.get(x.get('id'))
        if not r or not (x.get('translation') or '').strip() or x.get('skip'): st['skipped'] += 1; continue
        a, b = remap(r['unit'], r['part'], r['at'][0], r['at'][1])
        t = part_text(NEW[r['unit']], r['part'])
        a, b = widen(t, a, b)
        if t[a:b] != r['text']: st['placed in the corrected text'] += 1
        g = {'unit': r['unit'], 'at': [[r['part'], a, b]], 'lang': x.get('lang') or r['lang'], 'text': t[a:b],
             'translation': x['translation'].strip()}
        src = (x.get('source') or '').strip()
        ctx = (r['before'] + r['after']).lower()
        keys = [re.sub(r'[^a-z]', '', src.split()[0].lower())[:5]] + [w.lower()[:4] for w in re.findall(r'[A-Z][a-z]{3,}', src)
                                                                        if w not in ('Book', 'Books', 'Chapter', 'Line', 'Lines', 'Letter', 'Epistle', 'Part')] if src else []
        if src and any(k and k in ctx for k in keys): g['source'] = src
        elif src: st['source not in context'] += 1
        note = x.get('note')
        if r['id'] in TRIM:
            g['translation'], n2 = TRIM[r['id']]; note = n2 or (BR if '[' in g['translation'] else None); st['trimmed to the run'] += 1
        if note: g['note'] = note
        items.append(g); st['kept ' + g['lang']] += 1
items.sort(key=lambda g: (order[g['unit']], g['at'][0][0] != 't', g['at'][0][0], g['at'][0][1]))
items = [dict({'id': 'g%d' % (i + 1)}, **g) for i, g in enumerate(items)]
N = {'la': 'Latin', 'fr': 'French', 'it': 'Italian', 'es': 'Spanish'}
L = {'format': 'nle-layer/1', 'edition': ED, 'layer': 'glosses', 'kind': 'glosses', 'date': DATE,
     'description': 'English translations of the Latin, French, Italian and Spanish in the text and the notes. at: the passage in the unit '
                    '(part, start, end); lang: ISO 639 code; text: the passage; translation: English; source: the author and work, where '
                    'Sidney names them or the context does; note: a doubtful reading. Passages found by script (tools/transcription/sys_gloss.py, '
                    'sid_gloss_prep.py); translated by Claude Sonnet (GLOSS_PROMPT_SID.md); placed by tools/transcription/sid_gloss_merge.py. '
                    'Words in square brackets render words just outside the passage. Not checked by hand.',
     'items': items}
json.dump(L, open(os.path.join(ROOT, 'editions', ED, 'layers', 'glosses.json'), 'w'), ensure_ascii=False, separators=(',', ':'))
print(len(items), 'glosses', dict(st), dict(collections.Counter(g['lang'] for g in items)))
