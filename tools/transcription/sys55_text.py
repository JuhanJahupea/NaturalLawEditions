#!/usr/bin/env python3
"""Hutcheson, A System of Moral Philosophy (Glasgow 1755; sigla SYS55I, SYS55II): the page transcription as a text file.

Usage: python3 -I tools/transcription/sys55_text.py

Reads the page files (work/sys/sys55/tr/<VOL>/s<NNNN>.json, after sys55_apply_check.py) and the page map
(work/sys/sys55/pagemap.json). Writes texts/hutcheson-system-1755/SYS55I.json and SYS55II.json in nle-transcription/1:
{"format", "text", "volume", "scan": {...}, "pages": [{"scan", "kind", "page", "head", "mark", "margin", "body", "notes",
"catch", "sig", "notes_scan"}]}, one record per page of the page map that is read or blank, in scan order. "page" is the page
number as printed (empty where none is printed or the image did not show it).
A page with no page file in work/sys/sys55/tr/<VOL>/ keeps its record from the text file as it was (so the file can be
brought up to date from a few pages read again, after work/ is lost).
"""
import json
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from paths import ROOT, WORK  # noqa: E402

D = os.path.join(WORK, 'sys', 'sys55')
OUT = os.path.join(ROOT, 'texts', 'hutcheson-system-1755')
KEYS = ('scan', 'kind', 'page', 'head', 'mark', 'margin', 'body', 'notes', 'catch', 'sig', 'notes_scan')
VOL = {
    'SYS55I': {'item': 'systemmoralphilo01hutc', 'leaves': 438, 'label': 'vol. I',
               'note': 'scan = leaf of the archive.org item (leafNum of its scandata; the BookReader page index is scan - 1). '
                       'Scans 7 title, 8 blank, 9 dedication, 10 blank, 11-58 the preface pp. i-xlviii (page = scan - 10), '
                       '59-60 contents, 61-66 the subscribers, 67-424 the text pp. 1-358 (page = scan - 66). Not transcribed: '
                       'covers, endpapers and library leaves (0-6, 425-437).'},
    'SYS55II': {'item': 'systemmoralphilo02hutc', 'leaves': 402, 'label': 'vol. II',
                'note': 'scan = leaf of the archive.org item (leafNum of its scandata; the BookReader page index is scan - 1). '
                        'Scans 7 title, 8 blank, 9-10 contents, 11-390 the text pp. 1-380 (page = scan - 10; scan 158, p. 148, '
                        'blank). Not transcribed: covers, endpapers and library leaves (0-6, 391-401).'},
}


def main():
    pm = json.load(open(os.path.join(D, 'pagemap.json'), encoding='utf-8'))['pages']
    os.makedirs(OUT, exist_ok=True)
    for vol, v in VOL.items():
        old = os.path.join(OUT, vol + '.json')
        prev = {r['scan']: r for r in json.load(open(old, encoding='utf-8'))['pages']} if os.path.exists(old) else {}
        kept = 0
        recs = []
        for p in pm:
            if p['vol'] != vol or not (p['read'] or p['kind'] == 'blank'):
                continue
            fn = os.path.join(D, 'tr', vol, 's%04d.json' % p['scan'])
            if os.path.exists(fn):
                r = json.load(open(fn, encoding='utf-8'))
            elif p['scan'] in prev:
                r = prev[p['scan']]
                kept += 1
            elif p['kind'] == 'blank':
                continue
            else:
                raise SystemExit('missing page file: %s' % fn)
            recs.append({k: r.get(k, [] if k in ('margin', 'notes') else '') for k in KEYS})
        item = v['item']
        doc = {
            'format': 'nle-transcription/1',
            'text': 'hutcheson-system-1755',
            'volume': vol,
            'scan': {
                'source': 'University of California Libraries, at archive.org',
                'item': item,
                'url': 'https://archive.org/details/' + item,
                'images': 'https://archive.org/details/%s/page/n<scan - 1>/mode/1up' % item,
                'copy': 'Francis Hutcheson, A System of Moral Philosophy, in Three Books (Glasgow: R. and A. Foulis; London: '
                        'A. Millar and T. Longman, 1755), %s; University of California copy, colour photographs at 400 ppi' % v['label'],
                'pages': len(recs),
                'scans': [r['scan'] for r in recs],
                'note': v['note'],
            },
            'pages': recs,
        }
        out = os.path.join(OUT, vol + '.json')
        with open(out, 'w', encoding='utf-8') as f:
            json.dump(doc, f, ensure_ascii=False, indent=1)
            f.write('\n')
        print(out, len(recs), 'pages;', kept, 'kept from the file as it was')


if __name__ == '__main__':
    main()
