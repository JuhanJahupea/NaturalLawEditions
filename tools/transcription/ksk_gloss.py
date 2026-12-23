# The gloss batches of Kames's Sketches of the History of Man (1788) for the translator (docs/HANDOFF_ENGLISH_OLL.md, step 5).
# Usage: python3 -I tools/transcription/ksk_gloss.py work/kames_sketches/gloss
# Runs tools/transcription/sys_gloss.py batches (the finder of Latin runs) and rewrites its batches (<dir>/in/gNNN.json and .txt):
#  - a Latin run is extended word by word to the Latin words next to it, up to a stop (. ; : ? ! quotation marks, brackets, a dash)
#    or a word that is English; two runs of a unit part are joined where the words between them are Latin or names, with no dash or
#    quotation mark between (model: tools/transcription/klt_gloss.py);
#  - French runs: stretches of the text between stops in which three words or more, and half or more, are French words (frequent in
#    the French editions and corpora of the collection, rare in its English editions), titles of works cited left out; near
#    stretches are joined;
#  - the runs in DROP go: names and titles used as references, English, the imprints of the title pages; ADD: the Latin and
#    Italian the finders cut or miss, read by hand; TRIM: English words and names glued to a run (verse lines are printed without
#    a space at the line break).
# The translations come back as <dir>/out/gNNN.json (prompt tools/transcription/GLOSS_PROMPT_KSK.md) and are merged by
# sys_gloss.py merge <dir> <date> --ed kames-sketches-1788. In the .txt files a line break of the text shows as " / ".
import collections, json, os, re, subprocess, sys, unicodedata

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from paths import ROOT, WORK
D = sys.argv[1]
ED = 'kames-sketches-1788'
subprocess.run([sys.executable, os.path.join(ROOT, 'tools', 'transcription', 'sys_gloss.py'), 'batches', D, '--ed', ED], check=True)
R = []
for f in sorted(os.listdir(os.path.join(D, 'in'))):
    if f.endswith('.json'): R += json.load(open(os.path.join(D, 'in', f), encoding='utf-8'))
    os.remove(os.path.join(D, 'in', f))
U = {u['id']: u for u in json.load(open(os.path.join(ROOT, 'editions', ED, 'text.json'), encoding='utf-8'))['units']}


def part_text(uid, part):
    u = U[uid]
    return u['text'] if part == 't' else u['notes'][int(part[1:])]['text']


def fold(w):
    w = unicodedata.normalize('NFD', w.lower().replace('æ', 'ae').replace('œ', 'oe'))
    return ''.join(c for c in w if not unicodedata.combining(c)).replace('j', 'i').replace('v', 'u')


def words(t): return [fold(w) for w in re.findall(r'[A-Za-zÀ-ÿæœ]+', t)]


# the vocabularies: Latin and English as sys_gloss.py makes them; French from the French editions and corpora; English also from the
# English editions of the collection
lat, en, fr = collections.Counter(), collections.Counter(), collections.Counter()
for s in json.load(open(os.path.join(WORK, 'latlib', 'segments.json'), encoding='utf-8')): lat.update(words(s['text']))
for ed in ('pufendorf-de-officio-1673', 'carmichael-supplementa-1724', 'hutcheson-institutio-1745', 'grotius-de-jure-belli-1646',
           'heineccius-elementa-1738'):
    for u in json.load(open(os.path.join(ROOT, 'editions', ed, 'text.json'), encoding='utf-8'))['units']:
        lat.update(words(u.get('text', ''))); [lat.update(words(n['text'])) for n in u.get('notes', [])]
    for v in json.load(open(os.path.join(ROOT, 'editions', ed, 'layers', 'english.json'), encoding='utf-8'))['units'].values():
        en.update(words(' '.join(v.get('sents', [])))); en.update(words(' '.join(n for n in v.get('notes', []) if isinstance(n, str))))
for ed in ('vattel-1773', 'burlamaqui-1747', 'burlamaqui-droit-politique-1751', 'bayle-commentaire-1686'):
    for u in json.load(open(os.path.join(ROOT, 'editions', ed, 'text.json'), encoding='utf-8'))['units']:
        fr.update(words(u.get('text', ''))); [fr.update(words(n['text'])) for n in u.get('notes', [])]
for sig in ('GRO24', 'PUF34', 'DEV56'):
    for p in json.load(open(os.path.join(WORK, 'corpus', sig + '.json'), encoding='utf-8'))['pages']: fr.update(words(p['text']))
en2 = collections.Counter()
for ed in ('hutcheson-system-1755', 'turnbull-principles-1740', 'kames-essays-1779', 'kames-criticism-1785', 'fordyce-elements-1754', 'millar-ranks-1806'):
    for u in json.load(open(os.path.join(ROOT, 'editions', ed, 'text.json'), encoding='utf-8'))['units']:
        en2.update(words(u.get('text', ''))); [en2.update(words(n['text'])) for n in u.get('notes', [])]
AMBIG = {'a', 'an', 'is', 'his', 'at', 'me', 'tu', 'die', 'in', 'do', 'age'}


def latin(w):
    parts = re.split(r'(?<=[a-zæœ])(?=[A-Z])', w)   # two words joined at a line break of verse ("EurusFluctibus")
    if len(parts) > 1: return all(latin(x) for x in parts)
    f = fold(w)
    return f not in AMBIG - {'in'} and lat[f] >= 2 and lat[f] >= 2.5 * (en[f] + en2[f] / 20 + 1)


def english(w):
    f = fold(w)
    return f not in AMBIG and (en[f] >= 2 or en2[f] >= 20) and lat[f] < en[f] + 1


def french(w):
    f = fold(w)
    return fr[f] >= 5 and fr[f] >= 3 * (en2[f] / 10 + en[f] + 1)


END = {'in', 'et', 'a', 'ab', 'ad', 'de', 'ex', 'cum', 'per', 'pro', 'ut', 'si', 'sed', 'nec', 'aut', 'vel', 'an', 'is', 'quam', 'qui', 'quod'}
LATW = {'et', 'est', 'non', 'sed', 'ut', 'nec', 'neque', 'aut', 'vel', 'quod', 'quae', 'qui', 'cum', 'ac', 'atque', 'sunt', 'quam'}
STOP = re.compile(r'[.;:?!“”"()\[\]—]')


def unknown(w):
    """A word none of the vocabularies knows (a rare Latin form, a name), not in capitals (HORACE, VIRGIL)."""
    f = fold(w)
    return not w.isupper() and lat[f] < 2 and en[f] == 0 and en2[f] < 3 and fr[f] < 5


def latinish(w): return fold(w) in LATW or latin(w) or unknown(w)


def extend(t, a, b):
    """Extend a Latin run over the Latin words (and the words no vocabulary knows) next to it, up to a stop; then take off the
    English words and the dangling particles at its two ends."""
    while True:
        m = re.match(r'([\s,]*)([A-Za-zÀ-ÿæœ’\'-]+)', t[b:])
        if not m or STOP.search(m.group(1)) or not latinish(m.group(2)): break
        b += m.end()
    while True:
        m = re.search(r'([A-Za-zÀ-ÿæœ’\'-]+)([\s,]*)$', t[:a])
        if not m or STOP.search(m.group(2)) or not latinish(m.group(1)): break
        a = m.start()
    while True:
        m = re.search(r'[\s,]+([A-Za-z]+)$', t[a:b])
        if not m or not (m.group(1).lower() in END or (english(m.group(1)) and not latin(m.group(1)))): break
        b = a + m.start()
    while True:
        m = re.match(r'([A-Za-zÀ-ÿæœ’\'-]+)[\s,.]+(?=\S)', t[a:b])
        if not m or not english(m.group(1)) or latin(m.group(1)) or fold(m.group(1)) in LATW: break
        a += m.end()
    return a, b


def latin_gap(g):
    """The text between two Latin runs of a quotation: punctuation inside a sentence, Latin words or names; no quotation mark,
    bracket or dash, and no English word."""
    if len(g) > 160 or re.search(r'[“”"—\[\]]', g): return False
    return all(not english(w) for w in re.findall(r'[A-Za-zÀ-ÿæœ’\'-]+', g))


REF = re.compile(r'(\b(liv|lib|l|vol|tom|ch|chap|c|cap|p)\.)$')


def french_runs(t):
    """Stretches between quotation marks, brackets, dashes and sentence ends in which half the words or more, and three or more, are
    French, and a quarter or fewer are English; the titles of works cited (a stretch ending in "liv.", "vol.", "ch." and the like, or
    a short note that is a title only) are left out; stretches with only a short gap and no English word between them are joined."""
    out = []
    for m in re.finditer(r'[^“”"\[\]—.;:?!]+[.;:?!]*', t):
        s = m.group(); ws = [x for w in re.findall(r'[A-Za-zÀ-ÿæœ’\']+', s) for x in re.split(r'[’\']', w) if x]
        nf = sum(1 for w in ws if french(w)); ne = sum(1 for w in ws if english(w) and not french(w))
        nl = sum(1 for w in ws if latin(w) and not french(w))
        if nf < 3 or nf < 0.5 * len(ws) or ne > len(ws) // 4 or nl >= nf / 2: continue
        if REF.search(s.strip()) or (s.strip() == t.strip() and len(ws) < 8): continue
        a = m.start() + len(s) - len(s.lstrip()); b = m.end() - (len(s) - len(s.rstrip()))
        out.append([a, b])
    J = []
    for a, b in out:
        g = t[J[-1][1]:a] if J else ''
        if J and len(g) <= 40 and '[' not in g and not any(english(w) and not french(w) for w in re.findall(r'[A-Za-zÀ-ÿæœ]+', g)):
            J[-1][1] = b
        else: J.append([a, b])
    return J


# by hand (each read in context): (unit, part, the start of the run's text as the finder gives it)
DROP = {('Tit1', 't', 'EDINBURGH'), ('Tit2', 't', 'EDINBURGH'), ('Tit3', 't', 'EDINBURGH'), ('Tit4', 't', 'EDINBURGH'),
        ('PD.4', 't', 'In Arabia Felix'), ('PD.10', 't', 'Mammalia'), ('PD.10', 't', 'Primates'), ('PD.10', 't', 'Homo, Simia'),
        ('PD.33', 't', 'Lusitania mares'), ('I1.7', 'n2', 'Joannes Magnus'), ('I3.2', 'n0', 'Digest, De contrahenda'),
        ('I3.6', 'n0', 'Arabia Foelix'), ('I4.1.17', 't', 'Fabius Pictor'), ('I4.1.18', 'n0', 'Historia Romana'), ('I4.2.4', 't', 'Joannes Magnus'),
        ('I4.2.26', 't', 'Joannes Magnus'), ('I4.2.42', 't', 'Dares Phrygius'), ('I4.2.42', 't', 'Castor and Pollux'),
        ('I4.2.43', 't', 'Augustae Historiae'), ('I4.2.44', 't', 'Saxo Grammaticus'), ('I4.2.72', 't', 'Magna Graecia'),
        ('I4.2.76', 't', 'retia vulpem.In India'), ('I5.11', 'n1', 'Procopii Historia'), ('I5.25', 'n0', 'De patria potestate'),
        ('I5.38', 't', 'goddesses, Juno'), ('I5.58', 't', 'Heraclides Ponticus'), ('I5.84', 't', 'Lego'), ('I5.92', 'n2', 'Vita Agricolae'),
        ('I5.98', 'n0', 'Saxo Grammaticus'), ('I5.99', 't', 'Saxo Grammaticus'), ('I5.104', 't', 'Joannes Magnus'),
        ('I5.104', 'n2', 'Saxo Grammaticus'), ('I5.107', 't', 'Saxo Grammaticus'), ('I5.110', 't', 'Joannes Magnus'),
        ('I5.110', 't', 'Saxo Grammaticus'), ('I6.25', 't', 'Heraclides Ponticus'), ('I6.44', 'n0', 'Alexandri ab Alexandro'),
        ('II1.22', 'n3', 'Saxo Grammaticus'), ('II3.5', 'n0', 'legem Juliam'), ('II12.1', 't', 'rat, the mole'),
        ('III1.2.5', 't', 'Lima, ann'), ('III1.2.18', 't', 'Peine forte'), ('III1.2.18', 't', 'alias dictus'), ('III1.2.18', 't', 'Butcher, alias'),
        ('III1.2.18', 't', 'So gladium'), ('R1.1.5', 't', 'Ludovicus Vives'), ('R4.6.4', 't', 'Ludovicus Vives'),
        ('III2.P2.12', 'n0', 'Meursius de legibus'), ('III3.3s1.16', 't', 'Castor and Pollux'), ('III3.3s1.19', 't', 'numen of Minerva'),
        ('III3.3s2.3', 'n3', 'Minucius Foelix'), ('III3.3s2.37', 't', 'Pater Noster'), ('I5.33', 'n0', 'Européens dans les')}
# spans read by hand, from a start string to an end string (first occurrence in the part), each joined with the runs it overlaps
ADD = [('I4.2.66', 't', 'Noi ancora possiamo', 'nuova mirabili invenzioni', 'it'),
       ('Pref.2', 't', 'Homo sum', 'alienum puto', 'la'),
       ('PD.20', 't', 'Vobis auctoribus', 'capacesMortis', 'la'),
       ('I3.2', 'n0', 'Origo emendi', 'alterum pretium vocatur', 'la'),
       ('I4.2.69', 't', 'Priscis temporibus', 'Phidiasve fecerunt', 'la'),
       ('II1.38', 'n0', 'O felix Lapo', 'Deus optimus optime', 'la'),
       ('R4.2.4', 't', 'Barbara, Celarent', 'Bocardo, Ferison', 'la'),
       ('III3.2.11', 't', 'Mulciber in Trojam', 'Minerva suo', 'la'),
       ('III3.2.12', 't', 'Quare sic habete', 'addicit se socium', 'la'),
       ('III3.3s1.15', 'n3', 'Ecce si bos', 'varietatibus lubricum', 'la'),
       ('III3.3s1.34', 't', 'Credo quia', 'impossible est', 'la'),
       ('III3.3s2.3', 't', 'Hostias et victimas', 'qui justior', 'la'),
       ('III3.3s2.31', 't', 'Da veniam', 'si sciaris', 'la'),
       ('II3.12', 'n0', 'Has tantas', 'nulla religio', 'la'),
       ('III2.P2.13', 't', 'Sancimus, ibi', 'judicibus intimetur', 'la')]
# words a run is to lose at its start or end, read by hand: (unit, part, the run's text starts with, cut at the start, cut at the end)
TRIM = [('I4.2.9', 't', 'inscription, ', 'inscription, ', ''), ('I4.2.64', 't', 'prowess.', 'prowess.', ''),
        ('I5.51', 't', 'pro aris et focis, Hiero', '', ', Hiero'), ('II1.34', 't', 'Pater ipse', '', '.VIRGIL, Georg'),
        ('III3.1.2', 't', 'Lucretius,', 'Lucretius,', ''), ('III3.1.2', 't', 'Arbiter,', 'Arbiter,', ''),
        ('III3.2.3', 't', 'manet alta', '', '.Juno'), ('S3.6', 't', 'commissioner ', 'commissioner ', ''),
        ('S3.6', 't', 'Sterling ', 'Sterling ', '')]


def dropped(r):
    return any(r['unit'] == u and r['part'] == p and r['text'].startswith(x) for u, p, x in DROP)


runs = collections.defaultdict(list); nd = 0
for r in R:
    if dropped(r): nd += 1; continue
    runs[(r['unit'], r['part'])].append([r['at'][0], r['at'][1], r['lang'], 0])
nfr = 0
for uid, u in U.items():
    if uid.startswith('Tit') or uid == 'Cn': continue
    for part in ['t'] + ['n%d' % k for k in range(len(u.get('notes', [])))]:
        for a, b in french_runs(part_text(uid, part)):
            runs[(uid, part)].append([a, b, 'fr', 1]); nfr += 1
missing = []
for uid, part, s, e, lang in ADD:
    t = part_text(uid, part)
    if s not in t or e not in t: missing.append((uid, s)); continue
    a = t.index(s); b = t.index(e, a) + len(e); runs[(uid, part)].append([a, b, lang, 2])
assert not missing, missing
order = {u: i for i, u in enumerate(U)}
out = []; nj = 0; ntr = 0
for (uid, part) in sorted(runs, key=lambda k: (order[k[0]], k[1] != 't', k[1])):
    t = part_text(uid, part)
    # each run: [a, b, language, rank]; rank 0 the Latin finder (extended), 1 a French stretch, 2 a span read by hand
    rs = sorted([list(extend(t, a, b)) + [lg, rk] if rk == 0 else [a, b, lg, rk] for a, b, lg, rk in runs[(uid, part)]])
    J = []
    for a, b, lg, rk in rs:
        if J and a <= J[-1][1]:
            if rk > J[-1][3]: J[-1][2:] = [lg, rk]      # the language of the higher rank holds
            J[-1][1] = max(J[-1][1], b); nj += 1
        elif J and J[-1][2] == lg == 'la' and latin_gap(t[J[-1][1]:a]):
            J[-1][1] = max(J[-1][1], b); nj += 1
        else: J.append([a, b, lg, rk])
    J = [x[:3] for x in J]
    for a, b, lg in J:
        for u2, p2, st, cut_a, cut_b in TRIM:
            if (u2, p2) == (uid, part) and t[a:b].startswith(st):
                assert t[a:a + len(cut_a)] == cut_a and t[b - len(cut_b):b] == cut_b, (uid, st); a += len(cut_a); b -= len(cut_b); ntr += 1
        s = t[a:b]; s2 = s.rstrip(' ,'); b -= len(s) - len(s2); s3 = s2.lstrip(' ,'); a += len(s2) - len(s3)
        out.append({'unit': uid, 'part': part, 'at': [a, b], 'lang': lg, 'text': t[a:b], 'before': t[max(0, a - 150):a], 'after': t[b:b + 300]})
for i, r in enumerate(out): r['id'] = 'r%d' % i
out = [dict({'id': r.pop('id')}, **r) for r in out]


def show(uid, part, a, b):
    """The text from a to b with " / " at the line breaks of the text (text.json para)."""
    u = U[uid]; t = part_text(uid, part)
    paras = u.get('para', []) if part == 't' else u['notes'][int(part[1:])].get('para', [])
    br = [p for p in paras if a < p < b]; s = ''; k = a
    for p in br: s += t[k:p] + (' / ' if not t[p - 1].isspace() else '/ '); k = p
    return s + t[k:b]


B = [[]]; size = 0
for r in out:
    if len(B[-1]) >= 100 or size > 45000: B.append([]); size = 0
    B[-1].append(r); size += len(r['text']) + 450
LANG = {'la': 'Latin', 'fr': 'French', 'it': 'Italian', 'grc': 'Greek'}
for k, part in enumerate(B):
    txt = []
    for r in part:
        a, b = r['at']; t = part_text(r['unit'], r['part'])
        txt.append('RUN %s | %s %s | %s\nBEFORE: ...%s\n%s: %s\nAFTER: %s...\n' % (
            r['id'], r['unit'], 'text' if r['part'] == 't' else 'note', LANG[r['lang']], show(r['unit'], r['part'], max(0, a - 150), a),
            LANG[r['lang']].upper(), show(r['unit'], r['part'], a, b), show(r['unit'], r['part'], b, min(len(t), b + 300))))
    with open(os.path.join(D, 'in', 'g%03d.txt' % k), 'w', encoding='utf-8') as f: f.write('\n'.join(txt))
    with open(os.path.join(D, 'in', 'g%03d.json' % k), 'w', encoding='utf-8') as f: json.dump(part, f, ensure_ascii=False)
print('finder runs', len(R), 'dropped', nd, 'French stretches', nfr, 'joins', nj, 'trimmed', ntr, 'runs', len(out), dict(collections.Counter(r['lang'] for r in out)),
      'batches', len(B), [len(b) for b in B], 'characters', sum(len(r['text']) for r in out))
