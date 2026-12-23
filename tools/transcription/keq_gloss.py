# The gloss batches of Kames's Principles of Equity (1778) for the translator (docs/HANDOFF_ENGLISH_OLL.md, step 5).
# Usage: python3 -I tools/transcription/keq_gloss.py work/kames_equity/gloss
# Runs tools/transcription/sys_gloss.py batches (the finder of Latin runs) and rewrites its batches (<dir>/in/gNNN.json and .txt):
#  - a run is extended word by word to the Latin words next to it, up to a stop (. ; : ? ! quotation marks, brackets, a dash) or a
#    word that is English (the vocabularies of sys_gloss.py: the Latin texts and the English layers of the collection);
#  - two runs of a unit part are joined where the words between them are Latin or names, with no dash or quotation mark between
#    (the finder cuts a quotation at its punctuation and at words it does not know);
#  - the runs in DROP go: titles of the Digest and of books used as references, names, English; TRIM cuts English words at a run's
#    edge, NARROW at either edge; ADD: spans read by hand, the whole of a quotation the finder cut.
# The translations come back as <dir>/out/gNNN.json (prompt tools/transcription/GLOSS_PROMPT_KEQ.md) and are merged by
# sys_gloss.py merge <dir> <date> --ed kames-equity-1778. In the .txt files a paragraph break of the text shows as " / ".
# Model: klt_gloss.py.
import collections, json, os, re, subprocess, sys, unicodedata

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from paths import ROOT, WORK
D = sys.argv[1]
ED = 'kames-equity-1778'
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
TRIM = ['maxim', 'styled', 'arrestment', 'adjudication', 'termed', 'called', 'restitution', 'ranking', 'urge', 'aliened', 'in apprisers',
        'in adjudgers', 'adjudgers', 'arrester', 'vender', 'candor and', 'A']   # English words at the start of a run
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
DROP = {('PD.2.5', 'n0', 'legem Aquiliam'), ('PD.5.2', 'n0', 'legem Aquiliam'), ('PD.5.3', 'n0', 'legem Aquiliam'),
        ('PD.5.11', 'n0', 'legem Aquiliam'), ('I1c1.5.3', 'n0', 'legem Aquiliam'), ('I1c4.8.5', 'n0', 'Ad legem Aquil'),
        ('Gl', 't', 'Propone'),   # the Scots law term the glossary explains
        ('I1c1.1.2', 'n0', 'De aqua'), ('I1c1.1.2', 'n1', 'De aqua'), ('I1c1.1.8', 'n0', 'De aqua'), ('I1c3.1.22', 'n0', 'fine, De aqua'),
        ('I1c1.2.4', 'n2', 'Si quadrupes pauperiem'), ('I1c1.3a2.2', 'n0', 'De pactis pignorum'), ('I1c3.2a3.6', 'n0', 'De lege Rhodia'),
        ('I1c4.3.6', 'n0', 'De liberis et posthumis'), ('I1c4.3.7', 'n1', 'De heredibus instituendis'), ('I1c4.4.9', 'n0', 'Actionibus empt'),
        ('I1c4.8.1', 'n0', 'De verborum obligationibus'), ('I1c5.1a3.5', 'n0', 'De hereditatis petitione'),
        ('I2c1.5', 'n1', 'De obligationibus et actionibus'), ('I2c1.7', 'n0', 'De servis exportandis'),
        ('I2c1.7', 'n0', 'Si mancipium ita fuerit'),   # titles of the Digest and the Code in the notes: references
        ('I1c9.5', 't', 'quondam obligor')}   # English with one Latin word
# Spans read by hand, from a start string to an end string (first occurrence in the part), each joined with the runs it overlaps:
# quotations and maxims the finder cut at a name, a short word or a word it does not know.
ADD = [('PD.5.2', 'n0', 'Si putator', 'aliquis transiturus sit', 'la'), ('PD.5.3', 't', 'Culpam autem esse', 'non esset provisum', 'la'),
       ('I1c1.5.2', 't', 'Item Labeo scribit', 'in aucupibus probandum', 'la'),
       ('I1c6.2.10', 't', 'Quod potior debet esse', 'de lucro captando', 'la'), ('Pr.7', 't', 'Potior debet esse', 'de lucro captando', 'la'),
       ('IIc4.5', 't', 'Frustra petis', 'restituturus', 'la'), ('Pr.8', 't', 'Frustra petis', 'restituturus', 'la'),
       ('IIc7.2', 't', 'Bonum publicum insigne', 'et amplians', 'la'), ('IIIc1.3', 't', 'Si quis a non domino', 'agere non potest', 'la'),
       ('IIIc1.8', 't', 'Consuluit senatus', 'naturaliter obligaverunt', 'la'),
       ('IIIc2.1', 't', 'Non solum res in stipulatum', 'aureos dare spondes', 'la'),
       ('IIIc4.12', 't', 'Quamvis debitor debitoris', 'solvendum decernet', 'la'),
       ('IIIc6.15', 't', 'Celsus, lib. 2.', 'omnes judicasse palam est', 'la'), ('IIIc8.4.1', 't', 'Mobilia non habent', 'sequelam', 'la')]
# English words at the edge of a run, read by hand: (unit, the run's text) -> the Latin inside it
NARROW = {('I1c8.2.2', 'cessio bonorum anno'): 'cessio bonorum', ('IIIc5.30', 'in pari passu'): 'pari passu',
          ('IIIc5.47', 'in pari passu'): 'pari passu', ('IIIc8.5.4', 'in rem suam, the cedent'): 'in rem suam',
          ('IIIc2.7', 'bona fide defendant'): 'bona fide'}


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
        if (uid, t[a:b]) in NARROW: k = t.index(NARROW[(uid, t[a:b])], a); a, b = k, k + len(NARROW[(uid, t[a:b])]); ntrim += 1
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
