# QC of the System text (work/sys/data.json) against the archive.org OCR of the Glasgow 1755 print (two volumes, djvu text).
# Usage: python tools/transcription/sys_qc.py work/sys
# Each chapter's text is aligned word by word with its stretch of the OCR (long s read as f: s and f are made one letter).
# Writes <dir>/qc.json: for each chapter the share of words matched, the text runs the OCR lacks (margins or notes in the text?),
# and the OCR runs the text lacks that are found in the edition's notes or margins (text lost into a note or margin?).
import difflib, html, json, os, re, sys

D = sys.argv[1]
data = json.load(open(os.path.join(D, 'data.json'), encoding='utf-8'))


def words(t):
    t = t.lower().replace('ſ', 's').replace('s', 'f').replace('æ', 'ae').replace('œ', 'oe')
    t = re.sub(r'(\w)-\s*\n\s*(\w)', r'\1\2', t)
    return re.findall(r'[a-z]+', t)


def plain(h): return html.unescape(re.sub(r'<span class="pb"[^>]*>[^<]*</span>', ' ', re.sub(r'<span class="para"></span>', ' ', h)).replace('<i>', '').replace('</i>', '')) if True else ''


def strip_tags(h): return html.unescape(re.sub(r'<[^>]+>', '', re.sub(r'<span class="pb"[^>]*>[^<]*</span>', ' ', h)))


ocr = {v: words(open(os.path.join(D, 'systemmoralphilo0%dhutc.txt' % v), encoding='utf-8', errors='replace').read()) for v in (1, 2)}
chap = {}
order = []
for s in data['sections']:
    k = s['id'] if s['kind'] == 'front' and s['id'] in ('Ded', 'Subs') else 'Pref' if s['id'].startswith('Pref') else '.'.join(s['id'].split('.')[:2])
    if k not in chap: chap[k] = {'text': [], 'side': [], 'vol': 2 if (s['pages'][0]['vol'] == 'II') else 1}; order.append(k)
    chap[k]['text'] += words(strip_tags(s['html']))
    chap[k]['side'] += words(' '.join(strip_tags(n['html']) for n in s['notes']) + ' ' + s.get('margin', ''))
out = {}
ptr = {1: 0, 2: 0}
idx = {}
for v in (1, 2):
    d = {}
    O = ocr[v]
    for i in range(len(O) - 4): d.setdefault(' '.join(O[i:i + 5]), []).append(i)
    idx[v] = d
for k in order:
    c = chap[k]; v = c['vol']; A = c['text']
    if not A: continue
    O = ocr[v]
    # locate the start: the offsets of the chapter's first 5-grams found once in the OCR
    offs = []
    for i in range(min(300, len(A) - 4)):
        hits = idx[v].get(' '.join(A[i:i + 5]), [])
        if len(hits) == 1: offs.append(hits[0] - i)
    offs.sort()
    start = max(0, (offs[len(offs) // 2] if offs else ptr[v]) - 60)
    win = O[start:start + int(len(A) * 1.35) + 400]
    sm = difflib.SequenceMatcher(None, A, win, autojunk=False)
    ops = sm.get_opcodes()
    matched = sum(b.size for b in sm.get_matching_blocks())
    ins, lost = [], []
    side = ' '.join(c['side'])
    for tag, i1, i2, j1, j2 in ops:
        if tag in ('insert', 'replace') and j2 - j1 >= 6:
            run = win[j1:j2]
            # an OCR run found in the notes or margins of the edition: text that went into a note or margin?
            for x in range(0, len(run) - 5):
                g = ' '.join(run[x:x + 6])
                if g in side and g not in ' '.join(A): lost.append(' '.join(run)); break
        if tag in ('delete', 'replace') and i2 - i1 >= 4:
            ins.append(' '.join(A[i1:i2]))
    last = max((b.b + b.size for b in sm.get_matching_blocks() if b.size), default=0)
    ptr[v] = start + last
    out[k] = {'words': len(A), 'matched': round(matched / len(A), 3), 'text_not_in_ocr': ins, 'ocr_in_notes_or_margins': lost}
    print(k, len(A), out[k]['matched'], len(ins), len(lost))
json.dump(out, open(os.path.join(D, 'qc.json'), 'w'), ensure_ascii=False, indent=1)
