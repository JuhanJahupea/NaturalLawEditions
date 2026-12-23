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
- Chapters with sections or articles go by section and paragraph: I1c4.6.2 is chapter IV, section 6, paragraph 2; I1c4.1a1.2 is section 1, article 1, paragraph 2. A paragraph under 300 characters joins the next. 751 units; 506 notes of Kames.
- Pages: 1767 [7] to [10] (contents), 1 to 37 (Discourse), 375 (Notandum Bene); vol. I [3], v to xxiv, 1 to 429; vol. II 1 to 378, [419] to [420]. 793 page breaks fall inside units. Each page links to its leaf of the film.

## Step 1: extraction and QC (2026-12-22)

- `tools/transcription/keq_data.py` reads the XML: Kames's notes (marks *, †, ‡, §, ||, a, b and others as printed); the 1778 page breaks Lobban marks, placed on the leaves of the films by their OCR (3 pages of vol. I and 1 of vol. II placed between their neighbours); the 1767 pages of the Discourse, found by OCR; Lobban's numbered notes, brackets and expansions left out; Kames's abbreviations restored where Lobban expands them (56); hyphens at a page break joined (216; 3 compounds kept: "marriage-settlement", "where-ever", "decreet-arbitral"); the comma Liberty Fund sets between two note calls cut (33). The contents of 1778 take the 1778 pages (79 lines).
- QC (`tools/transcription/keq_qc.py`): each unit is aligned word by word with P, Q, T and N, notes apart. Mean share of words matched in the text: P 0.943, Q 0.938, T 0.850 (1767; Kames revised), N 0.784 (1825; its OCR is poor). In the notes: P 0.785, Q 0.871, T 0.853, N 0.371.
- First run: 611 places where the films' OCR agrees with another witness against the XML (467 where P and Q agree). Most are readings of a later printing: "judgment" for "judgement", "enforcing" for "inforcing", "farther" and "further" exchanged, "Roman Praetor" for "Roman Pretor", "22 January" for "22d January", words dropped or added ("as well as other matters" for "as well as in other matters"). The 1825 OCR reads with the XML in most of them.
- Corrected: 129 slips (FIX in `keq_data.py`): 111 found by the QC, where P and Q agree with T or N, or both OCRs agree on a reading checked on the page image; 7 found by the vocabulary screen of `tools/transcription/keq_slips.py` ("persevera-verit", "pari assu", "Bonafides", "Aquilae", and three names of cases as printed); 11 found by the reading for slips (step 6). 46 spellings of the print restored (SPELL in `keq_data.py`): judgement, abridgement, acknowledgement, alledged, aliened, arrester, evicter, ingrossed, expence, ouvert, subtile, Cuningham, authorising, chuse, conveniencies, inclosed, inclosure, intitle. Both OCRs of both volumes show none of the XML's forms and several of the print's.
- Kept as Lobban has them: misprints of the print he corrected ("payable to to himself", "end of event", "the exercise his property"); the labels SECT. and ART. that the contents of 1778 give once a column.
- After the corrections: 469 places where P agrees with another witness (436 with Q). The rest were read: OCR noise, the ligature æ, the old contents. 25 places where T and N agree against the XML and the 1778 films agree with the XML: Kames's 1767 or the 1825 reading, not a slip.
- The Notandum Bene's two page references are Kames's (1767). Lobban gives his own pages; corrected.
- No witness for the contents of 1760: kept as Lobban prints them.

## Step 2: build (2026-12-22)

- `tools/transcription/keq_edition.py` writes `edition.json` (45 divisions, 14 go-to patterns, three page volumes: 1767, I, II); `tools/convert_kames_equity.py` writes `text.json`, the variants layer and the reuse tables.
- Variants (`tools/transcription/keq_variants.py`): Lobban's notes on the readings of 1760 and 1767 (82) and the 36 extracts of his appendix (1760: 28; 1767: 8). 90 items, 78 placed. A note is placed on the sentence it follows; a note on a heading shows under the first paragraph of the division (4). An extract is joined to the note that refers to it, or placed by Lobban's description or by shared wording (`PLACE` in the script). The extracts of 1767 link to their leaf of the 1767 film.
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

## Checklist

- [x] 0. Witness: base, Liberty Fund's copy text, the films of 1767 and 1778, the reprint of 1825
- [x] 1. Extraction from the XML; QC against two OCRs of the films, 1767 and 1825
- [x] 2. Units, ids, title pages; variants layer from Lobban's notes and appendix
- [x] 3. Sources
- [x] 4. Reuse passes
- [x] 5. Divergences (none: no screen needed)
- [x] 6. Slips reading and glosses
- [x] 7. Build, catalogue, checks, changelog
