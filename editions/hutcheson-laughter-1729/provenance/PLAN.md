# Plan: Hutcheson, *Correspondence and Occasional Writings*

Rank 41 of `docs/NLEC_PLAN.md`. Liberty Fund prints: Francis Hutcheson, *Correspondence and Occasional Writings*, ed. M. A. Stewart and James Moore (Indianapolis: Liberty Fund, 2022). This file is the plan for the whole volume. Each edition made from it has a short `provenance/PLAN.md` of its own that points here.

## Step 0: the shape and the base (2026-12-23)

### What the volume holds

Liberty Fund's text is not on the Online Library of Liberty. The Liberty Fund book page answers with the general list of books (saved as `work/hutcheson_occasional/lf/book.html`), and its catalogue PDFs answer with the same page. The table of contents was not found. Liberty Fund's description and the notices found by search say this much:

- M. A. Stewart edits the private letters. They include 19 letters to Thomas Drennan, 13 letters from William Bruce, Hume's letters to Hutcheson, and Hutcheson's letter to his father of July 1726.
- James Moore edits the public letters and the occasional writings. They include the letters to the *London Journal* (1724–25), with those that announce the *Inquiry*, and the critiques of Hobbes and Mandeville (the letters on laughter and on the *Fable of the Bees* in the *Dublin Weekly Journal*, 1725–26).
- Moore translates two letters written in French.

### What can be reached

| Piece | First print | Copies found | Decision |
|---|---|---|---|
| Private letters | manuscripts | none open | left out |
| Letters to the *London Journal*, 1724–25, apart from the Burnet exchange ("Reflections on the Common Systems of Morality", 14 November 1724; the defence of the *Inquiry*) | *London Journal* | archive.org has one issue of 1724 (no. 261, 25 July) and none of 1725 | left out |
| The exchange with Gilbert Burnet on the foundation of virtue | *London Journal*, 1725 | London 1735, with Burnet's preface and postscript (ECCO film); Glasgow 1772 (ECCO film) | edition `hutcheson-burnet-letters-1735` |
| Three letters on laughter (Nos X–XII) | *Dublin Weekly Journal*, 5, 12 and 19 June 1725 | the journal (Oxford copy, Google scan); Arbuckle's *Collection of Letters and Essays* (London 1729), reissued as *Hibernicus's Letters* (London 1734); Glasgow 1750; Glasgow 1772 | edition `hutcheson-laughter-1729` |
| Three letters on the *Fable of the Bees* (Nos XLV–XLVII) | *Dublin Weekly Journal*, 4, 12 and 19 February 1725/6 | the same | edition `hutcheson-fable-1729` |
| *Considerations on Patronages* | London: J. Roberts, 1735 | London 1735 (ECCO film); 1774, with "A State of the Secession in Scotland in the Year 1773" (ECCO film) | edition `hutcheson-patronages-1735` |
| Two letters in French | not identified | none | left out |
| *De naturali hominum socialitate* (1730) | Glasgow 1730 | | in the collection as rank 20 (`hutcheson-de-socialitate-1756`); not repeated |

- The French letters: the OCR of 55 volumes of the *Bibliothèque raisonnée*, the *Bibliothèque angloise* and the *Bibliothèque britannique* (1726–1747) on archive.org was searched for Hutcheson's name (`work/hutcheson_occasional/ia_fr/`). The hits are notices of his books and of Balguy's answers. None is a letter of his.
- Authorship of the Dublin letters: James Arbuckle, who ran the journal as "Hibernicus", names the author of the *Inquiry* as the writer of "the three Papers upon Laughter" and of "the forty fifth, forty sixth, and forty seventh Papers, containing so many judicious and valuable Remarks on that pernicious Book, the Fable of the Bees" (1729, vol. II, p. 429). The 1750 print names Hutcheson on its title page.
- No ECCO-TCP keyed text of any of these prints exists. No Liberty Fund text is open. The base of each edition is a new transcription of an 18th-century print.

### Options

1. One edition for the volume. Not chosen. The pieces run from 1725 to 1735 and come from four prints. The collection's edition stands on one base witness with one date (`docs/FORMAT.md`). Rank 29 (Turnbull) split its volume for the same reason.
2. One edition for each printed work. Chosen. Four editions. The letters on laughter and the letters on the *Fable* are two works: each has its own title in every later print (the 1750 title page names both), they were first printed in different years (1725 and 1726), and they answer different authors (Hobbes, Mandeville).
3. The *Dublin Weekly Journal* as the base of the Dublin letters. Not chosen. It is the first print, but the only copy found is not complete: the Google scan whited out a patch round the decorated initial of each issue, so the initial and words of the first ten to fifteen lines are lost, and a block of about fifteen lines of the right column on p. 179 (No XLV) is blank. The full-size image has the same holes. The text was also revised for 1729: the address becomes "To HIBERNICUS.", No 10 adds a paragraph on Aristotle with a Greek quotation, and Hibernicus's covering letter to No X goes.
4. Arbuckle's *Collection* (London 1729) as the base of the Dublin letters. Chosen. It is complete, printed in Hutcheson's lifetime, and has the revised text. The ECCO film of vol. I is clean and readable. The reissue of 1734 is the same sheets with a new title page (the line breaks agree at No 10), so it serves as a second copy.
5. Glasgow 1750 as the base. Not chosen. It is posthumous. It follows 1729 (the address, the Aristotle paragraph) but sets nouns in lower case. It serves as a check text.
6. London 1735 as the base of the Burnet exchange and of *Patronages*. Chosen. It is the first collected print of the exchange and the only print of *Patronages* in Hutcheson's lifetime. The 1772 and 1774 prints are posthumous and serve as check texts.

The cost of the choice: four small editions in place of one; the Dublin letters are given in their revised form, with the journal's readings in a layer and its lost words marked as lost; no private letter, no other *London Journal* letter and no French letter is in the collection.

### The editions

| Edition | Base | Pages | Catalogue `first` | Variants | Check texts (OCR) |
|---|---|---|---|---|---|
| `hutcheson-laughter-1729` | *A Collection of Letters and Essays on Several Subjects, Lately Publish'd in the Dublin Journal*, vol. I (London: J. Darby and T. Browne, 1729), Nos 10–12 | pp. 77–107 | 1725 | *Dublin Weekly Journal* Nos X–XII (1725) | 1729 vol. I (same film), 1734 reissue, the Oxford copies of 1729 and the Michigan copy of 1734 (Google), Glasgow 1750, Glasgow 1772 |
| `hutcheson-fable-1729` | the same volume, Nos 45–47 | pp. 370–407 | 1726 | *Dublin Weekly Journal* Nos XLV–XLVII (1726) | the same |
| `hutcheson-burnet-letters-1735` | *Letters between the Late Mr. Gilbert Burnet, and Mr. Hutchinson, concerning the True Foundation of Virtue or Moral Goodness* (London 1735) | title; preface pp. iii–viii; letters pp. 1–72; postscript pp. 73–85 | 1725 | none | 1735 (same film), Glasgow 1772 |
| `hutcheson-patronages-1735` | *Considerations on Patronages. Addressed to the Gentlemen of Scotland* (London: J. Roberts, 1735) | title; pp. 3–24 | 1735 | none | 1735 (same film), 1774 |

- The Burnet edition keeps the whole print. Its title page says the preface and the postscript were "wrote by Mr. Burnet some time before his Death". They stay, with Burnet's letters, because the letters answer one another and the preface states the occasion. Unit titles will name the writer of each piece. The first letter is signed PHILOPATRIS; it praises the *Inquiry*, and Burnet's first letter answers it. Burnet signs PHILARETUS, Hutcheson PHILANTHROPUS.
- Transcription rules: the spelling, capitals, punctuation and italics of the print are kept. Long s is written as s. Line breaks and line-end hyphens are kept in the page files; the data step joins them.

## Witnesses

All on archive.org. Leaves are 0-based (archive.org's `page/n<leaf>`). OCR, metadata and `leaves.json` (OCR lines with their boxes, by `tools/transcription/hoc_ocr.py`) are in `work/hutcheson_occasional/ia/<id>/`.

| Siglum | Item | Leaves used | Notes |
|---|---|---|---|
| HLC29 | `bim_eighteenth-century_a-collection-of-letters-_arbuckle-james_1729_1` (ECCO film, vol. I, 472 leaves) | 0 (title), 84–114 (pp. 77–107), 377–414 (pp. 370–407) | page = leaf − 7. No 10 begins on p. 77, No 11 on p. 87, No 12 on p. 96, No 45 on p. 370, No 46 on p. 382, No 47 on p. 394. No 13 begins on p. 108 and No 48 on p. 408. |
| | `bim_eighteenth-century_a-collection-of-letters-_arbuckle-james_1729_2` (vol. II) | 438 (p. 429) | Arbuckle's attribution to Hutcheson. |
| HDJ25 | `dublinweeklyjou00unkngoog` (the *Dublin Weekly Journal*, Oxford copy, Google scan, black and white, 423 leaves) | 31–32 (No X, pp. 37–38), 35–36 (No XI, pp. 41–42), 39–41 (No XII, pp. 45–47), 171–173 (No XLV, pp. 179–181), 175–177 (No XLVI, pp. 183–185), 179–181 (No XLVII, pp. 187–189) | Folio, two columns, four pages an issue. The first page of an issue prints no page number. No XII is signed PHILOMEIDES; Nos XLV–XLVII are signed P. M. Lacunae as above. |
| | `bim_eighteenth-century_hibernicuss-letters-or_arbuckle-james_1734_1`, `_2` (ECCO film, the 1734 reissue) | | check text |
| | `acollectionlett00arbugoog`, `acollectionlett01arbugoog` (Oxford, 1729, Google); `hibernicusslett00arbugoog` (Michigan, 1734, Google) | | check texts |
| | `bim_eighteenth-century_reflections-upon-laughte_hutcheson-francis_1750` (Glasgow 1750, 82 leaves) | 4–74 (pp. 5–75) | check text; not transcribed |
| HBL35 | `bim_eighteenth-century_letters-between-the-late_burnet-gilbert_1735` (ECCO film, 95 leaves) | 0–92 | Leaf 0 title; 1 verso with the British Museum stamp; 2–7 preface (pp. iii–viii); 8–79 letters (pp. 1–72, page = leaf − 7; leaf 8 has a half-title and the first letter); 80–92 postscript (pp. 73–85, "FINIS."). Leaf 93: the bookseller's advertisements, left out. Leaf 94: blank. |
| | `bim_eighteenth-century_letters-concerning-the-t_burnet-gilbert_1772` (Glasgow 1772, 158 leaves) | | check text: Burnet's preface, the letters and the postscript (to about leaf 91), "Thoughts on Laughter" (leaves 92–121), "Observations on the Fable of the Bees" (leaves 122–157) |
| HCP35 | `bim_eighteenth-century_considerations-on-patron_hutcheson-francis_1735` (ECCO film, 25 leaves) | 0, 2–23 | Leaf 0 title; 1 blank; 2–23 pp. 3–24 (page = leaf + 1); 24 blank. |
| | `bim_eighteenth-century_considerations-on-patron_hutcheson-francis_1774` (32 leaves) | | check text; its "State of the Secession" is not Hutcheson's and is left out |

## Left out

- The private letters: manuscripts, not open.
- The *London Journal* letters other than the Burnet exchange: no copy of the 1724–25 issues found.
- The two French letters: not identified.
- Liberty Fund's introduction, notes, apparatus and translations: not open.
- The rest of Arbuckle's journal and *Collection*, the news and advertisements of the journal, the bookseller's advertisements of 1735, and the 1774 "State of the Secession".
- *De naturali hominum socialitate*: rank 20.

## Part A: images and batches (2026-12-23)

- `tools/transcription/hoc_ocr.py <id>` writes `leaves.json` from the djvu XML of an item.
- `tools/transcription/hoc_crop.py [VOL]` downloads archive.org's `page/n<leaf>_w1800.jpg` to `work/hutcheson_occasional/raw/<VOL>/` and writes `work/hutcheson_occasional/img/<VOL>/p<NNNN>.jpg` with the boxes in `img/<VOL>/clips.json`. Book films: cut to the widest band of type and its rows (the method of `psi_crop.py`), at most 1600 px; scan = leaf + 1. Three images are kept whole (HLC29 scans 1 and 105, HCP35 scan 2): they are readable as they are. The newspaper: each page is cut into a piece across the top where the page has one (date, address, motto) and four column halves; scan = leaf × 10 + piece. The header line was set by hand on two leaves (172, 179). Pieces overlap by about one line.
- Images: HLC29 70; HDJ25 79 pieces, of which 71 are transcribed (8 hold only news: 413–415, 1735, 1774, 1775, 1814, 1815); HBL35 95, of which 93 are transcribed; HCP35 25, of which 23 are transcribed. 257 images to transcribe.
- `tools/transcription/hoc_batches.py` writes `work/hutcheson_occasional/batches.json`: 16 transcription batches (Claude Sonnet) and 16 check batches (Claude Opus).
- Prompts: `tools/transcription/TRANSCRIBE_PROMPT_HOC.md`, `tools/transcription/CHECK_PROMPT_HOC.md`.
- `tools/transcription/hoc_qc.py` and `tools/transcription/hoc_apply_check.py` check the page files and apply the second reading.
- Prompt test: Claude Opus (this session) transcribed HLC29 scan 378 and HDJ25 scan 312 into `tr/HLC29_test/` and `tr/HDJ25_test/`. `hoc_qc.py --dir _test` passes on them. HLC29 p. 370 shares 0.97 of its 8-letter sequences with the OCR of the same print and 0.92 with the later prints. The newspaper piece shares 0.50 with the journal's OCR and 0.60 with the later prints: the journal's OCR is poor and the piece has a lacuna.

## Decisions (2026-12-23)

The main session decided these points of Part A's report:

1. The two Dublin editions stay two editions (laughter, *Fable*).
2. The Burnet edition keeps the whole 1735 print. The title of each letter names its writer.
3. The print's italics are kept.
4. Liberty Fund's table of contents and its copy texts are not known. Its book page and catalogue PDFs did not give them (Step 0). The four editions are built from the 18th-century prints without reference to Liberty Fund's text. The list of what the volume holds is taken from Liberty Fund's description and notices found by search.
5. The space the prints set before ; : ? ! is removed in all four editions (the data step). It is the printer's spacing. The collection's other English texts do not keep it.

## Step 1: the second reading applied (2026-12-23)

- The page transcriptions (Claude Sonnet) are in `work/hutcheson_occasional/tr/<VOL>/s<NNNN>.json`. The second reading (Claude Opus) wrote 16 check logs, `tr/<VOL>_check/<batch>.json`. `hoc_apply_check.py --write` applied them: HLC29 84 changes, HDJ25 63, HBL35 300, HCP35 77. Most of them put back the space the print sets before ; : ? !. The first transcription is kept in `work/hutcheson_occasional/tr_first/`.
- HBL35: the first reading of batch 4 put the LETTER markers one letter off. The check log corrects them. `hoc_qc.py` finds LETTER 1 to 8 at scans 9, 16, 25, 39, 48, 54, 63, 72. Each was checked against the letter's signature: letter 1 PHILOPATRIS; letters 2, 4, 5, 7, 8 PHILARETUS (Burnet); letters 3 and 6 PHILANTHROPUS (Hutcheson).
- HCP35 scan 21: the transcriber reported a slip ("su-" for "sus-" at a line end, "I can't but sus-/pect"). The check log corrects it.
- HDJ25: the readers mark blots and lost words [?] and [...]. Clip 1733 (No XLV, p. 181) is heavily blotted. These marks stay in `journal.json` and are counted as lost places in the variants layer.

## Step 2: QC (2026-12-23)

- `hoc_qc.py`: page numbers, the NO, LETTER, PREFACE, POSTSCRIPT and TEXT markers, catchwords and notes. All four volumes pass. The catchwords that differ from the next first word are pages with no catchword in the transcription (HLC29 3, HBL35 10).
- Share of 8-letter sequences with the OCR of the same print (median by page): HLC29 0.99, HBL35 0.91, HCP35 0.98, HDJ25 0.65 (the journal's OCR is poor).
- `hoc_collate.py` (run with `python3 -I`): a word collation with the OCR of the other copies of each print (the 1734 reissue, the Oxford copies) and of the later prints (Glasgow 1750, 1772, 1774). It lists every line that holds a mark of doubt, and the places where two witnesses agree against the transcription: HLC29 170, HBL35 19, HDJ25 2, HCP35 1. The places were read in the listing; none gave a correction beyond SETTLE below. Most are split or run-on words and misread letters of the OCR, and the lines of the four HLC29 pages the first crop cut short. Three were checked on the images and are OCR errors: HBL35's 15 places of "public" for the print's italic "Publick" (the OCR misreads the italic ck; scan 28), HDJ25 "sheer" for "Sneer" (clip 323), HCP35 "I" at a line start (scan 16: the print has it; the OCRs of 1735 and 1774 lose it).
- HLC29 scans 95, 97, 99 and 107 (pp. 87, 89, 91, 99): the first crop cut off the line ends, where a fold of the film splits the type into two bands. The readers marked the lost letters. `hoc_crop.py` cut these pages again whole (WIDEN). Claude Opus read the lines on the new images; p. 87 also on the 1734 reissue. The lines go to SETTLE in `hoc_data.py`.
- HBL35 scans 67, 68, 74, 76: the film loses letters in the gutter. The readers' guesses agree with the Glasgow print of 1772 and are kept. Two stops lost there are supplied. Scan 67: a quotation mark at a line start after a closed quotation is dropped (checked on the image). The printer's first name on the title page is lost: it stays [...].
- HCP35 scan 18 (p. 18): "Sco land" in the print, a gap where the t did not print (checked on the image). "Scotland" is supplied (SETTLE). The SETTLE keys count lines from 0; the first entry for this line counted from 1, so it replaced the next line and the clause stood twice. The second slips reading found it (Step 7); the key is corrected.
- HDJ25 clip 1801 (No XLVII, p. 188) spans both columns. The transcriber's note gives the reading order. The lines after "first Sentence is," are moved after clip 1803. Clip 413 (No XII, p. 47) was not transcribed: it holds the end of No XII. The subscription and the signature PHILOMEIDES were read from `img/HDJ25/p0413.jpg` and added to `journal.json` (JOURNAL_TAIL in `hoc_data.py`).

## Step 3: data and build (2026-12-23)

- `hoc_data.py` writes `work/hutcheson_occasional/<key>/data.json` and, for lau and fab, `journal.json`. The rules are in its header. Units: lau 47 (title page 1, papers 46), 1 note; fab 49 (1, 48), 27 notes; bur 136 (title page 1, preface 11, letters 98, postscript 26), 1 note; pat 31 (1, 30), no notes. No mark of doubt is left, apart from the printer's name on the Burnet title page.
- Page breaks: lau 24, fab 32, bur 80, pat 15, each linked to its leaf on archive.org. A word divided at a page break is joined, and the break follows it.
- `hoc_edition.py` writes `edition.json`: divisions, unit labels ("No 10 ¶ 3", "Letter 6 ¶ 14"), citation forms, go-to patterns, page links. The letter titles name the writer and the pen name ("3. Hutcheson (Philanthropus) to Britannicus").
- `tools/convert_hutcheson_occasional.py` writes `text.json`, the layers, the reuse tables and the catalogue entries (through `tools/nle.py`).
- `node tools/check_edition.js <id> work/hutcheson_occasional/<key>/data.json`: OK for all four. `node tools/check_links.js`: OK. Screenshots with Playwright of fab N.47.2 and N.47.4, bur L.3.1, L.6.14 and L.8.2, lau N.10.1 and N.10.3, pat E.1: no page errors.

## Step 4: the variants layer of the Dublin letters (2026-12-23)

- `hoc_variants.py` aligns the 1729 text with the journal's text, paper by paper, word by word. It writes the marks into `data.json` and the items into the layer `journal` (off by default). The journal's lost words ([?], [...], a broken word) are counted as lost places and give no reading.
- lau: 170 items (spelling 89, other words 33, added in 1729 18, not in 1729 29, note added 1); 41 lost places. fab: 239 items (spelling 114, other words 49, added in 1729 33, not in 1729 16, notes added 27); 55 lost places. No item is left unplaced. No passage was moved between the journal and 1729.

## Step 5: reuse (2026-12-23)

- Sources: `hoc_sources.py` (run with `python3 -I`) cuts the archive.org OCR of Mandeville's *Fable of the Bees* (4th ed., London 1725) by leaf, with its page numbers (`work/hutcheson_occasional/sources/MAN25.json`), and the EEBO-TCP text of Hobbes, *Humane Nature* (London 1684, A43995) by paragraph (`HOB84.json`).
- `hoc_reuse.py` screens content-word 4-grams against the collection's editions, the Latin of Cicero and Seneca, MAN25 and HOB84. 213 candidates. Claude Opus read the candidates as printed by the script, with both passages cut at 400 to 500 characters. The short candidates against the Passions were judged by their header lines. For the *Fable*, the pages Hutcheson's footnotes cite were compared whole, and every run of four words or more on a cited page was kept by rule. The scans of the *Fable* were not read. One run on a cited page was dropped (another sentence on the same page). The verdict is in the script's header.
- Rows kept: lau to Hobbes 1; fab to Mandeville 15; bur to Cicero (*De finibus* 5.38, the title page motto) 2, to Hutcheson's *Inquiry* 19, to itself (the later letter quoting the earlier) 23. Dropped: titles quoted as titles, phrases of Hutcheson's idiom common to many texts, quotations of a third text, rows towards later texts.
- The rows of bur to itself name the writer of the earlier letter: their family is H (Hutcheson, letters 3 and 6), G (Burnet, letters 2, 4, 5, 7, 8) or P (Philopatris, letter 1), and their work and locus read "Hutcheson (Philanthropus), letter 3 (London Journal, 1725)", "Letter 3 ¶ 1". The link to the letter shows the edition's short author name, now "Hutcheson and Burnet" (the catalogue's `authorShort` for bur); the viewer sets that label, not the row.
- Hutcheson's *Illustrations on the Moral Sense* (1728) reuse his letter 6. `hoc_reuse.py` listed 14 runs of seven words or more (`work/hutcheson_occasional/reuse/passions_suggested.json`). Claude Opus read the 14 in full and kept 12; the two runs "an Action to be fit to attain" (IV.1.24, a phrase letter 6 itself uses twice) were dropped. `hoc_passions.py` writes them as the pass `editions/hutcheson-passions-1728/passes/hutcheson-burnet-letters-1735.json` (family HL). `tools/convert_hutcheson_passions_1728.py` names the text and applies the dating header; `tools/source_dating.py` has the entry for the pair (the letter of 1725 is the earlier text). The Passions edition is now 1.1.

## Step 6: batches for the readers (prepared 2026-12-23)

- Slips: `hoc_slips.py` writes `work/hutcheson_occasional/slips/batch_01.json` to `batch_07.json` (259 units, about 40,000 characters each). Prompt: `tools/transcription/SLIPS_PROMPT_HOC.md`. Answers to `slips/out_NN.json`. The slips confirmed on the images go to SETTLE in `hoc_data.py`.
- Glosses: `sys_gloss.py batches` found 12, 9, 0 and 1 runs. They cut most mottoes at a comma, took in the heading before two mottoes and missed short phrases and the Cicero motto. `hoc_gloss.py` replaces them with the runs read from the italic passages of the four texts: lau 10, fab 14, bur 1, pat 1 (`work/hutcheson_occasional/gloss/<key>/in/g000.txt`). Prompt: `tools/transcription/GLOSS_PROMPT_HOC.md`. Answers to `gloss/<key>/out/g000.json`; then `sys_gloss.py merge work/hutcheson_occasional/gloss/<key> <date> --ed <id>`.

## Step 7: slips and glosses (2026-12-23)

- Slips: the first reading (Claude Sonnet) proposed 11 changes (`slips/out_01.json` to `out_07.json`), the second (Claude Opus) 8 (`out2_01.json` to `out2_07.json`). Each was read on the page image.
  - Applied: two. Patronages ¶ 22: the clause the SETTLE error repeated (Step 2). Postscript ¶ 23: the print has "other-/hand"; the data step joined it as "otherhand", a non-word. The hyphen is kept (HYPH_LINE_END in `hoc_data.py`). "Sco land" (Patronages ¶ 22) was supplied in Step 2.
  - Kept as printed (misprints and readings of the print, checked on the image): "Laughter" for "Laugher" (No 11 ¶ 11, scan 102; No 12 ¶ 7, scan 108); "And if any polite Assembly" (No 11 ¶ 12, scan 103); no stop after "absence" (No 45 ¶ 5, scan 380; the 1734 reissue and the Oxford copy of 1729 have none, the journal has "Absence."); "were to / to be" (preface ¶ 8, scan 6); "impelling the / the same" (letter 1 ¶ 2, scan 13); "desire, of or delight in" (letter 1 ¶ 2, scan 12); "Preception" (letter 2 ¶ 5, scan 18); "Pleasure. and" (letter 2 ¶ 6, scan 19); "it would it be" (letter 3 ¶ 6, scan 30); "cal-" at a line end with the rest of "called" lost, read as "cal-Speculative" (letter 4 ¶ 3, scan 41); "unrea-/able" (letter 7 ¶ 15, scan 70); "this Pow-/is" (Patronages ¶ 12, scan 11); "at last ninety-nine" (¶ 14, scan 12); "and, outward Appearance" (¶ 5, scan 6); "few Duty", the print's spelling of feu duty (¶ 8, scan 7).
- Glosses: Claude Sonnet translated the 26 runs (`gloss/<key>/out/g000.json`). `sys_gloss.py merge` wrote `layers/glosses.json` for each edition: lau 10, fab 14, bur 1, pat 1. The merge dropped six sources because the text abbreviates them ("HOR.", "JUV."); `hoc_gloss.py sources` puts them back where the context has the abbreviation (lau 3, fab 3). The glosses were not checked by hand.
- Checks: `check_edition.js` OK for the four editions and for `hutcheson-passions-1728`; `check_links.js` OK (211 tables, 18143 rows). Screenshots: bur L.4.3 (family H, link to letter 3), Passions IV.1.10 (family HL and the dating note), lau N.10.14 (the Lucretius gloss): no page errors.
- Versions: the four editions stay 1.0. No version was committed before these changes; the changelogs describe the final state.

## Checklist

- [x] 0. Shape, bases, witnesses
- [x] 1. Images, transcription, second reading applied
- [x] 2. QC and collation
- [x] 3. Data, units, build, catalogue, checks, changelog
- [x] 4. Variants layer of the Dublin letters
- [x] 5. Sources and reuse
- [x] 6. Batches for the readers
- [x] 7. Slips checked on the images; glosses merged; checks; changelogs
