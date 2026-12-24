#!/usr/bin/env python3
"""Hutcheson, A System of Moral Philosophy (Glasgow 1755; sigla SYS55I, SYS55II): the page map.

Usage: python3 -I tools/transcription/sys55_pagemap.py

Writes work/sys/sys55/pagemap.json: {"description", "vols", "pages": [{"vol", "scan", "kind", "printed", "read", "units",
"ocrWords"}]}, one entry for every leaf archive.org serves (scandata addToAccessFormats true).
- scan: the archive.org leaf number (jp2 file number); the BookReader page index is scan - 1.
- kind: cover, endpaper, title, blank, dedication, preface, contents, subscribers, text, library (end leaves, stamps).
- printed: the page number the page should carry (roman in the preface; "" where the print has none).
- read: true for the pages the readers transcribe. Blank pages inside the book get a page file from the builder.
- units: the units of the 1.1 edition (Liberty Fund text) whose pages name this scan, first and last.
- ocrWords: words in archive.org's OCR of the leaf.
Volume I (systemmoralphilo01hutc): title 7, dedication 9 (versos 8 and 10 blank), preface pp. i-xlviii scans 11-58, contents
of vol. I 59-60, subscribers 61-66, pp. 1-358 scans 67-424 (page = scan - 66). Volume II (systemmoralphilo02hutc): title 7,
contents of vol. II 9-10, pp. 1-380 scans 11-390 (page = scan - 10); p. 148 (scan 158) is blank.
"""
import json
import os
import re
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from paths import ROOT, WORK  # noqa: E402

D = os.path.join(WORK, 'sys', 'sys55')
IA = {'SYS55I': 'systemmoralphilo01hutc', 'SYS55II': 'systemmoralphilo02hutc'}
EDVOL = {'SYS55I': 'I', 'SYS55II': 'II'}


def roman(n):
    out = ''
    for v, s in ((40, 'xl'), (10, 'x'), (9, 'ix'), (5, 'v'), (4, 'iv'), (1, 'i')):
        while n >= v:
            out += s
            n -= v
    return out


def leaves(ia):
    x = open(os.path.join(WORK, 'sys', 'ia', ia, ia + '_scandata.xml'), encoding='utf-8').read()
    out = []
    for n, b in re.findall(r'<page leafNum="(\d+)">(.*?)</page>', x, re.S):
        if re.search(r'<addToAccessFormats>true</addToAccessFormats>', b):
            out.append(int(n))
    return out


def kind_of(vol, s):
    if vol == 'SYS55I':
        if s == 1 or s >= 430:
            return 'cover', ''
        if 2 <= s <= 6:
            return 'endpaper', ''
        if s == 7:
            return 'title', ''
        if s in (8, 10):
            return 'blank', ''
        if s == 9:
            return 'dedication', ''
        if 11 <= s <= 58:
            return 'preface', roman(s - 10)
        if s in (59, 60):
            return 'contents', ''
        if 61 <= s <= 66:
            return 'subscribers', ''
        if 67 <= s <= 424:
            return 'text', str(s - 66)
        return 'library', ''
    if s == 1 or s >= 396:
        return 'cover', ''
    if 2 <= s <= 6:
        return 'endpaper', ''
    if s == 7:
        return 'title', ''
    if s == 8:
        return 'blank', ''
    if s in (9, 10):
        return 'contents', ''
    if s == 158:
        return 'blank', '148'
    if 11 <= s <= 390:
        return 'text', str(s - 10)
    return 'library', ''


def main():
    text = json.load(open(os.path.join(ROOT, 'editions', 'hutcheson-system-1755', 'text.json'), encoding='utf-8'))
    on = {}
    for u in text['units']:
        for p in u.get('pages', []):
            on.setdefault((p['vol'], p['scan']), []).append(u['id'])
    pages = []
    for vol, ia in IA.items():
        ocr = {l['scan']: l['words'] for l in json.load(open(os.path.join(D, 'ocr', vol + '.json')))['leaves']}
        for s in leaves(ia):
            k, printed = kind_of(vol, s)
            us = on.get((EDVOL[vol], s), [])
            pages.append({'vol': vol, 'scan': s, 'kind': k, 'printed': printed,
                          'read': k in ('title', 'dedication', 'preface', 'contents', 'subscribers', 'text'),
                          'units': [us[0], us[-1]] if us else [], 'ocrWords': ocr.get(s, 0)})
    desc = __doc__.split('\n\n', 2)[2].strip()
    out = {'description': desc, 'vols': {v: {'ia': ia, 'url': 'https://archive.org/details/%s' % ia} for v, ia in IA.items()},
           'pages': pages}
    json.dump(out, open(os.path.join(D, 'pagemap.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=0)
    from collections import Counter
    for vol in IA:
        c = Counter(p['kind'] for p in pages if p['vol'] == vol)
        print(vol, dict(c), 'read', sum(p['read'] for p in pages if p['vol'] == vol))
    print('read in all', sum(p['read'] for p in pages))
    # checks: every text page with units, every read page with OCR words
    print('read pages with no OCR words', [(p['vol'], p['scan']) for p in pages if p['read'] and p['ocrWords'] < 40])
    print('text pages the 1.1 edition does not name', [(p['vol'], p['scan']) for p in pages if p['kind'] == 'text' and not p['units']])


if __name__ == '__main__':
    main()
