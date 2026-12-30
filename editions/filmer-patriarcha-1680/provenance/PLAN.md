# Plan: Filmer, *Patriarcha* (London 1680)

`docs/OLL_PLAN.md`, wave 1: Online Library of Liberty title 221, Sir Robert Filmer, *Patriarcha, or the Natural Power of Kings* (`Filmer_0140.xml`). Locke (*Two Treatises*), Sidney (*Discourses*) and Tyrrell (*Patriarcha non monarcha*) answer it passage by passage, and their builders compare their texts with this one. Script prefix `fil`.

## Step 0: the base (2026-12-29)

Editions: two settings dated 1680, page for page: one sold by Walter Davis (Wing F922), with an erratum leaf and a frontispiece of Charles II; one printed for Richard Chiswell, Matthew Gillyflower and William Henchman (in the volume *Political Discourses* and alone), which corrects Davis's erratum and most of his misprints and adds misprints of its own. The second edition, London 1685, for Chiswell, edited by Edmund Bohun "according to the Original Manuscript", with his preface and conclusion. The *Political Discourses* of 1680 (Wing F923, F925) bind the Davis sheets of Patriarcha with other tracts.

Options:

1. The OLL text. It gives the Chiswell setting, modernized: spelling, capitals, italics and punctuation changed. Not chosen: the coordinator's rule (2026-12-29) takes the keyed EEBO-TCP text where the OLL text is modernized and a complete keyed text of the base is open.
2. EEBO-TCP A41308, the Davis setting, Bodleian copy (Wing F922, ESTC R29832), keyed in full (CC0). Chosen. It is the first edition. Locke and Tyrrell quote its readings ("Sir John Heyward", "Abram commanded"), not the Chiswell ones.
3. The Chiswell setting. No complete keyed text of it alone; its readings are kept as a check witness.

The OLL text and the OCR of the base film are check witnesses. The edition of 1685 is a layer where it changes the wording (decision 7, below).

## Witnesses

- Base: EEBO-TCP A41308, from raw.githubusercontent.com/textcreationpartnership/A41308, saved in `work/filmer/tcp/A41308/`. Page images: the EEBO film of the same copy, archive.org `bim_early-english-books-1641-1700_patriarcha-or-the-natu_filmer-sir-robert_1680` (page links; djvu OCR in `work/filmer/ia/`).
- Check witnesses: EEBO-TCP A41310, *Political Discourses* (1680), the same Davis sheets of Patriarcha keyed independently from another copy (Wing F923, ESTC R215623), with its film `bim_early-english-books-1641-1700_political-discourses-of-_filmer-sir-robert_1680` (OCR); the OLL text (`work/filmer/oll/Filmer_0140.xml`); the OCR of the Chiswell setting, `bim_early-english-books-1641-1700_patriarcha-_filmer-sir-robert_1680`.
- The edition of 1685: the EEBO film `bim_early-english-books-1641-1700_patriarcha-or-the-natu_filmer-sir-robert_1685` (303 leaves; no keyed text). Bohun's dedication and preface (leaves 4 to 111), the contents, the text (120 to 254 and 280 to 295; the film puts chapter III, sections 13 to 17, after the Conclusion), his Conclusion (256 to 279, 296, 297), and Heylyn's letter (298 to 302).
- Left out: the OLL's editorial matter. The Chiswell setting's readings are not a layer: page for page the same text, with the Davis erratum corrected and other misprints changed. It is not the text the answerers quote.

## Units

- Tit (the caption of the frontispiece and the title page), Let (Heylyn's letter to Sir Edward Filmer), Cn (the contents), Err (the errata), then chapters I to III. Each chapter opens with the list of its numbered sections (I.0, II.0, III.0; shown as "list of sections"). The sections follow by the print's numbers in parentheses: I.1 to I.10, II.1 to II.18, III.1 to III.18.
- 53 units: Tit 1, Let 1, Cn 1, Err 1, I 11, II 19, III 19. Three marginal notes of the print (I.7, I.8, II.3).
- The print numbers sections 11 and 14 of chapter III "(12.)" and "(15.)", and p. 110 "101". The units and pages follow the true sequence (report in `work/filmer/report.json`).
- Ids are stable from the first build (2026-12-29). The other builders cite them.

## Step 1: extraction (2026-12-29)

- `tools/transcription/fil_data.py` reads the TCP XML: italics as keyed; long s as s; line-end hyphens joined (935, none kept); the abbreviation "q;" expanded as "que", as the TCP does (2); æ as the keyers give it ("ae"). Page breaks: 15 leaves of front matter and pp. 1 to 141, each placed on its leaf of the film (leaf = page + 15); 143 page breaks in the text.
- The Greek, which the keyers left out (7 places: II.1 twice, II.3, II.17, III.3 three times), read on the page images by Claude Opus. Each is a correction item (G1 to G7). The readers of step 2 read it again.
- The erratum leaf ("Page 4. line 3. for Calume read Calvin.") is applied: the text reads "Calvin" (I.1); the item E1 of the layer Corrections shows "Calume".
- `tools/transcription/fil_edition.py` writes `edition.json`; `tools/convert_filmer.py` writes `text.json`, the layers and the catalogue entry. `node tools/check_edition.js filmer-patriarcha-1680 work/filmer/data.json`: OK.

## Step 2: QC (2026-12-30)

- `tools/transcription/fil_qc.py prep`: the text, word by word, against A41310 (the same sheets keyed again), the OCR of both films and the OLL text. A word goes to the readers where A41308 and A41310 differ in letters and the OCR does not side with A41308; where A41310 and the OCR agree on a stop that A41308 lacks or changes; or where A41310 has a gap and both OCRs agree against A41308. Not sent: differences of hyphens alone, and æ keyed "ae" or "oe".
- 104 words and the 7 Greek places, 111 items, in 6 batches (`work/filmer/fil_qc/in/`), each with a crop of the page image (three lines around the word; ten lines from the line before the Greek). Prompt: `tools/transcription/QC_PROMPT_FIL.md`.
- Two independent readings: Claude Sonnet (`out/`) and Claude Opus (`out2/`). `fil_qc.py merge` accepts a reading where both agree; where they differ the editor reads the crop (`decide.json`, 7 items). Result: the keyed word confirmed 34; a keying slip 69; the Greek confirmed 6, changed 1; undecided 1 (q2, the crop showed the wrong line).
- The 69 slips: 64 italic capitals keyed I where the print has J ("Iohn", "Iacob", "Iudges"). The italic fount of this print has two sorts: on pp. 16 and 19 italic "Isaac" has I and "Jacob" J in the same lines. So J is kept where the print shows it, and V where it shows V (the italic capital U and V are one sort here: "Vsurpers", "Vlpian"). The other five: "sit" for "fit" (I.9), "King," for "King." (II.0), "Afsairs" (II.18), "out" for "but" and a stop (III.9). Each is a correction item (K1 to K69), applied by `fil_data.py` from `work/filmer/fil_qc/fixes.json`.
- Misprints of the print stay as printed and the layer says so: "Suctonius" (q50), "whatfoever" (q59), and in II.17 the Greek "χειταὶ" for "κριταὶ" (Aristotle, *Politics* III.9; item G4, and the gloss).
- The side titles of the sections are the items of the chapter lists. `fil_data.py` now takes them from the lists as corrected, so they follow the slips (4 changed: II.8, II.10, III.10, III.18).
- Second batch for Claude Opus (`fil_qc.py prep2`, `in/q006.txt`, 4 items): q2 with the right crop, and three words with I that the collation did not flag (the contents twice, III.7). One reading; `merge` accepts it alone. Result: q2 "(1)THE" and the two in the contents ("Iudge", "Iudges") as keyed; III.7 "Judgments" (p. 95), a slip (K70).
- Final: the keyed word confirmed 37, keying slips 70, the Greek confirmed 6 and changed 1. The corrections layer has 78 items: E1, K1 to K70, G1 to G7.

## Step 3: the edition of 1685 (decision 7; 2026-12-30)

- Bohun's title page: "corrected according to the Original Manuscript". His preface says the 1680 edition was printed from an imperfect copy, with passages left out and others put in, and that he leaves out its marginal quotations. The film shows changes of substance: leaves 146 to 148 give about three pages that 1680 lacks, on Grotius and two texts of the Civil Law (II.1). So the 1685 edition is compared in full, and its changes of wording become the variants layer "1685 edition".
- `tools/transcription/fil_1685.py prep`: each leaf of the film placed in the 1680 text by word triples shared with its OCR; 156 leaves of Filmer's text and Heylyn's letter in 14 batches (`work/filmer/e1685/in/`), each with the 1680 text of the units it covers. Prompt: `tools/transcription/E1685_PROMPT_FIL.md`. First reading by Claude Sonnet (`out/`).
- `fil_1685.py merge` writes `work/filmer/e1685/changes1685.json`. A change of wording is cut to the words that differ: words the two editions share at either end (spelling, case and stops aside) are left out. The readers' passages were copied from the text before the QC slips were corrected; `merge` applies the slips to find them. Not items: spelling, capitals, stops, the paragraph numbers 1685 adds, the chapter headings, and the side titles (the edition's, taken from the chapter lists; neither print has them beside the text; 8 reports of them as dropped).
- First reading: 197 changes listed; merged, 187 items.
- Check by Claude Opus on the page images (`E1685_CHECK_PROMPT_FIL.md`; output `out2/`, which `merge` reads in place of `out/`), all 14 batches: every item, the leaves where the first reading found nothing, the numerals of the margin notes on pp. 33 and 34, the Greek of the margin notes on pp. 105 to 109, and the page numbers. Of the 197 changes of the first reading, 173 kept, 13 corrected, 11 dropped (the 8 side titles among them); 20 added.
- Merged: 204 items: 102 words changed, 7 dropped, 30 words added, 18 passages added, 47 notes added in the margin; 2 of spelling only left out. `fil_data.py` marks each item in the text (the 1680 words in red, the 1685 words after them), and `convert_filmer.py` writes `layers/edition-1685.json`.
- Pages are given as 1685 prints them. The check confirms that it misnumbers p. 53 ("93") and pp. 102 to 111 ("100", "101", "104", "105", "194", "105", "108", "109", "108", "109").

## Step 4: Bellarmine and Suárez (2026-12-30)

- Filmer quotes Bellarmine and Suárez in his own English and names no book, chapter or page. So there are no citation rows read from the text. The places are found by script: `tools/transcription/fil_cite.py batches` takes each unit that names Bellarmine (8) or Suárez (4) and the four units of *De laicis* (`bellarmine-de-laicis-1620`) or of *De legibus* book III (`suarez-de-legibus-1612`) nearest to it, Filmer's English against the English layer of the Latin edition. 12 items in 4 batches. Prompt: `tools/transcription/LEAN_PARALLEL_PROMPT_FIL.md` (Claude Sonnet).
- `fil_cite.py merge`: 24 rows, Bellarmine 11 (I.2, II.1, II.5, II.9, II.10 against *De laicis* VI.3 and VI.5), Suárez 13 (II.2 to II.5 against *De legibus* III.2.3 to III.2.5). Renderings: translation 9 (faithful 8, free 1), close paraphrase 6 (faithful 3, free 2, alters 1: II.4), shared argument 9. Tables `passes/bellarmine-de-laicis-1620.json` and `passes/suarez-de-legibus-1612.json`.
- Every pair with a parallel is marked `diverges`: Filmer quotes the two in order to refute them. They are the divergences layer (`passes/divergences-<text>.json`, written by `fil_cite.py merge`; `convert_filmer.py` makes `layers/divergences.json`). Severity: from the check where it read the pair; otherwise 3 by rule.
- Check by Claude Opus (`fil_cite.py check`, `cite/in2/k000.txt`, prompt `CITE_CHECK_PROMPT_FIL.md`): the pair with a rendering marked `alters` (II.4, *De legibus* III.2.3), three pairs marked `diverges` as a sample (I.2 with *De laicis* VI.3, II.2 with *De legibus* III.2.3, II.5 with *De laicis* VI.5), and *De laicis* VI.4 for I.2, which the first reader did not have. No pair was marked `partly`.
- Check result: II.2 confirmed; II.4 revised (a second row is `alters`: Filmer drops the modal of "potuit ... habere" and turns Suárez's possibility into a fact); I.2 with VI.3 revised (one row cut to Filmer's report of the Latin); II.5 with VI.5 revised (its only row dropped: Filmer's question is his own objection, not a rendering); I.2 with VI.4 new (Filmer quotes it almost word for word; 4 rows, severity 2).
- Final: 27 rows, Bellarmine 14, Suárez 13. Renderings: translation 10 (faithful 9, free 1), close paraphrase 8 (faithful 5, free 1, alters 2), loose paraphrase 1, shared argument 8. 12 divergences, Bellarmine 7 and Suárez 5; 4 read by Claude Opus. II.5 with *De laicis* VI.5 has no passage after the check and is left out.
- Grotius is named in the 1680 text only in Heylyn's letter. The passage 1685 adds to II.1 discusses his opinion of natural community and the Digest. Reuse rows anchor in the 1680 text, so it has none; the comparison with *De iure belli ac pacis* II.2 waits for the checked layer. *Defensio fidei* is not quoted.

## Step 5: the other tracts (2026-12-30)

- Source text `filmer-tracts-1679` (`texts/filmer-tracts-1679/README.md`): Filmer's other political tracts as the collection of 1679 prints them, from EEBO-TCP A41303, the gaps filled from A41307 (the 1684 pages). Locke, Sidney and Tyrrell cite these tracts.
- `tools/transcription/fil_reuse.py find`: runs of eight words or more that Patriarcha shares with the tracts (word 5-grams, spelling folded), joined across short gaps. 51 runs, read by Claude Sonnet (prompt `tools/transcription/LEAN_REUSE_PROMPT_FIL.md`): 12 verbatim, 31 close paraphrase, 8 dropped. `fil_reuse.py write`: 43 rows in `passes/filmer-tracts-1679.json` (the Free-holders Grand Inquest 33, the Observations upon Aristotle 6, the Anarchy 4), table with `direction` `derivative`: the tracts, printed 1648 to 1653, repeat a text written before 1642. `find` was run again on the corrected text before `write`: the same 51 runs.

## Step 6: glosses (2026-12-30)

- `tools/transcription/fil_gloss.py batches`: `sys_gloss.py batches` (33 runs: Latin 26, Greek 7), and the Latin of the frontispiece and the two mottoes of the title page (Lucan, Claudian; 3 runs). Prompt: `tools/transcription/GLOSS_PROMPT_FIL.md` (Claude Sonnet).
- `fil_gloss.py merge 2026-12-30`: `sys_gloss.py merge`, then the description names Filmer and the Greek misprint of II.17 gets its note. 30 glosses (Latin 23, Greek 7); 6 runs dropped (English or names).

## Checklist

- [x] 0. Base: EEBO-TCP A41308 (Davis, 1680); check witnesses A41310, two films, OLL
- [x] 1. Extraction, units, page breaks, Greek, erratum; first build (ids stable)
- [x] 2. QC readings merged; keying slips corrected (69, then 70)
- [x] 2b. QC second batch (q006, Claude Opus; 1 more slip)
- [x] 3. The edition of 1685: first reading merged
- [x] 3b. The edition of 1685: checked by Claude Opus (layer "1685 edition", 204 items)
- [x] 4. Bellarmine and Suárez: rows and divergences, first reading
- [x] 4b. Bellarmine and Suárez: check by Claude Opus (5 pairs); 27 rows, 12 divergences
- [x] 5a. Source text `filmer-tracts-1679`
- [x] 5b. Reuse with the tracts read and written (43 rows)
- [x] 6. Glosses (30)
- [x] 7. Changelog; check_edition and check_links OK (2026-12-30)
