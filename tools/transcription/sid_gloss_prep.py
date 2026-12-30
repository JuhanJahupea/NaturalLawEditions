# sid_gloss_prep.py: edit the gloss batches of Sidney's Discourses (1698) after
# `sys_gloss.py batches work/sidney/gloss --ed sidney-discourses-1698`. Usage: python3 tools/transcription/sid_gloss_prep.py
# sys_gloss.py finds Latin by its vocabulary and cuts a quotation at words it cannot tell from English. Sidney sets his quotations
# in italics. Here:
#  - Latin runs of one unit and part are joined where the text between them is short (under 60 characters) and holds no English
#    word; a run is carried to the italic stretch it stands in, if the words it crosses are not English.
#  - Spanish, Italian and French: an italic stretch, or a note, with three marked words of the language or more (Spanish "los", "las",
#    "del", "por", "para", "como"; French "les", "des", "une", "faut", "soit", "Roy", "nous", "pour") and no English ones is a run
#    of that language (lang "es", "fr"). Latin runs inside it go.
#  - Names and titles are left to the reader, who marks them skip.
# The batch files (<dir>/in/gNNN.json and .txt) are written again in sys_gloss.py's form.
import collections, glob, json, os, re, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from paths import ROOT

ED = 'sidney-discourses-1698'
D = os.path.join(ROOT, 'work', 'sidney', 'gloss')
U = {u['id']: u for u in json.load(open(os.path.join(ROOT, 'editions', ED, 'text.json'), encoding='utf-8'))['units']}
R = [r for f in sorted(glob.glob(D + '/in/g*.json')) for r in json.load(open(f))]
if any(r['lang'] in ('fr', 'es', 'it') for r in R): sys.exit('the batches are already edited: run sys_gloss.py batches first')
ENG = set('the of and to is was says said which that see by as he it his her their this these those or are be been bin with from an '
          'also ibid called who whom but we our they them have has had not thus may shall would could should us me my lord book '
          'when what where how all any his him men man king kings people law laws'.split())
MARK = {'es': {'los', 'las', 'del', 'por', 'para', 'como', 'muy', 'sus', 'fue', 'fueron', 'pero', 'esta', 'este', 'hasta', 'donde',
               'aunque', 'ellos', 'sobre', 'tiene', 'todos', 'reyes', 'razon', 'porque', 'siempre', 'qual', 'tal'},
        'it': {'che', 'dove', 'questa', 'della', 'delle', 'degli', 'sono', 'gli', 'puo', 'far', 'nella', 'molto', 'perche', 'ed',
               'conclusione', 'materia', 'tumulti', 'nascono'},
        'fr': {'les', 'des', 'dans', 'leur', 'leurs', 'une', 'avec', 'cette', 'sont', 'ont', 'aux', 'je', 'vous', 'nous', 'pour', 'sur',
               'ces', 'ils', 'elle', 'pas', 'tous', 'faut', 'soit', 'autrement', 'roy', 'roys', 'loix', 'lois', 'croy', 'serons', 'il',
               'est', 'le', 'la'}}


def parts(u): return dict([('t', u['text'])] + [('n%d' % i, n['text']) for i, n in enumerate(u.get('notes', []))])


def ital(u, part): return u.get('i', []) if part == 't' else u['notes'][int(part[1:])].get('i', [])


def words(s): return [w.lower() for w in re.findall(r"[A-Za-zÀ-ÿæœÆŒ]+", s)]


def english(s): return any(w in ENG for w in words(s))


def grow(u, part, a, b):
    """Carry the run [a, b) to the italic stretch it stands in, if the words it crosses are not English."""
    t = parts(u)[part]
    for i, j in ital(u, part):
        if i <= a < j or i < b <= j:
            i2, j2 = min(i, a), max(j, b)
            if not english(t[i2:a]) and not english(t[b:j2]) and j2 - i2 < 2000:
                a, b = i2, j2
                while b > a and t[b - 1] in ',;: ': b -= 1
                while a < b and t[a] in ' ': a += 1
            break
    return a, b


lat = [r for r in R if r['lang'] == 'la']; grc = [r for r in R if r['lang'] == 'grc']
order = {u: i for i, u in enumerate(U)}
lat.sort(key=lambda r: (order[r['unit']], r['part'], r['at'][0])); J = []
for r in lat:
    u = U[r['unit']]; a, b = grow(u, r['part'], *r['at'])
    t = parts(u)[r['part']]
    if J and (J[-1]['unit'], J[-1]['part']) == (r['unit'], r['part']):
        if a < J[-1]['at'][1]:
            J[-1]['at'][1] = max(J[-1]['at'][1], b); continue
        gap = t[J[-1]['at'][1]:a]
        if len(gap) < 60 and not english(gap):
            J[-1]['at'][1] = b; continue
    J.append(dict(r, at=[a, b]))
# Spanish and French
OT = []
for uid, u in U.items():
    for part, t in parts(u).items():
        spans = [tuple(x) for x in ital(u, part)] + ([(0, len(t))] if part != 't' else [])
        for i, j in spans:
            s = t[i:j]; w = words(s)
            for lang, mk in MARK.items():
                if len(w) >= 4 and sum(x in mk for x in w) >= 3 and not english(s):
                    OT.append({'unit': uid, 'part': part, 'at': [i, j], 'lang': lang}); break


def over(p, q): return (p['unit'], p['part']) == (q['unit'], q['part']) and p['at'][0] < q['at'][1] and q['at'][0] < p['at'][1]


OT = [r for k, r in enumerate(OT) if not any(over(r, q) and (q['at'][1] - q['at'][0] > r['at'][1] - r['at'][0]) for q in OT[:k] + OT[k + 1:])]
keep = [r for r in J + grc if not any(over(r, f) for f in OT)] + OT
res = []
for r in keep:
    t = parts(U[r['unit']])[r['part']]; a, b = r['at']
    while b > a and t[b - 1] in ' ': b -= 1
    if not t[a:b].strip(): continue
    res.append({'unit': r['unit'], 'part': r['part'], 'at': [a, b], 'lang': r['lang'], 'text': t[a:b], 'before': t[max(0, a - 150):a], 'after': t[b:b + 300]})
res.sort(key=lambda r: (order[r['unit']], r['part'] != 't', r['part'], r['at'][0]))
res = [dict({'id': 'r%d' % i}, **r) for i, r in enumerate(res)]
for f in glob.glob(D + '/in/g*'): os.remove(f)
PER = 36   # runs a batch
B = [res[i:i + PER] for i in range(0, len(res), PER)] or [[]]
LN = {'la': ('Latin', 'LATIN'), 'fr': ('French', 'FRENCH'), 'es': ('Spanish', 'SPANISH'), 'it': ('Italian', 'ITALIAN'), 'grc': ('Greek', 'GREEK')}


def slash(r, t, off):
    # a paragraph or verse-line break joins two words with no space in `text`: show it as " / " in the batch (as sys_gloss.py)
    u = U[r['unit']]; pp = u.get('para') if r['part'] == 't' else u['notes'][int(r['part'][1:])].get('para')
    for p in sorted((p for p in pp or [] if off < p < off + len(t)), reverse=True): t = t[:p - off] + ' / ' + t[p - off:]
    return t


jobs = []
for k, part in enumerate(B):
    txt = ['RUN %s | %s %s | %s\nBEFORE: ...%s\n%s: %s\nAFTER: %s...\n' % (r['id'], r['unit'], 'text' if r['part'] == 't' else 'note',
           LN[r['lang']][0], slash(r, r['before'], r['at'][0] - len(r['before'])), LN[r['lang']][1], slash(r, r['text'], r['at'][0]),
           slash(r, r['after'], r['at'][1])) for r in part]
    fin = '%s/in/g%03d.txt' % (D, k); fout = '%s/out/g%03d.json' % (D, k)
    open(fin, 'w', encoding='utf-8').write('\n'.join(txt))
    json.dump(part, open('%s/in/g%03d.json' % (D, k), 'w', encoding='utf-8'), ensure_ascii=False)
    jobs.append({'task': 'Sidney 1698: English glosses of the Latin, Spanish and French (g%03d, %d runs)' % (k, len(part)), 'model': 'Claude Sonnet',
                 'batch': 'g%03d' % k, 'items': len(part), 'in': fin, 'out': fout,
                 'prompt': 'Read %s/tools/transcription/GLOSS_PROMPT_SID.md and follow it. Input: %s. Output: %s.' % (ROOT, fin, fout)})
json.dump(jobs, open(os.path.join(D, 'jobs_gloss.json'), 'w'), ensure_ascii=False, indent=1)
print(len(res), 'runs', dict(collections.Counter(r['lang'] for r in res)), len(B), 'batches')
