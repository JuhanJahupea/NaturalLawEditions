# ken_ocr.py <archive.org id> [...]: the djvu OCR of an archive.org item, by leaf, for the English layer of Pufendorf's
# De jure naturae et gentium (Kennett's translation, Of the Law of Nature and Nations; work folder work/djng_en, prefix ken_).
# Reads work/djng_en/ia/<id>/<id>_djvu.xml and writes work/djng_en/ia/<id>/leaves.json:
# [{"leaf": n, "w": width, "h": height, "lines": [[text, x0, y0, x1, y1]]}], leaf n = the n-th OBJECT of the djvu (0-based),
# the n of archive.org's page/n<leaf>_w1800.jpg. Long s stays as the OCR has it. The method of hoc_ocr.py.
# Run with python3 -I (the input is downloaded data).
import os, sys, json, re, html
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from paths import WORK
D = os.path.join(WORK, 'djng_en', 'ia')

def leaves(ident):
    src = open(os.path.join(D, ident, ident + '_djvu.xml'), encoding='utf-8', errors='replace').read()
    out = []
    for k, obj in enumerate(re.findall(r'(?s)<OBJECT\b(.*?)</OBJECT>', src)):
        mh, mw = re.search(r'\bheight="(\d+)"', obj), re.search(r'\bwidth="(\d+)"', obj)
        h, w = int(mh.group(1)) if mh else 0, int(mw.group(1)) if mw else 0
        lines = []
        for ln in re.findall(r'(?s)<LINE\b[^>]*>(.*?)</LINE>', obj):
            ws = re.findall(r'<WORD coords="(\d+),(\d+),(\d+),(\d+)[^"]*"[^>]*>(.*?)</WORD>', ln)
            if not ws: continue
            text = ' '.join(html.unescape(t) for *_, t in ws)
            x0 = min(int(a) for a, b, c, d, t in ws); x1 = max(int(c) for a, b, c, d, t in ws)
            y0 = min(int(d) for a, b, c, d, t in ws); y1 = max(int(b) for a, b, c, d, t in ws)
            lines.append([text, x0, y0, x1, y1])
        out.append({'leaf': k, 'w': w, 'h': h, 'lines': lines})
    return out

if __name__ == '__main__':
    for ident in sys.argv[1:]:
        L = leaves(ident)
        json.dump(L, open(os.path.join(D, ident, 'leaves.json'), 'w', encoding='utf-8'), ensure_ascii=False)
        print(ident, len(L), 'leaves', sum(len(x['lines']) for x in L), 'lines')
