# Edit the gloss batch of the Marcus Aurelius edition after the finder:
#   python3 tools/transcription/sys_gloss.py batches work/aurelius/gloss --ed aurelius-meditations-1742
#   python3 tools/transcription/mam_gloss.py work/aurelius/gloss
# The finder cuts verse at line ends and names, and takes Latin-looking names (Annius Verus, Castor and Pollux) and a reference
# ("Bern. in annum Serm. 1.") for Latin. Here runs are dropped (DROP: names, English, references) and the pieces of one quotation are
# joined into one run (JOIN: the first and last words of the quotation as printed). Rewrites <dir>/in/g000.json and .txt in the
# finder's format; the readers' prompt is tools/transcription/GLOSS_PROMPT_MAM.md.
import glob, json, os, sys
D = sys.argv[1]
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
T = {u['id']: u for u in json.load(open(os.path.join(ROOT, 'editions', 'aurelius-meditations-1742', 'text.json'), encoding='utf-8'))['units']}
DROP = {'Annius Verus', 'survived Annius Verus', 'Iunius Rusticus', 'Cinna Catulus', 'Eudoxus, Hipparchus, Archimedes', 'arrogant genii',
        'Arius, Maecenas', 'Castor and Pollux', 'annum Serm'}
JOIN = [   # (unit, part, first words, last words): one run from the first to the last, inclusive
    ('V.27', 'n0', 'Esse apibus', 'Omnia'),                                   # Virgil, Georgics 4.219-26
    ('VII.24', 'n0', 'Licet ora ipsa', 'gestiunt'),                           # Cicero, De officiis 1.102
    ('VIII.41', 'n1', 'in seipse', 'per leve morari'),                        # Horace, Satires 2.7.86-87
    ('X.8', 'n2', 'Compositum jus', 'et farre litabo'),                       # Persius 2.73-75
    ('XI.12', 'n1', 'Ille Deo plenus', 'Quidquid scire licet'),               # Lucan 9.564, 573-76
    ('XI.18', 'n8', 'jus aequum', 'populo libero'),
    ('Max.2.1', 'n6', 'Non sibi, sed', 'credere mundo'),                      # Lucan 2.383
]
def part(u, p): return T[u]['text'] if p == 't' else T[u]['notes'][int(p[1:])]['text']
f = sorted(glob.glob(os.path.join(D, 'in', 'g*.json'))); assert len(f) == 1, f
R = json.load(open(f[0], encoding='utf-8'))
out = []; dropped = 0
for r in R:
    if r['text'] in DROP: dropped += 1; continue
    j = [x for x in JOIN if x[0] == r['unit'] and x[1] == r['part']]
    if j:
        u, p, a, b = j[0]; t = part(u, p); s = t.index(a); e = t.index(b, s) + len(b)
        if not s <= r['at'][0] < e: out.append(r); continue
        if any(o.get('joined') == (u, p, a) for o in out): continue   # a later piece of a quotation already joined
        r = dict(r, at=[s, e], text=t[s:e], before=t[max(0, s - 150):s], after=t[e:e + 300], joined=(u, p, a))
    out.append(r)
for r in out: r.pop('joined', None)
lang = {'la': ('Latin', 'LATIN'), 'grc': ('Greek', 'GREEK')}
txt = ['RUN %s | %s %s | %s\nBEFORE: ...%s\n%s: %s\nAFTER: %s...\n' % (r['id'], r['unit'], 'text' if r['part'] == 't' else 'note', lang[r['lang']][0],
       r['before'], lang[r['lang']][1], r['text'], r['after']) for r in out]
open(f[0][:-5] + '.txt', 'w', encoding='utf-8').write('\n'.join(txt)); json.dump(out, open(f[0], 'w', encoding='utf-8'), ensure_ascii=False)
print(len(R), 'runs found;', dropped, 'dropped;', len(out), 'kept:', [(r['id'], r['unit'], r['text'][:40]) for r in out])
