#!/usr/bin/env python3
"""Hutcheson, A System of Moral Philosophy (Glasgow 1755; sigla SYS55I, SYS55II): the reading batches.

Usage: python3 -I tools/transcription/sys55_batches.py
       python3 -I tools/transcription/sys55_batches.py --fix SYS55I:s1,s2,... SYS55II:s1,s2,...

Reads work/sys/sys55/pagemap.json (the pages to read) and work/sys/sys55/img/<VOL>/clips.json (the pieces of each page).
Writes work/sys/sys55/batches.json: {"jobs": [{"vol", "batch", "task", "check", "img", "out", "checkOut", "skipTranscribe",
"scans", "pages", "pieces", "what"}]} and the page files of the blank pages (SYS55I scans 8 and 10, SYS55II scans 8 and
158) in work/sys/sys55/tr/<VOL>/.
The first job, SYS55-pilot, holds twelve pages of every kind in vol. I: title (7), dedication (9), preface pp. i-ii (11-12),
contents (59-60), subscribers (61), pp. 1-2 (67-68), p. 185 with two-column notes (251), pp. 227-228, the opening of
Book II (293-294). The other jobs take the remaining pages of each volume in order, about 12 a batch.
First reading: Claude Sonnet with TRANSCRIBE_PROMPT_SYS55.md; second reading: Claude Opus with CHECK_PROMPT_SYS55.md.
"""
import json
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from paths import ROOT, WORK  # noqa: E402

T = os.path.join(ROOT, 'tools', 'transcription')
D = os.path.join(WORK, 'sys', 'sys55')
SIZE = 12
PILOT = [7, 9, 11, 12, 59, 60, 61, 67, 68, 251, 293, 294]
BLANK = {'SYS55I': [(8, ''), (10, '')], 'SYS55II': [(8, ''), (158, '148')]}


def what(pm, vol, scans):
    pp = [pm[(vol, s)] for s in scans]
    kinds = []
    for p in pp:
        if p['kind'] not in kinds:
            kinds.append(p['kind'])
    nums = [p['printed'] for p in pp if p['printed']]
    s = ', '.join(kinds)
    if nums and scans == list(range(scans[0], scans[-1] + 1)):
        s += ', pp. %s-%s' % (nums[0], nums[-1])
    elif nums:
        s += ', pp. ' + ', '.join(nums)
    us = [u for p in pp for u in p['units']]
    if us:
        s += '; units %s to %s' % (us[0], us[-1])
    return s


def job(vol, name, scans, clips, pm):
    lst = ', '.join('%d (%d piece%s)' % (s, len(clips[str(s)]['pieces']), '' if len(clips[str(s)]['pieces']) == 1 else 's')
                    for s in scans)
    return {
        'vol': vol,
        'batch': name,
        'task': 'Read %s/TRANSCRIBE_PROMPT_SYS55.md and follow it. Your range: SIGLUM %s, scans %s.' % (T, vol, lst),
        'check': 'Read %s/CHECK_PROMPT_SYS55.md and follow it. Your batch: %s, SIGLUM %s, scans %s.' % (T, name, vol, lst),
        'img': '%s/img/%s/p<NNNN>_<k>.jpg' % (D, vol),
        'out': '%s/tr/%s/s<NNNN>.json' % (D, vol),
        'checkOut': '%s/tr/check/%s.json' % (D, name),
        'skipTranscribe': False,
        'scans': scans,
        'pages': len(scans),
        'pieces': sum(len(clips[str(s)]['pieces']) for s in scans),
        'what': what(pm, vol, scans),
    }


def fix(specs):
    """Batches for pages read again after a new cut (sys55_crop.py --wide). specs: ["SYS55I:280,286", "SYS55II:19,62"].
    The page files of these scans move to tr/<VOL>_cut/, so that the readers write them afresh in tr/<VOL>/.
    Writes work/sys/sys55/batches_fix.json; batch names <VOL>-fix<k>, logs in tr/check/."""
    pmj = json.load(open(os.path.join(D, 'pagemap.json'), encoding='utf-8'))
    pm = {(p['vol'], p['scan']): p for p in pmj['pages']}
    jobs = []
    for spec in specs:
        vol, ss = spec.split(':')
        scans = sorted(int(x) for x in ss.split(','))
        clips = json.load(open(os.path.join(D, 'img', vol, 'clips.json')))
        cut = os.path.join(D, 'tr', vol + '_cut')
        os.makedirs(cut, exist_ok=True)
        for sc in scans:
            fn = os.path.join(D, 'tr', vol, 's%04d.json' % sc)
            if os.path.exists(fn):
                os.replace(fn, os.path.join(cut, 's%04d.json' % sc))
        n = max(1, -(-len(scans) // SIZE))
        for k in range(n):
            part = scans[len(scans) * k // n:len(scans) * (k + 1) // n]
            jobs.append(job(vol, '%s-fix%d' % (vol, k + 1), part, clips, pm))
    out = os.path.join(D, 'batches_fix.json')
    json.dump({'jobs': jobs}, open(out, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    print(out, len(jobs), 'jobs,', sum(j['pages'] for j in jobs), 'pages,', sum(j['pieces'] for j in jobs), 'pieces')


def main():
    if '--fix' in sys.argv:
        return fix(sys.argv[sys.argv.index('--fix') + 1:])
    pmj = json.load(open(os.path.join(D, 'pagemap.json'), encoding='utf-8'))
    pm = {(p['vol'], p['scan']): p for p in pmj['pages']}
    jobs = []
    for vol in ('SYS55I', 'SYS55II'):
        clips = json.load(open(os.path.join(D, 'img', vol, 'clips.json')))
        os.makedirs(os.path.join(D, 'tr', vol), exist_ok=True)
        for s, printed in BLANK[vol]:
            json.dump({'vol': vol, 'scan': s, 'kind': 'blank', 'page': printed, 'head': '', 'mark': '', 'body': '', 'margin': [],
                       'notes': [], 'catch': '', 'sig': '', 'notes_scan': 'blank page, written by the builder'},
                      open(os.path.join(D, 'tr', vol, 's%04d.json' % s), 'w', encoding='utf-8'), ensure_ascii=False)
        if vol == 'SYS55I':
            jobs.append(job(vol, 'SYS55-pilot', PILOT, clips, pm))
        scans = [p['scan'] for p in pmj['pages'] if p['vol'] == vol and p['read'] and not (vol == 'SYS55I' and p['scan'] in PILOT)]
        n = max(1, round(len(scans) / SIZE))
        for k in range(n):
            part = scans[len(scans) * k // n:len(scans) * (k + 1) // n]
            jobs.append(job(vol, '%s-%02d' % ('SYS55I' if vol == 'SYS55I' else 'SYS55II', k + 1), part, clips, pm))
    os.makedirs(os.path.join(D, 'tr', 'check'), exist_ok=True)
    out = os.path.join(D, 'batches.json')
    json.dump({'jobs': jobs}, open(out, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    print(out, len(jobs), 'jobs,', sum(j['pages'] for j in jobs), 'pages,', sum(j['pieces'] for j in jobs), 'pieces;',
          'pages a job', min(j['pages'] for j in jobs), '-', max(j['pages'] for j in jobs),
          '; pieces a job', min(j['pieces'] for j in jobs), '-', max(j['pieces'] for j in jobs))


if __name__ == '__main__':
    main()
