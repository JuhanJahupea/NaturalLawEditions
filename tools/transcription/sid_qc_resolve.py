# sid_qc_resolve.py: the readings of reader stop 1 -> tools/transcription/sid_fixes.py (FIX, GAPS) and
# editions/sidney-discourses-1698/provenance/open.json (the places left as keyed with a doubt).
# Inputs (work/sidney/, not in git): qc/qc.json (the places, tools/transcription/sid_qc.py), qc/out/qcsNN.json (Claude Sonnet, every
# place), qc/out/qcoNN.json (Claude Opus, the places where West's text and the OCR do not agree with each other, and the gaps),
# pref/out/pref_s.json and pref_o.json (the title page and the preface), data_stop1.json (data.json as the readers saw it).
# The rules:
#  - A place read twice (Claude Sonnet and Claude Opus): the print's reading is taken where the two agree and at least one is sure.
#    Where they disagree, or both are unsure, the keyed text stays and the place is listed in open.json.
#  - A place read once (West's text and the OCR agree with each other against the keyed text): the reading is taken where it is sure;
#    otherwise the keyed text stays and the place is listed.
#  - A reading that agrees with the keyed text keeps it (a misprint of 1698 stays as printed).
#  - An italic capital V that a reader takes for U: the keyed V stays (the 1698 italic has both forms; the readers cannot tell them apart).
#  - Ligatures are compared as letters (æ as ae, as the TCP keys them).
#  - Gaps (the TCP's illegible letters): the reading of both readers, marked not sure unless both are sure. A gap that no reader
#    found on the crop takes the letters of West's text, marked so.
# Usage: python3 -I tools/transcription/sid_qc_resolve.py
import os, re, sys, json, glob, html, collections
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from paths import ROOT, WORK
W = os.path.join(WORK, 'sidney')
Q = json.load(open(os.path.join(W, 'qc', 'qc.json')))
S = {x['id']: x for f in glob.glob(os.path.join(W, 'qc', 'out', 'qcs*.json')) for x in json.load(open(f))['items']}
O = {x['id']: x for f in glob.glob(os.path.join(W, 'qc', 'out', 'qco*.json')) for x in json.load(open(f))['items']}
D = json.load(open(os.path.join(W, 'data_stop1.json')))
SEC = {s['id']: s for s in D['sections']}


def plain(h):
    h = re.sub(r'<span class="pb"[^>]*>[^<]*</span>', '', h)
    return html.unescape(re.sub(r'<[^>]+>', '', h))


TXT = {}
for s in D['sections']:
    TXT[(s['id'], 't')] = plain(s['html'])
    for k, n in enumerate(s['notes']): TXT[(s['id'], 'n%d' % k)] = plain(n['html'])
fold = lambda w: (w or '').replace('æ', 'ae').replace('Æ', 'AE').replace('œ', 'oe').replace('ſ', 's').strip()
# places whose keyed words hold or touch a gap: the gap's reading settles them (GAPS below)
GAPPED = {'Q013', 'Q026', 'Q064', 'Q124', 'Q180', 'Q203'}
# the coordinator's decisions and readings settled by hand from the readers' notes
OVER = {'Q059': ('It is not more consonant', 'Is it not more consonant', True,
                 'The print reads "Is it not" (both readers); the TCP keys "It is not".'),
        'Q390': (None, 'Buchan', True, 'Both readers read the one word "Buchan."; the period follows the place.')}
SKIP = {'Q438',   # the same place as Q008 ("Potentior a", one word in the print)
        'Q377'}   # "in it self": the reader gave the word before the place too; the print reads as keyed

fix, open_, stats = [], [], collections.Counter()


def page(uid):
    return str(SEC[uid]['pages'][0]['printed'])


def listed(p, why, s, o):
    open_.append({'id': p['id'], 'unit': p['unit'], 'part': p['part'], 'page': page(p['unit']), 'keyed': p['tcp'], 'context': p['context'],
                  'sonnet': [s.get('print', ''), s.get('sure')], 'opus': [o.get('print', ''), o.get('sure')] if o else None,
                  'why': why, 'notes': [x for x in (s.get('note'), (o or {}).get('note')) if x]})
    stats['kept, listed: ' + why] += 1


done = collections.defaultdict(list)   # (unit, part) -> changed spans
for p in Q:
    if p.get('gap') or p['id'] in SKIP: continue
    s, o = S[p['id']], O.get(p['id'])
    if p['id'] in GAPPED: stats['settled by a gap'] += 1; continue
    keyed = p['tcp']; sr = fold(s.get('print')); orr = fold(o.get('print')) if o else None
    note = ''
    if p['id'] in OVER:
        old, new, sure, note = OVER[p['id']]
        reading = new
    elif o is None:   # read once
        if not sr: listed(p, 'not found on the crop', s, o); continue
        if sr == keyed:
            if not s.get('sure'): listed(p, 'the reader confirms the keyed text, not sure', s, o)
            else: stats['keyed confirmed'] += 1
            continue
        if not s.get('sure'): listed(p, 'one reading, not sure', s, o); continue
        reading = sr
    else:
        if not sr and not orr: listed(p, 'not found on the crop', s, o); continue
        if sr != orr: listed(p, 'the two readings disagree', s, o); continue
        if sr == keyed:
            if not (s.get('sure') or o.get('sure')): listed(p, 'both readers confirm the keyed text, not sure', s, o)
            else: stats['keyed confirmed'] += 1
            continue
        if not (s.get('sure') or o.get('sure')): listed(p, 'both readings not sure', s, o); continue
        reading = sr
        if not (s.get('sure') and o.get('sure')): note = 'One of the two readings is not sure.'
    if p['id'] not in OVER and keyed[:1] == 'V' and reading[:1] == 'U':
        if keyed[1:] == reading[1:]: stats['italic V kept'] += 1; continue
        reading = 'V' + reading[1:]
    # the words to replace, with context to make them unique in the part
    t = TXT[(p['unit'], p['part'])]
    # the offsets of qc.json count a space at each paragraph start: the keyed words nearest to them
    hits = [m.start() for m in re.finditer(re.escape(keyed), t)]
    assert hits, (p['id'], keyed)
    a = min(hits, key=lambda x: abs(x - p['start'])); b = a + len(keyed)
    assert abs(a - p['start']) < 40, (p['id'], a, p['start'])
    if '◊' in t[max(0, a - 1):b + 1]: stats['settled by a gap'] += 1; continue   # the keyed words touch a gap
    if p['id'] in OVER and OVER[p['id']][0]:
        old = OVER[p['id']][0]; a = t.index(old); b = a + len(old); new = reading
    else:
        old, new = keyed, reading
    lo, hi = a, b
    while t.count(t[lo:hi]) > 1 or (lo > 0 and t[lo - 1].isalnum()) or (hi < len(t) and t[hi].isalnum()):
        if lo > 0 and (t.count(t[lo:hi]) > 1 or t[lo - 1].isalnum()): lo -= 1
        if hi < len(t) and (t.count(t[lo:hi]) > 1 or t[hi].isalnum()): hi += 1
        if lo == 0 and hi == len(t): break
    ctx_old = t[lo:hi]; ctx_new = t[lo:a] + new + t[b:hi]
    assert '◊' not in ctx_old, (p['id'], ctx_old)
    assert t.count(ctx_old) == 1, (p['id'], ctx_old)
    if any(x < hi and y > lo for x, y in done[(p['unit'], p['part'])]): stats['overlaps a change'] += 1; continue
    done[(p['unit'], p['part'])].append((lo, hi))
    fix.append([p['unit'], p['part'], ctx_old, ctx_new, note, True, p['id']])
    stats['corrected'] += 1

# the title page and the preface (pref/out): what both readers give as sure
PS = json.load(open(os.path.join(W, 'pref', 'out', 'pref_s.json')))['differences']
PO = json.load(open(os.path.join(W, 'pref', 'out', 'pref_o.json')))['differences']
pref_open = []


def delta(k, p):   # the change, without the words the two share at either end
    i = 0
    while i < min(len(k), len(p)) and k[i] == p[i]: i += 1
    j = 0
    while j < min(len(k), len(p)) - i and k[-1 - j] == p[-1 - j]: j += 1
    return k[i:len(k) - j], p[i:len(p) - j], k[:i][-8:]


for d in PO + PS:
    if d['keyed'].startswith('When *Augustus*'): continue   # the font of the preface: the TCP's contrast marking is kept (PLAN.md)
    other = PS if d in PO else PO
    both = [x for x in other if x['where'] == d['where'] and delta(x['keyed'], x['print']) == delta(d['keyed'], d['print'])]
    if d in PS and both: continue   # counted once, from the Claude Opus list
    if both and d['sure'] and both[0]['sure'] and '*' not in d['keyed'] + d['print']:
        t = TXT[(d['where'], 't')]; assert t.count(d['keyed']) == 1, d
        fix.append([d['where'], 't', d['keyed'], d['print'], '', True, 'preface']); stats['corrected (preface)'] += 1
    else:
        pref_open.append({'where': d['where'], 'keyed': d['keyed'], 'print': d['print'], 'sure': d['sure'],
                          'readers': 2 if both else 1, 'note': d['note']})
# the italics of the preface: the print sets the body in italic and the names in roman; the TCP marks the names (the contrast)
# and the edition keeps that, so the entry on the font is not a difference.

# the gaps: G -> (reading, sure, note, how)
GAPS = {
    'G1': ('Omnisque', False, 'The first word of the note, very faint.', 'read'),
    'G2': ('as im', False, 'The print reads "potestas im-" at the line end, faint (the readers of Q013 and Q419).', 'read'),
    'G3': ('a', False, 'The a did not print: a blank the width of one letter between "wh" and "t".', 'read'),
    'G4': ('7', False, 'The note was not on the reader\'s crop; West\'s text reads "Deut 17."', 'oll'),
    'G5': ('a', False, 'The a did not print: a trace between "de" and "d".', 'read'),
    'G6': ('g', False, 'The g is broken; only traces show.', 'read'),
    'G7': ('7', False, 'Only the top stroke of the 7 printed ("Deut. 17.").', 'read'),
    'G8': ('a', False, 'An ink blot covers the last letter; Lucan has "omnia".', 'read'),
    'G10': ('s', False, 'The final s is heavy and may be retouched in ink.', 'read'),
    'G12': ('is', False, 'Two faint marks at the line end after "Corn,"; West\'s text reads "is said".', 'read'),
    'G13': ('t', False, 'The note was not on the reader\'s crop; West\'s text reads "Paruta".', 'oll'),
    'G14': ('cc', False, 'The note was not on the reader\'s crop; West\'s text reads "Guicciard".', 'oll'),
    'G15': ('n.', False, 'The "an" is blurred ("Hotom. Fran. Gall.").', 'read'),
    'G16': ('.', False, 'A blurred mark after "10", probably a full stop.', 'read'),
    'G17': ('1', False, 'The note was not on the reader\'s crop; West\'s text reads "1 Kings 21."', 'oll'),
    'G18': ('us', True, '', 'read'),
    'G19': ('7', True, '', 'read'),
    'G20': ('s', True, '', 'read'),
}
# gaps settled with the keyed letters around them (FIX; their GAPS entry is left out, so that the TCP's ◊ is what the FIX replaces)
fix += [['II.20.3', 't', 'à◊ quo', 'à quo', 'The TCP marks a letter illegible after "à"; the print has none, only a faint mark. Not sure.', False, 'Q426'],
        ['II.26.3', 't', 'Por◊ Alexander', 'Pope Alexander', 'The TCP keys "Por" and marks the next letter illegible; the print reads "Pope", the tail of the p and the e not inked. Not sure.', False, 'Q428'],
        ['III.39.7', 'n0', '. 4.', '. 40.', 'The 0 is faint (both readers).', True, 'Q436']]
stats['gaps read'] = sum(1 for g in GAPS.values() if g[3] == 'read'); stats['gaps from West'] = sum(1 for g in GAPS.values() if g[3] == 'oll')

# check: each FIX stands once in its part, applied in order
cur = dict(TXT)
for u, part, old, new, note, sure, src in fix:
    t = cur[(u, part)]
    assert t.count(old) == 1, (src, u, part, old, t.count(old))
    cur[(u, part)] = t.replace(old, new)

L = ['# Generated by tools/transcription/sid_qc_resolve.py from the readings of reader stop 1 (work/sidney/qc/out/, pref/out/). Do not edit.',
     '# FIX: keying slips of the TCP text, (unit, part, old, new, note, sure); old stands once in the part (t, or n0, n1 ... a note).',
     '# The comment after each gives the QC place (work/sidney/qc/qc.json).', 'FIX = [']
for u, part, old, new, note, sure, src in fix:
    L.append('    (%r, %r, %r, %r, %r, %r),   # %s' % (u, part, old, new, note, sure, src))
L += [']', '# GAPS: the TCP\'s illegible letters (<gap>), by number: (reading, sure, note, how); how: read on the page image, or oll: the letters',
      '# of West\'s text (the place was not on the reader\'s crop).', 'GAPS = {']
for g in sorted(GAPS, key=lambda g: int(g[1:])): L.append('    %r: %r,' % (g, GAPS[g]))
L.append('}')
open(os.path.join(ROOT, 'tools', 'transcription', 'sid_fixes.py'), 'w').write('\n'.join(L) + '\n')
OP = {'format': 'nle-open/1', 'edition': 'sidney-discourses-1698',
      'description': 'The places of the quality check (tools/transcription/sid_qc.py) where the keyed text of the TCP stays with a doubt: the two '
                     'readings of the page image disagree, both are unsure, the only reading is unsure, or the place was not on the crop. '
                     'keyed: the TCP words; sonnet, opus: [reading, sure]. Then the title page and the preface (pref): the differences '
                     'that only one reader gave, or gave as unsure. Written by tools/transcription/sid_qc_resolve.py.',
      'places': open_, 'pref': pref_open}
# the divergence items of tools/transcription/sid_div.py, kept when this file is written again
OPF = os.path.join(ROOT, 'editions', 'sidney-discourses-1698', 'provenance', 'open.json')
OLDOP = json.load(open(OPF)) if os.path.exists(OPF) else {}
if 'divergences' in OLDOP:
    OP['divergences'] = OLDOP['divergences']
    OP['description'] += ' ' + 'Then the divergence items kept at confidence 0.5, the lowest kept (divergences): the reader judged them with the least certainty. Written by tools/transcription/sid_div.py write --write.'
json.dump(OP, open(os.path.join(ROOT, 'editions', 'sidney-discourses-1698', 'provenance', 'open.json'), 'w'), ensure_ascii=False, indent=1)
print(dict(stats)); print('FIX', len(fix), 'GAPS', len(GAPS), 'open', len(open_), 'pref open', len(pref_open))
