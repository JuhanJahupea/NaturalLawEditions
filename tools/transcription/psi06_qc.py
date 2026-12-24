#!/usr/bin/env python3
"""Checks of the transcription of Pufendorf, De statu imperii Germanici, editio posthuma (Berlin 1706; siglum PSI06).

Usage: python3 -I tools/transcription/psi06_qc.py [--dir PSI06] [--scans a-b]

Reads work/pufendorf_statu/psi06/tr/<dir>/s<NNNN>.json and work/pufendorf_statu/psi06/pagemap.json (psi06_batches.py).
Checks: a file for every leaf the map marks for transcription (and none for leaves 79-80); printed page numbers against
the map; the markers DEDICATIO (6), PRAEFATIO (12), LECTORI (22), MEZERAI (25), TEXTUS (28) and CAPUT 1-8 at the map's
leaves; the § markers 1-n in order in each chapter, with the count of the 1667 edition's §§ beside them (the 1706 text
can differ); catchwords against the next page's first word; marks of doubt; the readers' notes.
Witness: the share of a page's 8-letter sequences (accents folded, long s and f as one letter, u and v as one, j as i)
found in archive.org's OCR of the same page in the Florence copy (bub_gb_AksQ4N0BfhYC, the copy read) and in the Naples
copy (bub_gb_isCqvsZmPLkC, the same printing; Naples leaf = page + 19 in the text, the same leaf in the front matter).
The lowest pages are listed for reading.
"""
import collections
import json
import os
import re
import statistics
import sys
import unicodedata
import xml.etree.ElementTree as ET

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from paths import ROOT, WORK  # noqa: E402

D = os.path.join(WORK, 'pufendorf_statu')
VOL = sys.argv[sys.argv.index('--dir') + 1] if '--dir' in sys.argv else 'PSI06'
TR = os.path.join(D, 'psi06', 'tr', VOL)
MAP = json.load(open(os.path.join(D, 'psi06', 'pagemap.json'), encoding='utf-8'))
LEAVES = {r['leaf']: r for r in MAP['leaves']}
WANT = [n for n, r in LEAVES.items() if r['transcribe'] or r['kind'] == 'blank']
if '--scans' in sys.argv:
    a, b = map(int, sys.argv[sys.argv.index('--scans') + 1].split('-'))
    WANT = [n for n in WANT if a <= n <= b]
MARKS = [('DEDICATIO', 6), ('PRAEFATIO', 12), ('LECTORI', 22), ('MEZERAI', 25), ('TEXTUS', 28)]
CHAP = {int(k): v for k, v in MAP['chapters'].items()}


def fold(s):
    s = re.sub(r'<<[^>]*>>|<[^<>\n]{0,20}>|\[[^\[\]\n]{0,40}\]', '', s)
    s = re.sub(r'-\n', '', s)
    out = []
    for ch in s.lower():
        c = unicodedata.normalize('NFD', ch)[0]
        if c in 'ſf':
            c = 's'
        if c in 'uv':
            c = 'u'
        if c == 'j':
            c = 'i'
        if c == 'æ':
            out.append('ae'); continue
        if c == 'œ':
            out.append('oe'); continue
        if 'a' <= c <= 'z':
            out.append(c)
    return ''.join(out)


def ocr_pages(f):
    if not os.path.exists(f):
        return []
    t = ET.parse(f).getroot()
    return [fold(' '.join((w.text or '') for w in obj.iter('WORD')).replace('- ', '')) for obj in t.iter('OBJECT')]


def main():
    P = [json.load(open(os.path.join(TR, 's%04d.json' % n), encoding='utf-8')) for n in WANT
         if os.path.exists(os.path.join(TR, 's%04d.json' % n))]
    print(len(P), 'page files of', len(WANT), 'in', TR, dict(collections.Counter(p.get('kind') for p in P)))
    print('missing:', [n for n in WANT if not os.path.exists(os.path.join(TR, 's%04d.json' % n))])
    have = [int(f[1:5]) for f in os.listdir(TR) if re.fullmatch(r's\d{4}\.json', f)] if os.path.isdir(TR) else []
    print('files for leaves not to transcribe:', sorted(n for n in have if n not in LEAVES or not (LEAVES[n]['transcribe'] or LEAVES[n]['kind'] == 'blank')))
    bad = [(p['scan'], p.get('page'), LEAVES[p['scan']]['page']) for p in P
           if (p.get('page') or '') != LEAVES[p['scan']]['page'].strip('[]') and not LEAVES[p['scan']]['page'].startswith('[')]
    bad += [(p['scan'], p.get('page'), LEAVES[p['scan']]['page']) for p in P if LEAVES[p['scan']]['page'].startswith('[') and p.get('page')]
    print('page numbers other than the map:', bad)
    marks = [(m.group(1), p['scan']) for p in P for m in re.finditer(r'<<([A-Z]+)>>', p.get('body', '')) if m.group(1) != 'P']
    want = [m for m in MARKS if m[1] in WANT]
    print('markers:', marks, '' if marks == want else '(expected %s)' % want)
    caps = [(int(m.group(1)), p['scan']) for p in P for m in re.finditer(r'<<CAPUT (\d+)>>', p.get('body', ''))]
    print('CAPUT markers not at the map\'s leaves:', [c for c in caps if CHAP.get(c[0]) != c[1]],
          'missing', sorted(c for c in CHAP if CHAP[c] in WANT and c not in {x for x, s in caps}))
    n67 = collections.Counter()
    try:
        T = json.load(open(os.path.join(ROOT, 'editions', 'pufendorf-de-statu-imperii-1667', 'text.json'), encoding='utf-8'))
        for u in T['units']:
            if u.get('kind') == 'section':
                n67[u['div']] += 1
    except Exception:
        pass
    roman = ['', 'I', 'II', 'III', 'IV', 'V', 'VI', 'VII', 'VIII']
    seq, ch = [], 0
    for p in P:
        for m in re.finditer(r'<<CAPUT (\d+)>>|<<§ (\d+)>>', p.get('body', '')):
            if m.group(1):
                ch = int(m.group(1))
            else:
                seq.append((ch, int(m.group(2)), p['scan']))
    for c in range(1, 9):
        ns = [(n, s) for cc, n, s in seq if cc == c]
        if not ns and CHAP[c] not in WANT:
            continue
        oos = [x for k, x in enumerate(ns) if x[0] != (ns[0][0] if ns else 1) + k]
        print('chap. %d: %d § markers (%s); 1667: %s §§; out of sequence %s' % (
            c, len(ns), '%d-%d' % (ns[0][0], ns[-1][0]) if ns else '-', n67.get(roman[c], '?'), oos[:6]))
    cw = []
    for x, y in zip(P, P[1:]):
        c = re.sub(r'<[^>]+>', '', x.get('catch') or '').strip()
        if not c:
            if x.get('kind') in ('text', 'preface', 'letter', 'dedication') and y.get('kind') == x.get('kind'):
                cw.append((x['scan'], 'no catchword'))
            continue
        nb = re.sub(r'<<[^>]+>>|<[^>]+>|[\W_“]', '', y.get('body', '')).replace('ſ', 's').lower()
        cc = re.sub(r'[\W_]', '', c).replace('ſ', 's').lower()
        if nb and not nb.startswith(cc):
            cw.append((x['scan'], c, y.get('body', '')[:24]))
    print('catchwords that differ from the next first word:', len(cw), cw[:30])
    print('margin notes', sum(len(p.get('margin', [])) for p in P), '; footnotes', sum(len(p.get('notes', [])) for p in P),
          '; doubts [?]/[...]/[word?]:', [(p['scan'], len(re.findall(r'\[\?\]|\[\.\.\.\]|\[[^\]]+\?\]', p.get('body', ''))))
                                         for p in P if re.search(r'\[\?\]|\[\.\.\.\]|\[[^\]]+\?\]', p.get('body', ''))])
    print('notes_scan:')
    for p in P:
        if p.get('notes_scan'):
            print('  ', p['scan'], p['notes_scan'][:160])
    F = ocr_pages(os.path.join(D, 'ia', 'bub_gb_AksQ4N0BfhYC', 'bub_gb_AksQ4N0BfhYC_djvu.xml'))
    N = ocr_pages(os.path.join(D, 'ia', 'bub_gb_isCqvsZmPLkC', 'bub_gb_isCqvsZmPLkC_djvu.xml'))
    res = []
    for p in P:
        mine = fold(p.get('body', ''))
        if len(mine) < 200:
            continue
        n = p['scan']
        pg = LEAVES[n]['page']
        nl = int(pg) + 19 if pg.isdigit() and int(pg) >= 9 else n
        near = lambda O, i: ''.join(O[j] for j in (i - 1, i, i + 1) if 0 <= j < len(O))  # noqa: E731
        so, sn = near(F, n), near(N, nl)
        M = [mine[i:i + 8] for i in range(0, len(mine) - 7, 4)]
        res.append((round(sum(m in so for m in M) / len(M), 2), round(sum(m in sn for m in M) / len(M), 2), n))
    if res:
        res.sort(key=lambda r: max(r[0], r[1]))
        print('OCR witness: %d pages; median Florence %.2f, Naples %.2f; lowest (Florence, Naples, scan): %s' % (
            len(res), statistics.median(r[0] for r in res), statistics.median(r[1] for r in res), res[:15]))


if __name__ == '__main__':
    main()
