# fix_car24.py [--write]: corrections to the page files of Carmichael's Pufendorf (Edinburgh 1724; work/tr/CAR24). Without
# --write it lists them. A correction already made is skipped.
#  - Typing slips: Cyrillic look-alike letters, dotless ı, "sſ" for "ſſ", soft hyphens, stray combining strokes, a double space inside a line.
#  - Round s for long s in words the readers set by habit (posterior, perniciosus, inclusus): the print has ſ.
#  - The catchword set again as the last line of the body (with or without the signature before it): the line goes. The test is
#    that the next page begins with the same word. Where the catch was left empty, the line becomes the catch.
#  - The catchword of the small type set as the last line of the last observation: the line goes, where the next page's small
#    type opens with that word as a continuation.
#  - A marker left at the end of a body, with no text after it: it goes if the next page opens with it, else it moves there.
#  - Observation marks: the number in brackets that opens the text ("§ XIV. (1) …" → "1"); a § heading with no number → "".
#  - Italics: a closing tag with no opening tag in the first line of a field (a span carried over from the previous page) gets
#    an opening tag at the start; elsewhere it goes. An opening tag left open at the end of a field is closed.
#  - FIXES: single corrections, each with its reason.
#  - MOVES: small type (observations) that a reader set in the body; found by the collation against 1673
#    (tools/transcription/car_collate.py). The lines from the given words on become an observation.
import os, re, sys, json, glob, collections
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from paths import WORK
from qc_car24 import norm
WRITE = '--write' in sys.argv
CYR = str.maketrans('оаесрхіѕјмОАЕСРХМ', 'oaecpxisjmOAECPXM')
FIXES = [   # (scan, field, old, new, why)
    (25, 'body', '<<P>>\n<<§ 1>>\nNI receptus', '<<P>>\nNI receptus', 'the preface opens unnumbered; § I. is printed on p. 27'),
    (158, 'body', 'de-\nfiis', 'de-\nſiis', "reader's slip (ſ)"),
    (75, 'notes', '[?]romulgata', 'promulgata', "reader's report: the p is legible"),
    (333, 'body', 'conſundendi', 'confundendi', "reader's report of a slip"),
    (361, 'body', '<<LIBER 2>>\n', '', 'the book marker stays on the first text page (363), as for book I'),
    (372, 'body', 'liās', 'lias', "reader's report of a slip"),
    (406, 'notes', 'eaſdemque Jura, eaſdemque', 'eadem Jura, eaſdemque', "reader's report of a slip"),
    (160, 'body', '<<§ 3>>\nIII. Cum autem', '<<CAPUT 5>>\n<<§ 3>>\nIII. Cum autem', 'chapter V resumes after Supplement III (a repeated CAPUT marker resumes the chapter)'),
    (180, 'body', 'XIX. Quanquam aliàs', '<<§ 19>>\nXIX. Quanquam aliàs', 'the § marker was left out'),
    (171, 'body', '\nK 2 <i>diore</i>', '', 'the signature and catchword set as the last line'),
    (171, 'catch', 'modiore', 'diore', 'the catchword as printed (p. 172 opens "diore")'),
    (427, 'notes', 'omni-\nnum', 'omni-', 'the catchword "um" (p. 374 opens "um trium"), misread "num"'),
]
P = {int(os.path.basename(f)[1:5]): json.load(open(f)) for f in sorted(glob.glob(WORK + '/tr/CAR24/s*.json'))}
counts = collections.Counter(); log = []; changed = set()
strip = lambda t: re.sub(r'<[^>]+>', '', t).strip()
first_word = lambda t: (re.sub(r'<<[^>]+>>|<[^>]+>', ' ', t).split() or [''])[0]
fold = lambda w: norm(re.sub(r'[^\wſæœ]', '', w))
ROUND = re.compile(r'\b(poſ?)?(?:poſteri|perniciosi|pernicios|inclus)\w*')


def clean(t):
    t0 = t
    if re.search('[оаесрхіѕјмОАЕСРХМ]', t): t = t.translate(CYR); counts['Cyrillic'] += 1
    if 'ı' in t: t = t.replace('ı', 'i'); counts['dotless i'] += 1
    if '­' in t: t = t.replace('­', ''); counts['soft hyphen'] += 1
    t = re.sub('[̵-̸]', '', t)
    t = re.sub(r'(?<=\S)  +(?=\S)', ' ', t)
    if 'sſ' in t: counts['sſ'] += t.count('sſ'); t = t.replace('sſ', 'ſſ')
    t2 = re.sub(r'\b(po|perni|inclu)s(?=(?:teri|cios|s?[aeiou]))', lambda m: m.group(1) + 'ſ', t)
    if t2 != t: counts['round s'] += len(re.findall(r'\b(po|perni|inclu)s(?=(?:teri|cios|s?[aeiou]))', t)); t = t2
    return t


def italics(t):
    out = []; depth = 0; pos = 0; first_nl = t.find('\n') if '\n' in t else len(t); pre = False
    for m in re.finditer(r'</?i>', t):
        out.append(t[pos:m.start()]); pos = m.end()
        if m.group(0) == '<i>': depth += 1; out.append('<i>')
        elif depth: depth -= 1; out.append('</i>')
        elif m.start() < first_nl and not pre and not ''.join(out).count('<i>'): pre = True; out.append('</i>'); counts['italic carried over'] += 1
        else: counts['stray </i>'] += 1
    out.append(t[pos:])
    s = ''.join(out)
    if pre: s = '<i>' + s
    if depth: s = s.rstrip('\n') + '</i>' * depth; counts['italic closed'] += 1
    return s


for s, p in P.items():
    before = json.dumps(p, ensure_ascii=False)
    p['body'] = italics(clean(p.get('body', '')))
    for n in p.get('notes', []):
        n['text'] = italics(clean(n['text']))
        m = re.match(r'\s*(?:§+\.?\s*(?:(?:[IVXLC]+|Ult)\.?\s*)+)?\((\d+)\)', n['text'])
        mk = m.group(1) if m else ('' if re.match(r'\s*§', n['text']) else n.get('mark', ''))
        if mk != n.get('mark', ''): log.append((s, 'mark', repr(n.get('mark')), '->', repr(mk), n['text'][:30])); n['mark'] = mk; counts['mark'] += 1
    q = P.get(s + 1)
    nxt = first_word(q['body']) if q else ''
    # catchword (and signature) set as the last line of the body
    L = p['body'].rstrip('\n').split('\n')
    c = strip(p.get('catch', '')); sig = p.get('sig', '').strip()
    if len(L) > 1 and c and not L[-1].startswith('<<'):
        last = strip(L[-1])
        if sig and last.startswith(sig + ' '): last = last[len(sig):].strip()
        if last == c and nxt and fold(nxt).startswith(fold(c.split()[0]).rstrip('-')[:4]):
            L.pop(); p['body'] = '\n'.join(L); counts['catchword in body'] += 1
    # a catchword set as the last line of the body with the catch left empty
    L = p['body'].rstrip('\n').split('\n')
    if len(L) > 1 and not c and not L[-1].startswith('<<') and len(strip(L[-1]).split()) == 1 and nxt:
        last = strip(L[-1])
        if fold(nxt).startswith(fold(last).rstrip('-')) and len(fold(last)) >= 2:
            p['catch'] = last; L.pop(); p['body'] = '\n'.join(L); counts['catchword in body, catch empty'] += 1; log.append((s, 'catch from body', last))
    # marker at the end of the body
    L = p['body'].rstrip('\n').split('\n')
    if len(L) > 1 and re.fullmatch(r'<<[^>]+>>', L[-1].strip()) and q:
        mk = L.pop().strip(); p['body'] = '\n'.join(L); counts['trailing marker'] += 1
        if not q['body'].lstrip().startswith(mk): q['body'] = mk + '\n' + q['body']; changed.add(s + 1); log.append((s, 'marker moved', mk))
    # catchword of the small type set as the last line of the last observation
    if p.get('notes') and q and q.get('notes') and q['notes'][0].get('mark') == '+':
        NL = p['notes'][-1]['text'].rstrip('\n').split('\n')
        last = strip(NL[-1]); fw = strip(q['notes'][0]['text']).split()
        if len(NL) > 1 and len(last.split()) == 1 and fw and fold(fw[0]).startswith(fold(last).rstrip('-')):
            NL.pop(); p['notes'][-1]['text'] = '\n'.join(NL); counts['note catchword'] += 1
    if json.dumps(p, ensure_ascii=False) != before: changed.add(s)
for s, field, old, new, why in FIXES:
    p = P.get(s)
    if not p: continue
    if field == 'notes':
        hit = [n for n in p['notes'] if old in n['text'] and not (old in new and new in n['text'])]
        if not hit: log.append((s, 'skip', repr(old)[:40])); continue
        hit[0]['text'] = hit[0]['text'].replace(old, new, 1)
    else:
        if old not in p.get(field, '') or (old in new and new in p[field]): log.append((s, 'skip', repr(old)[:40])); continue
        p[field] = p[field].replace(old, new, 1)
    changed.add(s); counts['single'] += 1; log.append((s, why, repr(old)[:40], '->', repr(new)[:40]))
MOVES = [   # (scan, first words of the small type, mark, words that open a second observation or None, why)
    (228, 'impletum deprehenſus', '+', None, 'the end of observation (5) on § 12; "mittendum" before it is the catchword'),
    (331, 'Notandum porrò, in', '', None, 'an observation without a number after § 16'),
    (557, 'Ad hunc locum Auctoris', '', 'Quia hìc ſubjungit', 'two observations without a number at the end of Caput XVII'),
]
for s, start, mark, second, why in MOVES:
    p = P.get(s)
    if not p: continue
    L = p['body'].split('\n'); i = next((k for k, ln in enumerate(L) if ln.startswith(start)), None)
    if i is None: log.append((s, 'skip move', start)); continue
    block, L = L[i:], L[:i]
    if L and len(L[-1].split()) == 1 and not p.get('catch') and P.get(s + 1, {}).get('body', '').startswith(L[-1].strip()):
        p['catch'] = L.pop().strip()
    j = next((k for k, ln in enumerate(block) if second and ln.startswith(second)), None)
    new = [block] if j is None else [block[:j], block[j:]]
    new = [{'mark': mark, 'text': '\n'.join(b).strip()} for b in new]
    p['body'] = '\n'.join(L); p['notes'] = new + p['notes'] if mark == '+' else p['notes'] + new
    changed.add(s); counts['moved to the observations'] += 1; log.append((s, why))
# scan 147: the catchword "DUS (1)." set as the last line, the catch left empty
p = P.get(147)
if p and not p.get('catch') and p['body'].rstrip().endswith('\nDUS (1).'):
    p['body'] = p['body'].rstrip()[:-len('\nDUS (1).')]; p['catch'] = 'DUS (1).'; changed.add(147); counts['single'] += 1
for x in log: print(*x)
print(dict(counts), len(changed), 'pages changed', '' if WRITE else '(not written)')
if WRITE:
    for s in changed: json.dump(P[s], open(WORK + '/tr/CAR24/s%04d.json' % s, 'w'), ensure_ascii=False)
