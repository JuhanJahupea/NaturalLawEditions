# Plan: Mackintosh, *A Letter to the Right Honourable William Pitt* (London 1792)

Rank 39 of `docs/NLEC_PLAN.md`, series no. 19. Liberty Fund prints the Letter in James Mackintosh, *Vindiciae Gallicae and Other Writings on the French Revolution*, ed. Donald Winch (Indianapolis: Liberty Fund, 2006), from the pamphlet of 1792. The reasons for one edition for each of the four writings of the volume are in `editions/mackintosh-vindiciae-1791/provenance/PLAN.md`.

## Step 0: the base (2026-12-22)

Editions: the pamphlet, London: printed by T. Gillet, sold by H. D. Symonds, 1792. No later edition in Mackintosh's lifetime was found. The OCR of the *Miscellaneous Works* (1846, three volumes) does not have it.

Options:

1. The pamphlet of 1792 in Winch's text, checked against the scanned copy. Chosen. It is Liberty Fund's copy text, and Winch's XML has its page breaks.
2. The pamphlet transcribed from the scan. Not chosen: the one scan is an ECCO film whose OCR is poor in places; Winch's text read against it gives a better text.

The cost of the choice: one copy only. Where archive.org's OCR fails, a second OCR of the same film and the page images were read (step 7).

## Witnesses

- Base: Winch's text in the Online Library of Liberty XML, title 1665 (`Mackintosh_1301.xml`), saved in `work/mackintosh/oll/`.
- The pamphlet: the Eighteenth Century Collections Online film on archive.org, `bim_eighteenth-century_a-letter-to-the-right-ho_mackintosh-james-sir_1792` (page links), with djvu OCR, saved in `work/mackintosh/ia/`. No other copy was found on archive.org. ECCO-TCP has no keyed text of Mackintosh.
- Left out: Winch's introduction, notes (20, arabic numbers), his additions in square brackets (2 in Mackintosh's notes) and the index. Winch's metadata of the addressee, which the XML holds before the letter, is not text and is left out.

## Units

- The title page (Tit), the advertisement (Adv), the letter (L), the appendix (App), Nos. I to IX and the extracts from Pitt's speech of 30 April 1792 (App.1 to App.10). By paragraph; a paragraph under 300 characters joins the next.
- 69 units: Tit 1, Adv 2, L 44, App 22. 5 notes of Mackintosh.

## Step 1: extraction and QC (2026-12-22)

- `tools/transcription/mvg_data.py lp` reads the XML; Winch's page breaks of 1792 are placed on the leaves of the film by the OCR (70 pages placed).
- Winch writes "[…]" at seven places of the appendix: six at the breaks between the extracts of Pitt's speeches (App.8, App.9), where the print sets a space or a rule, and one inside the Duke of Richmond's letter (App.3.1), where the print runs on. Read on the page images: nothing of the print is missing. The marks are left out; the breaks are new paragraphs.
- Appendix No. IX and the extracts of Pitt's speech of 1792 stand in two columns on pp. 13 to 17; the text gives the first column, then the second. The page breaks of the second column were added in step 7.
- A word the print divides at the end of a page is joined, with the page break inside it (6 words).
- QC (`tools/transcription/mvg_qc.py lp`): each unit and note aligned word by word with the OCR. Lists: 24 places where the film's OCR differs from the text and reads a word, 5 stretches not found, 1 part not aligned (the table of App.7), 2 figures. All were read. They are OCR noise but for the slips below.
- Corrections (FIX in `mvg_data.py`): 6 (and 2 from the slips reading, step 4). "mediated Reforms" (print: "meditated"), "suspense" (print: "suspence"), "more effectual one" (print: "more equal one"), "decency and confidency" (print: "consistency"), a figure of the table of App.7, and Winch's reference under the motto of the title page ("Lucan Pharsalia, Lib. i. l. 269–71"): the title page prints the three lines of Lucan alone.

## Step 2: build (2026-12-22)

- `tools/transcription/mvg_edition.py lp` writes `edition.json`; `tools/convert_mackintosh.py lp` writes `text.json`, the reuse tables and the catalogue entry.
- `node tools/check_edition.js mackintosh-letter-pitt-1792 work/mackintosh/lp/data.json`: OK. Screenshot of App.7.2 (the table).

## Step 3: reuse (2026-12-23)

- `tools/transcription/mvg_reuse.py lp` (the screen of `editions/mackintosh-vindiciae-1791/provenance/PLAN.md`, step 3). 10 candidates, every one read by Claude Opus. Kept 6:
  - Locke, *Two Treatises of Government* (London 1690, EEBO-TCP A48901), Second Treatise sections 157 and 158, which appendix No. I prints as "Opinion of Mr. Locke on Representation": 5 rows on pp. 378 to 381 of 1690.
  - The Vindiciae Gallicae, 1 row (L.25): "chamber for registering ministerial edicts", Mackintosh's own phrase of 1791.
- Dropped: Tacitus, *Annals* 6.8 ("Tibi summum rerum judicium dii dedere", L.24), which Grotius also quotes; the collection's Tacitus holds the Germania and Annals I only. "the House of Commons".

## Step 4: slips reading (2026-12-23)

- 2 batches, `work/mackintosh/lp/slips/batch_01.json` and `batch_02.json` (`tools/transcription/mvg_slips.py`). Prompt: `tools/transcription/SLIPS_PROMPT_MVG.md`.
- Two readings: Claude Sonnet (3 proposals), then Claude Opus (2). Each checked on the page images of the film.
- Accepted 2: "religious persecution" (L.39; the XML has "perfection"); "*no-meaning*" (L.42; the XML has "nomeaning"). The print divides the word at the end of a line, "no-" and "meaning", in italics; the hyphen is kept.
- Rejected 3: the print reads as the text ("a Counsel of Despots", L.30; "far less would be hindered", L.41; "The temptation were too great", App.8.4, in Pitt's speech as the pamphlet prints it).
- Corrections now 8 (FIX in `mvg_data.py`).

## Step 5: glosses (2026-12-23)

- `sys_gloss.py batches work/mackintosh/lp/gloss --ed mackintosh-letter-pitt-1792`, then `tools/transcription/mvg_gloss_prep.py lp`. 3 Latin runs (Virgil, the dying prayer of a great man, Tacitus), one batch. Prompt: `tools/transcription/GLOSS_PROMPT_MVG.md`.
- Translated by Claude Sonnet, 3 of 3. `sys_gloss.py merge work/mackintosh/lp/gloss 2026-12-23 --ed mackintosh-letter-pitt-1792` writes `layers/glosses.json`. No source: the context names none.
- `tools/transcription/mvg_gloss_check.py lp`: every gloss and reuse row stands on its words.

## Step 6: checks (2026-12-23)

- `node tools/check_edition.js mackintosh-letter-pitt-1792 work/mackintosh/lp/data.json`: OK. `node tools/check_links.js`: OK. Screenshot of L.42, no page errors.

## Step 7: where the OCR fails (2026-12-24)

- `tools/transcription/mvg_lp_check.py` (the triage job J09 of `work/open_problems/TRIAGE.md`): a second OCR of the film, Tesseract on the page images (`work/mackintosh/dl_lp92/`, `tools/transcription/mvg_tess.py`), aligned with the text beside archive.org's (`mvg_align.py`). Of 12,086 words, 11,382 are read by both OCRs, 593 by one, 111 by neither. The words read by neither, and the words both read where the text has none, make 75 places (less than three words apart is one place), each cut from the page image; 4 more places are the page ends of the second column of No. IX (K1 to K4). Prompts: `tools/transcription/LP_READ_PROMPT_MVG.md`, `LP_CHECK_PROMPT_MVG.md`.
- First reading by Claude Sonnet (3 agents, `work/mackintosh/lpcheck/out_01.json` to `out_03.json`). Check by Claude Opus (`out2_01.json`) of 9 places: where the first reading differs from the text or its crop showed no print (7, two of them recropped), the Latin of the L.1 note, and K1. Not checked: four remarks of the first reader that raise no doubt (a drop capital, a faint letter). 69 places read as the text.
- 4 corrections (FIX in `mvg_data.py`): "withold" (Adv.1); "hæc" and "Pelidæ" (L.1 note); "considederation" (App.3.1: "conside-" ends a line and "deration" opens the next, as the Vindiciae's "specula-lation"); no dash after "Newport, Wight" in the table of App.7.2 (the long name fills the cell). Corrections now 12.
- Kept: "impartial" (L.35) and "ambition" (L.42). The film shows "mpartial" and "mbition": the first letter is lost in a flaw of the copy, not missing in the setting. The date "1792." of the title page and "FINIS." after the appendix are in the print; the first crops cut them off.
- The table rows of App.7.2 have running quotation marks in the print; the text leaves them out, as elsewhere.
- Pages: the second column of No. IX (App.10) had page breaks only at pp. 18 and 19. Its breaks at pp. 14 to 17 are placed now (COLUMN_LP in `mvg_data.py`), each at the last words and catchword of its page in the second column, read on the images (K1 to K4).
- `tools/transcription/mvg_gloss_check.py lp`: the Virgil gloss (L.1 note) moved to "hæc", "Pelidæ"; 6 rows stand on their words.
- `node tools/check_edition.js mackintosh-letter-pitt-1792 work/mackintosh/lp/data.json`: OK.

## Checklist

- [x] 0. Witness: base, Liberty Fund's copy text, the one copy found
- [x] 1. Extraction from the XML; QC against the film; corrections
- [x] 2. Units, ids, title page, page breaks on the film
- [x] 3. Sources
- [x] 4. Reuse passes
- [x] 5. Slips reading
- [x] 6. Glosses
- [x] 7. Changelog, catalogue, checks
- [x] 8. Second OCR and page images where the OCR fails; page breaks of the second column (version 1.1)
