# pei_flags.py: the translation check of the English layer of pufendorf-einleitung-1682 (Crull's translation, London 1695) against
# the German of 1682 (TRIAGE J36, item 15.5 of the open problems), on the model of tools/transcription/jfd_flags.py.
#   python3 -I tools/transcription/pei_flags.py batches   work/pufendorf_einleitung/flags/in/tNNN.json: one item per unit of the
#       layer with its aligned pairs ({"sid", "pairs": [{"k", "fr": German sentences of a group, "en": English sentences of the
#       group}]}), about CHARS characters a batch, one pair a line, two batches a reader. Claude Sonnet reads them
#       (tools/transcription/TRANSLATE_CHECK_PROMPT_PEI.md) and writes out/tNNN.json.
#   python3 -I tools/transcription/pei_flags.py check     the quotes of the flags set right where a reader slipped (repaired());
#       writes the batches for Claude Opus (FLAGS_CHECK_PROMPT_PEI.md): every flag of severity 3, with its pair, the English of the
#       pairs before and after, and the changes of 1683 and 1684 in its German (an omission whose names or figures stand in a
#       neighbouring pair's English is marked "maybe off by one").
#   python3 -I tools/transcription/pei_flags.py merge     applies the verdicts of Claude Opus (drop, revise), notes the changes of
#       1683 and 1684 in a flag's German, and merges the flags
#       into editions/pufendorf-einleitung-1682/layers/english.json with tools/transcription/en_flags.py (a flag whose German
#       stands in its pair and whose English stands in the pair or the one before or after).
#  - Units: the 250 of the layer (Tit, Vorr and the 248 §§). Crull's dedication and his chapter XIII (Sweden) have no German and
#    are not in the layer; Knoch's dedication, the Register and the Errata have no English.
#  - The layer is rebuilt by tools/transcription/pei_en.py, which keeps the flags of a unit whose sentences and German spans do
#    not change. Run the merge after pei_en.py.
import collections, difflib, glob, json, os, re, shutil, subprocess, sys
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
ED = 'pufendorf-einleitung-1682'
D = os.path.join(ROOT, 'work', 'pufendorf_einleitung', 'flags')
LAYER = os.path.join(ROOT, 'editions', ED, 'layers', 'english.json')
TEXT = os.path.join(ROOT, 'editions', ED, 'text.json')
PROMPT = os.path.join(ROOT, 'tools', 'transcription', 'TRANSLATE_CHECK_PROMPT_PEI.md')
CHECK_PROMPT = os.path.join(ROOT, 'tools', 'transcription', 'FLAGS_CHECK_PROMPT_PEI.md')
CHARS = 38000
PER_CHECK = 60   # flags a Claude Opus reader of the check
PER_READER = 2


def pairs_of():
    L = json.load(open(LAYER, encoding='utf-8'))['units']; T = {u['id']: u['text'] for u in json.load(open(TEXT, encoding='utf-8'))['units']}
    order = [u for u in T if u in L]; items = []
    for sid in order:
        u = L[sid]; fr = [T[sid][a:b] for a, b in u['fr']]
        items.append({'sid': sid, 'pairs': [{'k': k, 'fr': ' '.join(fr[i] for i in g[0]), 'en': ' '.join(u['sents'][j] for j in g[1])}
                                            for k, g in enumerate(u['align'])]})
    return items


def cmd_batches():
    items = pairs_of(); B = [[]]
    for it in items:
        if B[-1] and len(json.dumps(B[-1] + [it], ensure_ascii=False)) > CHARS: B.append([])
        B[-1].append(it)
    shutil.rmtree(D, ignore_errors=True)
    for x in ('in', 'out'): os.makedirs(os.path.join(D, x))
    for b, part in enumerate(B):
        with open(os.path.join(D, 'in', 't%03d.json' % b), 'w', encoding='utf-8') as f:
            f.write('[\n' + ',\n'.join('{"sid": %s, "pairs": [\n%s]}' % (json.dumps(it['sid']), ',\n'.join(json.dumps(pr, ensure_ascii=False) for pr in it['pairs']))
                                       for it in part) + '\n]\n')
    jobs = []
    for r in range(0, len(B), PER_READER):
        bs = list(range(r, min(len(B), r + PER_READER)))
        jobs.append({'task': 'PEI flags r%02d: Einleitung 1682, translation check of Crull 1695, batches %s' % (r // PER_READER, ', '.join('t%03d' % b for b in bs)),
                     'model': 'Claude Sonnet',
                     'prompt': 'Read %s and follow it. Batches: %s.' % (PROMPT, '; '.join('input %s, output %s' % (os.path.join(D, 'in', 't%03d.json' % b), os.path.join(D, 'out', 't%03d.json' % b)) for b in bs))})
    json.dump(jobs, open(os.path.join(D, 'jobs.json'), 'w'), ensure_ascii=False, indent=1)
    print(len(items), 'units', sum(len(it['pairs']) for it in items), 'pairs', len(B), 'batches', len(jobs), 'readers',
          'chars', min(os.path.getsize(os.path.join(D, 'in', 't%03d.json' % b)) for b in range(len(B))), '-',
          max(os.path.getsize(os.path.join(D, 'in', 't%03d.json' % b)) for b in range(len(B))))


WORD = re.compile(r'[^\W\d_]{4,}|\d+')


def off_by_one(flag, pairs):
    """Names and figures of the flag's German that stand in the English of the pair before or after, and not in its own."""
    pr = pairs.get((flag['sid'], flag['k']), {}); keys = [w for w in WORD.findall(flag['fr']) if w[0].isupper() or w.isdigit()]
    near = ' '.join(pairs.get((flag['sid'], flag['k'] + d), {}).get('en', '') for d in (-1, 1))
    return [w for w in keys if w in near and w not in pr.get('en', '')]


def nearest(q, t, least=0.9):
    """The stretch of t most like the quote q (a reader's slip: ' for ’, a letter doubled), if it is like enough."""
    m = difflib.SequenceMatcher(None, t, q, autojunk=False).find_longest_match(0, len(t), 0, len(q)); best = (0, None)
    for a in range(max(0, m.a - m.b - 15), min(len(t), m.a - m.b + 15) + 1):
        for n in range(max(1, len(q) - 12), len(q) + 13):
            r = difflib.SequenceMatcher(None, t[a:a + n], q, autojunk=False).ratio()
            if r > best[0]: best = (r, t[a:a + n])
    return best[1] if best[0] >= least else None


def repaired():
    """The readers' flags (out/tNNN.json), each with its batch, the quotes set right where they are not exact: a German quote
    not in its pair is replaced by the nearest stretch of the pair's German, or the flag moves to the pair before or after where
    the quote stands exactly (and its English too); an English quote likewise within the pair and the pairs before and after.
    Returns the flags and a log."""
    pairs = {}; order = []
    for f in sorted(glob.glob(os.path.join(D, 'in', '*.json'))):
        for it in json.load(open(f)):
            for pr in it['pairs']: pairs[(it['sid'], pr['k'])] = pr; order.append((it['sid'], pr['k']))
    seq = {x: j for j, x in enumerate(order)}; flags = []; log = collections.Counter()
    for f in sorted(glob.glob(os.path.join(D, 'out', '*.json'))):
        for x in json.load(open(f))['flags']:
            x['batch'] = os.path.basename(f)[:-5]; pr = pairs.get((x['sid'], x['k']))
            if pr and x['fr'] and x['fr'] not in pr['fr']:
                mv = [k for k in (x['k'] - 1, x['k'] + 1) if (x['sid'], k) in pairs and x['fr'] in pairs[(x['sid'], k)]['fr']
                      and (not x['en'] or x['en'] in pairs[(x['sid'], k)]['en'])]
                if mv: x['k'] = mv[0]; log['moved to the pair of its quotes'] += 1
                else:
                    q = nearest(x['fr'], pr['fr'])
                    if q: x['fr'] = q; log['German quote set right'] += 1
                    else: log['German quote not found (dropped by the merge)'] += 1
            i = seq.get((x['sid'], x['k']), -9)
            near = [pairs[order[j]]['en'] for j in (i, i - 1, i + 1) if 0 <= j < len(order)]
            if pr and x['en'] and not any(x['en'] in e for e in near):
                q = next((q for q in (nearest(x['en'], e) for e in near) if q), None)
                if q: x['en'] = q; log['English quote set right'] += 1
                else: log['English quote not found (dropped by the merge)'] += 1
            flags.append(x)
    return flags, pairs, log


def later_of():
    """Where the prints of 1683 and 1684 read otherwise (the layer changes-1683): {unit: [(a, b, words of the item)]}."""
    out = collections.defaultdict(list); pth = os.path.join(ROOT, 'editions', ED, 'layers', 'changes-1683.json')
    if not os.path.exists(pth): return out
    for it in json.load(open(pth, encoding='utf-8'))['items']:
        sp = [(a, b) for _, a, b in it.get('at', [])] + [(a, a) for _, a, _ in it.get('otherReadings', [])]
        if sp: out[it['unit']].append((min(a for a, _ in sp), max(b for _, b in sp), it['content'].split('. ')[0].replace('1683 and 1684 ', '')))
    return out


def later_at(flag, texts, later):
    """The changes of 1683 and 1684 within the flag's German."""
    t = texts.get(flag['sid'], ''); got = []
    if not flag['fr']: return got
    for m in re.finditer(re.escape(flag['fr']), t):
        got += [w for a, b, w in later.get(flag['sid'], []) if a <= m.end() and m.start() <= b and w not in got]
    return got


def cmd_check():
    """The batch for Claude Opus: the flags of severity 3 (the coordinator's choice of 2026-12-30: no omissions of severity 1 or 2)."""
    flags, pairs, log = repaired()
    texts = {u['id']: u['text'] for u in json.load(open(TEXT, encoding='utf-8'))['units']}; later = later_of()
    sel = []
    for x in flags:
        sev = int(x.get('severity', 1)); obo = off_by_one(x, pairs) if x['type'] == 'omission' else []
        if sev == 3:
            k = x['k']
            sel.append({'id': '%s|%d|%d' % (x['sid'], k, len(sel)), 'flag': {k2: x[k2] for k2 in ('sid', 'k', 'fr', 'en', 'type', 'severity', 'note')},
                        'maybe off by one': obo, '1683': later_at(x, texts, later),
                        'pairs': [dict(pairs[(x['sid'], k + d)], k=k + d) if d == 0 or x['type'] == 'addition' else
                                  {'k': k + d, 'en': pairs[(x['sid'], k + d)]['en']} for d in (-1, 0, 1) if (x['sid'], k + d) in pairs]})
    C = os.path.join(D, 'check'); shutil.rmtree(C, ignore_errors=True); os.makedirs(os.path.join(C, 'in')); os.makedirs(os.path.join(C, 'out'))
    n = max(1, round(len(sel) / PER_CHECK)); size = -(-len(sel) // n) if sel else 0; jobs = []
    for b in range(n):
        part = sel[b * size:(b + 1) * size]
        fi = os.path.join(C, 'in', 'c%02d.json' % b); fo = os.path.join(C, 'out', 'c%02d.json' % b)
        with open(fi, 'w', encoding='utf-8') as f: f.write('[\n' + ',\n'.join(json.dumps(x, ensure_ascii=False) for x in part) + '\n]\n')
        jobs.append({'task': 'PEI flags check c%02d: %d flags of severity 3' % (b, len(part)), 'model': 'Claude Opus',
                     'prompt': 'Read %s and follow it. Input %s, output %s.' % (CHECK_PROMPT, fi, fo)})
    json.dump(jobs, open(os.path.join(C, 'jobs.json'), 'w'), ensure_ascii=False, indent=1)
    print(len(flags), 'flags', collections.Counter(x['type'] for x in flags), 'severity', collections.Counter(int(x.get('severity', 1)) for x in flags))
    print('quotes', dict(log))
    print('to check', len(sel), '(severity 3; omissions marked maybe off by one among them: %d)' % sum(1 for x in sel if x['maybe off by one']),
          'agents', len(jobs), 'characters', [os.path.getsize(os.path.join(C, 'in', 'c%02d.json' % b)) for b in range(n)])


def cmd_merge(unchecked=False):
    """The flags into the layer: the readers' flags with their quotes set right (repaired()), the verdicts of Claude Opus on the
    flags of severity 3 applied (drop, revise); a flag whose German holds a change of 1683 and 1684 says so in its note. With
    unchecked (the word "unchecked" after merge), the severe flags go in as the readers wrote them."""
    C = os.path.join(D, 'check'); M = os.path.join(ROOT, 'work', 'pufendorf_einleitung', 'flags_merge')
    verdict = {}
    for f in glob.glob(os.path.join(C, 'out', '*.json')):
        for v in json.load(open(f))['flags']: verdict[v['id']] = v
    sel = {x['id']: x for f in glob.glob(os.path.join(C, 'in', '*.json')) for x in json.load(open(f))}
    if not unchecked: assert set(verdict) == set(sel), 'verdicts missing: %d' % len(set(sel) - set(verdict))
    key = lambda x: (x['sid'], x['k'], x['fr'], x['en'], x['type'])
    act = {key(sel[i]['flag']): v for i, v in verdict.items() if i in sel}
    flags, pairs, qlog = repaired()
    texts = {u['id']: u['text'] for u in json.load(open(TEXT, encoding='utf-8'))['units']}; later = later_of()
    shutil.rmtree(M, ignore_errors=True); os.makedirs(os.path.join(M, 'in')); os.makedirs(os.path.join(M, 'out')); log = collections.Counter()
    byb = collections.defaultdict(list)
    for x in flags:
        v = act.get(key(x))
        if v is not None:
            log[v['verdict']] += 1
            if v['verdict'] == 'drop': continue
            if v['verdict'] == 'revise':
                for k2 in ('type', 'severity', 'note', 'fr', 'en'):
                    if v.get(k2) not in (None, ''): x[k2] = v[k2]
        lt = later_at(x, texts, later)
        if lt and '1683' not in x['note']:
            x['note'] = x['note'].rstrip() + ' 1683 and 1684 %s (layer “1683 and 1684 editions”).' % '; '.join(lt); log['note: 1683 and 1684'] += 1
        byb[x['batch']].append({k2: x[k2] for k2 in x if k2 != 'batch'})
    for f in sorted(glob.glob(os.path.join(D, 'in', 't*.json'))):
        b = os.path.basename(f); shutil.copy(f, os.path.join(M, 'in', b))
        json.dump({'flags': byb.get(b[:-5], [])}, open(os.path.join(M, 'out', b), 'w'), ensure_ascii=False, indent=1)
    print('quotes', dict(qlog)); print('Claude Opus verdicts and notes', dict(log))
    subprocess.run([sys.executable, '-I', os.path.join(ROOT, 'tools', 'transcription', 'en_flags.py'), 'merge', LAYER, M], check=True)


if __name__ == '__main__':
    a = sys.argv[1:]
    if a[:1] == ['batches']: cmd_batches()
    elif a[:1] == ['check']: cmd_check()
    elif a[:1] == ['merge']: cmd_merge(a[1:2] == ['unchecked'])
    else: sys.exit('usage: pei_flags.py batches | check | merge')
