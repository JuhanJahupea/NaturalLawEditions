# Read Liberty Fund's OLL PDF of Hutcheson, Philosophiae moralis institutio compendiaria (ed. Turco, 2007; OLL title 2059, PDF v6.0)
# into paragraphs with their PDF pages. Italic runs are marked \x01...\x02. Running heads and footers are dropped.
# Usage (as a module): from hut_pdf import paragraphs; paras = paragraphs('work/hut/pdf/Hutcheson_1417_EBk_v6.0.pdf')
# Each paragraph: {'pg': first PDF page, 'pages': [pages], 'text': str with '\n' at line ends and '\x0c<pg>\x0c' at page breaks,
#                  'size': font size of its first span, 'bold': bool}
import re
import pymupdf

HEAD = ('Online Library of Liberty:', 'Moral Philosophy', 'PLL v6.0 (generated', 'http://oll.libertyfund.org/title/2059')


def line_text(l):
    out = []; ital = False
    for s in l['spans']:
        it = 'Italic' in s['font']
        if it != ital: out.append('\x01' if it else '\x02'); ital = it
        out.append(s['text'])
    if ital: out.append('\x02')
    return re.sub('\x01(\\s*)\x02', r'\1', ''.join(out))


def blocks(path):
    d = pymupdf.open(path)
    for pno in range(d.page_count):
        for b in d[pno].get_text('dict')['blocks']:
            lines = [l for l in b.get('lines', []) if l['spans']]
            if not lines: continue
            sz = round(lines[0]['spans'][0]['size'])
            if sz == 10: continue  # running head and footer
            txt = [line_text(l) for l in lines]
            if pno == 0 and sz != 12: pass
            if all(re.fullmatch(r'\d+', t.strip()) for t in txt) and lines[0]['bbox'][1] > 780: continue  # page number
            yield {'pg': pno + 1, 'lines': txt, 'size': sz, 'bold': 'Bold' in lines[0]['spans'][0]['font'],
                   'x1': lines[-1]['bbox'][2], 'top': lines[0]['bbox'][1]}


def paragraphs(path):
    """PDF blocks joined across page breaks: a block that opens a page continues the last paragraph when that paragraph's last line
    runs to the right margin, or when it starts lower-case."""
    out = []; prev_pg = None
    for b in blocks(path):
        first = re.sub('[\x01\x02]', '', b['lines'][0])
        cont = (out and b['pg'] != prev_pg and b['size'] == 12 and out[-1]['size'] == 12 and not out[-1]['bold'] and
                first != '[Back to Table of Contents]' and (out[-1]['x1'] > 440 or first[:1].islower()))
        if cont:
            p = out[-1]; p['text'] += '\x0c%d\x0c' % b['pg'] + '\n'.join(b['lines']); p['pages'].append(b['pg']); p['x1'] = b['x1']
        else:
            out.append({'pg': b['pg'], 'pages': [b['pg']], 'text': '\n'.join(b['lines']), 'size': b['size'], 'bold': b['bold'], 'x1': b['x1']})
        prev_pg = b['pg']
    return out


if __name__ == '__main__':
    import sys
    P = paragraphs(sys.argv[1])
    print(len(P))
    for p in P[:5]: print(p['pg'], repr(p['text'][:100]))
