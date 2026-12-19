# Suárez, *Opus de triplici virtute theologica, fide, spe et charitate* (Lyon: Jacques Cardon and Pierre Cavellat, 1621)

Page transcription, selections, made for the edition `suarez-de-triplici-virtute-1621`. The selections are those of Liberty Fund's *Selections from Three Works* (2015). Carnegie translated the Coimbra print of the same year; its one known scan (Universidad de Granada) could not be reached, so the Lyon print is the base (see the edition's PLAN.md).

| File | Scans | Copy | Contents |
|---|---|---|---|
| `TRV21.json` | 41 | Boston College (archive.org rpfranciscisuare00suar_6) | engraved title; dedication; Álvarez's preface; *De fide* disp. XVIII; "Benevolo lectori"; *De charitate* disp. XIII *De bello* |

Scan = archive.org image n, counted from 0. Printed page = scan − 19. Scans: 4 engraved title page (3 and 5 are blank); 6–7 the dedication "ILLVSTRISSIMO DOMINO, D. IOANNI EMMANVELI"; 8–9 "E COLLEGIO CONIMBRICENSI ... Ad Lectores pro Authore"; 301–317 (pp. 282–298) *De fide* disp. XVIII, sections 1 301, 2 304, 3 306, 4 309, 5 312, 6 314 (disp. XIX begins on 317); 406 (p. 387) "BENEVOLO LECTORI"; 500–517 (pp. 481–498) *De charitate* disp. XIII, sections 1 500, 2 501, 3 502, 4 504, 5 506, 6 507, 7 509, 8 514, "ultima" 515, "LAVS DEO." on 517.

## Method

As for `suarez-de-legibus-1612` (see its README): first reading by Claude Sonnet in 6 batches and one single scan (503), the rule fixes of `tools/transcription/fix_suarez.py`, a second reading by Claude Opus of 13 pages (title, dedication, prefaces and the pages with the most words missing from the OCR): 48 corrections, words 21, accents 14, italics 5, punctuation 5, abbreviation signs 1, lines 1, markers 1; side notes replaced on 7 pages (`apply_check_praedae.py --vol TRV21`). Check copy for `qc_suarez.py`: Aschaffenburg 1622 (archive.org rpfranciscisuare00suar_3). Words the OCR of both lacks: 390 of 15,570 (2.5%). No marks of doubt left.

## The print

- Unlike the Coimbra prints, the Lyon print sets ſſ before i ("poſſit"; the base OCR reads "poffi" 456 times, "pofsi" 52).
- The direction line "Franc. Suarez de fide, ſpe & charitate." at the foot of signed leaves is kept in "foot" on scans 310 and 312; the readers left it out on the other leaves.
- The title page's grave accents beside capitals ("E`", "VNA`") are written È, À.
