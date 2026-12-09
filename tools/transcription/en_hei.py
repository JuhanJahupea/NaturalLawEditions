# en_hei.py: the English of A Methodical System of Universal Law (London 1741, George Turnbull's translation of Heineccius's
# Elementa iuris naturae et gentium, Halle 1738; Liberty Fund 2008, ed. Thomas Ahnert and Peter Schroeder), body text only,
# by §: I.n and II.n (book, §; the §§ run through each book). Left out by type size: the notes (9.5 pt), the marginal
# summaries (8 pt), running heads, headings. Left out by place: the editors' front matter, Turnbull's dedication, preface and
# contents, his "Remarks" after the chapters and the book, the Supplement and the Discourse, the bibliography and index.
# The 1741 page numbers the edition prints ("<23>") and the note calls (*, †) are dropped.
# Writes work/en/hei/units.json: {unit: {page, text}}, page = the Liberty Fund page (PDF page index minus 23) where the § begins.
import os, re, sys, json, collections
import pymupdf
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from paths import WORK
PDF = WORK + '/en/hei/Heineccius_UniversalLaw1545_LFeBk.pdf'
ROM = {'i': 1, 'v': 5, 'x': 10, 'l': 50, 'c': 100, 'd': 500}
def rom(s): return sum(ROM[c] * (-1 if i + 1 < len(s) and ROM[s[i + 1]] > ROM[c] else 1) for i, c in enumerate(s))
def text_of(line):
    """The line's text, with the spaces the PDF leaves out put back from the gaps between characters."""
    out, prev = [], None
    for s in line['spans']:
        for c in s['chars']:
            if prev is not None and c['bbox'][0] - prev > 0.6 and out and out[-1] != ' ' and c['c'] != ' ': out.append(' ')
            out.append(c['c']); prev = c['bbox'][2]
    return ''.join(out).strip()
def size(line):
    s = [x for x in line['spans'] if ''.join(c['c'] for c in x['chars']).strip()]
    if not s: return 0
    n = collections.Counter()
    for x in s: n[round(x['size'], 1)] += len(x['chars'])
    return n.most_common(1)[0][0]
def clean(lines):
    t = ''
    for l in lines:
        if t.endswith('-') and l[:1].isalpha() and t[-2:-1].isalpha(): t = t[:-1] + l
        else: t = (t + ' ' + l) if t else l
    t = re.sub(r'-\s*<\s*[0-9ivxlc]+\s*>\s*', '', t); t = re.sub(r'\s*<\s*[0-9ivxlc]+\s*>\s*', ' ', t)
    t = re.sub(r'(?<=\S)[*†‡]+', '', t)
    return re.sub(r'\s+', ' ', t).strip()
def units():
    d = pymupdf.open(PDF); U = collections.OrderedDict(); PG = {}; cur = None; book = 1
    for pn in range(34, 554):
        if pn >= 346: book = 2
        page = pn - 23  # the printed page: the running heads agree on every page that has one
        for b in d[pn].get_text('rawdict')['blocks']:
            for l in b.get('lines', []):
                if not (60 < l['bbox'][1] < 600): continue
                t = text_of(l); sz = size(l)
                if sz >= 12:
                    m = re.match(r'section([ivxlcd]+)$', t.replace(' ', '').lower())
                    if m: cur = '%s.%d' % ('I' * book, rom(m.group(1))); U[cur] = []; PG[cur] = str(page)
                    elif t.lower().replace(' ', '').startswith('remarksonthis'): cur = None
                    continue
                if cur and 10.8 <= sz <= 11.6 and l['bbox'][0] < 330: U[cur].append(t)
    return collections.OrderedDict((k, {'page': PG[k], 'text': clean(v)}) for k, v in U.items())
if __name__ == '__main__':
    U = units(); json.dump(U, open(WORK + '/en/hei/units.json', 'w'), ensure_ascii=False, indent=0)
    bk = collections.Counter(k.split('.')[0] for k in U)
    print(len(U), 'units;', sum(len(v['text'].split()) for v in U.values()), 'words;', dict(bk))
