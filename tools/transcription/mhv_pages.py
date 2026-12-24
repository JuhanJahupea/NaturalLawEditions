# Pages of millar-historical-view-1803 to be read on the images of the BSB copy (docs/OPEN_PROBLEMS.md 13.6).
# Usage: python3 -I tools/transcription/mhv_pages.py batch    the page images and the batch for one reader (Claude Opus)
# Vol. II, pp. 263 and 482: the BSB OCR of their leaves is too poor to place them, so mhv_data.py placed them between their
# neighbours (leaves 270 and 489). The reader gives the printed number and the first and last words of leaves 269-271 and
# 488-490. The contents of the four volumes: the XML sets the breaks inside them at the ends of items, so mhv_data.py drops them;
# the reader gives the first words of each page of the contents (vol. I, pp. xi-xii; vol. II, pp. v-viii; vol. III, pp. iii-v;
# vol. IV, pp. iii-v). The readings go into mhv_data.py (PAGE_CHECK, CN_PB).
import json, os, subprocess, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
W = os.path.join(ROOT, 'work', 'millar_view'); P = os.path.join(W, 'pages13')
BSB = {'I': '10280980bsb', 'II': '10280981bsb', 'III': '10280982bsb', 'IV': '10280983bsb'}
LEAVES = [('II', lf, 'text') for lf in (269, 270, 271, 488, 489, 490)] + \
         [('I', lf, 'contents') for lf in (10, 11)] + [('II', lf, 'contents') for lf in (4, 5, 6, 7)] + \
         [('III', lf, 'contents') for lf in (4, 5, 6)] + [('IV', lf, 'contents') for lf in (2, 3, 4)]


def image(vol, lf):
    os.makedirs(os.path.join(P, 'img'), exist_ok=True)
    fn = os.path.join(P, 'img', '%s_n%d.jpg' % (BSB[vol], lf))
    if not os.path.exists(fn) or os.path.getsize(fn) < 1000:
        subprocess.run(['curl', '-sfL', '--retry', '3', '-o', fn, 'https://archive.org/download/%s/page/n%d_w1500.jpg' % (BSB[vol], lf)], check=True)
    return fn


def cmd_batch():
    for d in ('in', 'out'): os.makedirs(os.path.join(P, d), exist_ok=True)
    TX = json.load(open(os.path.join(ROOT, 'editions', 'millar-historical-view-1803', 'text.json'), encoding='utf-8'))
    cn = {u['pages'][0]['vol']: u['text'] for u in TX['units'] if u['div'].startswith('Cn')}
    items = []
    for vol, lf, kind in LEAVES:
        it = {'key': '%s_n%d' % (vol, lf), 'vol': vol, 'leaf': lf, 'kind': kind, 'image': image(vol, lf)}
        if kind == 'contents': it['contents_text'] = cn[vol]
        items.append(it)
    fin = os.path.join(P, 'in', 'pages.json'); fout = os.path.join(P, 'out', 'pages.json')
    json.dump({'items': items}, open(fin, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    pr = os.path.join(ROOT, 'tools', 'transcription', 'PAGES_PROMPT_MHV.md')
    json.dump([{'agent': 1, 'model': 'Claude Opus', 'items': len(items), 'in': fin, 'out': fout,
                'prompt': 'Read %s and follow it. Read %s and write %s.' % (pr, fin, fout)}],
              open(os.path.join(P, 'jobs_read.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    print('items', len(items))


if __name__ == '__main__':
    {'batch': cmd_batch}[sys.argv[1]]()
