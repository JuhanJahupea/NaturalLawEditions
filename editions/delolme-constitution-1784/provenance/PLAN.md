# Plan: De Lolme, *The Constitution of England* (4th ed., London 1784)

Rank 36 of `docs/NLEC_PLAN.md`, series no. 26. Liberty Fund prints: Jean Louis De Lolme, *The Constitution of England; Or, An Account of the English Government*, ed. David Lieberman (Indianapolis: Liberty Fund, 2007). Lieberman prints De Lolme's own English version in the text of the 1784 edition, with the 1784 pagination in angle brackets. One edition of the collection, `delolme-constitution-1784`:

| Siglum | Text | Witness | Copy for QC |
|---|---|---|---|
| DLC84 | *The Constitution of England, or an Account of the English Government*, the fourth edition, corrected and enlarged | London: G. Robinson and J. Murray, 1784 | archive.org `constitutioneng06lolmgoog` (New York Public Library, Google scan; page links), `constitutioneng05lolmgoog` (Bodleian, Google scan), `bim_eighteenth-century_the-constitution-of-engl_de-lolme-jean-louis_1784` (ECCO film); djvu OCR of all three |
| (not used) | *Constitution de l'Angleterre* | Amsterdam: E. van Harrevelt, 1771 | archive.org `constitutiondel02lolmgoog` (Bodleian, Google scan, OCR text only) |
| layer `changes-1775` | *The Constitution of England*, 1st English ed. | London: T. Spilsbury, 1775 | archive.org `constitutioneng07lolmgoog`; ECCO film `bim_eighteenth-century_constitution-de-langle_de-lolme-jean-louis_1775` (English despite its name) |
| dating of `changes-1775` | the same, "A new edition" | London: G. Kearsley, 1777 | ECCO film `bim_eighteenth-century_the-constitution-of-engl_de-lolme-jean-louis_1777`; archive.org `constitutionofe00lolmiala` |
| dating of `changes-1775` | the same, 3rd ed. | London 1781 | ECCO film `bim_eighteenth-century_the-constitution-of-engl_de-lolme-jean-louis_1781` |

No ECCO-TCP text of any edition is listed in `work/tcp/TCP.csv`.

## Step 0: the base (2026-12-22)

Editions, from Lieberman's introduction:

- French: Amsterdam 1771, 1774, 1778; London 1785; Geneva 1787–90; and later.
- English, De Lolme's own version: London 1775. He reorganized the chapters and added Book II, chapters XV–XVII.
- English 1777, 1781 and 1784, with Dublin reprints of 1776 and 1777. 1781 and 1784 added the dedication, the advertisement, Book I chapters X–XI, Book II chapters XIX–XX, and pp. 267–74 of Book II chapter XVII. Every later English edition follows the text of 1784.

Options:

1. Amsterdam 1771, the French original. The row of `docs/NLEC_PLAN.md` names it. Not chosen. Liberty Fund prints the English. De Lolme rewrote the work in English and enlarged it, so the French is a different and shorter book. It would need a transcription of about 330 page images from one Google scan, and an English layer would align badly with it.
2. London 1784, the fourth edition, in Lieberman's text. Chosen. It is Liberty Fund's copy text and De Lolme's last revision of the English. The XML carries every page break of 1784, and three scanned copies of 1784 give page links and a check.
3. London 1775, the first English edition. Not chosen. It lacks the chapters added in 1781 and 1784, and no keyed text of it exists.

The cost of the choice: the French original of 1771 stays outside the collection. A French edition would be a separate project.

## Witnesses

- Base: Lieberman's text in the Online Library of Liberty XML, title 2089 (`DeLolme_1449.xml`), from `oll-resources.s3.us-east-2.amazonaws.com/oll3/store/titles/2089/`, saved in `work/delolme/oll/` with the PDF and the table of contents. Lieberman's note on the text: he prints 1784, marks its page breaks, puts his additions to De Lolme's notes in double square brackets, and corrects obvious misprints silently.
- Check copies: the three copies of 1784 in the table, `work/delolme/ia/` (djvu XML and text). The page images come from `archive.org/download/<id>/page/n<leaf>_w1800.jpg` (`work/delolme/img/`).
- Left out: Lieberman's introduction, note on the text, acknowledgments, his numbered notes (191 in the text), his additions in double square brackets (218 in De Lolme's notes, one in the contents), the guide to further reading and the index. Catchwords, signatures and running heads.

## Units

- The title page (Tit), the dedication to the King (Ded), the contents (Cn), each one unit.
- The advertisement (Adv), its postscript (PS) and the introduction (Int), by paragraph.
- Book I, chapters I–XIV, and Book II, chapters I–XXI, by chapter and paragraph (B1.4.3, B2.17.43). The chapter title is the chapter's number and argument. The second part of Book II chapter XVII begins unit B2.17.43.
- A paragraph under 300 characters joins the next. 761 units: Tit, Ded, Cn 1 each; Adv 10, PS 5, Int 8, B1 270, B2 465. 263 notes of De Lolme, lettered as in the print, anew on each page.
- Pages: 556 numbered pages of 1784 (iv–xvi, 1–540; LF does not mark pp. i–iii) and the three unnumbered units; 422 page breaks inside units. Pages ii and iii are placed from the print. Each page is linked to its leaf of the New York copy, found by matching the words of the page against the OCR of each leaf.

## Step 1: extraction (2026-12-22)

- `tools/transcription/dlc_data.py` reads the XML. De Lolme's notes (lettered) are kept. Lieberman's numbered notes and his double square brackets are left out. Small capitals as capitals. Superscript o (Nº, 2º) as º. The verse line of Pope in a note and the coronation oath stay in their paragraph.
- A word divided at a page break is joined (89), unless the divided form occurs elsewhere and the joined form does not ("over-rate", kept).
- A page break at the end of a unit moves to the start of the next (133).
- One Greek character code (LF `udaivrgr`, upsilon with rough breathing and inverted breve) is read as ὖ: the word is εὖ, and the print (p. 293) shows a circumflex and no legible breathing.
- LF prints ae for the æ of 1784 (Prætor, Reipublicæ). Kept, as in the other English editions of the collection.

## Step 2: QC (2026-12-22)

- `tools/transcription/dlc_qc.py`: each unit's text and each note is found in the OCR of the three copies by 4-grams and aligned word by word (long s folded, line-end hyphens joined). Words of the text matched: New York 0.887, Bodleian 0.841, ECCO 0.855. 10 short notes (citations, Latin in italic) did not align; they were read on the page images.
- 184 places where two or three copies agree against the text. A filter drops the OCR confusions common to the copies (the ct ligature, a long s lost, the running head, æ). 131 remain. All were read, the doubtful ones on contact sheets of the page images (`tools/transcription/dlc_sheet.py`). They are OCR errors or notes run into the text, but for the slips below.
- 109 words in no copy and no English text of the collection were read: Latin and French in the notes, accented words the OCR splits, and period forms ("curfeu", "familiarised"). None is a slip.
- Slips of the XML corrected from the print (FIX in `dlc_data.py`, 9):
  - "Generalissmo" → "Generalissimo" (B1.5.6); "enemives" → "enemies" (B2.19.17).
  - "id modò cautum eft ne" → "est" (B2.15.4, note; Livy 2.1): the long s of the print read as f. Found while the gloss runs were read.
  - "the power of his Employers, was illegal" → "were illegal" (B1.11.11).
  - "expressly" → "expresly" in four places where 1784 prints "expresly" (B1.10.6, B2.8.4, B2.11.1, B2.20.9). The print has both forms, and LF keeps "expresly" in seven other places.
  - The contents: "the attempts that at particular times may be made" → "that may at particular times be made", as the print's contents read.
- Kept, Lieberman's silent corrections of misprints of 1784: "convinced, that an attempt" (print "no attempt", B1.3.19); "Statutes" (print "Statues", B1.8.5 note); "but if any partial unjust laws" (print "put", B2.19.12); "were Members of the Court Martial" (print "Member", B2.17.84 note); the heading of Book II chapter XIX (print "that may at particular times may be made").
- Kept, a misprint of 1784 that Lieberman keeps: "resolulution" (B2.1.33, divided "resolu-|lution" across pp. 211–12).
- Kept: "cruciatús carmina" (B2.16.6, note), as LF prints it; the accent of the print is not legible on the scan.
- Lieberman's double square brackets were cut with the space before them where a stop or a space follows (16 places such as "melius , shew").

## Step 3: build (2026-12-22)

- `tools/transcription/dlc_edition.py` writes `edition.json`: the divisions, the cite prefix "De Lolme, The Constitution of England (4th ed., London 1784), ed. Lieberman (Liberty Fund 2007)", ", p. {printed}" after it, the go-to patterns (I.4 ¶ 3, II.17, 2.17.43, adv 2, ps 3, int 1, tit, ded, cont), and the page links to the New York copy.
- `tools/convert_delolme.py` writes `text.json`, the reuse tables and the catalogue entry (menu "De Lolme, Constitution of England 1784").
- `node tools/check_edition.js delolme-constitution-1784 work/delolme/data.json`: OK. `node tools/check_links.js`: no problem in this edition (the problems it lists are in other editions). The viewer was looked at with Playwright (II.12 ¶ 3 with its note and the Greek, I.10 ¶ 15, II.17 ¶ 43); the go-to patterns resolve.

## Step 4: reuse (2026-12-22)

- `tools/transcription/dlc_reuse.py`: the screen of `km_reuse.py` (content-word 4-grams, runs of four words or more) against every edition of the collection, the Latin of Cicero and Seneca and the French corpora. 68 candidates, read by Claude Opus. Kept 10 rows, all Cicero, whom De Lolme names ("Tully", "Cic."): *Pro Rabirio perduellionis reo* 13, *Pro Murena* 35, *De domo sua* 71, *Pro Plancio* 8, *De inventione* 2.57, *De re publica* 2.41, *De officiis* 3.60, *De legibus* 2.31 (three runs).
- Dropped: 45 in Millar's *Historical View of the English Government* (1803), later than 1784: set phrases and quotations both make of a third text (Magna Charta, the Bill of Rights, the title of the *Wealth of Nations*). Pope's line "Still for the strong too weak, the weak too strong" and Cicero's fragment on the mixed republic, also quoted by Turnbull. Set phrases in Turnbull, Hutcheson, Millar's *Ranks* and Kames.
- The De legibus segments of The Latin Library carry a piece counter as their locus ("§ 65"); the rows give the section from the text (2.31).
- Montesquieu, Blackstone, Rousseau, Hume and Livy, whom De Lolme uses most, are not in the collection.

## Step 5: batches for the readers (2026-12-22)

- Slips: `tools/transcription/dlc_batches.py` writes 18 batches of about 40,000 characters (`work/delolme/slips/batch_01.json` to `batch_18.json`), notes appended as [n0], [n1]. Prompt: `tools/transcription/SLIPS_PROMPT_DLC.md`.
- Glosses: `sys_gloss.py batches work/delolme/gloss --ed delolme-constitution-1784` found 155 runs (154 Latin, 1 Greek). `tools/transcription/dlc_gloss.py` corrects them by hand: 38 dropped (English, names, titles of laws and books, repeats of "Magna Charta", "Habeas Corpus", "Aula Regis", "Actiones legis"), 33 widened to the whole quotation the finder cut (28 runs joined into them), 30 Latin passages added that the finder missed. 119 runs in 2 batches (`work/delolme/gloss/in/g000`, `g001`). Prompt: `tools/transcription/GLOSS_PROMPT_DLC.md`. The French (the Rolls of Parliament, Mezeray, Mme de Sévigné) is not glossed; De Lolme translates most of it.

## Step 6: slips readings (2026-12-22)

- Two readings of the whole text for slips of the XML, on the 18 batches of step 5 (`SLIPS_PROMPT_DLC.md`): Claude Sonnet, then Claude Opus, both on the same batches. The first proposed 24 corrections, the second 14, most of them words it thought missing and marked unsure. Each proposal was checked against the OCR of the three copies of 1784, and on the page images where the OCR is doubtful (`work/delolme/sheets/z1.png` to `z6.png`). A correction was made only where the print reads it.
- Corrected, 6 (FIX in `dlc_data.py`; 15 in all with step 2):
  - "by granting subsides" → "subsidies" (B1.6.4).
  - "per severance" → "perseverance" (B2.12.9): the print divides "per-|severance" at a line end. "as certained" → "ascertained" (B2.14.14).
  - "There are the limitations" → "These are" (B2.16.32).
  - "by slashes and shocks" → "flashes" (B2.17.65): the fl ligature of the print.
  - "the solemn Commission that failed for the purpose" → "sailed" (B2.20.19, note): a long s, shaped like those of "solicited" and "solemn" in the same lines. The f of "for" has a bar to the right; this letter has none.
- Kept, because the print reads so (19):
  - Misprints of 1784: "similiarity" (B1.12.20), "beomes" (B2.10.13), "exorbibitant" (B2.17.78), "Sucession" (B2.17.25, note), "a Gentlemen very learned" (B1.8.17, note), "by a act" (B1.8.3), "resolulution" (B2.1.33), "The principle articles" (B1.14.9), "takes places" (B2.3.10, note), "the means or turning" (B2.9.12), "together which the ceremony" (B2.13.2, note), "necessarily solemnly" (B2.16.18), "this even was one of the causes" (B2.16.53, note).
  - Spellings and divisions of the time: "transfering" (B2.10.3), "At sometimes" (B2.2.2, one word in the print), "On n’ oseroit" (B2.17.35, note), "un pays d’ Etats" (B2.20.11).
  - The double stops "contests..", "&c.." (Adv.10, B1.11.8; also B1.13.6 and B1.13.12): the print has a stop before De Lolme's note mark and one after it ("&c. (b)."). The edition drops the mark and keeps both stops. In Adv.10 "Nov. 1781." is the dateline and begins a new paragraph of the unit, so the proposed join is rejected.
- Rejected, 12 other proposals of the second reading: the three copies read as the text ("it gave much concern", "the Conquest has placed it", "even to rise", "the fortune of State", "have it their power", "the Senate and Consul", "it became to be publicly known", "as soon the constitutional parts", "which the wish is", "threw their arms", "had become to hold", the clause without "he" in B1.12.21).
- Kept, a silent correction of Lieberman: "the Plaintiffs" (print "Plantiffs", B1.10.15, note). The second reading proposed "Plaintiff"; the print has the plural.

## Step 7: glosses (2026-12-22)

- The 119 runs of step 5 were read in two batches (`work/delolme/gloss/out/g000.json`, 70; `g001.json`, 49). All 119 translated; none skipped. 118 Latin, 1 Greek (εὖ and τόπος, B2.12.3).
- The runs were checked against `text.json` after the corrections of step 6: all 119 match their place and context. No correction falls in a glossed passage with a change of length.
- One source removed by hand in `g001.json`: "imperium in imperio" (B2.15.12) was given as Livy's. The phrase is not Livy's. "As Livy expresses it" goes with "Acerrimum telum", the next run.
- `sys_gloss.py merge work/delolme/gloss 2026-12-22 --ed delolme-constitution-1784` writes `layers/glosses.json`: 119 items; 26 sources dropped by the merge because the author's name is not in the context (De Lolme cites "Tit. Liv.", "Cic."). `tools/convert_delolme.py` adds the layer "Translations" to `edition.json`, on by default.
- The French is not glossed.

## Step 8: checks (2026-12-22)

- `node tools/check_edition.js delolme-constitution-1784 work/delolme/data.json`: OK, 761 units, 10 reuse rows.
- `node tools/check_links.js`: no problem in this edition (one missing changelog in another edition).
- The viewer, with Playwright: II.16 ¶ 4 and I.10 ¶ 3 with their glosses (`work/delolme/shotg1.png`, `shotg2.png`). No console errors.

## Step 9: the 1775 edition (2026-12-30)

The variants layer "1775 edition" (`layers/changes-1775.json`), `tools/transcription/dlc_1775.py`. Downloads: the djvu OCR of the five prints of 1775, 1777 and 1781 in `work/delolme/ed/ia/`, page images in `work/delolme/ed/img/`.

- Collation (`dlc_1775.py stats`): each part (text, each note) aligned with the OCR of both copies of 1775 and of the prints of 1777 and 1781 (`mil_collate.align`). About 9,500 differences are OCR confusions by rule. 1,373 places where both OCRs of 1775 (or one of them and one of 1777) read the same words, other than this text's; 30 of them are long and go to the readers with the 186 places where the OCRs differ; 6 set aside because a copy of 1784 reads as 1775. 249 parts that neither OCR of 1775 has; 7 stretches of 1775 that no part takes (one a heading).
- Round 1 (`dlc_1775.py cands`; `work/open_problems/readers/dlc_1775_round1.json`, `dlc_1775_opus1.json`): Claude Sonnet read 216 places on crops of both copies, the stretches, 16 short notes on whole pages, and the front matter; it translated the French (`GLOSS_FR_PROMPT_DLC.md`). Claude Opus read a blind sample of 36 places the script confirms, and "sailed" in four copies (`SAILED_PROMPT_DLC.md`). Prompt: `tools/transcription/READ_1775_PROMPT_DLC.md`.
- Round 2 (`dlc_1775.py round2`; `dlc_1775_opus2.json`): Claude Opus read 73 items on crops and whole pages: 10 places the crops did not show, 11 Claude Sonnet readings no OCR supports, 6 of those that read as 1784, 14 places at a part's edge, 30 places where 1775 lacks only short words, the note of II.17 ¶ 46 and the 1775 note to I.3 ¶ 8.
- Write step (`dlc_1775.py write`): two places round 2 could not place (II.18 ¶ 6 and ¶ 22) read from the images of pp. 413–414 and 421–422 of the Google copy (`HAND` in the script). The readings by priority: the write step, Claude Opus (round 2, round 1), Claude Sonnet, the script. Each item dated by the OCR of 1777 (two copies) and 1781. Page numbers from the running heads of the film where they hold, else of the Google copy; links to the Google copy. 1,709 items (CHANGELOG 1.1).
- `dlc_1775.py write` writes the marks into `work/delolme/data.json` (`mil_collate.mark_data`) and flags the notes 1775 lacks entire as "added"; `tools/convert_delolme.py` reads both back and asserts they match the layer.
- Glosses: `tools/transcription/dlc_glossfix.py`, after the `sys_gloss.py` merge, restores the gloss sources the merge drops (checked against De Lolme's short citation forms) and adds the 5 French glosses.
- Checks: `node tools/check_edition.js delolme-constitution-1784 work/delolme/data.json http://localhost:8047/`: OK. `node tools/check_links.js`: no problem in this edition. The viewer with the layer on, II.18 ¶ 16–23 (`work/delolme/shot1775.png`): no console errors.

Build order:

1. `python3 -I tools/transcription/dlc_data.py work/delolme` (data.json without marks)
2. `python3 -I tools/transcription/dlc_1775.py write` (the layer and its marks in data.json; the readings in `work/delolme/ed/read/out/` and `read2/out/`)
3. `python3 -I tools/transcription/sys_gloss.py merge work/delolme/gloss 2026-12-22 --ed delolme-constitution-1784`
4. `python3 -I tools/transcription/dlc_glossfix.py`
5. `python3 -I tools/transcription/dlc_edition.py work/delolme/data.json` (version 1.1, 2026-12-30)
6. `cd tools && python3 convert_delolme.py ../work/delolme/data.json`

## Checklist

- [x] 0. Witness: base, Liberty Fund's copy text, three copies of 1784
- [x] 1. Extraction from the XML
- [x] 2. QC against the OCR of three copies; 9 slips corrected
- [x] 3. Build, checks, screenshot
- [x] 4. Reuse passes
- [x] 5. Batches for the slips readings and the glosses
- [x] 6. Two readings for slips; 6 more corrected
- [x] 7. Glosses
- [x] 8. Changelog, catalogue, checks
- [x] 9. The 1775 edition: variants layer, French glosses, gloss sources (version 1.1)
- [ ] 10. PR (the main session)
