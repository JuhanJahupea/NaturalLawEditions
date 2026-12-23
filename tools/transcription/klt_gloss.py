# The gloss batches of the Kames Historical Law-Tracts (1792) for the translator (docs/HANDOFF_ENGLISH_OLL.md, step 5).
# Usage: python3 -I tools/transcription/klt_gloss.py work/kames_tracts/gloss
# Runs tools/transcription/sys_gloss.py batches (the finder of Latin runs) and rewrites its batches (<dir>/in/gNNN.json and .txt):
#  - a run is extended word by word to the Latin words next to it, up to a stop (. ; : ? ! quotation marks, brackets, a dash) or a
#    word that is English (the vocabularies of sys_gloss.py: the Latin texts and the English layers of the collection);
#  - two runs of a unit part are joined where the words between them are Latin or names, with no dash or quotation mark between
#    (the finder cuts a quotation at its punctuation and at words it does not know);
#  - the runs in DROP go: titles and names used as references, Scots, English; TRIM cuts English or Scots words at a run's edge;
#  - ADD: the French of Racine in Tract I (Andromaque IV.3), a run of its own.
# The translations come back as <dir>/out/gNNN.json (prompt tools/transcription/GLOSS_PROMPT_KLT.md) and are merged by
# sys_gloss.py merge <dir> <date> --ed kames-law-tracts-1792. In the .txt files a line break of the text shows as " / ".
import collections, json, os, re, subprocess, sys, unicodedata

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from paths import ROOT, WORK
D = sys.argv[1]
ED = 'kames-law-tracts-1792'
subprocess.run([sys.executable, os.path.join(ROOT, 'tools', 'transcription', 'sys_gloss.py'), 'batches', D, '--ed', ED], check=True)
R = []
for f in sorted(os.listdir(os.path.join(D, 'in'))):
    if f.endswith('.json'): R += json.load(open(os.path.join(D, 'in', f), encoding='utf-8'))
    os.remove(os.path.join(D, 'in', f))
U = {u['id']: u for u in json.load(open(os.path.join(ROOT, 'editions', ED, 'text.json'), encoding='utf-8'))['units']}


def part_text(uid, part):
    u = U[uid]
    return u['text'] if part == 't' else u['notes'][int(part[1:])]['text']


# the vocabularies, as sys_gloss.py makes them
def fold(w):
    w = unicodedata.normalize('NFD', w.lower().replace('æ', 'ae').replace('œ', 'oe'))
    return ''.join(c for c in w if not unicodedata.combining(c)).replace('j', 'i').replace('v', 'u')


def words(t): return [fold(w) for w in re.findall(r'[A-Za-zÀ-ÿæœ]+', t)]


lat, en = collections.Counter(), collections.Counter()
for s in json.load(open(os.path.join(WORK, 'latlib', 'segments.json'), encoding='utf-8')): lat.update(words(s['text']))
for ed in ('pufendorf-de-officio-1673', 'carmichael-supplementa-1724', 'hutcheson-institutio-1745', 'grotius-de-jure-belli-1646',
           'heineccius-elementa-1738'):
    for u in json.load(open(os.path.join(ROOT, 'editions', ed, 'text.json'), encoding='utf-8'))['units']:
        lat.update(words(u.get('text', ''))); [lat.update(words(n['text'])) for n in u.get('notes', [])]
    for v in json.load(open(os.path.join(ROOT, 'editions', ed, 'layers', 'english.json'), encoding='utf-8'))['units'].values():
        en.update(words(' '.join(v.get('sents', [])))); en.update(words(' '.join(n for n in v.get('notes', []) if isinstance(n, str))))
TRIM = ['brieve', 'maxim', 'styled', 'arrestment', 'adjudication']   # English or Scots words at the start of a run
SCOTS = {'and', 'of', 'the', 'to', 'all', 'thir', 'quhilk', 'zeir', 'sundrie', 'pointis', 'partis', 'clausis', 'thairof', 'be', 'or',
         'brieve', 'maxim', 'styled', 'arrestment', 'adjudication', 'writ', 'statute', 'chap', 'cap', 'tit', 'lib', 'p', 'l', 'c', 'vol'}


AMBIG = {'a', 'an', 'is', 'his', 'at', 'me', 'tu', 'die', 'in', 'do', 'age'}   # words of both languages


def latin(w):
    """A word that may extend a run: frequent in the Latin texts, rare in the English ones."""
    parts = re.split(r'(?<=[a-zæœ])(?=[A-Z])', w)   # two words joined at a line break of verse ("EurusFluctibus")
    if len(parts) > 1: return all(latin(x) for x in parts)
    f = fold(w)
    return f not in SCOTS and f not in AMBIG - {'in'} and lat[f] >= 2 and lat[f] >= 2.5 * (en[f] + 1)


def english(w):
    """A word that keeps two runs apart: frequent in the English texts, rare in the Latin ones (names and unknown words are not)."""
    f = fold(w)
    if f in SCOTS: return True
    return f not in AMBIG and en[f] >= 2 and lat[f] < en[f] + 1


END = {'in', 'et', 'a', 'ab', 'ad', 'de', 'ex', 'cum', 'per', 'pro', 'ut', 'si', 'sed', 'nec', 'aut', 'vel', 'an', 'is', 'quam', 'qui', 'quod'}
STOP = re.compile(r'[.;:?!“”"()\[\]—]')


def extend(t, a, b):
    """Extend [a, b) word by word over Latin words, up to a stop or a word that is not plainly Latin; a run does not end on a
    preposition or a conjunction."""
    while True:
        m = re.match(r'([\s,]*)([A-Za-zÀ-ÿæœ’\'-]+)', t[b:])
        if not m or STOP.search(m.group(1)) or not latin(m.group(2)): break
        b += m.end()
    while True:
        m = re.search(r'([A-Za-zÀ-ÿæœ’\'-]+)([\s,]*)$', t[:a])
        if not m or STOP.search(m.group(2)) or not latin(m.group(1)): break
        a = m.start()
    while True:
        m = re.search(r'[\s,]+([A-Za-z]+)$', t[a:b])
        if not m or m.group(1).lower() not in END: break
        b = a + m.start()
    return a, b


def latin_gap(g):
    if len(g) > 160 or re.search(r'[“”"—\[\]]', g): return False
    return all(not english(w) for w in re.findall(r'[A-Za-zÀ-ÿæœ’\'-]+', g))


# by hand (each read in context): (unit, part, the run's text as the finder gives it, or its start)
DROP = {
    ('T1.11', 'n1', 'Si quadrupes pauperiem fecisse dicatur'),   # the title of Digest 9.1, a reference
    ('T1.53', 'n0', 'Judicia civitatis'), ('T2.9', 'n0', 'Curia quatuor'), ('T3.26', 'n0', 'De inoff test'),
    ('T3.5', 'n4', 'metusque caus'), ('T7.32', 'n4', 'agi oporteat'), ('T8.14', 'n0', 'Skene, voce Breve de recto'),
    ('T14.10', 'n0', 'Diplomata Scotiae'), ('T14.10', 'n1', 'Glossary, voce Auxilium'), ('T3.14', 'n0', 'Janus Anglorum'),
    ('T5.4', 'n0', 'Selden’s Janus Anglorum'), ('T3.23', 'n2', 'Heineccii Antiquitates Romanae'),
    ('T2.3', 'n0', 'Bacchus and Urania'), ('T2.19', 't', 'Regiam Majestatem'), ('T12.26', 't', 'Regiam Majestatem'),
    ('T13.5', 't', 'Regiam Majestatem'), ('T10.3', 't', 'Magna Charta'), ('T10.9', 't', 'Magna Charta'),
    ('T3.35', 't', 'Quia emptores terrarum'), ('T3.48', 't', 'Quia emptores terrarum'), ('T3.49', 't', 'donis conditionalibus'),
    ('T6.4', 't', 'donis conditionalibus'), ('T1.10', 't', 'même encor'), ('T1.10', 't', 'coups bien plus'),
    ('App.1.1', 't', 'occasiones of actiones'), ('App.9.1', 't', 'sundrie pointis'), ('App.9.2', 't', 'pointis partis'),
}
DROP |= {('T14.22', 't', 'date anno 1506'), ('T12.5', 't', 'familia of different stirpes')}
# Spans read by hand, from a start string to an end string (first occurrence in the part), each joined with the runs it overlaps:
# Latin quotations the finder cut at a name, a number, or a word it does not know, and the
# Latin documents of the Appendix, each whole (Number VII in two parts, around the Scots letter it confirms).
ADD = [('T1.10', 't', 'CLEONE.', 'que c’est moi qui le tue.', 'fr'),   # Racine, Andromaque IV.3: the whole unit
       ('T1.14', 't', 'Sancimus', 'intimetur', 'la'), ('T5.1', 't', 'Feudum est jus', 'exhibeat', 'la'),
       ('T14.22', 't', 'Valent nunc L. 20', 'pacis 20 merks', 'la'),
       ('T1.22', 't', 'At tu, nauta', 'te sospite', 'la'), ('T3.5', 'n4', 'Quomodo igitur', 'Nodus hic indissolubilis est', 'la'),
       ('T3.16', 'n0', 'Heredes tamen', 'Et nullum testamentum', 'la'), ('T3.26', 't', 'Pater-familias uti', 'ita jus esto', 'la'),
       ('T7.27', 't', 'quia spoliatus', 'restituendus', 'la'), ('T8.2', 'n1', 'Quum bellum', 'controversiasque minuunt', 'la'),
       ('T8.12', 't', 'Quod placita de catallis', 'placitari non debent', 'la'), ('T9.3', 't', 'Etiam absente', 'pronunciaturum', 'la'),
       ('T9.16', 't', 'Is, qui in reatu', 'morte crimine liberatur', 'la'), ('T12.4', 't', 'certantes de damno', 'evitando', 'la'),
       ('T12.33', 't', 'certantes de damno', 'evitando', 'la'), ('T13.8', 't', 'in rem singularem', 'singularem', 'la'),
       ('T13.8', 't', 'heredes cum beneficio', 'inventarii', 'la'), ('T14.3', 't', 'Rex dilect.', 'et hoc breve', 'la'),
       ('T14.11', 't', 'tam infra burgos', 'quam extra', 'la'), ('T14.15', 't', 'Item dicunt', 'valent per annum 12 l', 'la'),
       ('T14.15', 't', 'Et dictae terrae valebant', 'L. 10 : 13 : 7', 'la'), ('T14.15', 'n0', 'Quod terra de Kilravock', 'per annum 12 lib', 'la'),
       ('T14.18', 't', 'Qui jurati', '100 solidos', 'la'), ('T14.19', 't', 'Valent per annum L. 33', 'valuerunt L. 10', 'la'),
       ('T14.19', 't', 'Valent nunc per annum 20 merks', 'tempore pacis L. 10', 'la'),
       ('T14.22', 't', 'Terrae de Pittarow', 'tempore pacis 2 merks', 'la'), ('T14.22', 't', 'Valent nunc 50 merks', 'tempore pacis L. 4', 'la'),
       ('App.2.1', 't', 'In Dei nomine', 'et rogatis', 'la'), ('App.2.2', 't', 'Et ego Jacobus', 'testimonium premissorum', 'la'),
       ('App.3.1', 't', 'Omnibus hanc cartam', 'et multis aliis', 'la'), ('App.5.1', 't', 'Hoc est transcriptum', 'vicesimo septimo', 'la'),
       ('App.6.1', 't', '22 Martii', 'in trono justiciae', 'la'), ('App.6.2', 't', 'Accusatio super', 'ut sequitur', 'la'),
       ('App.6.3', 't', 'Quae assisa', 'suprascripta et consueta', 'la'), ('App.7.1', 't', 'Jacobus, Dei gratia', 'sub hac forma', 'la'),
       ('App.7.1', 't', 'Quamquidem literam', 'decimo quarto', 'la'), ('App.10.1', 't', 'Jacobus, &c. Quia', 'infra septennium', 'la'),
       ('App.11.1', 't', 'Maria, &c. omnibus', 'Virtute quarum', 'la')]


def dropped(r):
    return any(r['unit'] == u and r['part'] == p and r['text'].startswith(x) for u, p, x in DROP)


runs = collections.defaultdict(list); nd = 0
for r in R:
    if dropped(r): nd += 1; continue
    runs[(r['unit'], r['part'])].append([r['at'][0], r['at'][1], r['lang'], ''])
for uid, part, s, e, lang in ADD:
    t = part_text(uid, part); a = t.index(s); b = t.index(e, a) + len(e); runs[(uid, part)].append([a, b, lang, 'span'])
order = {u: i for i, u in enumerate(U)}
out = []; nj = 0; ntrim = 0
for (uid, part) in sorted(runs, key=lambda k: (order[k[0]], k[1] != 't', k[1])):
    t = part_text(uid, part); rs = sorted(runs[(uid, part)])
    rs = sorted([list(extend(t, a, b)) + [lg] if lg == 'la' and not sp else [a, b, lg] for a, b, lg, sp in rs])
    J = []
    for a, b, lg in rs:
        if J and J[-1][2] == lg and (a <= J[-1][1] or lg == 'la' and latin_gap(t[J[-1][1]:a])):
            J[-1][1] = max(J[-1][1], b); nj += 1
        else: J.append([a, b, lg])
    for a, b, lg in J:
        m = re.match(r'(?:(?:%s)\b[\s,]*)+' % '|'.join(TRIM), t[a:b])
        if m and lg == 'la': a += m.end(); ntrim += 1
        s = t[a:b]; s2 = s.rstrip(' ,'); b -= len(s) - len(s2); s3 = s2.lstrip(' ,'); a += len(s2) - len(s3)
        out.append({'unit': uid, 'part': part, 'at': [a, b], 'lang': lg, 'text': t[a:b], 'before': t[max(0, a - 150):a], 'after': t[b:b + 300]})
for i, r in enumerate(out): r['id'] = 'r%d' % i
out = [dict({'id': r.pop('id')}, **r) for r in out]


def show(uid, part, a, b):
    """The text from a to b with " / " at the line breaks of the text (text.json para)."""
    if part != 't': return part_text(uid, part)[a:b]
    t = U[uid]['text']; br = [p for p in U[uid].get('para', []) if a < p < b]; s = ''; k = a
    for p in br: s += t[k:p] + (' / ' if not t[p - 1].isspace() else '/ '); k = p
    return s + t[k:b]


B = [[]]; size = 0
for r in out:
    if len(B[-1]) >= 100 or size > 45000: B.append([]); size = 0
    B[-1].append(r); size += len(r['text']) + 450
LANG = {'la': 'Latin', 'fr': 'French', 'grc': 'Greek'}
for k, part in enumerate(B):
    txt = []
    for r in part:
        a, b = r['at']; t = part_text(r['unit'], r['part'])
        txt.append('RUN %s | %s %s | %s\nBEFORE: ...%s\n%s: %s\nAFTER: %s...\n' % (
            r['id'], r['unit'], 'text' if r['part'] == 't' else 'note', LANG[r['lang']], show(r['unit'], r['part'], max(0, a - 150), a),
            LANG[r['lang']].upper(), show(r['unit'], r['part'], a, b), show(r['unit'], r['part'], b, min(len(t), b + 300))))
    with open(os.path.join(D, 'in', 'g%03d.txt' % k), 'w', encoding='utf-8') as f: f.write('\n'.join(txt))
    with open(os.path.join(D, 'in', 'g%03d.json' % k), 'w', encoding='utf-8') as f: json.dump(part, f, ensure_ascii=False)
print('finder runs', len(R), 'dropped', nd, 'joins', nj, 'trimmed', ntrim, 'runs', len(out), dict(collections.Counter(r['lang'] for r in out)),
      'batches', len(B), [len(b) for b in B], 'characters', sum(len(r['text']) for r in out))
