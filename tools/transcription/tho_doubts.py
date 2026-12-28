# tho_doubts.py prep | apply [--write] | layers <old text.json>: the four marks of doubt left in the transcription of Thomasius,
# Institutiones jurisprudentiae divinae (Halle 1688; THO88; work/tr/THO88/), OPEN_PROBLEMS 28.2.
#  - prep: for each place three witnesses: the base copy (work/scans/img/THO88/p<scan>.jpg), the check copy of the same printing
#    (work/scans/img/THO88J<vol>/p<page>.jpg, by work/tho/jmap.json), both cut around the line and enlarged 1.5 times; and the leaf
#    of the Halle printing of 1702 (archive.org 11224615bsb, page/n<leaf>.jpg, 2008 x 2360; work/tho_doubts/img1702/) in an upper and a
#    lower half. Batch file work/tho_doubts/batch.txt; prompt tools/transcription/THO88_DOUBTS_PROMPT.md; the job's line goes to the
#    jobs file of the second round of De veritate (work/ver24_doubts/jobs2.txt).
#  - apply: the reader's answers (work/tho_doubts/out.json; status "read" only) replace the marked words in the page files.
#    Then: export_tr.py thomasius-institutiones-1688 THO88, tho88_data.py work/tho/tho88_data.json,
#    convert_thomasius_institutiones_1688.py work/tho/tho88_data.json. Do not run en_align_tho.py (it would drop the second reading
#    of the flags): run "layers" instead.
#  - notes [--write]: the outcome of the reading, added to the page file's notes_scan (the doubt note of the transcription, exported to
#    texts/thomasius-institutiones-1688/THO88.json) where the mark stays. Round of 2026-12-28: all four unsure; both 1688 copies show the
#    same broken or faint sort, so the marks stay and the 1702 reading is named.
#  - layers <old text.json>: moves the offsets of layers/english.json (fr) and layers/glosses.json (at) of the changed units to the new
#    text, and the quotations (fr) of the flags.
import sys, os, re, json, glob, difflib
from PIL import Image
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from paths import ROOT, WORK
D = os.path.join(WORK, 'tho_doubts'); TR = os.path.join(WORK, 'tr', 'THO88'); IMG = os.path.join(WORK, 'scans', 'img')
ED = 'thomasius-institutiones-1688'; PROMPT = os.path.join(ROOT, 'tools', 'transcription', 'THO88_DOUBTS_PROMPT.md')
JOBS = os.path.join(WORK, 'ver24_doubts', 'jobs2.txt')
# id, scan, body line (0-based, in the page file's body), the marked words, the unit, the leaves of 1702 that hold the place
PLACES = [('t1', 49, 2, 'addu[?]eret', 'Diss.40', [42]),
          ('t2', 348, 2, 'rand[?]', 'II.6.27', [303]),
          ('t3', 542, 27, 'H[?]res', 'II.11.39', [427, 428]),
          ('t4', 789, 1, 'privign[i]', 'III.3.218', [618])]

def page(s): return json.load(open(os.path.join(TR, 's%04d.json' % s)))

def block(im):
    """The rows of the text block: the first and last rows with ink across a fifth of the width."""
    w, h = im.size; px = im.load(); rows = []
    for y in range(0, h, 2):
        dark = sum(1 for x in range(0, w, 4) if px[x, y] < 110)
        if dark > 0.05 * (w / 4): rows.append(y)
    return (rows[0], rows[-1]) if rows else (0, h)

def around(f, k, n, out):
    im = Image.open(f).convert('L'); w, h = im.size; y0, y1 = block(im); pt = (y1 - y0) / max(n, 1)
    y = y0 + (k + 0.5) * pt; box = (0, max(0, int(y - 6 * pt)), w, min(h, int(y + 6 * pt)))
    c = im.crop(box); c.resize((int(c.width * 1.5), int(c.height * 1.5)), Image.LANCZOS).save(out, quality=92)
    return out

def prep():
    jmap = json.load(open(os.path.join(WORK, 'tho', 'jmap.json'))); os.makedirs(os.path.join(D, 'crops'), exist_ok=True); lines = []
    for pid, s, k, old, unit, leaves in PLACES:
        P = page(s); body = P['body'].split('\n'); n = len(body)
        assert old in body[k], (pid, body[k])
        imgs = [('base copy (1688), around the line', around(os.path.join(IMG, 'THO88', 'p%04d.jpg' % s), k, n, os.path.join(D, 'crops', '%s_base.jpg' % pid)))]
        vol, jp, _ = jmap[str(s)]
        imgs.append(('check copy (1688, the same printing), around the line',
                     around(os.path.join(IMG, 'THO88' + vol, 'p%04d.jpg' % jp), k, n, os.path.join(D, 'crops', '%s_check.jpg' % pid))))
        for lf in leaves:
            im = Image.open(os.path.join(D, 'img1702', 'n%d.jpg' % lf)).convert('L'); w, h = im.size
            for half, box in (('upper', (0, 0, w, h // 2 + 60)), ('lower', (0, h // 2 - 60, w, h))):
                out = os.path.join(D, 'crops', '%s_1702_n%d_%s.jpg' % (pid, lf, half)); im.crop(box).save(out, quality=90)
                imgs.append(('Halle 1702, leaf %d, %s half' % (lf, half), out))
        ctx = '\n'.join(body[max(0, k - 2):k + 3]); ctx = ctx.replace(old, '⟦' + old + '⟧', 1)
        lines.append('ITEM %s | scan %d (p. %s) | unit %s | body line %d of the page file\nIMAGES:\n%s\nFILE TEXT (the place in ⟦ ⟧; " / " is a line break): %s\n' % (
            pid, s, P.get('page', ''), unit, k + 1, '\n'.join('- %s: %s' % (a, b) for a, b in imgs), ctx.replace('\n', ' / ')))
    open(os.path.join(D, 'batch.txt'), 'w').write('\n'.join(lines))
    job = 'Read %s and follow it. Batch t01: %s (%d items). Write: %s' % (PROMPT, os.path.join(D, 'batch.txt'), len(PLACES), os.path.join(D, 'out.json'))
    keep = [l for l in (open(JOBS).read().splitlines() if os.path.exists(JOBS) else []) if 'THO88_DOUBTS_PROMPT' not in l]
    open(JOBS, 'w').write('\n'.join(keep + [job]) + '\n')
    print(len(PLACES), 'items', len(glob.glob(os.path.join(D, 'crops', '*.jpg'))), 'images; job added to', JOBS)

NOTES = {
    't1': "Third reading (Claude Opus, 2026-12-28): base and check copy show the same broken sort between 'addu' and 'eret'; Halle 1702 (p. 39) reads 'adduceret'. The mark stays.",
    't2': "Third reading (Claude Opus, 2026-12-28): base copy 'rand' and a speck, check copy a faint upright stroke (an under-inked i?); Halle 1702 (p. 216) reads 'declarandi'. The mark stays.",
    't3': "Third reading (Claude Opus, 2026-12-28): both 1688 copies show a faint roundish trace after 'H', probably e, æ not ruled out; Halle 1702 (p. 341) reads 'Heres'. The mark stays.",
    't4': "Third reading (Claude Opus, 2026-12-28): both 1688 copies show only a faint dot after 'privign' (an under-inked i?); Halle 1702 (p. 529) reads 'privigni'. The mark stays.",
}

def notes(write):
    V = {v['id']: v for v in json.load(open(os.path.join(D, 'out.json'))).get('items', [])}
    for pid, s, k, old, unit, leaves in PLACES:
        if V.get(pid, {}).get('status') == 'read': continue   # a settled reading is applied by apply
        P = page(s); ns = P.get('notes_scan', '')
        if NOTES[pid] in ns: print(pid, s, 'note there'); continue
        P['notes_scan'] = (ns.rstrip() + ' ' if ns else '') + NOTES[pid]; print(pid, s, P['notes_scan'][-160:])
        if write: json.dump(P, open(os.path.join(TR, 's%04d.json' % s), 'w'), ensure_ascii=False)

def apply(write):
    V = {v['id']: v for v in json.load(open(os.path.join(D, 'out.json'))).get('items', [])}
    for pid, s, k, old, unit, leaves in PLACES:
        v = V.get(pid, {}); new = v.get('reading', '')
        if v.get('status') != 'read' or not new or new == old: print(pid, s, old, 'kept', '|', v.get('status'), v.get('note', '')[:120]); continue
        P = page(s); body = P['body'].split('\n'); assert old in body[k], (pid, body[k])
        body[k] = body[k].replace(old, new, 1); P['body'] = '\n'.join(body); print(pid, s, old, '->', new, '|', v.get('note', '')[:120])
        if write: json.dump(P, open(os.path.join(TR, 's%04d.json' % s), 'w'), ensure_ascii=False)

def layers(old_path):
    O = {u['id']: u['text'] for u in json.load(open(old_path))['units']}
    N = {u['id']: u['text'] for u in json.load(open(os.path.join(ROOT, 'editions', ED, 'text.json')))['units']}
    changed = [u for u in N if O.get(u) != N[u]]; print('units changed', changed)
    def mapper(o, n):
        ops = difflib.SequenceMatcher(None, o, n, autojunk=False).get_opcodes()
        def mp(x, end=False):
            for tag, i1, i2, j1, j2 in ops:
                if i1 <= x < i2 or (end and x == i2 and tag == 'equal'): return j1 + (x - i1) if tag == 'equal' else (j2 if end else j1)
            return len(n)
        return mp
    F = os.path.join(ROOT, 'editions', ED, 'layers', 'english.json'); L = json.load(open(F)); raw = open(F).read()
    for u in changed:
        mp = mapper(O[u], N[u]); x = L['units'].get(u)
        if not x: continue
        x['fr'] = [[mp(a), mp(b, True)] for a, b in x['fr']]
        for fl in x.get('flags', []):
            if fl.get('fr') and fl['fr'] not in N[u]: print('flag quotation not in the new text:', u, fl['fr'])
    open(F, 'w').write(json.dumps(L, ensure_ascii=False, separators=(',', ':')) + ('\n' if raw.endswith('\n') else ''))   # the layer's own layout
    G = os.path.join(ROOT, 'editions', ED, 'layers', 'glosses.json'); GL = json.load(open(G)); graw = open(G).read()
    for g in GL['items']:
        if g['unit'] in changed and g['at'][0][0] == 't':
            mp = mapper(O[g['unit']], N[g['unit']]); p, a, b = g['at'][0]; g['at'] = [[p, mp(a), mp(b, True)]]
            assert N[g['unit']][g['at'][0][1]:g['at'][0][2]] == g['text'], g['id']
    open(G, 'w').write(json.dumps(GL, ensure_ascii=False, separators=(',', ':')) + ('\n' if graw.endswith('\n') else ''))
    print('layers moved')

if __name__ == '__main__':
    if sys.argv[1] == 'prep': prep()
    elif sys.argv[1] == 'apply': apply('--write' in sys.argv)
    elif sys.argv[1] == 'notes': notes('--write' in sys.argv)
    elif sys.argv[1] == 'layers': layers(sys.argv[2])
