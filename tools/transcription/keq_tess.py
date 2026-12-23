# A second OCR of the prints behind the Principles of Equity edition: the page images of the ECCO films of 1778 (two volumes) and
# 1767 (the leaves of the Preliminary Discourse and the Notandum Bene), read by Tesseract 5 (one thread, --psm 6), for
# tools/transcription/keq_qc.py. The djvu OCR of archive.org is the first reading; two engines on one image agree on most of
# what the image shows, and seldom on the same misreading.
# Usage: python3 tools/transcription/keq_tess.py work/kames_equity
# Writes work/kames_equity/tess/<vol>/<leaf>.txt. Images are fetched from archive.org (1000 px wide), read and deleted. A leaf
# already read is skipped, so the script can be run again after a break.
import os, subprocess, sys, time, urllib.request

D = sys.argv[1]
FILMS = {'1767': ('bim_eighteenth-century_principles-of-equity_kames-henry-home-lord_1767', list(range(12, 50)) + [385, 386, 387]),
         'I': ('bim_eighteenth-century_principles-of-equity-th_kames-henry-home-lord_1778_1', list(range(2, 456))),
         'II': ('bim_eighteenth-century_principles-of-equity-th_kames-henry-home-lord_1778_2', list(range(2, 421)))}
env = dict(os.environ, OMP_THREAD_LIMIT='1')
for vol, (ia, leaves) in FILMS.items():
    od = os.path.join(D, 'tess', vol); os.makedirs(od, exist_ok=True)
    for lf in leaves:
        out = os.path.join(od, '%d.txt' % lf)
        if os.path.exists(out): continue
        img = os.path.join(od, '%d.jpg' % lf)
        url = 'https://archive.org/download/%s/page/n%d_w1000.jpg' % (ia, lf)
        for attempt in range(4):
            try:
                with urllib.request.urlopen(url, timeout=60) as r, open(img, 'wb') as f: f.write(r.read())
                break
            except Exception as e:
                print('retry', vol, lf, e, flush=True); time.sleep(10 * (attempt + 1))
        else:
            print('failed', vol, lf, flush=True); continue
        txt = subprocess.run(['tesseract', img, '-', '--psm', '6'], capture_output=True, text=True, env=env).stdout
        open(out, 'w', encoding='utf-8').write(txt)
        os.remove(img)
        time.sleep(0.3)
    print('done', vol, flush=True)
