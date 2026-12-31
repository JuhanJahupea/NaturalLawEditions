# Plan: Pufendorf, *Einleitung zu der Historie der vornehmsten Reiche und Staaten* (Frankfurt am Main 1682)

Rank 31 of `docs/NLEC_PLAN.md`, series no. 35. Edition id `pufendorf-einleitung-1682`. Siglum of the text: PEI82. Work directory `work/pufendorf_einleitung/`. Script prefix `pei`.

## Step 0: the base (2026-12-22)

Choice: the first edition, *Samuelis Pufendorff Einleitung zu der Historie der Vornehmsten Reiche und Staaten/ so itziger Zeit in Europa sich befinden* (Frankfurt am Main: Friedrich Knoch; printed by Johannes Haaß, 1682). 12mo, [12] leaves, 895 pages, [7] leaves. Text: the Deutsches Textarchiv (DTA) transcription of the SLUB Dresden copy, checked page by page against the images of the same copy.

### Which edition

1. Frankfurt am Main 1682. The first edition. Pufendorf published it because an unauthorized Swedish translation of his lectures by Petrus Brask had appeared (Stockholm 1680). Twelve chapters: I the ancient monarchies and Rome, II Spain, III Portugal, IV England, V France, VI the Netherlands, VII the Swiss, VIII Germany, IX Denmark, X Poland, XI Muscovy, XII the papacy (his essay of 1679, first printed under the pseudonym Basileus Hypereta). Chosen.
2. Frankfurt am Main 1683 and 1684, "zum andern mal gedruckt und verbessert". The 1684 issue (archive.org `11246842bsb`) is page for page with 1682: 895 pages, the same dedication. Its OCR matches the 1682 text by printed page (median share of 8-letter sequences 0.67 against 0.82 for another copy of 1682). A screen of the 1684 OCR finds no events of 1683 or 1684. Seidler checked Crull against both 1682 and 1684 and reports no difference between them in his notes. The revision was not found; it is small if it exists. Not chosen. The 1684 OCR is a check witness (`tools/transcription/pei_qc.py`).
   Corrected 2026-12-30 (step 9). The finding above holds for omissions and additions of passages only, and so does Seidler's report of no difference. It does not hold for wording. 1683 (BSB Eur. 612, `10618375bsb`) and 1684 are two new settings, page for page with 1682, of one revised text. The revision changes words, names and facts and applies most of the Errata: 204 items in the layer "1683 and 1684 editions". Another copy dated 1683 (BSB Eur. 611, `10408178bsb`) is the 1682 sheets with a new title page. 1682 stays the base: it is the first edition, and the DTA's checked text is of it.
3. The *Continuirte Einleitung* (1686) is a separate work on Sweden. Not part of this edition.

### How to get the text

About 930 printed pages in Fraktur. The options and their cost, from the costs of ranks 17 and 21 (Claude Sonnet transcription $0.03 a page, Claude Opus second reading $0.10 to $0.12 a page):

| Option | Work | Cost |
|---|---|---|
| A. Fresh transcription | Claude Sonnet transcribes 932 pages; Claude Opus reads all of them a second time | about $145 |
| B. DTA text, checked | The DTA text converted to page files; Claude Sonnet compares every page with its image and lists differences; Claude Opus decides each listed difference on the image | about $55 to $70 |
| C. DTA text, unchecked | The DTA text converted; automated checks against two OCR copies only | $0 |

Choice: B. The DTA text was keyed twice by different typists and the versions reconciled. It comes from the same copy whose images we have. A single Claude Sonnet transcription has more errors than a double-keyed text, so option A spends more to start from a worse text. Option C leaves the DTA's errors in place. The test pages show what they are: on two pages, two letters ("ler" for "ter", "zuſammen" for "zuſam̃en") and a lost line break in a side note. The side notes are the weakest part of the DTA text: 48 of the 600 notes show a hyphen inside a line, where the DTA ran two lines together.

Fallback: if the DTA text cannot be used (licence or quality), the transcription prompt `tools/transcription/TRANSCRIBE_PROMPT_PEI82.md` makes option A ready. It was tested on two pages (scans 32 and 139). The test pages differ from the DTA in the three places above and in the § number of scan 139.

## Witness

- Copy: SLUB Dresden, Hist.univ.A.951-1, as reproduced by the DTA (`pufendorf_einleitung_1682`, DTAID 20463, URN urn:nbn:de:kobv:b4-20463-5). 944 images, 1600 pixels wide, fetched by `tools/transcription/pei_fetch.py` from `https://www.deutschestextarchiv.de/media/images/` into `work/pufendorf_einleitung/scans/` (`full/PEI82/`, `img/PEI82/` for the whole page, `img/PEI82h/` for the upper and lower parts).
- Text: the DTA TEI file, from the DTA core corpus for 1600-1699 (`dta_kernkorpus_1600-1699_2026-02-10.zip`, the file server, no cookie page).
- Licence. The TEI header (2025-02-28) gives CC BY-SA 4.0 (Creative Commons Attribution-ShareAlike 4.0 International). The DTA's OAI record for the same text gives CC BY-NC 3.0. The edition follows the TEI header, the later and more specific statement. It credits "Deutsches Textarchiv, Berlin-Brandenburgische Akademie der Wissenschaften" and gives CC BY-SA 4.0 in `provenance/README.md`, in the source note of `edition.json` and in `texts/pufendorf-einleitung-1682/README.md`. The text and the page transcription are distributed under the same licence. The English layer is not covered by it.
- Scans: 7 title page; 9–22 the publisher's dedication to Ernst Ludwig, "Erb-Printz und Land-Graf zu Heſſen", signed by Friedrich Knoch, Frankfurt am Main, 6 September 1682; 23–30 Pufendorf's Vorrede; 31–925 pages 1–895 (page = scan − 30); 927–939 the Register; 940 the Errata. Scans 1–6, 8, 926, 941–944: covers and blank leaves.
- Printed page numbers that are wrong: 142 for 242 (scan 272), 282 for 382 (412), 578 for 575 (605), 566 for 596 (626), 790 for 799 (829), 790 for 816 (846). The page files keep the printed number and note the right one.
- § numbers printed out of sequence: "§. 1." for § 12 of chapter II (scan 139, a blot where the 2 should be); "§. 12." for § 17 of chapter VIII (scan 638); "§. 19." for § 16 of chapter XII (scan 795). The markers carry the number of the sequence; the text keeps the print.
- Side notes in the outer margin: 600 in the DTA text.
- Other copies on archive.org: 1682 `11343463bsb` (BSB, 945 images, djvu OCR); 1683 `10408178bsb` and `10618375bsb`; 1684 `11246842bsb`; 1695 `11249508bsb`. The OCR of `11343463bsb` and `11246842bsb` is in `work/pufendorf_einleitung/ocr/`.

## English

- Liberty Fund 2013: *An Introduction to the History of the Principal Kingdoms and States of Europe*, translated by Jodocus Crull (London 1695), edited by Michael J. Seidler. Online Library of Liberty XML, titles/2594, `Pufendorf_1618.xml`.
- `tools/transcription/pei_english.py` → `work/pufendorf_einleitung/english.json`: 271 units. Tit (the 1695 title page), Ded (Crull's dedication to the Duke of Shrewsbury, no German counterpart), Pref (Pufendorf's preface = the Vorrede), and 268 sections `<chapter>.<§>`. Crull's 1139 shoulder notes, 534 marginal dates and 558 page breaks of 1695 with their places in the text. Seidler's notes, insertions and restorations are left out; Crull's additions and changes are kept.
- Checked against the 1695 print as keyed by EEBO-TCP (A56253, Wing P4177): 99 per cent or more of the words agree in every chapter (99.0 in chapter XIII, 99.1 in chapters VII and X, 99.4 to 99.8 in the others). The 863 differences are mostly gaps and slips in the TCP text.
- Chapters I–XII of Crull have the same number of §§ as the German chapters: 20, 20, 10, 36, 29, 22, 10, 22, 12, 18, 8, 41. Chapter XIII (Sweden, 20 §§) is in Crull only. Seidler takes it to be Crull's condensation of the *Continuirte Einleitung* (1686). It goes into the English layer without a German unit.

## Step 1: the text (2026-12-22)

- `tools/transcription/pei_dta.py` converted the DTA text to 944 page files (`work/pufendorf_einleitung/tr/PEI82/`), 932 with text.
- Second reading: Claude Sonnet compared each page with its image in 47 batches (`CHECK_PROMPT_PEI82.md`) and proposed 305 changes: words 192, other 41, punctuation 33, supplied letters 12, long s 10, umlauts 8, hyphens 7, italics 1, a marker 1. It proposed new side notes on 146 pages.
- Claude Opus decided each proposal on the image (`VERIFY_PROMPT_PEI82.md`): 221 accepted, 5 amended, 79 rejected.
- `tools/transcription/pei_apply.py --write` applied 226 changes (words 147, punctuation 30, other 28, supplied letters 10, hyphens 5, umlauts 3, long s 2, a marker 1) and replaced the side notes of 137 pages. None failed to apply. Many word changes join compounds the DTA split ("wieder umb" → "wiederumb").
- The pilot pages: the second reading found scan 139 "ler" → "ter" and the side note of scan 32 ("quen zu\nmachen."). It missed scan 32, line 30, "zuſammen" → "zuſam̃en". That correction was made by hand in `work/pufendorf_einleitung/tr/PEI82/s0032.json`, with a note in its `notes_scan`.
- QC after the check (`tools/transcription/pei_qc.py`): median share of 8-letter sequences 0.82 against the OCR of the BSB copy of 1682 and 0.67 against the 1684 issue. Six pages fall below 0.4 against both (scans 214, 345, 886, 912, 914, 918). Their text was read and is sound; the OCR of both copies is poor there.
- `tools/transcription/pei_export.py` writes the checked page files to `texts/pufendorf-einleitung-1682/PEI82.json`, with `README.md`.

## Step 2: units, ids, English layer (2026-12-22)

- `tools/transcription/pei_data.py` → `work/pufendorf_einleitung/data.json`; `tools/transcription/pei_edition.py` → `edition.json`; `tools/convert_pufendorf_einleitung_1682.py` → `text.json`, `provenance/README.md` and the catalogue entry.
- 253 units: Tit (title page), Ded (Knoch's dedication), Vorr (the Vorrede), C.1.1 … C.12.41 (the 248 §§; one division C with chapters 1–12; numbers restart in each chapter), Reg (the Register, one paragraph an entry), Err (the Errata, printed as a unit; since 1.1 also the layer "Errata of 1682").
- Titles: the chapter headings as printed; the § titles are the first side note of the §.
- Side notes: 600, joined with " | " as the margin text of their §. A note beside a heading or marker line goes to the next text line.
- Pages: 907 page breaks. Printed page numbers; the right number after a misprinted one ("142 [242]"); scan numbers in brackets for unnumbered pages ("[24]"). Every page links to the DTA's 1600-pixel image of the same page (`pageLink`, field `facs`).
- The three misnumbered §§ (C.2.12, C.8.17, C.12.16) keep the printed number in their text.
- Go-to: "2.12", "2,12", "cap. 2 § 12", "II § 12", "vorr", "reg", "err", "tit", "ded".
- English layer (`tools/transcription/pei_en.py` → `layers/english.json`): 250 units (Tit, Vorr and the 248 §§). 4,174 English sentences against 4,620 German, in 3,596 alignment groups, 2,515 of them one to one. 1,457 notes (Crull's shoulder notes and marginal dates); 456 page marks of 1695 inside the sentences. Words broken across a 1695 page are joined, with the page mark inside the word. Crull's dedication (no German counterpart) and his chapter XIII (Sweden, 20 §§) are left out. Ded, Reg and Err have no English. No translation flags.

## Step 3: sources

Pufendorf names few authors. The Vorrede names Nepos, Curtius, Justin and Livy as school reading. In the chapters: Aristotle (C.1.2), Tacitus (C.5.1; C.12.25, a quotation), Buchanan (C.4.22), Melanchthon (C.10.18, a saying), Grotius (C.6.13, his escape from prison). He quotes two of them: Tacitus (C.12.25) and Melanchthon (C.10.18). The collection holds neither text. No source table.

## Step 4: reuse (2026-12-22)

`tools/transcription/pei_reuse.py`: content-word 4-grams against every edition of the collection, the Latin segments of Cicero and Seneca and the French corpora GRO24, PUF34, DEV56, then word alignment, runs of four words or more. One candidate: the side note of C.8.1 ("Carolus Magnus. | Ludovicus Pius") against Grotius, De iure belli ac pacis I.3.13. Two names; dropped. The German texts of Thomasius share no content-word 4-gram with the Einleitung. No pass, no reuse table.

## Step 5: divergences

Not applicable. The Einleitung is a history of states. It does not argue natural law against the authors of the collection.

## Step 6: incoming links

None. No text of the collection quotes the Einleitung.

## Step 7: build, glosses, checks

- `node tools/check_edition.js pufendorf-einleitung-1682 work/pufendorf_einleitung/data.json`: OK, 253 units.
- `node tools/check_links.js` (189 tables, 17,752 rows, 6,105 link targets): no problem in this edition. It reports 3 problems elsewhere: missing changelogs of kames-sketches-1788, kames-equity-1778 and pufendorf-de-statu-imperii-1667, editions other builders are making.
- Viewer screenshots (German and English of C.2.12, Vorrede, Register): the text, side-note titles, page breaks and English notes show as intended.
- Glosses: the DTA marks roman type. `tools/transcription/pei_gloss.py batches` found 104 Latin and French passages in it (76 Latin, 28 French by the script's guess) and wrote 2 batches of 52 (`work/pufendorf_einleitung/gloss/in/g000.txt`, `g001.txt`) for `tools/transcription/GLOSS_PROMPT_PEI.md`. Four roman passages are not in a unit's text: two in the Register (scans 930, 939), a list of French provinces (scan 389) and a word cut by a line end (scan 732). No slips pass: the text is double-keyed and checked.

## Step 8: glosses merged, checks (2026-12-22)

- Claude Sonnet translated the runs: 93 translated, 11 skipped (names, place lists, German loanwords, fragments of German words).
- `tools/transcription/pei_gloss.py merge 2026-12-22` → `layers/glosses.json`: 93 glosses, 70 Latin, 22 French, 1 Portuguese (the translator corrected the language of two runs). Three are attributed: Antonius Vargas (C.2.11), Melanchthon (C.10.18), Tacitus, Annals 6.8 (C.12.25).
- Read by Claude Opus. Three notes corrected in the script's FIX list: r16 (the print has "quin", checked on scan 185), r79 (Tacitus has "principis"; Pufendorf puts "Numinis"), r81 (roman "lis contesti" with the German ending "ret" in Fraktur). One gloss span widened to the whole word ("lis contestiret").
- Every gloss offset checked against `text.json`: 93 of 93 match their passage and begin and end at word boundaries.
- The glosses layer entry is in `tools/transcription/pei_edition.py` (label "Translations", on by default).
- `node tools/check_edition.js pufendorf-einleitung-1682 work/pufendorf_einleitung/data.json`: OK, 253 units, 0 reuse rows.
- `node tools/check_links.js` (196 tables, 18,012 rows, 6,284 link targets): no problem in this edition. Its one problem is the missing changelog of kames-equity-1778, another builder's edition.
- Screenshots: the Vorrede with a gloss underlined; the end of C.12.25 with its three glosses listed. No console errors. The viewer no longer shows "0" above the front-matter units.
- `CHANGELOG.md` 1.0 completed with the glosses.

## Step 9: the changes of 1683 and 1684, the Errata, corrections, translation flags (2026-12-30)

TRIAGE J28 (open problems 15.2, 15.4), J36 (15.5), the errata (15.6). The licence (15.1) stays open: CC BY-SA 4.0 is kept.

Build order:

1. `python3 -I tools/transcription/pei_export.py`: the page files to `texts/pufendorf-einleitung-1682/PEI82.json` (unchanged).
2. `python3 -I tools/transcription/pei_data.py work/pufendorf_einleitung/data.json`. It applies `tools/transcription/pei_fix.py` to each page as it reads it.
3. `python3 -I tools/transcription/pei_edition.py`: `edition.json` (version 1.1, the four layer entries).
4. `cd tools && python3 convert_pufendorf_einleitung_1682.py ../work/pufendorf_einleitung/data.json --unmarked`: `text.json` (the first pass asserts that `data.json` has no marks yet).
5. `python3 -I tools/transcription/pei_en.py`: the English layer, then `python3 -I tools/transcription/pei_gloss.py merge 2026-12-22`: the glosses.
6. `python3 -I tools/transcription/pei_1683.py write`: the collation on the new `text.json`, `layers/changes-1683.json`, `layers/corrections.json` (by `pei_errata.py`), and both layers' marks in `data.json` (`mil_collate.mark_data`).
7. `python3 -I tools/transcription/pei_flags.py merge`: the translation flags into `layers/english.json`.
8. The converter again, without `--unmarked`. It reads the marks of both variants layers back from `data.json` and asserts that they are those of the items. It writes the catalogue entry.

Downloads, each in its own folder under `work/pufendorf_einleitung/` (archive.org only): `ia_10618375bsb/`, `ia_10408178bsb/` (djvu XML, text, page numbers), the page images in `later/img_P82/`, `later/img_R83/`, `later/img_R84/`. The OCR of `11343463bsb` and `11246842bsb` was already in `ocr/`.

Witnesses: P82 1682 (BSB `11343463bsb`); I83 1683 (BSB Eur. 611, `10408178bsb`); R83 1683 (BSB Eur. 612, `10618375bsb`); R84 1684 (`11246842bsb`). Mean share of the unit's words aligned: P82 0.81, I83 0.65, R83 0.75, R84 0.74. I83 is the 1682 setting: where R83 and R84 agree against 1682, its OCR reads 1682 at 114 places and the revised words at none.

The collation (`tools/transcription/pei_1683.py`):
- Each OCR is aligned word by word with each unit. Words are folded (umlauts, long s, u/v, i/j, tildes written out). Side-note words are dropped by their place on the page.
- A place is classed. "spelling" covers equal skeletons, word division, an added e, cut-short words and two-letter abbreviations. Other classes: one print only, the two prints agreeing, figures, OCR noise, long failures.
- First run: 21,806 places, 247 where both prints read the same real words. Claude Opus read 40 of them blind on crops (`READ_1683_PROMPT_PEI.md`, jobs o00 and o01; `later/readings_round1/`). The OCR words were the print's at 37, wrong at 2, and 1 was cut off; 5 of the 37 were spelling only. The 285 places planned for Claude Sonnet (unclear readings, suspects, three errata) were not read, to keep the cost down.
- Refinements after the sample: spelling rules (vv, dr-/dar-, -ligkeit, bt/pt, two-letter abbreviations); single letters that stand in the text are kept in the readings. Places are left out where the OCR is in doubt: side notes run into the line (7), cut single letters (5), words that stand near by in the OCR (4), gaps of the transcription (2), a catchword (1), a rare short word (1), a single letter (1).
- Second run: 226 places of both prints, 205 kept, in 204 items (149 changed, 44 dropped, 12 added). 33 carry the words of Claude Opus, the rest the OCR's words in the spelling of the collection's German texts. Each item links the 1683 page on archive.org and gives the pages of 1683 and 1684.
- An item on words that an erratum corrects gives only the 1683 words (no struck span). The erratum's span is in the other layer: 10 such items.

The Errata (`tools/transcription/pei_errata.py`): 69 entries. Each is set on the words most like the right reading, on the line named, else on the lines up to two away, else on the page. Three were set by hand (p. 81, 100, 405), and "blat 92" is read as p. 892. 66 were found; at 3 (pp. 300, 317, 389) this copy prints the right reading, and the BSB copy of 1682 reads "Pomingo" at p. 300: perhaps a correction made during the press run. The items have no other readings, so the text shows no inserted words.

Corrections of the text (`tools/transcription/pei_fix.py`):
- JOIN: 17 side-note line ends without a hyphen. Claude Sonnet read them on the DTA images (`READ_NOTES_PROMPT_PEI.md`, job n00), and all are one word divided; two marks are not sure (scans 31, 551).
- REG: two Register entries without a space.
- TEXT: C.8.7 (scan 612), "das Reich abtreten Anno 1212.", found by the collation.
- No gloss, flag or alignment span stood on the changed words. The English layer is unchanged by them.

Translation flags (`tools/transcription/pei_flags.py`):
- Claude Sonnet read the 3,596 pairs of 250 units in 67 batches (34 readers, `TRANSLATE_CHECK_PROMPT_PEI.md`) and flagged 1,249: shift 442, omission 426, mistranslation 284, addition 43, terminology 40, false friend 14; severity 1 589, 2 544, 3 116.
- Quotes set right: 3 German, 9 English, and 2 flags moved to the pair of their quotes. 4 flags could not be matched.
- Claude Opus checked the 116 flags of severity 3 with their pair and the English of the pairs around it (`FLAGS_CHECK_PROMPT_PEI.md`, c00 and c01): 88 kept, 25 revised, 3 dropped. The drop at C.3.9 ("no final consequence") is borne out by the 1695 print, which reads "of no ſmall conſequence" (EEBO-TCP A56253). Seidler's text, which the layer follows, reads "final".
- The two year flags of C.5.20 (1576 for 1567, 1571 for 1572) are Crull's errors; Seidler marks them "‘1576’ [1567]" and "‘1571’ [1572]".
- 12 flags whose German holds a change of 1683 and 1684 say so in their note.
- In the layer: 1,242 flags in 235 units (severity 1 590, 2 559, 3 93).

Readers and cost, at the triage's rates (Claude Sonnet $0.6 and Claude Opus $2 for an agent of 100k tokens):
- the collation sample, 2 Claude Opus readers;
- the side notes, 1 small Claude Sonnet reader;
- the flags, 34 Claude Sonnet readers;
- the check of the severe flags, 2 Claude Opus readers, estimated at about $2.2.
The exact figures are the main session's.

Checks: see the checklist.

## Checklist

- [x] 0. Witness: base print, scans, page count, Liberty Fund's text
- [x] 1. Text: DTA converted (`pei_dta.py`); second reading against the images (Claude Sonnet, `CHECK_PROMPT_PEI82.md`); decisions on the differences (Claude Opus, `VERIFY_PROMPT_PEI82.md`); applied by `pei_apply.py`; one correction by hand; QC by `pei_qc.py`
- [x] 2. Units, ids, English layer
- [x] 3. Sources: none in the collection
- [x] 4. Reuse passes: none kept
- [x] 5. Divergences: not applicable
- [x] 6. Incoming links: none
- [x] 7. Build and checks; glosses (93); changelog 1.0
- [x] 9. The changes of 1683 and 1684 (204 items), the Errata (69 items), three kinds of text corrections (`pei_fix.py`), the translation flags (1,242); version 1.1, changelog 1.1
- [ ] Cost: the check, verify, gloss, collation and flag runs were made by the main session; their figures go into the cost table of `docs/NLEC_PLAN.md`
