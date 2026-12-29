# Plan: Kames, *Principles of Equity* (3rd ed., Edinburgh 1778)

Rank 32 of `docs/NLEC_PLAN.md`, series no. 37. Liberty Fund prints: Henry Home, Lord Kames, *Principles of Equity*, ed. Michael Lobban (Indianapolis: Liberty Fund, 2014): the text of the third edition (1778), with the tables of contents of 1760 and 1767, and the 1778 pagination in angle brackets. One edition of the collection, `kames-equity-1778`:

| Siglum | Text | Witness | Copy for QC |
|---|---|---|---|
| KEQ78 | *Principles of Equity*, 3rd ed., two volumes | Edinburgh: J. Bell and W. Creech; London: T. Cadell, 1778 | ECCO films on archive.org `bim_eighteenth-century_principles-of-equity-th_kames-henry-home-lord_1778_1` and `_1778_2` (djvu OCR, P; Tesseract OCR of the page images, Q) |
| KEQ67 | the same, 2nd ed. | Edinburgh: printed for A. Millar, London, and A. Kincaid & J. Bell, Edinburgh, 1767 | ECCO-TCP keyed text K057664.000 (CC0), T; ECCO film on archive.org `bim_eighteenth-century_principles-of-equity_kames-henry-home-lord_1767` (djvu OCR, P; Tesseract OCR of 41 leaves, Q) |
| KEQ25 | the same, "a new edition" | Edinburgh: Bell & Bradfute, Manners & Miller, A. Constable & Co., John Fairbairn, 1825 | archive.org `principlesequit00kamegoog` (djvu OCR), N. Its OCR reads the date as 1835. The imprint names A. Constable & Co., a firm that failed in 1826: the date is 1825 |
| KEQ60 | the same, 1st ed. | Edinburgh, 1760 | none found |

## Step 0: the base (2026-12-22)

Editions in Kames's lifetime: 1760, 1767 (rearranged, with a new Preliminary Discourse on the moral laws of society) and 1778 (rearranged again, the chapter on deeds and covenants recast, the Preliminary Discourse left out). The preface of 1778 says the Discourse was left out "being published more complete in Sketches of the History of Man" (1774).

Options:

1. Edinburgh 1760. The row of `docs/NLEC_PLAN.md` named it. Not chosen: no scan or keyed text of 1760 was found, and Liberty Fund prints 1778. Lobban's notes give the readings of 1760 where he records them; they are in the variants layer.
2. Edinburgh 1778 in Lobban's text, checked against the 1778 films. Chosen. It is Liberty Fund's copy text and Kames's last revision. The films give page links and two OCRs. Lobban's notes on 1760 and 1767 and his appendix of extracts make the variants layer.
3. 1778 transcribed from the films. Not chosen: Lobban's text is keyed and clean; the two OCRs of the films serve as a check of it, word by word.
4. 1767 from the TCP keyed text. Not chosen as base: Kames revised the text for 1778. The Preliminary Discourse and the Notandum Bene of 1767 are added from Lobban's text, with the 1767 pages.

The cost of the choice: Lobban's text follows a later printing in many small places (see Step 1). Each such place needs a witness of 1778 to restore it.

## Witnesses

- Base: Lobban's text in the Online Library of Liberty XML, title 2644 (`Kames_1635.xml`), from `oll-resources.s3.us-east-2.amazonaws.com/oll3/store/titles/2644/`, saved in `work/kames_equity/oll/` with the PDF. The XML marks the 1778 pages (`<pb ed="current">` is Liberty Fund's page; the 1778 page is in angle brackets in the text).
- Check texts: the djvu OCR of the three films (`work/kames_equity/ia/`); Tesseract 5 OCR of the 1778 page images and of the 1767 leaves that hold the Discourse and the Notandum Bene (`work/kames_equity/tess/`, `tools/transcription/keq_tess.py`); the TCP keyed text of 1767 (`work/kames_equity/tcp/`); the djvu OCR of 1825.
- Not used: the restricted archive.org scan of Lobban's edition.
- Left out: Lobban's introduction, note on the text, acknowledgments, numbered notes (640), square brackets (614 in Kames's notes, 10 in the text), his essay on the editions, glossary, bibliography and index; Kames's index of 1778; the manuscript letter and paper of 1764 that Lobban prints; the trailer "end of the first volume".

## Units

- 1767: the Preliminary Discourse (PD, by chapter and paragraph: PD.2.5) and the Notandum Bene (NB.1, NB.2), with the 1767 pages.
- 1778, vol. I: the title page (Tit1), the letter to Lord Mansfield (Ded), the prefaces to the second and the third edition (Pref2, Pref3), the contents (Cn), the explanation of Scotch law terms (Gl), the Introduction (In), Book I, Part I, chapters I to VII (I1c1 to I1c7).
- 1778, vol. II: the title page (Tit2), Book I, Part I, chapters VIII and IX (I1c8, I1c9), Part II (I2, I2c1, I2c2), Book II (II, IIc1 to IIc7, and its conclusion IIC), Book III (III, IIIc1 to IIIc8), the principles founded on in this work (Pr).
- Then the contents of 1760 (Cn60) and of 1767 (Cn67), as Lobban prints them, without his page references.
- Chapters with sections or articles go by section and paragraph: I1c4.6.2 is chapter IV, section 6, paragraph 2; I1c4.1a1.2 is section 1, article 1, paragraph 2. A paragraph under 300 characters joins the next. Heading units (number 0: NB.0, I1c4.3.0, I1c4.6.0, IIIc8.3.0) only where a heading carries one of Lobban's variant notes (1.1). 755 units; 506 notes of Kames.
- Pages: 1767 [7] to [10] (contents), 1 to 37 (Discourse), 375 (Notandum Bene); vol. I [3], v to xxiv, 1 to 429; vol. II 1 to 378, [419] to [420]. 793 page breaks fall inside units. Each page links to its leaf of the film.

## Step 1: extraction and QC (2026-12-22)

- `tools/transcription/keq_data.py` reads the XML: Kames's notes (marks *, †, ‡, §, ||, a, b and others as printed); the 1778 page breaks Lobban marks, placed on the leaves of the films by their OCR (vol. I pp. 104, 108, 256 and vol. II p. 1, whose leaves archive.org's OCR reads as noise, by the Tesseract OCR: step 8); the 1767 pages of the Discourse, found by OCR; Lobban's numbered notes, brackets and expansions left out; Kames's abbreviations restored where Lobban expands them (56); hyphens at a page break joined (216; 3 compounds kept: "marriage-settlement", "where-ever", "decreet-arbitral"); the comma Liberty Fund sets between two note calls cut (33). The contents of 1778 take the 1778 pages (79 lines).
- QC (`tools/transcription/keq_qc.py`): each unit is aligned word by word with P, Q, T and N, notes apart. Mean share of words matched in the text: P 0.943, Q 0.938, T 0.850 (1767; Kames revised), N 0.784 (1825; its OCR is poor). In the notes: P 0.785, Q 0.871, T 0.853, N 0.371.
- First run: 611 places where the films' OCR agrees with another witness against the XML (467 where P and Q agree). Most are readings of a later printing: "judgment" for "judgement", "enforcing" for "inforcing", "farther" and "further" exchanged, "Roman Praetor" for "Roman Pretor", "22 January" for "22d January", words dropped or added ("as well as other matters" for "as well as in other matters"). The 1825 OCR reads with the XML in most of them.
- Corrected: 129 slips (FIX in `keq_data.py`): 111 found by the QC, where P and Q agree with T or N, or both OCRs agree on a reading checked on the page image; 7 found by the vocabulary screen of `tools/transcription/keq_slips.py` ("persevera-verit", "pari assu", "Bonafides", "Aquilae", and three names of cases as printed); 11 found by the reading for slips (step 6). 46 spellings of the print restored (SPELL in `keq_data.py`): judgement, abridgement, acknowledgement, alledged, aliened, arrester, evicter, ingrossed, expence, ouvert, subtile, Cuningham, authorising, chuse, conveniencies, inclosed, inclosure, intitle. Both OCRs of both volumes show none of the XML's forms and several of the print's.
- Kept as Lobban has them: the labels SECT. and ART. that the contents of 1778 give once a column. Misprints of the print he corrected ("payable to to himself", "end of event", "the exercise his property") were kept as he has them in 1.0; they are restored as printed in 1.1 (step 8).
- After the corrections: 469 places where P agrees with another witness (436 with Q). The rest were read: OCR noise, the ligature æ, the old contents. 25 places where T and N agree against the XML and the 1778 films agree with the XML: Kames's 1767 or the 1825 reading, not a slip.
- The Notandum Bene's two page references are Kames's (1767). Lobban gives his own pages; corrected.
- No witness for the contents of 1760: kept as Lobban prints them.

## Step 2: build (2026-12-22)

- `tools/transcription/keq_edition.py` writes `edition.json` (45 divisions, 14 go-to patterns, three page volumes: 1767, I, II); `tools/convert_kames_equity.py` writes `text.json`, the variants layer and the reuse tables.
- Variants (`tools/transcription/keq_variants.py`): Lobban's notes on the readings of 1760 and 1767 (82) and the 36 extracts of his appendix (1760: 28; 1767: 8). 90 items, 82 placed. A note is placed on the sentence it follows; a note on a heading (4) on its heading unit (1.1; before, under the first paragraph of the division). An extract is joined to the note that refers to it, or placed by Lobban's description or by shared wording (`PLACE` in the script). The extracts of 1767 link to their leaf of the 1767 film.
- `node tools/check_edition.js kames-equity-1778 work/kames_equity/data.json` prints OK.

## Steps 3 to 5: sources, reuse, divergences (2026-12-22)

- `tools/transcription/keq_reuse.py`: content-word 4-grams, one shared 4-gram makes a candidate, runs of four words or more, against every edition of the collection, the Latin of Cicero and Seneca, Justinian's Digest, Code and Institutes, and the French corpora. 667 candidates, read by Claude Opus. Kept 260 rows from 167 candidates:
  - Roman law, 41 rows: the Digest (37 rows, 34 leges), the Code (C. 1.14.5), the Institutes (3). Kames cites each in his note; each reason gives his citation.
  - Kames's Sketches of the History of Man, 188 rows: the Preliminary Discourse of 1767 is the first form of Book III, Sketch II. Also the rule against harming others, errors in lucro captando, the moral sense and covenants, the duty of submission to government.
  - Kames's Essays (14), Elements of Criticism (12) and Historical Law-Tracts (5). Each reason gives the share of the passage in the first edition of the other book.
- Dropped: Latin maxims several authors quote; the same Roman texts where Grotius, Suarez, Heineccius or the Sketches quote them; legal formulas; set phrases. The verdict is in the script's header.
- The writers Kames cites most (Stair, Dirleton, Fountainhall, Voet, Bacon, the English reports) are not in the collection.
- No divergence screen: the rows are quotations Kames cites and his own words.

## Step 5: reading passes (prepared 2026-12-22)

- Slips: 26 batches of about 40,000 characters, `work/kames_equity/slips/batch_01.json` to `batch_26.json` (749 units, the title pages left out), prompt `tools/transcription/SLIPS_PROMPT_KEQ.md`. Rebuild with `python3 -I tools/transcription/keq_slips.py work/kames_equity --batches`.
- Glosses: `python3 -I tools/transcription/keq_gloss.py work/kames_equity/gloss` runs `sys_gloss.py batches --ed kames-equity-1778` (597 runs) and rewrites its batches: 178 joins, 23 runs dropped (titles of the Digest used as references, a Scots term, English), 36 trims, 14 spans read by hand. 410 runs in 5 batches, `work/kames_equity/gloss/in/g000` to `g004`, prompt `tools/transcription/GLOSS_PROMPT_KEQ.md`.

## Step 6: slips and glosses (2026-12-23)

- Slips: the 26 batches were read twice for slips of the XML (`SLIPS_PROMPT_KEQ.md`): by Claude Sonnet (9 proposals), then by Claude Opus (19, all but one marked unsure). Each proposal was checked in the two OCRs of the 1778 films, in the 1767 keyed text where the passage stands there, and on the page image where the OCRs differ. A proposal was accepted only where the 1778 print reads so.
- Accepted, 11 (FIX in `keq_data.py`): a word the XML drops ("as a court", "already a hardened sinner", "for ever" for "forever"); a semicolon the XML drops before "and to this question" and "the answer is" (the print has ";", the readers proposed "?"); a wrong word ("promise" for "purpose", "Nor" for "Not"); Latin letters ("porregi", "appertissime", "procuratoria nomine"); and the words the XML drops from Ulpian's quotation of Labeo in I.1.1 §5 (D. 9.2.29.3): "navis impulsa esset in funes anchorarum alterius, et nautae funes praecidissent, si nullo", read on the page image of vol. I, p. 99.
- Rejected, 17, because the 1778 print reads as the text: Kames's Latin where the Digest reads otherwise ("quemadmodem", "adnumerandum", "vel locato", "actione ita utetur", "prestare" (page image of vol. I, p. 186), "pares, vel", "oblatum", "certans de damno captando"); "Harcase" in a note (page image of vol. I, p. 177); "device", "its offspring", "constructed", "due him", "in the English side", "this a supposition", "because of the creditors", "as legal exercise" (1767 reads "as a legal").
- Glosses: the 410 runs of the 5 batches were translated by Claude Sonnet (`GLOSS_PROMPT_KEQ.md`). The corrections above moved 4 runs; `tools/transcription/keq_gloss_remap.py` carries each run onto the corrected text (`work/kames_equity/gloss/base_text.json` holds the text the runs were cut from). Merged with `sys_gloss.py merge work/kames_equity/gloss 2026-12-23 --ed kames-equity-1778`: 410 kept. The translator rendered the Labeo quotation in I.1.1 §5 with the lost words supplied in brackets; after the correction its own rendering of the same words in the Discourse (PD.2.5) takes their place (`keq_gloss_remap.py --merged`).
- The reuse rows were written again on the corrected text (`keq_reuse.py --write`): the same 260 rows. Written again after the texts of the Sketches (1788) and the Elements of Criticism (1785) were final: the same 260 rows, with the same offsets. The tables into the Sketches, the Elements, the Essays and the Law-Tracts carry a `dating` header from `tools/source_dating.py`: each of those books first appeared before 1778, and the collection holds a later edition.

## Step 8: open problems (2026-12-24, version 1.1)

- Pages (docs/OPEN_PROBLEMS.md): vol. I pp. 104, 108, 256 and vol. II p. 1 had been placed between their neighbours, because archive.org's OCR of their leaves is noise. `keq_data.py` now places such a page by the Tesseract OCR of the leaves between its neighbours (shared word pairs 0.56, 0.78, 0.77, 0.40; no other leaf above 0.25). The leaves are the ones they had. The page number and first line of each are read on the page image with the 480 places below.
- Heading notes: `keq_data.py` makes a heading unit (kind `heading`, number 0) for each division whose heading carries one of Lobban's variant notes: NB.0 ("NOTANDUM BENE.", with the stop of the 1767 print: ECCO-TCP and the Tesseract OCR), I1c4.3.0, I1c4.6.0, IIIc8.3.0 (Lobban's label and head, the head in italics as the XML has it). The note is placed on the heading. The viewer shows a heading with layer items as the chapter's title, and opens it in the side panel.
- Lobban's pages (`keq_variants.py`): the units on each page of his edition, by the `<pb ed="current">` marks of the XML and shared word 4-grams. Used for his references to his own pages: "above, p. 102" (L071: I1c3.2a1.18), "p. 434 below" (L082: IIIc8.6.14), and "vol. 2 of the third edition, p. 112" (L035: IIc5.6): the unit follows in brackets. The five "Referred to at p. P n. N" lines of the appendix that matched no variant note: p. 279 n. 2, p. 390 n. 15 and p. 193 n. 16 are his notes 5, 14 and 15 on those pages, which the extracts are joined to by their label already; p. 102 n. * is Kames's note * in I1c3.2a1.18, where Lobban's bracket (left out) names the extract; p. 456 n. 11 is a note of his essay on the editions, editor's matter, left out. That essay note gives the page of the third edition for the last paragraph of Extract [1st: 100–101] (3rd: 1: 164): X13 stays on I1c1.4.3 (shared wording) and its statement names I1c3.2a1.17 for that paragraph. The five extracts placed by his description (X03, X05, X06, X11, X12) agree with his essay's account of where the material went.

- Misprints: the rule is that misprints stay as printed. The three misprints of 1778 that Lobban corrected are restored (MISPRINTS in `keq_data.py`): "payable to to himself" (I1c4.3.4), "a certain end of event" (I1c4.4.1), "the exercise his property" (I2c1.16). Both OCRs of the film read them. The gloss run g109 moves 3 characters (`keq_gloss_remap.py`, merged again 2026-12-24); the Digest row in I1c4.3.4 moves with it (`keq_reuse.py --write`). The QC has three fewer places where the films agree with another witness against the text (464).

- The 480 places where archive.org's OCR alone differs from the text (printOnly of `keq_qc.py`) were read on the page images of the films (`tools/transcription/keq_ocrcheck.py`): a crop of each line with the OCR's words underlined, read by Claude Sonnet (`OCRCHECK_PROMPT_KEQ.md`, 12 batches, with the heads of the four pages above); Claude Opus (`OCRCHECK2_PROMPT_KEQ.md`, 2 batches) checked 58 of them: 37 whose first reading did not show the text's words, 17 samples (1 in 23), 2 the first reader doubted and 2 where it noted a stop. None of the 480 differs from the print in its words. In 42 the print's contents give the numeral alone where Lobban sets CHAP., SECT. or ART.: kept as he sets them. The four page heads are as placed. The first readers saw three stops near a place that differ from the text; Claude Opus confirmed them, and the print's stops are restored (STOPS in `keq_data.py`): "agreement. He" (I1c4.4.8), "deceased; and" (I1c8.2.4), "proprietor takes" (IIIc4.2).
- Stops (8b): `keq_qc.py` compares words only. `tools/transcription/keq_punct.py` sets the stop of the text between two words against the stops both OCRs read there: 170,199 gaps, 138,095 where both OCRs read both words, 675 where both read one stop and the text another, 136 where the two OCRs read two stops and neither is the text's. In a sample of 28 read on the images, specks read as full stops (261) and this fount's full stop read as a comma (124) held no difference; these two classes are left out. The other 290 and the 136, less the three stops settled above, 423 places, were cut as line crops (`keq_ocrcheck.py stops-prepare`, 298 more leaves of the films), read by Claude Sonnet (`STOPS_PROMPT_KEQ.md`, 11 batches) and checked by Claude Opus (`STOPS2_PROMPT_KEQ.md`, 4 batches: 90 the first reader found to differ, 7 unclear, 1 whose transcription showed another stop, 14 samples). The print differs at 90. They are in STOPS in `keq_data.py`, written by `keq_ocrcheck.py stops-apply`; 12 entries by hand (stops at italics or a page mark, a repeated line of the contents, two places in one note, and the glossary's "Propone. To propone a defence is"). One goes to FIX: the print has "cap. 13." where the text has "cap. 14," (I1c5.1a3.4); FIX holds 130. Left as the text has them, the print not plain: s024 (In.6, note 1: "rationes adducant"), s025 (In.8: "provided for"), s079 (I1c2.2: "virtuous and"), s288 (I2c1.9: "intitled to demand"; the crop shows another passage). After the corrections, `keq_punct.py` finds 205 and 128 candidates in the classes read, all read as the text. Not read: the 385 in the two classes left out, the 19% of gaps where the OCRs do not both read the two words, and numerals, which the OCR comparison leaves out.

## Step 9: the changes of 1767 (2026-12-29, version 1.2)

- `docs/handoff-open-problems/CHANGES_LAYERS.md`, job 2. The viewer shows one variants layer for each edition. The collation's items therefore go into the layer `editions`, after Lobban's 90.
- `tools/transcription/keq_collate.py` collates the ECCO-TCP keyed text of 1767 (T) with the base, unit by unit. It imports `kames_collate.py` and `mil_collate.py` unchanged.
  - Each unit is found in T by its 5-grams and aligned word by word. An alignment needs 15 per cent of the unit's words.
  - The 1767 order comes from a weighted longest chain of the units' places. A unit off the chain must share 30 per cent of its words in order, or 12 words in runs of five or more. 11 units share phrases only and count as not found.
  - A stray match of one or two words at the edge of an alignment is set aside. The unit's words before its first and after its last equal word are aligned with the keyed words beside them that no unit takes.
  - Notes are paired by likeness (ratio 0.4). Between two paired notes, as many unpaired notes of each edition are paired in order (21). Notes of 1767 that stand in another unit are "note moved" (24).
  - Titles are compared with the heads of T (23 changed).
- Set aside: s/f slips of the keyers (38); "L." of the print where Lobban has £ (58); the page numbers of the 1767 list of principles; the 1767 index and its list of decisions (`list_of_decisions`, left out of T).
- OCR checks: each item is looked up in the djvu OCR of the 1767 film and of the 1778 films (`kames_collate.Witness`). Dropped passages of eight words or more that 1778 has in another place are "moved" (20).
- Readers (`tools/transcription/keq_c67read.py prepare`, prompt `KEQ_C67_READ_PROMPT.md`, crops in `work/kames_equity/c67/`, jobs file `work/open_problems/readers/keq_c67.json`):
  - Claude Sonnet read the 33 places where the OCR of a film disagrees with the keyed text: 19 slips of the keyers, 11 as keyed, and 3 where the 1778 print reads as 1767 against Lobban's text.
  - Claude Opus read 11 of these again, and agreed on all 11. Claude Opus also read a random sample of 50 items drawn by type (seed 2026): all 50 stand, and 3 quote a 1767 word with a slip of the keyers.
  - The readings are in READINGS (`keq_c67read.py`). `keq_collate.py write` leaves out the slips, corrects the 3 quotations, and gives the 3 places against the 1778 print a type of their own.
- `keq_collate.py write` writes `work/kames_equity/collation.json` and puts the marks of every item, Lobban's included, into `work/kames_equity/data.json` (`mil_collate.mark_data`). It reads them back and asserts that they match. `tools/convert_kames_equity.py` reads them back again through `tools/kames_collation.py` and asserts that the marks match the layer.
- Result: 3154 items, 2922 placed. text.json is unchanged.
- Build order: `keq_data.py` → `keq_variants.py` → `keq_edition.py` → `keq_collate.py write` → `convert_kames_equity.py`. `keq_data.py` rewrites data.json with Lobban's marks only, and `keq_variants.py` reads it so, so `keq_collate.py write` runs after both.

## Checklist

- [x] 0. Witness: base, Liberty Fund's copy text, the films of 1767 and 1778, the reprint of 1825
- [x] 1. Extraction from the XML; QC against two OCRs of the films, 1767 and 1825
- [x] 2. Units, ids, title pages; variants layer from Lobban's notes and appendix
- [x] 3. Sources
- [x] 4. Reuse passes
- [x] 5. Divergences (none: no screen needed)
- [x] 6. Slips reading and glosses
- [x] 7. Build, catalogue, checks, changelog
- [x] 8. Open problems: four pages by the second OCR, heading notes on heading units, Lobban's page references, three misprints restored
- [x] 8a. The 480 places where archive.org's OCR alone differs from the text, read on the page images
- [x] 8b. The stops where the OCRs suggest the print differs from the text, read on the page images
- [x] 9. The changes of 1767: a collation of the keyed text, checked on the OCR of the films and on page images (version 1.2)
