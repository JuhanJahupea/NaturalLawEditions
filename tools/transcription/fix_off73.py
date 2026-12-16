# fix_off73.py [--write]: corrections to the page files of Pufendorf, De officio (Lund 1673; work/tr/OFF73), each with its reason.
# Without --write it lists them. Run once after the transcription and again after any re-read; a correction already made is skipped.
import os, json, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from paths import WORK
FIXES = [
    # (scan, field, old, new, reason)
    (23, 'body', 'conſi-\ndeterur', 'conſi-\nderetur', "reader's slip, reported by the reader"),
    (120, 'body', '\n<<§ 4>>\n§. 4', '', 'the catchword "§. 4" was written as the start of § 4 (it opens p. 75)'),
    (236, 'body', 'initturi', 'inituri', "reader's slip, reported by the reader"),
    (276, 'page', '201', '200', 'the number is blotted; p. 201 follows on scan 277'),
    (76, 'catch', 'tici-', 'titi-', 'catchword misread (catchword check)'),
    (77, 'body', 'cillari vult;', 'titillari vult;', 'first word misread: the print has "titillari" (catchword check)'),
    (261, 'catch', 'ferat,', 'ſerat,', 'catchword misread; p. 186 prints "terat," (catchword check)'),
    (82, 'body', 'ſubſtravimus', 'ſubſtravimꝰ', 'the -us sign kept as printed, as on scans 172 and 271'),
    (174, 'body', 'extrinſecus rebus', 'extrinſecꝰ rebus', 'the -us sign kept as printed, as on scans 172 and 271'),
    (175, 'body', 'adhiberi rebus', 'adhiberi rebꝰ', 'the -us sign kept as printed, as on scans 172 and 271'),
    # the marks of doubt left in the text, read again in the image (2026-12-08)
    (32, 'body', 'ἀμύη[τος?]', 'ἀμύητος', 'the print has the τ and ος ligatures: ἀμύητος'),
    (88, 'body', 'fore[?]', 'fores', 'the print has "fores", a misprint for "fore"'),
    (105, 'body', 'non [co?]nceditur', 'non conceditur', '"co" is not inked'),
    (105, 'body', 'erep[?]um', 'ereptum', 'one letter faint'),
    (134, 'body', 'præl[?]ationem', 'prælationem', 'clear in the image'),
    (136, 'body', 'i[?]ſis', 'iſtis', 'under an ink blot; the letters read "iſtis"'),
    (166, 'body', '[proſim?]', 'proſim', 'clear in the image'),
    (222, 'body', 'lati[?], odioſa ſtricti[?]', 'latiꝰ, odioſa ſtrictiꝰ', 'the -us sign'),
    (251, 'body', 'politicum</i>[?]<i>i. e.', 'politicum</i>, <i>i. e.', 'a comma under an ink blot'),
    (258, 'body', 'ſingul[?]', 'ſinguli', 'the scan cuts the line end; "ſinguli cum ſingulis"'),
    (262, 'body', 'quid [pro?] illicito', 'quid pro illicito', 'a pen stroke crosses "pro"'),
    (264, 'body', 're[?]civitatis', 're civitatis', 'a stray mark between the words'),
    (276, 'body', 'ad[?]incommoda', 'ad incommoda', 'a pen stroke crosses "ad in"'),
    # the -us sign as the rules write it (the readers wrote a superscript 9)
    (61, 'body', 'actionib⁹', 'actionibꝰ', 'the -us sign'), (75, 'body', 'hominib⁹', 'hominibꝰ', 'the -us sign'),
    (187, 'body', 'neceſſitatib⁹', 'neceſſitatibꝰ', 'the -us sign'), (188, 'body', 'vent⁹', 'ventꝰ', 'the -us sign'),
    (195, 'body', 'læſionib⁹', 'læſionibꝰ', 'the -us sign'), (228, 'body', 'quib⁹', 'quibꝰ', 'the -us sign'),
    (260, 'body', 'diſſentientib⁹', 'diſſentientibꝰ', 'the -us sign'), (304, 'body', 'fructib⁹', 'fructibꝰ', 'the -us sign'),
    (304, 'body', 'provenientib⁹', 'provenientibꝰ', 'the -us sign'),
]
write = '--write' in sys.argv; n = 0
for scan, field, old, new, why in FIXES:
    f = '%s/tr/OFF73/s%04d.json' % (WORK, scan); p = json.load(open(f)); v = p.get(field, '')
    if old not in v or (field == 'page' and v != old):
        print('skip', scan, field, repr(old)[:40]); continue
    p[field] = new if field == 'page' else v.replace(old, new, 1)
    print(scan, field, repr(old)[:40], '->', repr(new)[:40], '|', why); n += 1
    if write: json.dump(p, open(f, 'w', encoding='utf-8'), ensure_ascii=False)
print(n, 'corrections', '(written)' if write else '(not written)')
