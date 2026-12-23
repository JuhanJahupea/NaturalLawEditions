#!/usr/bin/env python3
"""Pufendorf, De jure naturae et gentium (Amsterdam 1688; siglum DJN88): the reading batches.

Usage: python3 -I tools/transcription/djn_batches.py

Writes work/djng/batches.json: {"jobs": [{"vol", "batch", "task", "check", "img", "out", "checkOut",
"skipTranscribe"}]}. Scans 74-1011 (title, the two prefaces, pp. 1-928, the Index capitum), 12 scans a batch;
the last batch takes the remainder. Batch djn00 (scans 74-85: title, prefaces, pp. 1-4) is the pilot.
First reading: Claude Sonnet with TRANSCRIBE_PROMPT_DJN.md; second reading: Claude Opus with CHECK_PROMPT_DJN.md.
"""
import json
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from paths import ROOT, WORK  # noqa: E402

FIRST, LAST, SIZE = 74, 1011, 12
T = os.path.join(ROOT, 'tools', 'transcription')
D = os.path.join(WORK, 'djng')


def main():
    starts = list(range(FIRST, LAST + 1, SIZE))
    if LAST + 1 - starts[-1] < SIZE // 2:
        starts.pop()
    jobs = []
    for k, a in enumerate(starts):
        b = starts[k + 1] - 1 if k + 1 < len(starts) else LAST
        name = 'djn%02d' % k
        jobs.append({
            'vol': 'DJN88',
            'batch': name,
            'task': 'Read %s/TRANSCRIBE_PROMPT_DJN.md and follow it. Your range: SIGLUM DJN88, scans %d to %d.' % (T, a, b),
            'check': 'Read %s/CHECK_PROMPT_DJN.md and follow it. Your batch: %s, SIGLUM DJN88, scans %d to %d.' % (T, name, a, b),
            'img': '%s/img/p<NNNN>a.jpg and p<NNNN>b.jpg, NNNN = %04d to %04d' % (D, a, b),
            'out': '%s/tr/DJN88/s<NNNN>.json, NNNN = %04d to %04d' % (D, a, b),
            'checkOut': '%s/tr/DJN88_check/%s.json' % (D, name),
            'skipTranscribe': False,
        })
    out = os.path.join(D, 'batches.json')
    json.dump({'jobs': jobs}, open(out, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    print(out, len(jobs), 'batches', jobs[0]['task'], '...', jobs[-1]['task'])


if __name__ == '__main__':
    main()
