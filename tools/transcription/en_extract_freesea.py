# en_extract_freesea.py: Hakluyt's English of Grotius's Mare liberum from the Online Library of Liberty PDF of The Free Sea
# (ed. David Armitage, Liberty Fund 2004).
# Usage: python3 tools/transcription/en_extract_freesea.py <free_sea_OLL.pdf> <out.json>
# Reads PDF pages 15-53 (the dedication "To the Princes and Free States of the Christian World", chapters 1-13, the two letters of
# the king of Spain). Out: {"source", "sections": [{"key": "Ded" | "I".."XIII" | "App", "title", "paras": [{"text", "page"}]}]}.
#  - page: the page number the OLL PDF prints at its foot (= PDF page).
#  - Note calls (a span of figures set close after the text before it) are dropped; the editor's notes are at the end of the PDF and are not read.
#  - A paragraph begins after a gap of more than 20 points, at the left margin, with a capital, when the text before it ends a
#    sentence; verse (indented) stays in its paragraph. "Finis" and "Soli Deo Laus et Gloria" are left out.
#  - Greek letters the PDF lacks stand as "?": en_align_mare.py restores them from the Latin.
import json, re, sys
import pymupdf
src, out = sys.argv[1:3]
D = pymupdf.open(src)
ROM = ['', 'I', 'II', 'III', 'IV', 'V', 'VI', 'VII', 'VIII', 'IX', 'X', 'XI', 'XII', 'XIII']
secs, cur = [], None
def section(key):
    global cur
    cur = {'key': key, 'title': '', 'paras': []}; secs.append(cur)
mode = None; prev_y = None; prev_text = ''; prev_short = False
for pn in range(14, 53):
    page = pn + 1
    lines = []
    for b in D[pn].get_text('dict')['blocks']:
        for l in b.get('lines', []):
            y = l['bbox'][1]
            if y < 60 or y > 780: continue
            sp = l['spans']; parts = []
            for k, s in enumerate(sp):
                t = s['text']
                if re.fullmatch(r'\d{1,3}', t) and k and not sp[k - 1]['text'].endswith(' '):   # a note call
                    if k + 1 < len(sp) and sp[k + 1]['text'][:1].isalpha(): parts.append(' ')
                    continue
                parts.append(t)
            t = ''.join(parts).strip()
            if not t or t == '[Back to Table of Contents]': continue
            lines.append((y, l['bbox'][0], max(s['size'] for s in sp), t))
    lines.sort()
    first = True
    for y, x, size, t in lines:
        if size >= 15:   # headings
            if t.startswith('To The Princes'): section('Ded'); cur['title'] = t; mode = 'H'
            elif t.startswith('The Free Sea, Or'): mode = 'WORK'
            elif re.fullmatch(r'Chapter \d+', t): section(ROM[int(t.split()[1])]); mode = 'H'
            elif cur and cur['key'] == 'App': cur['paras'].append({'text': t, 'page': page}); mode = None   # a letter's salutation
            elif mode == 'H' and cur: cur['title'] = (cur['title'] + ' ' + t).strip()
            prev_y = y; first = False; continue
        if t in ('Finis', 'Soli Deo Laus et Gloria'):
            if cur['key'] != 'App': section('App')
            mode = 'APP'; prev_y = y; continue
        gap = prev_y is not None and not first and y - prev_y > 20
        verse = x > 110
        newp = (mode in ('H', 'APP') or (gap and not verse and t[:1].isupper() and re.search(r'[.?!”’)]$', prev_text))
                or (first and not verse and t[:1].isupper() and re.search(r'[.?!”’)]$', prev_text) and prev_short))
        if newp or not cur['paras']: cur['paras'].append({'text': t, 'page': page})
        else:
            p = cur['paras'][-1]
            p['text'] = p['text'][:-1] + t if re.search(r'\w-$', p['text']) and t[:1].islower() else p['text'] + ' ' + t
        mode = None; prev_y = y; prev_text = t; first = False
    prev_short = bool(lines) and len(lines[-1][3]) < 70
    prev_y = None
for s in secs: s['title'] = re.sub(r'\s+', ' ', s['title']).strip()
json.dump({'source': 'The Free Sea, trans. Richard Hakluyt, ed. David Armitage (Liberty Fund, 2004), OLL PDF (PLL v6.0, 2011)',
           'sections': secs}, open(out, 'w'), ensure_ascii=False, indent=1)
for s in secs: print(s['key'], len(s['paras']), sum(len(p['text']) for p in s['paras']), s['title'][:70])
