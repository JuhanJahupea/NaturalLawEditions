#!/usr/bin/env python3
"""Hutcheson, A System of Moral Philosophy (Glasgow 1755; sigla SYS55I, SYS55II): QC of the page transcriptions.

Usage: python3 -I tools/transcription/sys55_qc.py [VOL ...] [--scans a,b,c]
       python3 -I tools/transcription/sys55_qc.py --structure

Each transcribed page (work/sys/sys55/tr/<VOL>/s<NNNN>.json) is compared word by word with two other readings:
- the archive.org OCR of the same leaf (work/sys/sys55/ocr/<VOL>.json, sys55_ocr.py): head, text, margins, notes and foot
  run together in the OCR's order;
- the Liberty Fund text of the 1.1 edition (editions/hutcheson-system-1755/text.json): the stretch of its units that the
  1.1 page breaks give to that scan (with 40 words more on each side), its notes and its marginal titles.
Words are compared without case, accents and punctuation, line-end hyphens joined. Against the Liberty Fund text s and f
stay apart; against the OCR, which reads long s as f, s and f are one letter, and so are u and v, i and j. Heading lines
(after <<H>>, <<BOOK n>>, <<CHAP n>> and the front-matter markers) and the title pages and contents are not in the Liberty
Fund text: they are compared with the OCR only ("ocr-only": a word the OCR has nowhere, not even nearly).
For each run of words where the transcription and the Liberty Fund text differ, the OCR decides: a transcribed word the OCR
lacks makes the run a "suspect"; words of the Liberty Fund text that the OCR has and the transcription lacks make it
"missing"; a difference of s and f alone is "longs"; else the run is a Liberty Fund difference ("lf"). Runs that differ
only by spacing are skipped. Where the words agree, their punctuation is compared ("punct", inverted commas and note calls
left out) and Greek words with their accents ("greek"). "calls": the note calls of the text do not answer the notes of
the page. Notes are matched to the most like Liberty Fund note of the units on the page and the pages beside it; marginal
titles likewise.
--structure: the markers read as unit ids (a chapter opened without a numeral gives .0 before a "I.", else .1; a repeated
numeral gives "b") against the section ids of the 1.1 edition; the printed page numbers against the page map; the number of
note calls against the number of notes of each page; italic tags per line. Writes work/sys/sys55/qc/structure.json.
Writes work/sys/sys55/qc/<VOL>.json ({scan: {words, lfShare, ocrShare, items: [{zone, kind, line, t, lf}]}}) and prints
the suspects and missing words, page by page.
"""
import difflib
import json
import os
import re
import sys
import unicodedata

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from paths import ROOT, WORK  # noqa: E402

D = os.path.join(WORK, 'sys', 'sys55')
ED = os.path.join(ROOT, 'editions', 'hutcheson-system-1755')
VOLS = {'SYS55I': 'I', 'SYS55II': 'II'}
PAD = 40


def strict(w):
    """Folded for the Liberty Fund text: lower case, no accents, no punctuation; s and f stay apart."""
    w = unicodedata.normalize('NFD', w.lower())
    w = ''.join(c for c in w if not unicodedata.combining(c))
    w = w.replace('ſ', 's').replace('æ', 'ae').replace('œ', 'oe').replace('ς', 'σ')
    return re.sub(r'[^\w]', '', w)


def fold(w):
    """Folded for the OCR: as strict, and s = f, u = v, i = j."""
    return strict(w).replace('f', 's').replace('v', 'u').replace('j', 'i')


CALLS = '*†‡§‖¶'


def punct(w):
    """The punctuation of a word: inverted commas and note calls left out, apostrophes made one, accents left out."""
    w = w.replace('’', "'").replace('‘', "'")
    w = ''.join(c for c in unicodedata.normalize('NFD', w) if not unicodedata.combining(c))
    return re.sub(r'[\w“”"' + CALLS + ']', '', w)


def calls(text):
    return [c for c in re.sub(r'<[^>]+>', '', text) if c in CALLS]


def greek(w):
    return bool(re.search(r'[\u0370-\u03ff\u1f00-\u1fff]', w))


HEADS = ('<<H>>', '<<BOOK', '<<PART', '<<CHAP', '<<TITLE>>', '<<PREFACE>>', '<<CONTENTS>>', '<<SUBSCRIBERS>>')


def tokens(text, heads=None):
    """Words of a text with their line numbers (1-based), line-end hyphens joined; markup and markers dropped.
    heads: a list that receives the words of heading lines (after <<H>>, <<BOOK n>>, <<CHAP n>> and the front-matter
    markers, up to the next <<P>> or <<§ n>>); those words are left out of the result."""
    out = []
    lines = text.split('\n')
    carry = None
    head = subs = False
    for n, line in enumerate(lines, 1):
        if line.startswith('<<'):
            head = line.startswith(HEADS)
            subs = line.startswith('<<SUBSCRIBERS>>')
            continue
        if head and subs and n > 1 and 'SUBSCRIBERS' in lines[n - 2] and not lines[n - 2].startswith('<<'):
            head = False
        line = re.sub(r'</?i>', '', line)
        ws = line.split()
        if carry is not None and ws:
            ws[0] = carry[0] + ws[0]
            n0 = carry[1]
            carry = None
        else:
            n0 = None
        for k, w in enumerate(ws):
            ln = n0 if (k == 0 and n0) else n
            if k == len(ws) - 1 and w.endswith('-') and len(w) > 1 and n < len(lines) and not lines[n].startswith('<<'):
                carry = (w[:-1], ln)
                continue
            if head and heads is not None:
                heads.append((w, ln, fold(w), strict(w)))
            else:
                out.append((w, ln))
    if carry:
        out.append(carry)
    return [(w, ln, fold(w), strict(w)) for w, ln in out if fold(w)]


def lf_words(text):
    return [(w, 0, fold(w), strict(w)) for w in text.split() if fold(w)]


def load_lf():
    t = json.load(open(os.path.join(ED, 'text.json'), encoding='utf-8'))
    per = {'I': [], 'II': []}
    notes, margins = {}, {}
    for u in t['units']:
        p0 = u['pages'][0]
        cuts = [(0, p0['scan'])] + [(b[0], b[2]) for b in u.get('pb', [])]
        txt = u['text']
        for at in sorted(set(u.get('para', [])), reverse=True):
            txt = txt[:at] + ' ' + txt[at:]
        # para offsets shift the page-break offsets: count the spaces put in before each
        paras = sorted(set(u.get('para', [])))
        cuts = [(a + sum(1 for q in paras if q <= a), sc) for a, sc in cuts]
        for k, (a, scan) in enumerate(cuts):
            b = cuts[k + 1][0] if k + 1 < len(cuts) else len(txt)
            vol = p0['vol'] if k == 0 else u['pb'][k - 1][1]
            for w in lf_words(txt[a:b]):
                per[vol].append(w + (scan, u['id']))
        for p in u['pages']:
            key = (p['vol'], p['scan'])
            notes.setdefault(key, []).extend((u['id'], n) for n in u.get('notes', []))
            margins.setdefault(key, []).extend((u['id'], m) for m in u.get('margin', '').split(' · ') if m)
    return per, notes, margins


def ocr_words(leaf):
    return tokens('\n'.join(leaf['lines']))


def compare(T, L, O, zone):
    """T, L, O: lists of (word, line, folded, ...). Returns items and counts."""
    items = []
    ft, fo = [x[2] for x in T], [x[2] for x in O]
    st, sl = [x[3] for x in T], [x[3] for x in L]
    in_o = set()
    sm = difflib.SequenceMatcher(None, ft, fo, autojunk=False)
    for a, b, size in sm.get_matching_blocks():
        in_o.update(range(a, a + size))
    o_set = set(fo)
    sm = difflib.SequenceMatcher(None, st, sl, autojunk=False)
    same_l = 0
    ops = sm.get_opcodes()
    for k, (op, i1, i2, j1, j2) in enumerate(ops):
        if op == 'equal':
            same_l += i2 - i1
            for a, b in zip(T[i1:i2], L[j1:j2]):
                if greek(a[0]):
                    na = unicodedata.normalize('NFC', a[0].replace('’', "'"))
                    nb = unicodedata.normalize('NFC', b[0].replace('’', "'").replace('\u0311', '\u0342'))
                    if na != nb:
                        items.append({'zone': zone, 'line': a[1], 't': a[0], 'lf': b[0], 'kind': 'greek'})
                elif punct(a[0]) != punct(b[0]) and not (a[0].endswith('-') and punct(a[0])[:-1] == punct(b[0])):
                    items.append({'zone': zone, 'line': a[1], 't': a[0], 'lf': b[0], 'kind': 'punct'})
            continue
        if zone == 'body' and (k == 0 or k == len(ops) - 1) and op == 'insert':
            continue  # the Liberty Fund window runs past the page
        tw = T[i1:i2]
        lw = L[j1:j2]
        if ''.join(x[3] for x in tw) == ''.join(x[3] for x in lw):
            continue  # the same letters, spaced otherwise
        sus = [x for n, x in enumerate(tw, i1) if n not in in_o]
        miss = [x for x in lw if x[2] in o_set and x[2] not in ft[max(0, i1 - 3):i2 + 3]]
        if not sus and tw and lw and ''.join(x[2] for x in tw) == ''.join(x[2] for x in lw):
            rec_kind = 'longs'  # s against f: the OCR cannot decide
        else:
            rec_kind = None
        line = tw[0][1] if tw else (T[i1 - 1][1] if i1 else 0)
        rec = {'zone': zone, 'line': line, 't': ' '.join(x[0] for x in tw), 'lf': ' '.join(x[0] for x in lw)}
        if rec_kind:
            rec['kind'] = rec_kind
        elif sus:
            rec['kind'] = 'suspect'
            rec['unsupported'] = ' '.join(x[0] for x in sus)
        elif miss and op != 'replace':
            rec['kind'] = 'missing'
        else:
            rec['kind'] = 'lf'
        items.append(rec)
    return items, same_l, len(in_o)


def ocr_has(w, ocr_join, ocr_set):
    if w in ocr_set or (len(w) > 3 and w in ocr_join):
        return True
    return bool(difflib.get_close_matches(w, ocr_set, n=1, cutoff=.75))


def best(text, cands):
    ft = [x[2] for x in tokens(text)]
    top, score = None, 0
    for c in cands:
        fc = [x[2] for x in lf_words(c)]
        r = difflib.SequenceMatcher(None, ft, fc, autojunk=False).ratio()
        if r > score:
            top, score = c, r
    return top, score


def structure():
    """The markers read as unit ids, against the units of the 1.1 edition; printed pages against the page map; note calls
    against the notes of each page; italic tags per line."""
    t = json.load(open(os.path.join(ED, 'text.json'), encoding='utf-8'))
    old = [u['id'] for u in t['units'] if u['kind'] == 'section']
    pm = {(p['vol'], p['scan']): p for p in json.load(open(os.path.join(D, 'pagemap.json'), encoding='utf-8'))['pages']}
    seq, where = [], {}
    book = chap = None
    pending = None  # a chapter opened by <<P>> before its first numeral
    out = {'pages': [], 'calls': [], 'italic': [], 'units': []}
    for vol in VOLS:
        for f in sorted(os.listdir(os.path.join(D, 'tr', vol))):
            if not re.fullmatch(r's\d{4}\.json', f):
                continue
            p = json.load(open(os.path.join(D, 'tr', vol, f), encoding='utf-8'))
            scan = p['scan']
            exp = pm[(vol, scan)]['printed']
            if p.get('kind') == 'text' and (p.get('page') or '') != exp:
                out['pages'].append((vol, scan, exp, p.get('page')))
            lines = p['body'].split('\n')
            for n, line in enumerate(lines, 1):
                if line.count('<i>') != line.count('</i>'):
                    out['italic'].append((vol, scan, n, line))
                m = re.match(r'<<(BOOK|CHAP|§) (\d+)>>', line)
                if m:
                    k, num = m.group(1), int(m.group(2))
                    if k == 'BOOK':
                        book, chap = num, None
                    elif k == 'CHAP':
                        chap, pending = num, (vol, scan, n)
                    else:
                        if pending:
                            if num > 1:
                                seq.append('%s.%d.1' % ('I' * book, chap))
                            elif pending[1] != scan or any(x.startswith('<<P>>') for x in lines[pending[2]:n]):
                                seq.append('%s.%d.0' % ('I' * book, chap))
                            pending = None
                        uid = '%s.%d.%d' % ('I' * book, chap, num)
                        while uid in seq:
                            uid += 'b'
                        seq.append(uid)
                        where[uid] = (vol, scan)
            bc = [c for c in re.sub(r'<[^>]+>', '', p['body']) if c in CALLS]
            nc = [n['mark'] for n in p.get('notes', []) if n['mark'] != 'cont']
            if len(bc) != len(nc):
                out['calls'].append((vol, scan, ' '.join(bc), ' '.join(nc)))
    sm = difflib.SequenceMatcher(None, old, seq, autojunk=False)
    for op, i1, i2, j1, j2 in sm.get_opcodes():
        if op != 'equal':
            out['units'].append((op, old[i1:i2], seq[j1:j2], [where.get(u) for u in seq[j1:j2]]))
    print('units: 1.1 has %d sections, the markers give %d' % (len(old), len(seq)))
    for x in out['units']:
        print('  ', x)
    print('printed pages that differ from the page map (%d):' % len(out['pages']))
    for x in out['pages']:
        print('  ', x)
    print('pages whose calls and notes differ in number (%d):' % len(out['calls']))
    for x in out['calls']:
        print('  ', x)
    print('lines with unbalanced italic tags: %d' % len(out['italic']), out['italic'][:10])
    json.dump(out, open(os.path.join(D, 'qc', 'structure.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1)


def main():
    if '--structure' in sys.argv:
        return structure()
    args = [a for a in sys.argv[1:] if not a.startswith('--')]
    only = None
    if '--scans' in sys.argv:
        only = {int(x) for x in sys.argv[sys.argv.index('--scans') + 1].split(',')}
        args = [a for a in args if not re.fullmatch(r'[\d,]+', a)]
    vols = args or list(VOLS)
    per, lnotes, lmargins = load_lf()
    os.makedirs(os.path.join(D, 'qc'), exist_ok=True)
    for vol in vols:
        v = VOLS[vol]
        ocr = {l['scan']: l for l in json.load(open(os.path.join(D, 'ocr', vol + '.json'), encoding='utf-8'))['leaves']}
        LF = per[v]
        res = {}
        tot = {'suspect': 0, 'missing': 0, 'longs': 0, 'calls': 0, 'lf': 0, 'punct': 0, 'greek': 0, 'ocr-only': 0, 'words': 0}
        for f in sorted(os.listdir(os.path.join(D, 'tr', vol))):
            m = re.fullmatch(r's(\d{4})\.json', f)
            if not m:
                continue
            scan = int(m.group(1))
            if only and scan not in only:
                continue
            p = json.load(open(os.path.join(D, 'tr', vol, f), encoding='utf-8'))
            if p.get('kind') == 'blank':
                continue
            items = []
            O = ocr_words(ocr[scan]) if scan in ocr else []
            oset = {x[2] for x in O}
            ojoin = ''.join(x[2] for x in O)
            H = []
            T = tokens(p['body'], H)
            for x in H:
                if not ocr_has(x[2], ojoin, oset):
                    items.append({'zone': 'heading', 'line': x[1], 't': x[0], 'lf': '', 'kind': 'ocr-only'})
            idx = [k for k, x in enumerate(LF) if x[4] == scan]
            L = LF[max(0, idx[0] - PAD):idx[-1] + 1 + PAD] if idx else []
            if L:
                it, same_l, same_o = compare(T, L, O, 'body')
                items += it
            else:
                same_l = 0
                same_o = len([1 for x in T if x[2] in oset])
                for x in T:
                    if not ocr_has(x[2], ojoin, oset):
                        items.append({'zone': 'body', 'line': x[1], 't': x[0], 'lf': '', 'kind': 'ocr-only'})
            # notes
            cands = [n['text'] for _, n in lnotes.get((v, scan), [])] + \
                    [n['text'] for _, n in lnotes.get((v, scan - 1), [])] + [n['text'] for _, n in lnotes.get((v, scan + 1), [])]
            for k, n in enumerate(p.get('notes', [])):
                top, score = best(n['text'], cands)
                if not top or score < .5:
                    items.append({'zone': 'note%d' % k, 'line': 0, 't': n['text'][:80], 'lf': '', 'kind': 'note-unmatched'})
                    continue
                Tn, Ln = tokens(n['text']), lf_words(top)
                it, _, _ = compare(Tn, Ln, O, 'note%d' % k)
                items += it
            # margins
            mc = [m for _, m in lmargins.get((v, scan), [])] + [m for _, m in lmargins.get((v, scan - 1), [])] + \
                 [m for _, m in lmargins.get((v, scan + 1), [])]
            for k, mg in enumerate(p.get('margin', [])):
                top, score = best(mg['text'], mc)
                if not top or score < .5:
                    items.append({'zone': 'margin%d' % k, 'line': mg['line'], 't': mg['text'], 'lf': '', 'kind': 'margin-unmatched'})
                    continue
                it, _, _ = compare(tokens(mg['text']), lf_words(top), O, 'margin%d' % k)
                for x in it:
                    x['line'] = mg['line']
                items += it
            bc = [c for c in calls(p['body'])]
            nc = [n['mark'] for n in p.get('notes', []) if n['mark'] != 'cont']
            if [c for c in bc if c != '¶'] != [c for c in ''.join(nc) if c in CALLS and c != '¶'] and len(bc) != len(nc):
                items.append({'zone': 'calls', 'line': 0, 't': ' '.join(bc), 'lf': ' '.join(nc), 'kind': 'calls'})
            nw = len(T)
            res[scan] = {'words': nw, 'lfShare': round(same_l / nw, 3) if nw and L else None,
                         'ocrShare': round(same_o / nw, 3) if nw else None, 'items': items}
            tot['words'] += nw
            for x in items:
                if x['kind'] in tot:
                    tot[x['kind']] += 1
            bad = [x for x in items if x['kind'] not in ('lf', 'punct', 'greek')]
            print('%s %d p.%s: %d words, LF %s, OCR %s; %d LF differences, %d punctuation, %d to look at' % (
                vol, scan, p.get('page', ''), nw, res[scan]['lfShare'], res[scan]['ocrShare'],
                sum(1 for x in items if x['kind'] == 'lf'), sum(1 for x in items if x['kind'] == 'punct'), len(bad)))
            for x in bad:
                print('   %-14s %-8s line %3s  T: %s | LF: %s' % (x['kind'], x['zone'], x['line'], x['t'][:70], x['lf'][:70]))
        out = os.path.join(D, 'qc', vol + ('_part' if only else '') + '.json')
        json.dump(res, open(out, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
        print(vol, tot, '->', out)


if __name__ == '__main__':
    main()
