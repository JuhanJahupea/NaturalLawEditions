# mro_gloss_prep.py: edit the gloss batches of Millar's Ranks after `sys_gloss.py batches work/millar_ranks/gloss --ed
# millar-ranks-1806`. Usage: python3 tools/transcription/mro_gloss_prep.py
# sys_gloss.py finds Latin and Greek. It cuts a Latin quotation at words it cannot tell from English ("est", "in", "sunt"), and it
# takes French words for Latin ("dans les", "sur les"). Here:
#  - Runs that are not Latin to translate are dropped: titles of books and their references ("Histoire generale des voyages, tom",
#    "Vide Petit"), names, an English phrase ("Minerva and Neptune"), and French words the finder took for Latin.
#  - Runs of one unit and part are joined where the text between them is short and holds no quotation mark and no English word; a
#    run cut short of its quotation marks is carried to them over Latin words only.
#  - French: Millar quotes French travel books and historians in his notes. A stretch between quotation marks, brackets or dashes of
#    five words or more, with three French function words or more and no English ones, is a French run (lang "fr").
#  - Quotations the finder cut in pieces or began late are set by hand (SPANS: from the first words to the last ones); the runs they
#    overlap go. Four short runs are set by hand too: "conditio furtiva" and "actio rerum amotarum", which the finder joined over
#    "but", "Aleam", the first word of a Tacitus quotation that Millar breaks with "says he", and the French phrase "maladie du pays".
#  - French runs stand inside quotation marks; titles of French books outside them are not translated.
# The batch files (<dir>/in/gNNN.json and .txt) are written again in sys_gloss.py's form, with "French" and "FRENCH:" for French runs.
import glob, json, os, re, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from paths import ROOT

D = os.path.join(ROOT, 'work', 'millar_ranks', 'gloss')
ED = 'millar-ranks-1806'
U = {u['id']: u for u in json.load(open(os.path.join(ROOT, 'editions', ED, 'text.json'), encoding='utf-8'))['units']}
R = [r for f in sorted(glob.glob(D + '/in/g*.json')) for r in json.load(open(f))]
if any(r['lang'] == 'fr' for r in R): sys.exit('the batches are already edited: run sys_gloss.py batches first')
ENG = set('the of and to is was says which that see by as he it his her their this these those or are be been mentioned with from '
          'an also ibid called who whom said but in vol p page'.split())
FR = set('le la les de des du et en est qu que qui dans pour par au aux sur une un ne pas il ils elle elles leur leurs se sont ont avec '
         'comme cette ces son sa ses mais ou plus nous vous on y à où lui même tout tous fait été avoit avoient étoit estoit'.split())
FRMARK = {'les', 'des', 'dans', 'leur', 'leurs', 'du', 'une', 'avec', 'cette', 'car', 'entre', 'surtout'}   # French, not Latin
DROP = {'Recherches philosophiques sur les', 'Histoire generale des voyages, tom', 'dans les Païs Bas, 8vo, tom', 'Indes Orientales, tom',
        'Indes orientales, tom', 'dans les', 'vita Lycurg', 'Minerva and Neptune', 'Vide Petit', 'Menander apud Stobaeum',
        'Vide Heineccii antiq', 'lettres historiques sur les', 'sur les', 'Boulainvilliers, lettres sur les', 'monarchie Françoise dans les',
        'Vide Grot', 'lettres sur les', 'Regiam Majestatem', 'conditio furtiva, but actio'}


def part_text(u, p): return U[u]['text'] if p == 't' else U[u]['notes'][int(p[1:])]['text']


def french(s):
    ws = [w.lower() for w in re.findall(r"[A-Za-zÀ-ÿ]+", s)]
    return ws and sum(w in FR for w in ws) >= 3 and sum(w in FR for w in ws) >= 0.2 * len(ws) and not (set(ws) & (ENG - FR - {'p', 'vol', 'or'}))


out = []; joined = dropped = 0
for r in R:
    if r['text'] in DROP or r['text'] == 'plus poli' or (r['lang'] == 'la' and set(w.lower() for w in re.findall(r'[A-Za-zÀ-ÿ]+', r['text'])) & FRMARK):
        dropped += 1; continue
    if out and out[-1]['unit'] == r['unit'] and out[-1]['part'] == r['part'] and r['lang'] == out[-1]['lang'] == 'la':
        t = part_text(r['unit'], r['part']); gap = t[out[-1]['at'][1]:r['at'][0]]
        if len(gap) <= 40 and not re.search(r'[“”"\[\]()]', gap) and not ({w.lower() for w in re.findall(r'[A-Za-z]+', gap)} & ENG):
            out[-1]['at'][1] = r['at'][1]; joined += 1
            continue
    out.append(dict(r, at=list(r['at'])))


def latin(s): return not ({w.lower() for w in re.findall(r'[A-Za-z]+', s)} & ENG) and not re.search(r'[\[\]()]|\d', s)


extended = 0
for r in out:   # a run cut short of its quotation marks: back to the opening mark, on to the closing one, over Latin words only
    if r['lang'] != 'la': continue
    t = part_text(r['unit'], r['part']); a, b = r['at']
    i = t.rfind('“', max(0, a - 30), a)
    if i >= 0 and latin(t[i + 1:a]) and t[i + 1:a].strip(): r['at'][0] = i + 1; extended += 1
    j = t.find('”', b, b + 30)
    if j >= 0 and latin(t[b:j]) and t[b:j].strip(' .,;:'): r['at'][1] = len(t[:j].rstrip(' .,;:')); extended += 1
SPANS = [('C1.1.16', 'n0', 'Uxores habent', 'deducta est'), ('C1.1.17', 'n0', 'Interea, Phoebo', 'flexere virum voce'),
         ('C1.1.21', 'n1', 'Cujus rei nulla', 'corporis parte nuda'), ('C1.1.47', 'n0', 'Viri in uxores', 'quaestionem habent'),
         ('C1.2.4', 'n0', 'Qui ex duobus', 'parentibus orirentur'), ('C1.3.17', 't', 'Nondum caesa', 'sine semine flores'),
         ('C1.6.8', 'n1', 'Tu protenus', 'artem illusus omittas'), ('C3.1.26', 'n1', 'Suevorum gens', 'sunt in venationibus'),
         ('C3.2.15', 'n0', 'Eliguntur in iisdem', 'auctoritas adsunt'), ('C3.2.15', 'n0', 'Quum bellum civitas', 'fides derogatur'),
         ('C4.1.7', 'n1', 'Δώδεκα', 'ἐγὼ αὐτός'), ('C4.1.23', 'n0', 'Una cum nostris', 'nostrorum praesentia'),
         ('C4.2.11', 'n0', 'Fidelis Deo propitio', 'amborum decrevit voluntas'), ('C6.2.11', 't', 'Ipse dominus', 'iniquom imperet, cogitabit'),
         ('C6.2.12', 't', 'Hic frangit ferulas', 'non mitior aula'), ('C6.3.1', 'n0', 'sobrii inter seria', 'victoriae exsolvant'),
         ('C6.3.23', 'n0', 'Mancipia monachis', 'libertatis otio potiantur'), ('C3.1.3', 't', 'maladie du pays', 'maladie du pays'),
         ('C1.6.7', 'n0', 'conditio furtiva', 'conditio furtiva'), ('C1.6.7', 'n0', 'actio rerum amotarum', 'actio rerum amotarum'),
         ('C6.3.1', 'n0', 'Aleam', 'Aleam')]
for k, (uid, part, s0, s1) in enumerate(SPANS):
    t = part_text(uid, part); assert t.count(s0) == 1 and t.count(s1) == 1, (uid, s0, s1)
    a = t.index(s0); b = t.index(s1) + len(s1); assert a < b
    lang = 'grc' if re.match(r'[Ͱ-Ͽἀ-῿]', s0) else 'fr' if s0 == 'maladie du pays' else 'la'
    out = [r for r in out if not (r['unit'] == uid and r['part'] == part and r['at'][0] < b and a < r['at'][1])]
    out.append({'id': 'm%d' % k, 'unit': uid, 'part': part, 'at': [a, b], 'lang': lang, 'text': t[a:b]})
# French runs
nfr = 0
for uid, u in U.items():
    if u['kind'] in ('title', 'contents'): continue
    parts = [('t', u['text'])] + [('n%d' % k, n['text']) for k, n in enumerate(u.get('notes', []))]
    for part, t in parts:
        for m in re.finditer(r'[^“”\[\]—]+', t):
            s = m.group(); a = m.start() + len(s) - len(s.lstrip()); s = s.strip().rstrip(',:;.').strip(); b = a + len(s)
            if len(re.findall(r"[A-Za-zÀ-ÿ]+", s)) < 5 or not french(s) or t[:a].count('“') <= t[:a].count('”'): continue
            if any(r['unit'] == uid and r['part'] == part and r['at'][0] < b and a < r['at'][1] for r in out): continue
            out.append({'id': 'f%d' % nfr, 'unit': uid, 'part': part, 'at': [a, b], 'lang': 'fr', 'text': s}); nfr += 1
order = {u: i for i, u in enumerate(U)}
out.sort(key=lambda r: (order[r['unit']], r['part'] != 't', r['part'], r['at'][0]))
for r in out:
    t = part_text(r['unit'], r['part']); a, b = r['at']
    r['text'] = t[a:b]; r['before'] = t[max(0, a - 150):a]; r['after'] = t[b:b + 300]
for f in glob.glob(D + '/in/g*'): os.remove(f)
B = [[]]; size = 0
for r in out:
    if len(B[-1]) >= 100 or size > 45000: B.append([]); size = 0
    B[-1].append(r); size += len(r['text']) + 450
LANG = {'la': ('Latin', 'LATIN'), 'grc': ('Greek', 'GREEK'), 'fr': ('French', 'FRENCH')}
for k, part in enumerate(B):
    txt = ['RUN %s | %s %s | %s\nBEFORE: ...%s\n%s: %s\nAFTER: %s...\n' % (r['id'], r['unit'], 'text' if r['part'] == 't' else 'note', LANG[r['lang']][0],
           r['before'], LANG[r['lang']][1], r['text'], r['after']) for r in part]
    open('%s/in/g%03d.txt' % (D, k), 'w').write('\n'.join(txt)); json.dump(part, open('%s/in/g%03d.json' % (D, k), 'w'), ensure_ascii=False)
import collections
print(len(R), 'runs found;', dropped, 'dropped;', joined, 'joined to the run before;', extended, 'ends carried to a quotation mark;',
      nfr, 'French runs;', len(SPANS), 'set by hand;', len(out), 'runs', dict(collections.Counter(r['lang'] for r in out)), 'in', len(B), 'batches')
