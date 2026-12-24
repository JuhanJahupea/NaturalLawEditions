# Hutcheson, *A System of Moral Philosophy* (Glasgow 1755)

Page transcription of the first edition (Glasgow: R. and A. Foulis; London: A. Millar and T. Longman, 1755; two volumes quarto), made to re-base the edition `hutcheson-system-1755` on the print. Until now that edition's text has been the Liberty Fund text, checked against the 1755 OCR.

| File | Scans | Copy | Contents |
|---|---|---|---|
| `SYS55I.json` | 418 (7–424) | University of California copy, archive.org `systemmoralphilo01hutc` | title, dedication, Leechman's preface pp. i–xlviii, contents, subscribers, Book I and Book II chapters I–VIII (pp. 1–358) |
| `SYS55II.json` | 384 (7–390) | University of California copy, archive.org `systemmoralphilo02hutc` | title, contents, Book II chapters IX–XVIII and Book III (pp. 1–380) |

Scan numbers are the leaves of the archive.org items (the `leafNum` of the scandata and the number of the jp2 file). The BookReader page index is scan − 1: `https://archive.org/details/systemmoralphilo01hutc/page/n<scan − 1>/mode/1up`.
- Vol. I. Scans 7 title, 8 blank, 9 dedication, 10 blank, 11–58 preface pp. i–xlviii (page = scan − 10), 59–60 contents, 61–66 subscribers, 67–424 text pp. 1–358 (page = scan − 66).
- Vol. II. Scans 7 title, 8 blank, 9–10 contents, 11–390 text pp. 1–380 (page = scan − 10). Scan 158 (p. 148) is blank.
- Not transcribed: covers, endpapers and library leaves (vol. I 0–6 and 425–437, vol. II 0–6 and 391–401).

Records: `scan`, `kind` (title, dedication, preface, contents, subscribers, text, blank), `page` (as printed), `head` (running head), `mark` (the "Chap. n." or "Book n." at the top of the outer margin), `margin` (Hutcheson's marginal titles, `[{line, text}]`, `line` = the body line beside which the title begins, marker lines counted), `body`, `notes` (`[{mark, text}]`; `cont` = continued from the page before), `catch`, `sig` (signature, with "VOL. I." where printed), `notes_scan` (the readers' remarks).

## Method

- Images. The jp2 files of both items (400 ppi colour) were downloaded to `work/sys/ia/<item>/`. `tools/transcription/sys55_crop.py` cut each page to its type area and into pieces of at most 1.15 MP (scale 0.55). It cut the notes and the subscribers in two columns at their rule. Most pages have two pieces (1,638 pieces for 798 pages). The page map is `work/sys/sys55/pagemap.json` (`sys55_pagemap.py`). The archive.org OCR is in `work/sys/sys55/ocr/` (`sys55_ocr.py`).
- First reading. Claude Sonnet read each page by `tools/transcription/TRANSCRIBE_PROMPT_SYS55.md` in 67 batches: a pilot of 12 pages, then 66 batches of 11 or 12 pages (`work/sys/sys55/batches.json`, `sys55_batches.py`). The rules are diplomatic. Long s is written as s, as in the collection's other English transcriptions. Line breaks and line-end hyphens are kept. Italics are marked `<i>…</i>`, closed at each line end. Small capitals are written as capitals. The inverted commas the print sets at each line start of a quotation are kept, and note calls (* † ‡ § ‖) stand where printed. Hutcheson's own square brackets are kept. Markers: `<<TITLE>>`, `<<DEDICATION>>`, `<<PREFACE>>`, `<<CONTENTS>>`, `<<SUBSCRIBERS>>`, `<<BOOK n>>`, `<<PART 2>>`, `<<CHAP n>>`, `<<§ n>>` (the printed numeral, which stays in the line), `<<P>>`, `<<H>>`.
- Second reading. Claude Opus read every page again against the images by `tools/transcription/CHECK_PROMPT_SYS55.md` (logs in `work/sys/sys55/tr/check/`). `tools/transcription/sys55_apply_check.py` applied 19 changes (punctuation 10, note call 3, italic 3, word 1, other 2). It replaced the marginal titles on 17 pages and the notes on 4 pages. No change failed to apply. The first reading is kept in `work/sys/sys55/tr/<VOL>_first/`. The checkers left 204 remarks; the doubts among them are listed below.
- Pilot cost: $1.03 for 12 pages (Claude Sonnet $0.32, Claude Opus $0.71).
- `tools/transcription/sys55_text.py` writes the two files from the page files.

Counts: 802 records (798 read, 4 blank), 23,132 lines, 947 italic runs, 213 notes (2 continued from the page before), 903 marginal titles, 197 signatures. The print has no catchwords and no errata leaf.

## Checks (`tools/transcription/sys55_qc.py`, `work/sys/sys55/qc/`)

- Liberty Fund text. Each page's words are aligned with the stretch of the Liberty Fund text that the 1.1 edition's page breaks give to the page. Case, accents and punctuation are left out; s and f are not merged. 99.79 % of the words of vol. I agree and 99.85 % of vol. II (99,626 and 96,471 words).
- OCR. 93.7 % and 93.2 % of the words are found in the archive.org OCR of the same leaf (s and f, u and v, i and j merged). Most of the rest are OCR misreads.
- Where the transcription and the Liberty Fund text differ, the OCR is asked. A transcribed word that the OCR lacks makes the difference a suspect: 37 suspects, listed below. Liberty Fund words that the OCR has and the transcription lacks: 15 places, all at page edges, in notes running over two pages, or in Leechman's signature. None is a lost line. 69 differences have the OCR on the side of the transcription. Most are Liberty Fund's silent normalizations: "immediately" for "immediatly" (12 places), "ancient", "expense", "conveniences", "completed", "alleged", "knowledge", "economy", "always", "administered", "empowered", "controversies". A few are Liberty Fund's own slips ("uneasfy", "Cicoro", "bankruptcics", "administeration"). 159 differences of punctuation, most of them Liberty Fund's (it drops ";)" after "modifications" on p. 2, for example).
- Structure (`sys55_qc.py --structure`, `work/sys/sys55/qc/structure.json`).
  - All 40 chapters and 4 book headings are marked.
  - Read as unit ids, the markers give the 1.1 edition's 350 sections, with three exceptions, all readings of the print:
    - I.6.1b (p. 101) and II.16.1b (vol. II p. 105) begin at a paragraph the print numbers "1.". Liberty Fund prints "I.".
    - II.12.3 (vol. II p. 56, "Metals have first been used") has no numeral in the print. Liberty Fund adds "III.".
  - Repeated numerals give the 1.1 "b" units: I.9 VI and XVI, III.5 V, III.9 X and III.11 III. The print also has I.10 IV, II.10 IV and III.7 IV twice. I.7 has no VIII (IX follows VII).
  - Italic tags are balanced on every line. One page has more calls than notes (vol. II scan 75: calls * * † ‡ †, notes * † ‡ †).

## The print

- Misprinted page numbers: xlii for xli (vol. I scan 51), 63 for 36 (102), 104 for 105 (171).
- Margin marks that disagree with the chapter: "Chap. 1." in chapter 2 (vol. I scan 97), "Chap. .7" (399), "Chap. 6." in chapter VII (401), "Chap. 7." in chapter VIII (407, 409); vol. II "Chap. 11." in chapter XII (63, 67), "Chap. 6." in chapter VII (277).
- Misprints kept as printed, for example: "bretheren" (vol. I scan 28), "keeness" (89), "similies" (95), "postumous" (142), "innocenec" (214), "too greater" (247), "miscief" (254), "freted" (290); vol. II "painly" (28), "purchasses" (82), "immediare" (132), "momentuous" (174), "decerned" (238), "the ir assistanc" (256), "in their one cause" (282), "must fee" and "the focial" (326), "contraversies" (374), "may tempt wicked men to in their robberies" (347).
- The notes of vol. II pp. 185–186 (scans 195–196) are exchanged in the print: the call on p. 185 answers the note printed on p. 186, and the other way round. They are transcribed as printed.
- On 16 pages the only note is marked †, with no * on the page (vol. I scans 75, 330, 370, 384, 391, 397, 410, 417, 420; vol. II 134, 149, 179, 183, 186, 189, 266). The readers copied the mark as printed.

## Doubts not yet settled

This file keeps the transcription as read and checked. The settlements go into the data step of the re-base (a SETTLE list with the reason for each, as for DJN88), not into this file.

1. Outer margin lost on 43 pages. The first cut lost the outer margin of some pages where the marginal titles are few or stand far from the text. On those pages the page number, the mark and some marginal titles are missing or cut. They are cut again (`sys55_crop.py --wide`, already done in `work/`) and must be read again (step 1 of the re-base below):
   - vol. I: 129, 136, 200, 280, 286, 290, 291, 292, 297, 398, 400, 402, 403, 411, 414, 417;
   - vol. II: 19, 20, 62, 64, 84, 86, 92, 96, 98, 108, 112, 144, 147, 148, 152, 154, 162, 180, 184, 190, 192, 196, 234, 258, 260, 268, 317.
   - Vol. II scans 108, 192, 234 and 258 carry `[...]` in their marginal titles for that reason.
2. Greek, to be checked on the full photographs. The pieces are too small for accents and breathings. In the pilot the first reader added an accent the print lacks (Θερσίτης, vol. I scan 251).
   - vol. I scans 74 (βούλησις, εὐλάβεια, χαρὰ), 82 (ζῶον μιμητικώτατον), 228 (αἰδὼς), 251 (the Homer line), 288 (Ενέργεια κατ' ἀρετὴν…), 340 (Επιεικέα, Liberty Fund Επιεικεία);
   - vol. II scans 195 (Φυλακες), 222 (ζωόν πολιτικόν, συνδυαστικὸν μᾶλλον ἢ πολιτικόν).
3. Suspects of the QC to read on the photographs:
   - Vol. I:
     - "exereise" (scan 48, note);
     - "possessor." (202, Liberty Fund "possession.");
     - "Coutrary" (246, margin);
     - "intestate." (414, Liberty Fund "interstate.");
     - "savour" and "savours" (151, 189, Liberty Fund "favour", "favours");
     - "nor" (407, Liberty Fund "not");
     - "theft." (410, Liberty Fund "these.");
     - "l." and "1." in citations (266, 311 "book j.").
   - Vol. II:
     - "divulg[?]d" (50, margin);
     - "commmon" (65, margin);
     - "come" (74, note, Liberty Fund "came");
     - "Damages" (99, margin);
     - "tye" (164, Liberty Fund "type");
     - "1. Like fidelity" (168, margin, Liberty Fund "2.");
     - "instincts" (197, margin, Liberty Fund "instances");
     - "both" (200, margin, Liberty Fund "the");
     - "meer" (201, margin);
     - "[?]uccession" (314, margin);
     - "intempt-rance" (330, margin);
     - "or" (349 and 375, Liberty Fund "of");
     - "safe" (357, note, perhaps "sole").
4. Punctuation the checkers could not settle at the size of the pieces: about 25 places where a comma may be a semicolon or a point a colon (remarks on vol. I scans 22, 151, 175, 182, 189, 191, 262, 263, 279, 300, 303, 335, 360, 399; vol. II 19, 48, 100, 126, 263, 269, 279, 287, 311, 316, 327).
5. Layout decisions for the data step. The order of Leechman's signature and the place and date (vol. I scan 58). "OMITTED;" under the subscribers (scan 66). A marginal title split in two or joined (vol. I scan 85 "Compassion."; vol. II 251 "Monarchy.", 255 "1. In Monarchy."). The turned dagger used as a fourth note mark (vol. I scan 82, vol. II 75), written †.

## Re-base from the 1755 print: state on 2026-12-24

Done:
- Part A: the downloads, the page map, the crops, the prompts, the batches.
- Both readings of all 798 pages.
- The checks applied.
- The QC.
- This text.
- The 43 pages of doubt 1 have been cut again in `work/` (not yet read).

The edition `editions/hutcheson-system-1755` is unchanged (version 1.1).

Decisions taken:
- The base of the edition becomes this transcription of the 1755 print, read twice, with italics. The Liberty Fund text is no longer the base.
- Misprints stay as printed. Only readings the photographs settle (damaged type, doubts of the readers) are changed, in the data step, each with its reason.
- Unit ids are kept. The markers map to the 1.1 ids as the structure check shows, with these mappings:
  - I.6.1b and II.16.1b begin at the print's paragraph "1.";
  - II.12.3 begins at "Metals have first been used";
  - repeated numerals give the "b" ids of 1.1;
  - a chapter that opens without a numeral gives .0 before a "I." (II.1.0, II.4.0, II.11.0) and .1 otherwise.
  - No id is retired, so the new version is 1.2 (MINOR, FORMAT.md "Versions").
- Every layer and pass is kept. Their anchors are moved from the Liberty Fund text to the new text by a character alignment, unit by unit. Rows whose quoted words change are listed and checked by hand.
- The differences between the print and Liberty Fund go to a `variants` layer, `layers/liberty-fund.json`: one item per difference in words (Liberty Fund's silent corrections and normalizations, its added numerals, its own slips), anchored in the 1755 text, with Liberty Fund's reading. Differences of typography only (long s, inverted commas at line starts, spacing) are counted in provenance, not listed. Differences of punctuation: decide when the counts are known (159 found so far).
- Liberty Fund's editorial matter stays out of the layers: its introduction, its notes and its bracketed insertions. The 1.1 "margin" field has a few Liberty Fund entries that are not in the print ("Locke's role in this.", "Barbeyrac's notes.", "Religion XI.", "THE END", "Digest.]"). The new marginal titles come from the print only.
- Hutcheson's own square brackets in the notes come back (for example "[allowed by your doctors]", vol. II scan 189). The 1.1 build removed them with Liberty Fund's.
- The data step reads `texts/hutcheson-system-1755/SYS55I.json` and `SYS55II.json`, not `work/`, so it survives the loss of `work/`.

Next, in order (run from the repository root; Python that reads downloads with `python3 -I`):

0. Only if `work/` is lost, restore the downloads and the page map:
   ```
   for id in systemmoralphilo01hutc systemmoralphilo02hutc; do mkdir -p work/sys/ia/$id && (cd work/sys/ia/$id && for f in _jp2.zip _djvu.xml _scandata.xml _page_numbers.json _meta.xml; do curl -sSL -O https://archive.org/download/$id/$id$f; done && unzip -q ${id}_jp2.zip); done
   python3 -I tools/transcription/sys55_ocr.py
   python3 -I tools/transcription/sys55_pagemap.py
   ```
1. Read the 43 pages again (doubt 1). Cut again (already done unless `work/` was lost):
   ```
   python3 -I tools/transcription/sys55_crop.py SYS55I --wide 129,136,200,280,286,290,291,292,297,398,400,402,403,411,414,417
   python3 -I tools/transcription/sys55_crop.py SYS55II --wide 19,20,62,64,84,86,92,96,98,108,112,144,147,148,152,154,162,180,184,190,192,196,234,258,260,268,317
   python3 -I tools/transcription/sys55_batches.py --fix SYS55I:129,136,200,280,286,290,291,292,297,398,400,402,403,411,414,417 SYS55II:19,20,62,64,84,86,92,96,98,108,112,144,147,148,152,154,162,180,184,190,192,196,234,258,260,268,317
   ```
   The last command moves the old page files to `work/sys/sys55/tr/<VOL>_cut/` and writes `work/sys/sys55/batches_fix.json`: 5 batches (`SYS55I-fix1`, `SYS55I-fix2`, `SYS55II-fix1` to `SYS55II-fix3`; 43 pages, 109 pieces) Run the reader workflow on it (Claude Sonnet, then Claude Opus; about $4). Then:
   ```
   python3 -I tools/transcription/sys55_apply_check.py --logs '*-fix*' --write
   python3 -I tools/transcription/sys55_text.py
   python3 -I tools/transcription/sys55_qc.py
   python3 -I tools/transcription/sys55_qc.py --structure
   ```
   Apply the fix logs with `--logs '*-fix*'` before any run without `--logs`. A run without it would also apply the old logs to the new pages. `sys55_text.py` keeps the records of pages that have no file in `work/`.
2. Settle doubts 2 to 5 on the full photographs (crops of the jp2 files). Record each settlement with its reason in the SETTLE list of `sys55_data.py`.
3. `tools/transcription/sys55_data.py` (to write). It reads the two text files and SETTLE and writes `work/sys/sys55/data.json`:
   - units with the 1.1 ids;
   - the text with line-end hyphens resolved;
   - `i` ranges, `para`, `pb`, `pages`;
   - notes with their marks and italics;
   - Hutcheson's marginal titles;
   - the title pages, if FORMAT.md's `titlepage.json` fits.
   Compare its unit list with the 1.1 `text.json`.
4. `tools/transcription/sys55_remap.py` (to write). It aligns the old unit texts (the 1.1 `editions/hutcheson-system-1755/text.json`, in git) with the new ones and moves every anchor:
   - layers: `manuscript`, `glosses`, `divergences`;
   - passes: `hutcheson-institutio-1745` (1,123 rows), `hutcheson-inquiry-1726`, `hutcheson-passions-1728`, `carmichael-supplementa-1724`, `pufendorf-de-officio-1673`, `cicero-latin`, and the three `divergences-*` passes.
   Every row must again quote the edition exactly.
5. `tools/transcription/sys55_lf.py` (to write). It writes `layers/liberty-fund.json` (kind `variants`) from the same alignment.
6. Update `tools/convert_hutcheson_system_1755.py` and the edition:
   - `edition.json`: the base witness and the transcription, the new layer, version 1.2, changed date;
   - `CHANGELOG.md`: a 1.2 entry;
   - `provenance/PLAN.md`: rewritten;
   - `provenance/README.md`.
7. Checks, with the repository served on http://localhost:8000/:
   ```
   node tools/check_edition.js hutcheson-system-1755 work/sys/sys55/data.json
   node tools/check_links.js
   ```
