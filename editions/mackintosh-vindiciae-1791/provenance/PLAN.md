# Plan: Mackintosh, *Vindiciae Gallicae* (3rd ed., London 1791)

Rank 39 of `docs/NLEC_PLAN.md`, series no. 19. Liberty Fund prints: James Mackintosh, *Vindiciae Gallicae and Other Writings on the French Revolution*, ed. Donald Winch (Indianapolis: Liberty Fund, 2006). The volume holds four writings: *Vindiciae Gallicae* (copy text the third edition, August 1791); *A Letter to the Right Honourable William Pitt* (1792); *A Discourse on the Study of the Law of Nature and Nations* (from the *Miscellaneous Works*, 1846, with notes from the third edition of 1800); *On the State of France in 1815* (from the *Works*, with the end of the article from the *Edinburgh Review*).

## One edition or four (2026-12-22)

Four editions of the collection, one for each writing:

| Edition | Writing | Base |
|---|---|---|
| `mackintosh-vindiciae-1791` | *Vindiciae Gallicae* | 3rd ed., London: Robinsons, 1791 |
| `mackintosh-letter-pitt-1792` | *A Letter to the Right Honourable William Pitt* | London: Gillet for Symonds, 1792 |
| `mackintosh-discourse-1799` | *A Discourse on the Study of the Law of Nature and Nations* | 2nd ed., London: Cadell and Davies, 1799 |
| `mackintosh-state-of-france-1815` | *On the State of France in 1815* | *Edinburgh Review* 24, no. 48 (February 1815) |

Reasons:

- Each writing was published alone, in a different year, with its own title page and pagination. Mackintosh never printed them together. The volume is Winch's selection.
- Each has its own base and its own witnesses. The page links of an edition go to one scanned copy; four copies are four volumes of page links.
- The Discourse has its own history of editions (1799, 1800, 1828, 1846). Its base debate does not touch the other three.
- Rank 21 (the Thomasius essays) made one edition for each work. The same rule here.
- A citation names the work: "Vindiciae Gallicae, S4.31", "Discourse, D.4".

Cost: four catalogue entries and four sets of files for one Liberty Fund volume. Winch's introduction and chronologies, which tie the four together, are not in the collection.

## Step 0: the base (2026-12-22)

Editions: the first (London, April 1791), the second, corrected (July 1791), the third, "with additions" (August 1791), the fourth, "with additions" (1792), and a Dublin edition (Corbet, 1791). Winch: the third edition adds Section VI; the fourth differs from the third only in its pagination. The third inserts pp. \*203 to \*205 after p. 202.

Options:

1. The first edition (April 1791). The row of `docs/NLEC_PLAN.md` names London 1791. Not chosen: it lacks Section VI and the other additions of the third, and Liberty Fund prints the third.
2. The third edition in Winch's text, checked against two scanned copies of the third. Chosen. It is Liberty Fund's copy text and Mackintosh's last revision of 1791. Winch's XML has the page breaks of the third edition.
3. The fourth edition (1792). Not chosen: Winch says it repeats the third; its pages differ, and Liberty Fund cites the third.

The cost of the choice: the text is Winch's keying. Where he departs from the print and the two copies agree, the print is restored. His regular spelling of a name is undone (Necker to Neckar, 10 places). His accents in the French quotations were read against the images of both copies in step 7.

## Witnesses

- Base: Winch's text in the Online Library of Liberty XML, title 1665 (`Mackintosh_1301.xml`), from `oll-resources.s3.us-east-2.amazonaws.com/oll3/store/titles/1665/`, saved in `work/mackintosh/oll/` with the PDF.
- The third edition, two copies: the Eighteenth Century Collections Online film on archive.org, `bim_eighteenth-century_vindici-gallic-defenc_mackintosh-james-sir_1791_0` (page links); the Osmania University copy, Digital Library of India, `in.ernet.dli.2015.81047`. Both have djvu OCR, saved in `work/mackintosh/ia/`.
- Other copies seen and not used: the first edition (`bim_eighteenth-century_vindici-gallic-defenc_mackintosh-james-sir_1791`), the second edition, corrected (`bim_eighteenth-century_vindiciae-gallicae-defe_mackintosh-james-sir_1791`), the Dublin edition (`bim_eighteenth-century_vindiciae-gallicae-defe_mackintosh-right-hon-s_1791`), the fourth edition, 1792 (`vindiciaegallica00mackiala`, `vindiciaegallic00unkngoog`), and the Royal Asiatic Society (Bombay) copy (`india.history.resource.72238`).
- ECCO-TCP: no keyed text of Mackintosh in `work/tcp/TCP.csv`.
- Left out: Winch's introduction, note on the texts, acknowledgments, chronologies, notes (108, arabic numbers), his additions in square brackets (71 cut from Mackintosh's notes) and the index.

## Units

- The title page (Tit), the advertisement (Adv), the advertisement to the third edition (Adv3), the introduction (Intr), Sections I to VI (S1 to S6), by paragraph. A paragraph under 300 characters joins the next.
- 218 units: Tit 1, Adv 2, Adv3 2, Intr 14, S1 63, S2 20, S3 28, S4 48, S5 29, S6 11. 117 notes of Mackintosh.

## Step 1: extraction and QC (2026-12-22)

- `tools/transcription/mvg_data.py vg` reads the XML: Mackintosh's notes (\*, †, ‡); small capitals as capitals; Winch's page breaks of the third edition, each placed on its leaf of the film by the OCR (380 pages placed, none weak).
- Pages: Winch numbers the pages straight on. The print has \*203 to \*205 after p. 202 and then goes on from 203. From his 206, Winch's numbers are three above the print's. The edition gives the print's numbers.
- A word the print divides at the end of a page is joined, with the page break inside it (75 words). "short-lived" keeps its hyphen.
- QC (`tools/transcription/mvg_qc.py vg`): each unit and note is aligned word by word with the OCR of both copies. Lists: 3 places where both copies agree against the text, 2 where one copy differs and its reading is a word, 25 stretches of the text not found in a copy, 1 part not aligned, 51 figures that differ, 21 spellings. All were read; most are OCR noise, the starred pages and the leaves out of order in the film.
- Kept: the readings of the text where the print has a misprint that Winch corrected ("than", S2.18; "or", S4.43 note), and the print's own misprints of figures (the print cites Burke "Id. p. 295" for p. 195, S4.31 note).
- Corrections (FIX in `mvg_data.py`): 41 (and 3 from the slips reading, step 4). Winch gives Mackintosh's references to Burke's *Reflections* by the pages of his own Liberty Fund Burke. The print's pages are restored: 30 references. 11 slips of the XML: "constuction", "native Provence" (print: "Province"), "conduct of their Representatives" (print: "the"), a stray "Go;n-" before a page break, and 7 hyphens of Winch's line ends left inside words ("legis-lation", "compla-cence", "there-fore", "sub-ordinate", "circum-stances", "obser-vations", "adhe-roient").
- One note of the print that the XML lacks is added (S5.3, †, "P. 19.").

## Step 2: build (2026-12-22)

- `tools/transcription/mvg_edition.py vg` writes `edition.json`; `tools/convert_mackintosh.py vg` writes `text.json`, the reuse tables and the catalogue entry.
- `node tools/check_edition.js mackintosh-vindiciae-1791 work/mackintosh/vg/data.json`: OK. Screenshot of S1.5 with its notes: page break inside a divided word, notes in place.

## Step 3: reuse (2026-12-23)

- `tools/transcription/mvg_reuse.py vg`: content-word 4-grams, one shared 4-gram makes a candidate, runs of four words or more; against every edition of the collection, the Latin of Cicero and Seneca, Justinian, the French corpora, Montesquieu's *De l'esprit des loix* (archive.org OCR), and five keyed texts of ECCO-TCP and EEBO-TCP saved in `work/mackintosh/tcp/`: Burke, *Reflections on the Revolution in France* (1790, K043880.000) and *A Letter to a Member of the National Assembly* (1791, K038710.000); Price, *A Discourse on the Love of our Country* (1789, Boston reprint 1790, N17608); Paine, *Rights of Man* (2nd ed. 1791, K023278.000); Locke, *Two Treatises of Government* (1690, A48901).
- 78 candidates, every one read by Claude Opus. Kept 37:
  - Burke's *Reflections*, 34 rows. Mackintosh cites the pages of the first edition of 1790, which the TCP text has ("Burke, p. 50", "Id. p. 53").
  - Price's *Discourse*, 2 rows (S5.3, S5.16): "to chuse our own Governors, to cashier them for misconduct, and to frame a Government for ourselves", given as Price's.
  - The Letter to Pitt, 1 row (S5.21): "chamber for registering Ministerial edicts", a phrase Mackintosh uses again in 1792.
- Dropped: the statute of 1 W. & M. and the Act of Settlement, which Burke and Paine also quote; Price's words as Burke and Paine repeat them; Paine's quotations of Burke; Horace's "utilitas justi prope mater" (also in Grotius, Heineccius, Thomasius, Vattel); the Declaration of Arbroath in the note to S6.1 (also in Vattel); Warburton's title "alliance between Church and State"; set phrases.

## Step 4: slips reading (2026-12-23)

- `tools/transcription/mvg_slips.py vg` writes 10 batches, `work/mackintosh/vg/slips/batch_01.json` to `batch_10.json`, about 40,000 characters each, notes appended. Prompt: `tools/transcription/SLIPS_PROMPT_MVG.md`.
- Two readings of the whole text: Claude Sonnet (33 proposals, `out_NN.json`), then Claude Opus (13, most of them unsure, `out2_NN.json`). Each proposal was checked against the OCR of both copies, and on the page images where the OCR is unclear.
- Accepted 3: "manly port" (S1.5; the XML has "part"); "reglement" (S1.20 note; the XML has "regement"); "Tune genus humanum" (S4.48; the XML has "Tume"). The reader proposed "Tum". Both copies print "Tune", a misprint for "Tunc", and the text keeps the print.
- Rejected 43: the print reads as the text. Among them are the print's own misprints and spellings ("opprobium", "ignominous", "loftly", "specula-lation", "unparalelled", "vigilent", "Phenecian", "Paramond", "monastry"), its Latin and French as printed ("barbæriem", "suppe ditaret", "nobis cum", "adiisque", "accibior", "tuisvellent", "Sulla Mario que", "quo utimur", "reversant", "pours", "parles", "de tous le sentiments"), and Burke as Mackintosh quotes or reports him (S4.31 note, S5.5, S5.7). Words that the grammar asks for and the print lacks are not supplied ("of which he is member", "it may urged", "with idea of election").
- Corrections now 44 (FIX in `mvg_data.py`): 30 page references and 14 slips.

## Step 5: glosses (2026-12-23)

- `sys_gloss.py batches work/mackintosh/vg/gloss --ed mackintosh-vindiciae-1791`, then `tools/transcription/mvg_gloss_prep.py vg`: cut runs joined, runs carried to their quotation marks, French runs added (Calonne, Lally Tolendahl, Mounier, Mirabeau, the Bishop of Autun, the Abbé Maury, Rousseau, Helvétius), titles and names dropped, quotations the script cut set by hand. 52 runs (27 Latin, 25 French), one batch. Prompt: `tools/transcription/GLOSS_PROMPT_MVG.md`.
- Translated by Claude Sonnet, 52 of 52. `sys_gloss.py merge work/mackintosh/vg/gloss 2026-12-23 --ed mackintosh-vindiciae-1791` writes `layers/glosses.json`: 52 glosses, 22 with a source that the context names; 4 sources dropped because the context does not name them.
- `tools/transcription/mvg_gloss_check.py vg`: every gloss and every reuse row stands on its words after the slips corrections. One gloss (S4.48) takes the corrected "Tune"; its note was rewritten to match. The layer description names `mvg_gloss_prep.py`. Run the check again after any new merge.
- The translator's notes name the print's Latin and French misprints ("adiisque" for "odiisque", "accibior", "barbaeriem", "quo utimur", "suppe ditaret", "reversant"). The text keeps the print.

## Step 6: checks (2026-12-23)

- `node tools/check_edition.js mackintosh-vindiciae-1791 work/mackintosh/vg/data.json`: OK. `node tools/check_links.js`: OK. Screenshots of S4.2 (two Burke rows) and S4.48 (the Lucan gloss), no page errors.

## Step 7: the French, and Price on the first edition (2026-12-24)

- `tools/transcription/mvg_fr_crops.py` (the triage job J09 of `work/open_problems/TRIAGE.md`): 41 places of French (the French runs of the gloss layer, and the French titles, references and words of the text and the notes; runs less than a line apart are one place). Each is found in the djvu OCR of both copies, and the lines that hold it are cut from the page images (`work/mackintosh/vgfr/crops/`). Prompts: `tools/transcription/FRENCH_READ_PROMPT_MVG.md`, `FRENCH_CHECK_PROMPT_MVG.md`.
- The `<LINE>` pattern of the djvu reading missed the notes, which the OCR marks `<LINE x-struct="caption">`; `mvg_align.py`, `mvg_fr_crops.py` and `mvg_collate.py` now read every line.
- First reading, letter by letter, by Claude Sonnet (2 agents, `out_01.json`, `out_02.json`). Check by Claude Opus (`out2_01.json`) of 11 places: where the first reading differs from the text, and four where it read one copy only (F12, F18, F22, F25). The four read as the text on both copies.
- 6 corrections (FIX in `mvg_data.py`): "cœurs" and "Assemblée Nationale, 31 Aout" (S1.22 note), "salaries" without an accent (S1.45 note), no closing quotation mark after "ERREURS!" (S3.4 note; the print opens the quotation and does not close it), "M. M. d’Orleans" (S3.16), "ex parte, See" (S3.17). Corrections now 50.
- Kept as printed: "tous le sentiments", "Pieces Justificatifs", "pours", "elévées", "a craindre". Not shown: the note call after "Mirabeau" (S3.20), since the edition does not mark note calls in the text; the new paragraph at "Il en est d’autres" in the third note to S6.8, since a note is one paragraph in the format (`docs/FORMAT.md`). Not read: "M.M. d’Epresmenil" (S1.14), English.
- Price: the two rows of the *Discourse on the Love of our Country* are set on the first edition (London: George Stafford for T. Cadell, 1789), the ECCO film `bim_eighteenth-century_a-discourse-on-the-love-_price-richard-dd_1789`, p. 34 (leaf 35). The words read on the page image by Claude Opus (`work/mackintosh/sfread/out.json`, part B): "The right to chuse our own governors; to cashier them for misconduct; and to frame a government for ourselves" (`READ_PRICE89` in `mvg_reuse.py`). The screen still runs on the Boston reprint; the table id is `price-love-of-country-1789`.
- `tools/transcription/mvg_gloss_check.py vg`: two glosses (S1.22, S1.45) moved to the corrected words; the check now follows a correction whose string runs past the gloss. All 37 rows stand on their words.
- `node tools/check_edition.js mackintosh-vindiciae-1791 work/mackintosh/vg/data.json`: OK.

## Step 8: the changes of the 1st and 2nd editions (2026-12-29)

The job of `docs/handoff-open-problems/CHANGES_LAYERS.md` (job 4): one variants layer, `changes-1791-1st-2nd`, for both earlier prints, in the card format of Millar's `changes-1787-1790`. Script: `tools/transcription/mvg_vg12.py` (it imports `mil_collate.py` unchanged).

- Witnesses (archive.org, `work/mackintosh/vg12_ia/`): the 1st, `bim_eighteenth-century_vindici-gallic-defenc_mackintosh-james-sir_1791` (title page "By JAMES MACKINTOSH.", no edition statement; an errata page after the advertisement); the 2nd, `bim_eighteenth-century_vindiciae-gallicae-defe_mackintosh-james-sir_1791` (title page "THE SECOND EDITION, CORRECTED."). Both go page for page with the third to the end of Section V (leaf = page + 3); the third inserts pp. \*203 to \*205, and the notes the 2nd adds push a few pages on by one. Two OCRs of each: archive.org's djvu and Tesseract (`mvg_tess.py`).
- `mvg_vg12.py cands`: each part of a unit aligned word by word with the four OCRs; 2028 places where an OCR differs. Round 1 (Claude Sonnet, 21 agents, jobs `work/open_problems/readers/vg12_round1.json`): 448 places read on crops of the lines of both prints (`READ_PROMPT_VG12.md`), with a sample of 60 places the script would leave unread; the notes and paragraphs an OCR does not find, the title pages, the advertisements and the last pages read on whole pages (`PASSAGE_PROMPT_VG12.md`).
- `mvg_vg12.py check`: round 2 (Claude Opus, 15 agents, `vg12_round2.json`): 93 readings and two whole-page copies checked (`CHECK_PROMPT_VG12.md`); 222 places the script had set aside, where an OCR reads other words, read in full (the round-1 sample showed that such places can hold changes).
- `mvg_vg12.py write`: the reading of each print at each place by rank (checked by Claude Opus, read by Claude Opus, read by Claude Sonnet, both OCRs of the print); `OVERRIDE` holds the coordinator's word on broken type and blots, and places read on the page images (two lines both OCRs lost, a signature, a word in the gutter, a reader's copy of the wrong line). Differences word by word, capitals, accents, punctuation and word division aside; a reader's copy that runs past the place or stops short is cut back. The passages a print lacks, from the passage readings (`ABSENT_TAIL` for the end of Section IV and the end of the note to S2.12). Items: the differences of both prints that meet, and those of one print no more than two words apart, are one item; the type dates each by the 2nd edition. Hand items: the title pages, the errata of the 1st (not applied), the advertisement to the third edition, Section VI, the 1st's "M. Calonne" (S4.30 note). The marks go into `work/mackintosh/vg/data.json` (`mil_collate.mark_data`); `tools/convert_mackintosh.py vg` reads them back and asserts they match the layer. The version step (1.2, 2026-12-29) is in `mvg_vg12.py write`.
- Fixed inputs: the vocabularies leave out the editions added after the collation (`VA_SKIP`, `VE_EDITIONS`), so that the OCR tokens and the word indices of `work/mackintosh/vg12/cands.json` come out as they did.
- Build order: `python3 -I tools/transcription/mvg_data.py vg work/mackintosh/vg`; `python3 -I tools/transcription/mvg_vg12.py write`; `python3 tools/convert_mackintosh.py vg work/mackintosh/vg/data.json`. The layer does not change `text.json`.
- Result: 331 items (CHANGELOG 1.2). Not read: 6 readings the readers could not settle; 1284 places the script set aside as OCR noise.
- Checks: `node tools/check_edition.js mackintosh-vindiciae-1791 work/mackintosh/vg/data.json http://localhost:8023/`: OK. `node tools/check_links.js`: no failure for this edition. Screenshot of S1.5 with the layer on.

## Checklist

- [x] 0. Witness: base, Liberty Fund's copy text, two copies of the third edition
- [x] 1. Extraction from the XML; QC against two copies; corrections
- [x] 2. Units, ids, title page, page breaks on the film
- [x] 3. Sources
- [x] 4. Reuse passes
- [x] 5. Slips reading
- [x] 6. Glosses
- [x] 7. Changelog, catalogue, checks
- [x] 8. The French read on both copies; Price on the first edition (version 1.1)
- [x] 9. The changes of the 1st and 2nd editions (version 1.2)
