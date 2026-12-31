# pei_fix.py: corrections of the transcription of pufendorf-einleitung-1682 that the open problems settle (2026-12-30). The page
# files (texts/pufendorf-einleitung-1682/PEI82.json) stay as exported; tools/transcription/pei_data.py applies these fixes to
# each page as it reads it (apply()).
#   python3 -I tools/transcription/pei_fix.py notes    the side-note screen: candidates, crops and the reader batch
#   python3 -I tools/transcription/pei_fix.py check    lists what apply() changes
#  - Side notes (item 15.4): the DTA transcription lost the line-end hyphen of some words divided in the side notes, and the
#    notes kept a space there ("deß mensch lichen"). Screen: a note line not ending in a hyphen, the next line beginning with a
#    small letter, and the two pieces joined a word of the collection's German texts (pei_1683.vocabulary()) while one piece is
#    rare there (5 times or fewer): 17 of the 588 line ends of the notes without a hyphen. Claude Sonnet read each on a crop of
#    the DTA image (READ_NOTES_PROMPT_PEI.md, work/pufendorf_einleitung/notes/out/n00.json): all 17 are one word divided at the
#    line end, and the print sets no hyphen at any of them (two not sure: a faint mark after "menſch" and "Crom"). The DTA did
#    not lose a hyphen there; the print has none. JOIN lists them; apply() puts a hyphen at the line end, so that pei_data's
#    margin_text() joins the word.
#  - The Register (item 15.6): two entries run two words together where the DTA lost a space: "Bauren-Kriegin Teutſchland"
#    (scan 928), "warumb er zu Romſeye" (scan 935). REG splits them.
#  - TEXT: slips of the transcription in the body that the collation of pei_1683.py found. C.8.7 (p. 582, scan 612): the print
#    reads "das Reich abtreten Anno 1212." where the transcription had "das Reich Anno 1212. abtreten": the OCR of two copies of
#    the 1682 sheets (BSB 11343463bsb and 10408178bsb) and Claude Opus on a crop of the 1682 lines (work/pufendorf_einleitung/
#    later/read/out/o00.json, C.8.7@1309) read the same order, and so do 1683 and 1684.
import json, os, re, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
ED = 'pufendorf-einleitung-1682'
W = os.path.join(ROOT, 'work', 'pufendorf_einleitung', 'notes')
PROMPT = os.path.join(ROOT, 'tools', 'transcription', 'READ_NOTES_PROMPT_PEI.md')
# (scan, note index on the page, line index in the note): the line ends joined (filled from the readings)
JOIN = [(31, 0, 2), (56, 0, 2), (87, 5, 0), (91, 1, 0), (92, 0, 0), (224, 0, 0), (264, 0, 2), (318, 0, 0), (437, 0, 2),
        (551, 0, 1), (588, 0, 1), (621, 2, 0), (700, 1, 1), (742, 1, 0), (744, 1, 1), (795, 0, 0), (909, 0, 5)]
REG = [(928, 'Bauren-Kriegin Teutſchland', 'Bauren-Krieg in Teutſchland'), (935, 'zu Romſeye', 'zu Rom ſeye')]
# (scan, old line, new line): body lines corrected (filled from the readings)
TEXT = [(612, 'derſtand das Reich Anno 1212. abtreten', 'derſtand das Reich abtreten Anno 1212.')]


def apply(p):
    """The page with the fixes: a hyphen put back at the line ends of JOIN, the Register's spaces, the lines of TEXT."""
    s = int(p['scan'])
    if any(j[0] == s for j in JOIN):
        p = dict(p); p['margin'] = [dict(m) for m in p['margin']]
        for sc, k, i in JOIN:
            if sc != s: continue
            L = p['margin'][k]['text'].split('\n'); assert not L[i].rstrip().endswith('-'), (s, k, i)
            L[i] = L[i].rstrip() + '-'; p['margin'][k]['text'] = '\n'.join(L)
    for sc, old, new in REG + TEXT:
        if sc != s: continue
        if p is not None and old in p['body']:
            p = dict(p); assert p['body'].count(old) == 1, (s, old); p['body'] = p['body'].replace(old, new)
        else:
            raise AssertionError('fix not on its page: %d %r' % (s, old))
    return p


def candidates():
    import pei_1683 as P
    V = P.vocabulary(); pages = json.load(open(os.path.join(ROOT, 'texts', ED, 'PEI82.json'), encoding='utf-8'))['pages']
    out = []; ends = 0
    W1 = r'(?:[^\W\d_]|[\u0300-\u036f])+'
    for pg in pages:
        for k, m in enumerate(pg.get('margin') or []):
            L = m['text'].split('\n')
            for i in range(len(L) - 1):
                a, b = L[i].rstrip(), L[i + 1].lstrip()
                if not a or not b or re.search(r'[-⸗=¬]$', a): continue
                ends += 1
                ta = re.findall(W1 + '$', a); tb = re.match(W1, b)
                if not ta or not tb: continue
                wa, wb = ta[0], tb.group()
                if wb[0].islower() and V.get(P.fold(wa + wb), 0) > 0 and min(V.get(P.fold(wa), 0), V.get(P.fold(wb), 0)) <= 5:
                    out.append({'scan': pg['scan'], 'note': k, 'line': i, 'at': m['line'], 'pieces': [wa, wb], 'text': m['text'],
                                'page': pg['page']})
    return out, ends


def margin_crop(pg, note, out):
    """The outer margin of the DTA image beside the note (right on odd pages, left on even), from a line above it to a line
    below its end."""
    import pei_errata as PE
    from PIL import Image
    fn = PE.P.DTAIMG % pg['scan']; im = Image.open(fn).convert('L'); runs = PE.dta_rows(fn)
    n = len(PE.page_lines(pg)); k = len(note['text'].split('\n'))
    first = max(1, int(note['at']) - 1); last = int(note['at']) + k
    if len(runs) in (n + 1, n + 2):
        lo = runs[min(len(runs) - 1, first)][0]; hi = runs[min(len(runs) - 1, last)][1]
    else:
        top, bot = (runs[0][0], runs[-1][1]) if runs else (0, im.height); lh = (bot - top) / (n + 2)
        lo, hi = top + first * lh, top + (last + 1) * lh
    odd = (pg['scan'] - 30) % 2 == 1
    box = (int(im.width * 0.58), max(0, lo - 40), im.width, min(im.height, hi + 40)) if odd else (0, max(0, lo - 40), int(im.width * 0.42), min(im.height, hi + 40))
    im.crop(box).save(out, quality=88)


def cmd_notes():
    import shutil
    C, ends = candidates()
    pages = {p['scan']: p for p in json.load(open(os.path.join(ROOT, 'texts', ED, 'PEI82.json'), encoding='utf-8'))['pages']}
    shutil.rmtree(W, ignore_errors=True)
    for d in ('crops', 'in', 'out'): os.makedirs(os.path.join(W, d))
    items = []
    for c in C:
        cid = 's%d.n%d.l%d' % (c['scan'], c['note'], c['line'])
        img = os.path.join(W, 'crops', cid + '.jpg'); margin_crop(pages[c['scan']], c, img)
        items.append({'id': cid, 'image': img, 'note': c['text'].split('\n'), 'line': c['line'] + 1, 'pieces': c['pieces'],
                      'page': 'p. %s' % c['page']})
    fi = os.path.join(W, 'in', 'n00.json'); fo = os.path.join(W, 'out', 'n00.json')
    with open(fi, 'w', encoding='utf-8') as f: f.write('[\n' + ',\n'.join(json.dumps(x, ensure_ascii=False) for x in items) + '\n]\n')
    job = {'task': 'PEI side notes n00: Einleitung 1682, %d line ends of side notes on the DTA images' % len(items), 'model': 'Claude Sonnet',
           'prompt': 'Read %s and follow it. Input %s, output %s.' % (PROMPT, fi, fo)}
    json.dump([job], open(os.path.join(W, 'jobs.json'), 'w'), ensure_ascii=False, indent=1)
    print('line ends without a hyphen', ends, 'candidates', len(items))


if __name__ == '__main__':
    a = sys.argv[1:]
    if a[:1] == ['notes']: cmd_notes()
    elif a[:1] == ['check']:
        pages = json.load(open(os.path.join(ROOT, 'texts', ED, 'PEI82.json'), encoding='utf-8'))['pages']
        n = sum(1 for p in pages if apply(p) is not p); print('pages changed', n, 'joins', len(JOIN), 'register', len(REG), 'text', len(TEXT))
    else: sys.exit('usage: pei_fix.py notes | check')
