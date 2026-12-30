# tho_ahnert.py prep | apply [--write]: Ahnert's English (layers/english.json of thomasius-institutiones-1688) and the later Latin text
# (OPEN_PROBLEMS item 28.6). Ahnert translates the Latin of 1688, checked against the seventh edition (Halle 1730) and the German of 1709;
# where he follows the later text, a translation flag of the layer may come from that text, not from a mistake.
#  - The later text is the 1730 print as tools/transcription/tho_changes.py collates it: its two OCR copies aligned with the 1688 text
#    (work/tho_changes/collate.json and align.pkl; run `tho_changes.py collate` first). The 1702 OCR (tho1702_collate.py) is too poor.
#  - prep: each flag's Latin words ("fr") are found in the unit text and set beside the 1730 places there. A flag where both 1730 copies
#    read the 1688 words (no place of kind read, confirmed or dropped inside them or at their edges) stands: 1730 has the same Latin. A
#    flag where 1730 may differ is an item for Claude Opus (THO_AHNERT_PROMPT.md): the 1688 Latin, Ahnert's English, the flag and a
#    crop of the 1730 page (the crops of tho_changes.py). Writes work/tho_ahnert/flags.json (every flag and its outcome) and the batches
#    work/tho_ahnert/in/aNN.txt; the reader writes work/tho_ahnert/out/aNN.json.
#  - apply: where the reader finds that Ahnert follows 1730, a sentence is added to the flag's note (the verdicts of the second reading
#    of the flags are kept); the layer's source names the places where Ahnert's own notes say he follows the later text (I.1.75 note 10,
#    II.11.86 note 124, II.11.148 note 136). With --write it rewrites layers/english.json in place; en_align_tho.py is not run (it
#    would undo the second reading of the flags).
import sys, os, re, json, collections
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from paths import ROOT, WORK
import tho_changes as C

ED = 'thomasius-institutiones-1688'
LAYER = os.path.join(ROOT, 'editions', ED, 'layers', 'english.json')
OUT = os.path.join(WORK, 'tho_ahnert')
PROMPT = os.path.join(ROOT, 'tools', 'transcription', 'THO_AHNERT_PROMPT.md')
CHANGE = ('read', 'confirmed', 'dropped')


def flags():
    L = json.load(open(LAYER, encoding='utf-8'))
    T = {u['id']: u for u in json.load(open(os.path.join(ROOT, 'editions', ED, 'text.json'), encoding='utf-8'))['units']}
    out = []
    for uid, u in L['units'].items():
        for n, f in enumerate(u.get('flags', [])):
            t = T[uid]['text']; g = u['align'][f['k']]
            sp = [u['fr'][i] for i in g[0]]; lo = min(s[0] for s in sp); hi = max(s[1] for s in sp)
            a = t.find(f['fr'], lo, hi + 5)
            if a < 0: a = t.find(f['fr'])
            out.append({'unit': uid, 'n': n, 'k': f['k'], 'at': [a, a + len(f['fr'])], 'sent': [lo, hi], 'flag': f,
                        'en': ' '.join(u['sents'][i] for i in g[1])})
    return L, T, out


def prep(per=12):
    L, T, F = flags()
    Tb, A = C.base_tokens()
    col = json.load(open(os.path.join(C.OUTD, 'collate.json'), encoding='utf-8'))
    items1 = {(it['i1'], it['i2']): it for it in json.load(open(os.path.join(C.RD, 'allcrops.json'), encoding='utf-8'))}
    tok = collections.defaultdict(list)
    for i, t in enumerate(A): tok[t[1]].append(i)
    pl = [p for p in col['places'] if p['kind'] in CHANGE]
    res = []; items = []
    for f in F:
        ids = [i for i in tok[f['unit']] if A[i][2] < f['at'][1] and A[i][3] > f['at'][0]]
        if not ids: f['outcome'] = 'no tokens'; res.append(f); continue
        i1, i2 = ids[0], ids[-1] + 1
        near = lambda p: (p['i1'] < i2 and p['i2'] > i1) or (p['i1'] == p['i2'] and i1 <= p['i1'] <= i2)
        hit = [p for p in pl if near(p)]
        nc = [p['kind'] for p in col['places'] if p['kind'] in ('greek', 'vernacular') and near(p)]
        if not hit and nc:
            f['outcome'] = 'not compared: %s' % ('Greek' if 'greek' in nc else 'German or French'); res.append(f); continue
        if not hit:
            f['outcome'] = 'stands: 1730 reads the 1688 words'; res.append(f); continue
        f['outcome'] = 'read'; f['places'] = [[p['i1'], p['i2'], p['kind']] for p in hit]
        crops = [items1[(p['i1'], p['i2'])]['crop'] for p in hit if (p['i1'], p['i2']) in items1]
        ocr = ' | '.join((p.get('1730a') or p.get('1730b') or {}).get('ocr', '')[:600] for p in hit)
        t = T[f['unit']]['text']; a, b = f['at']
        lat = t[f['sent'][0]:a] + '[[' + t[a:b] + ']]' + t[b:f['sent'][1]]
        items.append({'id': 'f%03d' % (len(items) + 1), 'unit': f['unit'], 'n': f['n'], 'latin': lat, 'en': f['en'], 'flag': f['flag'],
                      'crop': ' ; '.join(crops), 'ocr': ocr, 'x': ' '.join(p['x'] for p in hit)[:600]})
        f['item'] = items[-1]['id']; res.append(f)
    os.makedirs(os.path.join(OUT, 'in'), exist_ok=True); os.makedirs(os.path.join(OUT, 'out'), exist_ok=True)
    jobs = []
    for bi in range(0, len(items), per):
        b = items[bi:bi + per]; name = 'a%02d' % (bi // per)
        with open(os.path.join(OUT, 'in', name + '.txt'), 'w', encoding='utf-8') as fh:
            fh.write('BATCH %s: %d flags\n\n' % (name, len(b)))
            for it in b:
                fl = it['flag']
                fh.write('ITEM %s (%s, flag %d)\ncrop: %s\nLatin 1688: %s\nEnglish (Ahnert): %s\nflag: %s, severity %s. Latin "%s"; English "%s". Note: %s\n'
                         'OCR of 1730 at the places where it differs: %s\n\n' % (
                             it['id'], it['unit'], it['n'], it['crop'] or '(none)', it['latin'], it['en'], fl['type'], fl.get('sev', ''),
                             fl['fr'], fl['en'], fl['note'], it['ocr']))
        jobs.append({'task': 'THO Ahnert %s: %d translation flags against the 1730 Latin, %d crops' % (name, len(b), sum(len([c for c in it['crop'].split(' ; ') if c]) for it in b)),
                     'model': 'Claude Opus',
                     'prompt': 'Read %s and follow it. Input %s, output %s.' % (PROMPT, os.path.join(OUT, 'in', name + '.txt'), os.path.join(OUT, 'out', name + '.json'))})
    json.dump({'flags': res, 'items': items}, open(os.path.join(OUT, 'flags.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=0)
    json.dump(jobs, open(os.path.join(OUT, 'jobs.json'), 'w'), ensure_ascii=False, indent=1)
    print('flags', len(res), collections.Counter(f['outcome'] for f in res), 'items', len(items), 'batches', len(jobs))
    print('by type of the items', collections.Counter(it['flag']['type'] for it in items))


SOURCE_OLD = 'at I.1.75 he follows the later editions (his note 10).'
SOURCE_NEW = ('at I.1.75 he follows the later editions (his note 10), and he translates the sentences the later editions add at II.11.86 '
              '(his note 124) and II.11.148 (his note 136).')
DESC_ADD = (' Check against the 1730 Latin (2026-12-30): each flag was set beside the OCR of two copies of Halle 1730 (tools/transcription/'
            'tho_changes.py); where 1730 may differ, Claude Opus read the 1730 page (tools/transcription/tho_ahnert.py, THO_AHNERT_PROMPT.md). '
            'Where Ahnert follows 1730, the flag\'s note says so.')


def verdicts():
    """The readers' verdicts by item id: round 1 (out/), then round 2 (out2/), which replaces round 1 for its items."""
    import glob
    V = {}
    for d in ('out', 'out2'):
        for f in sorted(glob.glob(os.path.join(OUT, d, '*.json'))):
            for v in json.load(open(f, encoding='utf-8'))['items']: V[v['id']] = dict(v, round=d)
    return V


def apply(write):
    """A flag whose reader finds that Ahnert follows 1730 (sure) gets the reader's sentence at the end of its note. The items that
    go to round 2 (HOLD) wait for it. Idempotent: a note that has the sentence is left as it is."""
    HOLD = {'f003', 'f009'}   # doubtful in round 1: read again in round 2
    D = json.load(open(os.path.join(OUT, 'flags.json'), encoding='utf-8')); V = verdicts()
    L = json.load(open(LAYER, encoding='utf-8')); done = []; st = collections.Counter()
    for it in D['items']:
        v = V.get(it['id'])
        if not v: st['no verdict'] += 1; continue
        if it['id'] in HOLD and v['round'] == 'out': st['held for round 2'] += 1; continue
        if v.get('follows') != '1730' or not v.get('sure', True): st['follows %s' % v.get('follows')] += 1; continue
        f = L['units'][it['unit']]['flags'][it['n']]
        assert f['fr'] == it['flag']['fr'], it['id']
        sent = v['sentence'].strip()
        if sent and sent not in f['note']: f['note'] = f['note'].rstrip() + ' ' + sent; st['sentence added'] += 1
        else: st['sentence there'] += 1
        done.append({'id': it['id'], 'unit': it['unit'], 'flag': it['n'], 'sentence': sent})
    if SOURCE_OLD in L['source']: L['source'] = L['source'].replace(SOURCE_OLD, SOURCE_NEW); st['source'] += 1
    if DESC_ADD.strip() not in L['description']: L['description'] = L['description'].rstrip() + DESC_ADD; st['description'] += 1
    print(dict(st)); [print(' ', d['id'], d['unit'], d['flag'], d['sentence']) for d in done]
    if write:
        with open(LAYER, 'w', encoding='utf-8') as fh: json.dump(L, fh, ensure_ascii=False, separators=(',', ':')); fh.write('\n')
        json.dump(done, open(os.path.join(OUT, 'applied.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
        print('written', LAYER)


def prep2():
    """Round 2 (Claude Opus): the flags held from round 1, with the crop of round 1 and a crop of the whole 1730 page column
    around it (the page image of tho_changes.py), so that the reader sees the reworked passage whole."""
    from PIL import Image
    HOLD = ['f003', 'f009']
    D = json.load(open(os.path.join(OUT, 'flags.json'), encoding='utf-8')); V = verdicts()
    os.makedirs(os.path.join(OUT, 'in2'), exist_ok=True); os.makedirs(os.path.join(OUT, 'out2'), exist_ok=True); os.makedirs(os.path.join(OUT, 'pages'), exist_ok=True)
    allc = {c['crop']: c for c in json.load(open(os.path.join(C.RD, 'allcrops.json'), encoding='utf-8'))}
    lines = ['BATCH b00: %d flags read again\n' % len(HOLD)]
    for fid in HOLD:
        it = next(x for x in D['items'] if x['id'] == fid); v = V[fid]; pages = []
        col = json.load(open(os.path.join(C.OUTD, 'collate.json'), encoding='utf-8'))
        for cp in [c for c in it['crop'].split(' ; ') if c]:
            c = allc.get(cp)
            if not c: continue
            pl = next(p for p in col['places'] if p['i1'] == c['i1'] and p['i2'] == c['i2'])
            for lf in pl[c['witness']]['leaves']:
                dst = os.path.join(OUT, 'pages', '%s_%s_n%d.jpg' % (fid, c['witness'], lf))
                if dst not in pages:
                    Image.open(os.path.join(C.IMG[c['witness']], 'n%d.jpg' % lf)).convert('L').save(dst, quality=85); pages.append(dst)
        fl = it['flag']
        lines.append('ITEM %s (%s, flag %d)\ncrop: %s\npages (the whole 1730 page): %s\nLatin 1688: %s\nEnglish (Ahnert): %s\n'
                     'flag: %s, severity %s. Latin "%s"; English "%s". Note: %s\nfirst reader (round 1; check it, do not trust it): latin1730 "%s"; '
                     'follows %s; sure %s; note: %s\n' % (fid, it['unit'], it['n'], it['crop'], ' ; '.join(pages), it['latin'], it['en'], fl['type'],
                                                           fl.get('sev', ''), fl['fr'], fl['en'], fl['note'], v.get('latin1730', ''), v.get('follows'), v.get('sure'), v.get('note', '')))
    open(os.path.join(OUT, 'in2', 'b00.txt'), 'w', encoding='utf-8').write('\n'.join(lines))
    job = [{'task': 'THO Ahnert b00: 2 translation flags read again against the 1730 Latin (whole pages)', 'model': 'Claude Opus',
            'prompt': 'Read %s and follow it. Input %s, output %s.' % (PROMPT, os.path.join(OUT, 'in2', 'b00.txt'), os.path.join(OUT, 'out2', 'b00.json'))}]
    json.dump(job, open(os.path.join(OUT, 'jobs2.json'), 'w'), ensure_ascii=False, indent=1)
    print('round 2 items', len(HOLD))


if __name__ == '__main__':
    mode = sys.argv[1] if len(sys.argv) > 1 else ''
    if mode == 'prep': prep()
    elif mode == 'apply': apply('--write' in sys.argv)
    elif mode == 'prep2': prep2()
    else: sys.exit('usage: tho_ahnert.py prep | apply [--write] | prep2')
