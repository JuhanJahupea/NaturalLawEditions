# The gloss batches of Kames's Elements of Criticism (1785) for the translator (docs/HANDOFF_ENGLISH_OLL.md, step 5).
# Usage: python3 -I tools/transcription/kec_gloss.py work/kames_criticism/gloss [--show]
# The book quotes much verse and some prose in Latin, French and Italian, most of it set off in lines of its own (text.json para).
#  1. sys_gloss.py batches (the finder of Latin runs) gives the Latin runs of the text and the notes.
#  2. The quotations set off in lines: each line of a unit is scored as English, French, Latin or Italian (word frequencies of the
#     English, French and Latin texts of the collection; a list of Italian words); the lines that are not English, with no English
#     line, reference ("Virg. Georg. l. 1.") or name of a speaker or a poet ("Moliere.", "Guarini.") between them, make one run,
#     in the language of the greater score. LANG sets the language by hand where the score is wrong; DROPB drops a block.
#  3. A finder run inside or across a block goes (the block is the whole quotation). The other finder runs are extended word by word
#     to the Latin words next to them and joined where only Latin words stand between them (as klt_gloss.py); DROP removes titles,
#     names and English.
#  4. ADD: French, Italian and Latin in the prose and the notes, read by hand, each from a start string to an end string.
# The translations come back as <dir>/out/gNNN.json (prompt tools/transcription/GLOSS_PROMPT_KEC.md) and are merged by
# sys_gloss.py merge <dir> <date> --ed kames-criticism-1785. In the .txt files a line break of the text shows as " / ".
# --show: print the runs, for the reading by hand.
import collections, json, math, os, re, subprocess, sys, unicodedata

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from paths import ROOT, WORK
D = sys.argv[1]
ED = 'kames-criticism-1785'
SHOW = '--show' in sys.argv
subprocess.run([sys.executable, os.path.join(ROOT, 'tools', 'transcription', 'sys_gloss.py'), 'batches', D, '--ed', ED], check=True,
               stdout=subprocess.DEVNULL)
R = []
for f in sorted(os.listdir(os.path.join(D, 'in'))):
    if f.endswith('.json'): R += json.load(open(os.path.join(D, 'in', f), encoding='utf-8'))
    os.remove(os.path.join(D, 'in', f))
UL = json.load(open(os.path.join(ROOT, 'editions', ED, 'text.json'), encoding='utf-8'))['units']
U = {u['id']: u for u in UL}
SKIP = {'TitA', 'TitB', 'Cn', 'Ix'}   # title pages, contents, index


def part_text(uid, part):
    u = U[uid]
    return u['text'] if part == 't' else u['notes'][int(part[1:])]['text']


def fold(w):
    w = unicodedata.normalize('NFD', w.lower().replace('æ', 'ae').replace('œ', 'oe'))
    return ''.join(c for c in w if not unicodedata.combining(c))


def toks(s): return [fold(w) for w in re.findall(r'[A-Za-zÀ-ÿœæ]+', s)]


# word frequencies: Latin (work/latlib), French (the French editions), English (English editions of the collection)
V = {k: collections.Counter() for k in ('en', 'fr', 'la')}
for s in json.load(open(os.path.join(WORK, 'latlib', 'segments.json'), encoding='utf-8')): V['la'].update(toks(s['text']))
for k, eds in (('fr', ('vattel-1773', 'burlamaqui-1747', 'burlamaqui-droit-politique-1751', 'bayle-commentaire-1686')),
               ('en', ('hutcheson-system-1755', 'kames-essays-1779', 'turnbull-principles-1740', 'millar-ranks-1806', 'hutcheson-inquiry-1726'))):
    for ed in eds:
        for u in json.load(open(os.path.join(ROOT, 'editions', ed, 'text.json'), encoding='utf-8'))['units']: V[k].update(toks(u['text']))
N = {k: sum(v.values()) for k, v in V.items()}
IT = set('il lo gli la le di del della dello delle dei degli de che e è ed non per con mi ti ci si sono più ma io tu lui lei nel nella al '
         'alla ai a se come quel quella questo questa sì già ogni fra tra né cui mio mia miei suo sua suoi o da dal dalla un una uno ch '
         'anco cor amor mai altro altra poi pur così ancor sol fosse sia ho ha hai era fu son vo ben chi qual quale quando dove ove anch '
         'tutto tutti tutte cosa amore core cuore occhi volto pena morte vita alma alme cielo terra fiamma dolce bella bello'.split())


def score(s):
    """Log-likelihood of the line in each language, word by word (an unknown word: 3e-7; Italian: its list, or a word ending in a
    vowel)."""
    sc = dict.fromkeys(('en', 'fr', 'la', 'it'), 0.0)
    for w in toks(s):
        for k in ('en', 'fr', 'la'): sc[k] += math.log(V[k][w] / N[k] if V[k][w] else 3e-7)
        sc['it'] += math.log(0.01 if w in IT else 2e-6 if re.search(r'[aeiou]$', w) and not re.search(r'(ae|ue|oe)$', w) else 1e-8)
    if re.search(r'[āēīōūȳăĕĭŏŭ]', s): sc['en'] += 50   # English verse marked for quantity (Chapter XVIII)
    return sc


REF = re.compile(r'(\bact\b|\bsc\.|\bchant|\bcant[o.]|\bl\.\s*\d|\bb\.\s*\d|\bode\b|\bep\.|\bsat\.|\blib\.|\bcap\.|\bst\.\s*\d|'
                 r'\bv\.\s*\d|\bch\.\s*\d|\bbook\b|\d)', re.I)
# lines that name a poet, a play or a work after a quotation, or give a stage direction (read in the text)
NAMES = {'Aminta di Tasso.', 'Berni.', 'Bolingbroke.', 'Careless Husband.', 'Catullus.', 'Coriolanus.', 'Cowley.', 'De moribus Germanorum.',
         'Dryden.', 'Fingal.', '&c. Fingal.', 'Guardian.', 'Guarini.', 'Hamlet.', 'Hor.', 'Horat.', 'Ibid.', 'Indian Queen.', 'Iphigenie.',
         'Jane Shore.', 'Julius Caesar.', 'K. Henry VIII.', 'Lucret.', 'Malleville.', 'Maynard.', 'Merchant of Venice.', 'Metastasio.',
         'Milton.', 'Moliere.', 'Ovid.', 'Paradise Lost.', 'Parnell.', 'Plautus.', 'Pope.', 'Romeo and Juliet.', 'Sanazarius.',
         'Shakespear.', 'Southern.', 'Spectator.', 'Strephon and Chloe.', 'Swift.', 'Virgil.', 'Waller.', 'Henry V. Shakespear.',
         'Song of Solomon.', 'Strada de bello Belgico.', 'Pastor Fido.'}


def line_kind(s):
    if not toks(s): return 'n', None
    if REF.search(s) and len(toks(s)) <= 10: return 'r', None
    if s.strip() in NAMES or s.lstrip().startswith('['): return 'r', None
    sc = score(s); return max(sc, key=sc.get), sc


def blocks(u):
    t = u['text']; ps = [0] + u.get('para', []) + [len(t)]
    L = [(a, b) + line_kind(t[a:b]) for a, b in zip(ps, ps[1:]) if t[a:b].strip()]
    out = []; i = 0
    while i < len(L):
        if L[i][2] in ('en', 'n', 'r'): i += 1; continue
        j = i
        while j + 1 < len(L) and L[j + 1][2] not in ('en', 'r'): j += 1
        while L[j][2] == 'n': j -= 1
        sc = dict.fromkeys(('en', 'fr', 'la', 'it'), 0.0)
        for x in L[i:j + 1]:
            if x[3]:
                for k in sc: sc[k] += x[3][k]
        lg = max(('fr', 'it', 'la'), key=lambda k: sc[k]); a, b = L[i][0], L[j][1]
        while t[b - 1] == ' ': b -= 1
        out.append([a, b, lg, sc[lg] - sc['en'], len(toks(t[a:b]))])
        i = j + 1
    return out


# by hand, each read in context (the unit, the first words of the block or the run)
LANG = {('C22.7', 'Poco é funesta'): 'it', ('C18.s4.74', 'Ardito ti renda'): 'it'}   # Metastasio
DROPB = {('C20.s7.24', 'O Prince!'), ('C20.s7.28', 'Almeria. O Alphonso'), ('C21.26', 'Ezekiel.')}   # English verse, a reference
DROP = {   # finder runs: titles, names, references, English, and Latin words given as examples of metre
    ('C1.14', 't', 'ode, Plancus'), ('C2.p1s1.18', 'n1', 'Phrygia or Scythia'), ('C2.p4.26', 't', 'Pastor Fido'),
    ('C20.s1.17', 't', 'Pastor Fido'), ('C4.17', 'n0', 'Sappho’s ode'), ('C4.39', 't', 'Sejanus, Ben'), ('C10.12', 't', 'Cinna, Aemilia'),
    ('C16.7', 't', 'Cinna, Aemilia'), ('C18.s1.10', 'n0', 'De structura perfectae orationis'), ('C18.s3.20', 'n0', 'De structura orationis'),
    ('C18.s2.4', 't', 'tenet or rite'), ('C18.s4.77', 't', 'permanere, procurator'), ('C20.s1.8', 't', 'larum-bell'),
    ('C20.s3.2', 't', 'lance to lance'), ('C20.s7.19', 't', 'Ceres for corn'), ('C20.s7.22', 't', 'Black omen'),
    ('C21.24', 't', 'gloria Atheniensium')}
# spans by hand (unit, part, start, end, language): French and Italian in the prose and the notes, quotations the line blocks cut or
# ran together, Latin runs the finder cut short. A block or a finder run that a span overlaps goes.
ADD = [('C2.p4.23', 'n0', 'Si le Prince est joyeux', 'à propos de tout.', 'fr'),      # a French writer on the ballets
       ('C6.7', 'n0', 'le cœur humain', 'le cœur humain', 'fr'),                       # Maurice de Saxe
       ('C8.16', 't', 'Unumquodque eodem modo', 'colligatum est', 'la'),
       ('C8.23', 't', 'Mentre fan questi', 'sospirando fuore.', 'it'),                 # Tasso, the whole stanza
       ('C12.8', 't', 'Ah l’etourdie!', 'Ah l’etourdie!', 'fr'),                       # Congreve, Millamant
       ('C16.3', 'n1', 'Chez Racine tout est sentiment', 'de sa nation.', 'fr'),       # Rousseau
       ('C16.28', 'n0', 'Les mots mêmes d’amour', 'qu’on ne lit plus.', 'fr'),
       ('C16.31', 't', 'Que son nom soit beni.', 'Au de la de l’eternité.', 'fr'),     # Racine, Esther
       ('C18.s2.26', 't', 'Veni, vidi, vici.', 'Veni, vidi, vici.', 'la'), ('C18.s2.26', 't', 'Ite:', 'impellite remos.', 'la'),
       ('C18.s4.2', 't', 'Numerus in continuatione', 'nullus est', 'la'),
       ('C20.s6.3', 't', 'Totusque ille Horatii locus', 'dicit.', 'la'),               # Quintilian
       ('C20.s7.5', 't', 'Brevis esse laboro', 'obscurus fio', 'la'),
       ('C20.s7.24', 't', 'Et lepido quae sunt fucata', 'sonore', 'la'),
       ('C21.24', 'n0', 'Mais tout dort', 'et Neptune.', 'fr'),
       ('C21.30', 't', 'Prata canis', 'pruinis', 'la'), ('C21.30', 't', 'liquidos fontes', 'liquidos fontes', 'la'),
       ('C22.13', 'n0', 'En général il y a', 'sur leurs jambes.', 'fr')]              # Rousseau

runs = collections.defaultdict(list); nb = nd = nabs = 0
for uid, part, s, e, lang in ADD:
    t = part_text(uid, part); a = t.index(s); b = t.index(e, a) + len(e); runs[(uid, part)].append([a, b, lang, 'span'])
for u in UL:
    if u['div'] in SKIP: continue
    for a, b, lg, margin, n in blocks(u):
        s = u['text'][a:b]
        if any(s.startswith(x) for uid, x in DROPB if uid == u['id']): continue
        if n < 2 or margin < 0:
            if SHOW: print('skipped block', u['id'], lg, round(margin, 1), n, '|', s[:80])
            continue
        if any(x[0] < b and a < x[1] for x in runs[(u['id'], 't')]): continue   # a span by hand
        lg = next((l for (uid, x), l in LANG.items() if uid == u['id'] and s.startswith(x)), lg)
        runs[(u['id'], 't')].append([a, b, lg, 'block']); nb += 1
for r in R:
    if U[r['unit']]['div'] in SKIP or any(r['unit'] == u and r['part'] == p and r['text'].startswith(x) for u, p, x in DROP): nd += 1; continue
    a, b = r['at']
    if any(x[0] < b and a < x[1] for x in runs[(r['unit'], r['part'])] if x[3] in ('block', 'span')): nabs += 1; continue
    runs[(r['unit'], r['part'])].append([a, b, 'la', ''])


# extension and joins of the finder's Latin runs, as klt_gloss.py
def latin(w):
    parts = re.split(r'(?<=[a-zæœ])(?=[A-Z])', w)
    if len(parts) > 1: return all(latin(x) for x in parts)
    f = fold(w)
    return f not in ('a', 'an', 'is', 'his', 'at', 'me', 'tu', 'die', 'do', 'age') and V['la'][f] / N['la'] > 3 * (V['en'][f] + 1) / N['en']


def english(w):
    f = fold(w)
    return f not in ('a', 'an', 'is', 'his', 'at', 'me', 'tu', 'die', 'in', 'do', 'age') and V['en'][f] >= 2 and V['la'][f] / N['la'] < V['en'][f] / N['en']


END = {'in', 'et', 'a', 'ab', 'ad', 'de', 'ex', 'cum', 'per', 'pro', 'ut', 'si', 'sed', 'nec', 'aut', 'vel', 'an', 'is', 'quam', 'qui', 'quod'}
STOP = re.compile(r'[.;:?!“”"()\[\]—]')


def extend(t, a, b):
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


order = {u: i for i, u in enumerate(U)}
out = []; nj = 0
for (uid, part) in sorted(runs, key=lambda k: (order[k[0]], k[1] != 't', k[1])):
    t = part_text(uid, part)
    rs = sorted([list(extend(t, a, b)) + [lg, sp] if lg == 'la' and not sp else [a, b, lg, sp] for a, b, lg, sp in runs[(uid, part)]])
    J = []
    for a, b, lg, sp in rs:
        if J and J[-1][2] == lg and (a <= J[-1][1] or lg == 'la' and not sp and not J[-1][3] and latin_gap(t[J[-1][1]:a])):
            J[-1][1] = max(J[-1][1], b); nj += 1
        else: J.append([a, b, lg, sp])
    for a, b, lg, sp in J:
        s = t[a:b]; s2 = s.rstrip(' ,'); b -= len(s) - len(s2); s3 = s2.lstrip(' ,'); a += len(s2) - len(s3)
        out.append({'unit': uid, 'part': part, 'at': [a, b], 'lang': lg, 'text': t[a:b], 'before': t[max(0, a - 150):a], 'after': t[b:b + 300],
                    'how': sp or 'finder'})
for i, r in enumerate(out): r['id'] = 'r%d' % i
out = [dict({'id': r.pop('id')}, **r) for r in out]


def show(uid, part, a, b):
    """The text from a to b with " / " at the line breaks of the text (text.json para)."""
    if part != 't': return part_text(uid, part)[a:b]
    t = U[uid]['text']; br = [p for p in U[uid].get('para', []) if a < p < b]; s = ''; k = a
    for p in br: s += t[k:p] + (' / ' if not t[p - 1].isspace() else '/ '); k = p
    return s + t[k:b]


if SHOW:
    for r in out: print(r['id'], r['unit'], r['part'], r['lang'], r['how'], '|', show(r['unit'], r['part'], *r['at'])[:160])
B = [[]]; size = 0
for r in out:
    if len(B[-1]) >= 100 or size > 45000: B.append([]); size = 0
    B[-1].append(r); size += len(r['text']) + 450
LANG_NAME = {'la': 'Latin', 'fr': 'French', 'it': 'Italian'}
for k, part in enumerate(B):
    txt = []
    for r in part:
        a, b = r['at']; t = part_text(r['unit'], r['part'])
        txt.append('RUN %s | %s %s | %s\nBEFORE: ...%s\n%s: %s\nAFTER: %s...\n' % (
            r['id'], r['unit'], 'text' if r['part'] == 't' else 'note', LANG_NAME[r['lang']], show(r['unit'], r['part'], max(0, a - 150), a),
            LANG_NAME[r['lang']].upper(), show(r['unit'], r['part'], a, b), show(r['unit'], r['part'], b, min(len(t), b + 300))))
    with open(os.path.join(D, 'in', 'g%03d.txt' % k), 'w', encoding='utf-8') as f: f.write('\n'.join(txt))
    with open(os.path.join(D, 'in', 'g%03d.json' % k), 'w', encoding='utf-8') as f: json.dump(part, f, ensure_ascii=False)
print('finder runs', len(R), 'dropped', nd, 'inside a block or span', nabs, 'blocks', nb, 'added', len(ADD), 'joins', nj, 'runs', len(out),
      dict(collections.Counter(r['lang'] for r in out)), dict(collections.Counter(r['how'] for r in out)), 'batches', len(B),
      [len(b) for b in B], 'characters', sum(len(r['text']) for r in out))
