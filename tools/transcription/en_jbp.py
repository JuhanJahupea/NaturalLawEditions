# en_jbp.py: the English of The Rights of War and Peace (London 1738, translated from Barbeyrac's French of 1724; Liberty Fund
# 2005, ed. Richard Tuck), body text only, by unit: Ded (the dedication to Louis XIII), Prol.n (the §§ of the Preliminary
# Discourse), B.C.S (book, chapter, §). Left out by type size: Barbeyrac's notes (9.5 pt), the marginal summaries (7.8 pt),
# the note calls (6.4 pt), running heads, chapter titles. Left out by place: Tuck's introduction and apparatus, the translator's
# Life of Grotius, the contents, the indexes and Tuck's appendix. The 1738 page numbers the edition prints ("<xiv>") are dropped.
# Writes work/en/jbp/units.json: {unit: {page, text}}, page = the Liberty Fund page (the PDF's page label) where the unit begins.
import os, re, sys, json, collections
import pymupdf
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from paths import WORK
ROM = {'I': 1, 'V': 5, 'X': 10, 'L': 50, 'C': 100}
def rom(s): return sum(ROM[c] * (-1 if i + 1 < len(s) and ROM[s[i + 1]] > ROM[c] else 1) for i, c in enumerate(s))
def toroman(n):
    out = ''
    for v, r in ((100, 'C'), (90, 'XC'), (50, 'L'), (40, 'XL'), (10, 'X'), (9, 'IX'), (5, 'V'), (4, 'IV'), (1, 'I')):
        while n >= v: out += r; n -= v
    return out
def text_of(line):
    """The line's text, with the spaces the PDF leaves out put back from the gaps between characters; note calls dropped."""
    out, prev = [], None
    for s in line['spans']:
        if s['size'] < 7: continue
        for c in s['chars']:
            if prev is not None and c['bbox'][0] - prev > 0.6 and out and out[-1] != ' ' and c['c'] != ' ': out.append(' ')
            out.append(c['c']); prev = c['bbox'][2]
    return ''.join(out).strip()
def body(line):
    s = [x for x in line['spans'] if x['size'] >= 7 and ''.join(c['c'] for c in x['chars']).strip()]
    if not s or not (45 < line['bbox'][1] < 575) or any(x['size'] > 12 for x in s): return False
    n = sum(len(x['chars']) for x in s); b = sum(len(x['chars']) for x in s if 10.3 < x['size'] < 11.5)
    return b >= 0.6 * n and not all('SC' in x['font'] and x['size'] < 11 for x in s)
def clean(lines):
    t = ''
    for l in lines:
        if t.endswith('-') and l[:1].isalpha() and t[-2:-1].isalpha(): t = t[:-1] + l
        else: t = (t + ' ' + l) if t else l
    t = re.sub(r'-\s*<\s*[0-9ivxlc]+\s*>\s*', '', t); t = re.sub(r'\s*<\s*[0-9ivxlc]+\s*>\s*', ' ', t)
    return re.sub(r'\s+', ' ', t).strip()
def units():
    U = collections.OrderedDict(); PG = {}; cur = None; nxt = None; book = chap = 0
    for v in (1, 2, 3):
        d = pymupdf.open(WORK + '/en/jbp/1032-0%d_LFeBk.pdf' % v)
        for pn in range(len(d)):
            if v == 1 and pn < 112: continue
            if v == 3 and pn >= 470: break
            txt = d[pn].get_text()
            if v == 1 and pn == 116: cur, nxt = 'Prol', 1
            for b in d[pn].get_text('rawdict')['blocks']:
                for l in b.get('lines', []):
                    sp = [x for x in l['spans'] if x['size'] > 12]
                    head = ''.join(c['c'] for x in sp for c in x['chars']).replace(' ', '')
                    if head.startswith('chapter'): book, chap, cur, nxt = v, rom(head[7:].upper()), None, 1; continue
                    if not body(l): continue
                    t = text_of(l)
                    if v == 1 and 112 <= pn < 116:
                        if pn == 112 and l['bbox'][1] < 230: continue
                        U.setdefault('Ded', []).append(t); PG.setdefault('Ded', d[pn].get_label()); continue
                    m = re.match(r'([IVXLC]+)\.\s', t)
                    if m and nxt and rom(m.group(1)) == nxt and m.group(1) == toroman(nxt):
                        cur = 'Prol.%d' % nxt if not chap else '%d.%d.%d' % (book, chap, nxt); nxt += 1; U[cur] = []; PG[cur] = d[pn].get_label()
                    if cur and cur != 'Prol': U[cur].append(t)
    return collections.OrderedDict((k, {'page': PG[k], 'text': clean(v)}) for k, v in U.items())
if __name__ == '__main__':
    U = units(); json.dump(U, open(WORK + '/en/jbp/units.json', 'w'), ensure_ascii=False, indent=0)
    ch = collections.Counter(re.sub(r'\.\d+$', '', k) for k in U)
    print(len(U), 'units;', sum(len(v['text'].split()) for v in U.values()), 'words;', 'Prol', ch['Prol'], '; chapters', len([c for c in ch if c[0].isdigit()]))
    print(' '.join('%s:%d' % (c, n) for c, n in ch.items()))
