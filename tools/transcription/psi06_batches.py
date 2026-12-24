#!/usr/bin/env python3
"""Pufendorf, De statu imperii Germanici, editio posthuma (Berlin 1706; siglum PSI06): page map and reading batches.

Usage: python3 -I tools/transcription/psi06_batches.py

Copy: archive.org bub_gb_AksQ4N0BfhYC (Biblioteca Nazionale Centrale di Firenze, Google scan, 265 leaves 0-264).
Second copy for doubtful places: bub_gb_isCqvsZmPLkC (Naples), the same printing.

The page map, from the leaves (psi06_crop.py images) and the OCR of both copies:
  0-3      binding, endleaves                                   not transcribed
  4        title page (A1r)                                     p. [1]
  5        its blank verso                                      p. [2]; written here as a blank page
  6-11     the publisher's dedication "Domino Marquardo Ludovico de Prinz", signed Joh. Andreas Rüdiger ()(1r-)(3v)
  12-21    Gundling's preface, "Lectori Benevolo S. P." ()(4r-)(8v), running head PRÆFATIO.
  22-24    "Lectori benevolo salutem" (A2r-A3r), pp. [3]-5      (Seidler: "the second preface of the editio posthuma")
  25-27    Mézeray's letter of 19 August 1666, in French, pp. 6-8
  28-78    the text, pp. 9-59 (page = leaf - 19)
  79-80    a second photograph of pp. 58-59 (leaves 77-78)     not transcribed
  81-261   the text, pp. 60-240 (page = leaf - 21); p. 240 ends "FINIS."
  262-264  endleaves, binding                                   not transcribed
Chapters (CAPUT headings in the OCR): I p. 9 (leaf 28), II p. 41 (60), III p. 74 (95), IV p. 97 (118), V p. 114 (135),
VI p. 174 (195), VII p. 198 (219), VIII p. 231 (252).
No Epistola to Laelius and no Index capitum: the 1706 print has neither.

Writes work/pufendorf_statu/psi06/pagemap.json, work/pufendorf_statu/psi06/tr/PSI06/s0005.json (the blank verso) and
work/pufendorf_statu/psi06/batches.json: {"jobs": [{"vol", "batch", "scans", "task", "check", "img", "out", "checkOut",
"skipTranscribe"}]}. About 12 pages a batch. Batch psi06_00 (leaves 22-33: the gutter page with its second image, the
1706 preface, Mézeray's French, the start of the text, pp. 3-14) is the pilot.
First reading: Claude Sonnet with TRANSCRIBE_PROMPT_PSI06.md; second reading: Claude Opus with CHECK_PROMPT_PSI06.md.
"""
import json
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from paths import ROOT, WORK  # noqa: E402

T = os.path.join(ROOT, 'tools', 'transcription')
D = os.path.join(WORK, 'pufendorf_statu', 'psi06')
ITEM = 'bub_gb_AksQ4N0BfhYC'
SKIP = {5, 79, 80}
CHAPTERS = {1: 28, 2: 60, 3: 95, 4: 118, 5: 135, 6: 195, 7: 219, 8: 252}
FRONT = {4: '[1]', 5: '[2]', 22: '[3]', 23: '4', 24: '5', 25: '6', 26: '7', 27: '8'}
# the pilot first, then the front matter, then the text in batches of 12 pages
GROUPS = [(22, 33), (4, 12), (13, 21)]


def part(n):
    if n <= 3 or n >= 262:
        return 'binding', None
    if n == 4:
        return 'title', 'Titulus'
    if n == 5:
        return 'blank', 'Titulus'
    if n <= 11:
        return 'dedication', 'Dedicatio (Rüdiger)'
    if n <= 21:
        return 'preface', 'Praefatio (Gundling)'
    if n <= 24:
        return 'preface', 'Lectori benevolo'
    if n <= 27:
        return 'letter', 'Lettre de Mezerai'
    if n in (79, 80):
        return 'duplicate', None
    return 'text', None


def page(n):
    if n in FRONT:
        return FRONT[n]
    if 28 <= n <= 80:
        return str(n - 19 if n <= 78 else n - 21)
    if 81 <= n <= 261:
        return str(n - 21)
    return ''


def main():
    os.makedirs(os.path.join(D, 'tr', 'PSI06'), exist_ok=True)
    os.makedirs(os.path.join(D, 'tr', 'PSI06_check'), exist_ok=True)
    chap_at = {v: k for k, v in CHAPTERS.items()}
    ch = 0
    rows = []
    for n in range(0, 265):
        kind, sec = part(n)
        if n in chap_at:
            ch = chap_at[n]
        rows.append({
            'leaf': n, 'kind': kind, 'part': sec or ('Caput %d' % ch if kind == 'text' else None),
            'page': page(n), 'chapterStart': chap_at.get(n),
            'transcribe': kind not in ('binding', 'duplicate', 'blank'),
            'url': 'https://archive.org/details/%s/page/n%d/mode/1up' % (ITEM, n),
            'note': {5: 'blank verso of the title; written by psi06_batches.py',
                     22: 'the Florence copy loses letters in the gutter; second image p0022n.jpg from the Naples copy',
                     79: 'second photograph of p. 58 (leaf 77)', 80: 'second photograph of p. 59 (leaf 78)',
                     261: 'last page, FINIS.'}.get(n, ''),
        })
    json.dump({'format': 'psi06-pagemap/1', 'item': ITEM, 'second': 'bub_gb_isCqvsZmPLkC',
               'chapters': CHAPTERS, 'leaves': rows},
              open(os.path.join(D, 'pagemap.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=0)

    blank = os.path.join(D, 'tr', 'PSI06', 's0005.json')
    if not os.path.exists(blank):
        json.dump({'vol': 'PSI06', 'scan': 5, 'kind': 'blank', 'page': '', 'head': '', 'body': '', 'margin': [],
                   'notes': [], 'catch': '', 'sig': '', 'notes_scan': 'blank verso of the title page (written by the builder)'},
                  open(blank, 'w', encoding='utf-8'), ensure_ascii=False)

    todo = [r['leaf'] for r in rows if r['transcribe'] and r['leaf'] >= 34]
    groups = list(GROUPS)
    for k in range(0, len(todo), 12):
        g = todo[k:k + 12]
        groups.append((g[0], g[-1]))
    jobs = []
    for k, (a, b) in enumerate(groups):
        name = 'psi06_%02d' % k
        scans = [n for n in range(a, b + 1) if n not in SKIP]
        skip = [n for n in range(a, b + 1) if n in SKIP]
        rng = 'scans %d to %d' % (a, b) + (' (not %s)' % ' and '.join(map(str, skip)) if skip else '')
        extra = ' and p0022n.jpg' if a <= 22 <= b else ''
        jobs.append({
            'vol': 'PSI06',
            'batch': name,
            'scans': scans,
            'task': 'Read %s/TRANSCRIBE_PROMPT_PSI06.md and follow it. Your range: SIGLUM PSI06, %s.' % (T, rng),
            'check': 'Read %s/CHECK_PROMPT_PSI06.md and follow it. Your batch: %s, SIGLUM PSI06, %s.' % (T, name, rng),
            'img': '%s/img/p<NNNN>.jpg, NNNN = %04d to %04d%s%s' % (D, a, b, ' (not %s)' % ', '.join('%04d' % n for n in skip) if skip else '', extra),
            'out': '%s/tr/PSI06/s<NNNN>.json, NNNN = %04d to %04d%s' % (D, a, b, ' (not %s)' % ', '.join('%04d' % n for n in skip) if skip else ''),
            'checkOut': '%s/tr/PSI06_check/%s.json' % (D, name),
            'skipTranscribe': False,
        })
    out = os.path.join(D, 'batches.json')
    json.dump({'jobs': jobs}, open(out, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    n_pages = sum(len(j['scans']) for j in jobs)
    print(out, len(jobs), 'batches,', n_pages, 'pages to read;', jobs[0]['task'])
    for j in jobs:
        print(j['batch'], len(j['scans']), j['scans'][0], '-', j['scans'][-1])


if __name__ == '__main__':
    main()
