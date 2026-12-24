#!/usr/bin/env python3
"""Hutcheson, A System of Moral Philosophy (Glasgow 1755; sigla SYS55I, SYS55II): the second reading applied.

Usage: python3 -I tools/transcription/sys55_apply_check.py [--logs GLOB] [--write]

Reads the logs of the second reading (work/sys/sys55/tr/check/*.json, CHECK_PROMPT_SYS55.md, Claude Opus) and applies them to
the page files of the first reading (work/sys/sys55/tr/<VOL>/s<NNNN>.json, Claude Sonnet). Before the first write the first
reading is copied to work/sys/sys55/tr/<VOL>_first/.
- body: a line is replaced where it still reads as the log's "old" (at its line number, or once elsewhere on the page); an
  empty "new" deletes the line; an empty "old" inserts the new line after the given line. Changes are applied from the
  last line up, so the line numbers of the log stay valid.
- head, page, mark, catch, sig, kind: changed where the file still reads as "old".
- margin, notes: the log's complete list replaces the file's.
A page is marked "checked": true once done, so a second run changes nothing. Without --write it only counts.
--logs GLOB: only the logs whose names match (for the pages read again: --logs '*-fix*'). The first reading of a page that
is not yet checked is then kept as tr/<VOL>_first/s<NNNN>_fix.json.
"""
import collections
import glob
import json
import os
import shutil
import sys
import unicodedata

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from paths import WORK  # noqa: E402

D = os.path.join(WORK, 'sys', 'sys55', 'tr')
nfc = lambda x: unicodedata.normalize('NFC', x)  # noqa: E731


def main():
    write = '--write' in sys.argv
    kinds = collections.Counter()
    miss = []
    byscan = collections.defaultdict(list)
    lists = {}
    pages = words = 0
    pat = sys.argv[sys.argv.index('--logs') + 1] if '--logs' in sys.argv else '*.json'
    if not pat.endswith('.json'):
        pat += '.json'
    for f in sorted(glob.glob(os.path.join(D, 'check', pat))):
        for pg in json.load(open(f, encoding='utf-8'))['pages']:
            key = (pg['vol'], int(pg['scan']))
            pages += 1
            words += int(pg.get('words') or 0)
            byscan[key] += pg.get('changes', [])
            for z in ('margin', 'notes'):
                if z in pg:
                    lists[key + (z,)] = pg[z]
    if write:
        for vol in ('SYS55I', 'SYS55II'):
            first = os.path.join(D, vol + '_first')
            if not os.path.exists(first):
                shutil.copytree(os.path.join(D, vol), first)
    changed = rewritten = 0
    for key in sorted(set(byscan) | {k[:2] for k in lists}):
        vol, scan = key
        fn = os.path.join(D, vol, 's%04d.json' % scan)
        if not os.path.exists(fn):
            miss.append((vol, scan, 'no page file'))
            continue
        p = json.load(open(fn, encoding='utf-8'))
        if p.get('checked'):
            continue
        L = p['body'].split('\n')
        ch = byscan.get(key, [])
        for c in sorted([c for c in ch if c.get('zone') == 'body'], key=lambda c: -int(c.get('line') or 0)):
            i = int(c.get('line') or 0) - 1
            old, new = c.get('old', ''), c.get('new', '')
            if old == '':
                L.insert(i + 1, new)
            else:
                here = 0 <= i < len(L) and nfc(L[i]) == nfc(old)
                if not here and [nfc(x) for x in L].count(nfc(old)) != 1:
                    miss.append((vol, scan, c.get('line'), old[:50]))
                    continue
                j = i if here else [nfc(x) for x in L].index(nfc(old))
                if new == '':
                    del L[j]
                else:
                    L[j] = new
            kinds[c.get('kind', 'other')] += 1
            changed += 1
        p['body'] = '\n'.join(L)
        for c in ch:
            z = c.get('zone')
            if z in ('head', 'page', 'mark', 'catch', 'sig', 'kind'):
                if (p.get(z) or '') == c.get('old', ''):
                    p[z] = c.get('new', '')
                    kinds[c.get('kind', 'other')] += 1
                    changed += 1
                else:
                    miss.append((vol, scan, z, c.get('old', '')[:50]))
        for z in ('margin', 'notes'):
            if key + (z,) in lists:
                p[z] = lists[key + (z,)]
                rewritten += 1
        p['checked'] = True
        if write and '--logs' in sys.argv:
            shutil.copy(fn, os.path.join(D, vol + '_first', 's%04d_fix.json' % scan))
        if write:
            json.dump(p, open(fn, 'w', encoding='utf-8'), ensure_ascii=False)
    print('second reading: %d pages, about %d words; %d changes applied %s; %d margin or note lists replaced; not applied %d %s'
          % (pages, words, changed, dict(kinds), rewritten, len(miss), miss))


if __name__ == '__main__':
    main()
