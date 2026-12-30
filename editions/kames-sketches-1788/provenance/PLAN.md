# Plan: Kames, *Sketches of the History of Man* (3rd ed., Edinburgh 1788)

Rank 38 of `docs/NLEC_PLAN.md`, series no. 25. Liberty Fund prints: Henry Home, Lord Kames, *Sketches of the History of Man*, Considerably Enlarged by the Last Additions and Corrections of the Author, ed. James A. Harris, 3 vols. (Indianapolis: Liberty Fund, 2007). One edition of the collection, `kames-sketches-1788`:

| Siglum | Text | Witness | Copy for QC |
|---|---|---|---|
| KSK88 | *Sketches of the History of Man*, 3rd ed., 4 vols. | Edinburgh: printed for A. Strahan and T. Cadell, London; and for William Creech, Edinburgh, 1788 | John Carter Brown Library copy, archive.org `sketchesofhistor01kame` to `sketchesofhistor04kame` (page links and OCR); ECCO films `bim_eighteenth-century_sketches-of-the-history-_kames-henry-home-lord_1788_1` to `_4` (OCR) |
| KSK74 | the same, 1st ed., 2 vols. | Edinburgh: printed for W. Creech, Edinburgh; and for W. Strahan and T. Cadell, London, 1774 | ECCO films `bim_eighteenth-century_sketches-of-the-history-_kames-henry-home-lord_1774_1` and `_2` (page links of the variants layer); the Dublin reprint (James Williams, 1774-75, 4 vols.) in the keyed text of ECCO-TCP, K059867.001 to .004 (CC0) |
| KSK78 | the same, 2nd ed., 4 vols. | Edinburgh: printed for W. Strahan and T. Cadell, London; and for W. Creech, Edinburgh, 1778 | ECCO films `bim_eighteenth-century_sketches-of-the-history-_kames-henry-home-lord_1778_1` to `_4` (the title page only) |

## Step 0: the base (2026-12-22)

Editions: 1774 (2 vols.), 1778 (4 vols., much enlarged: Harris records 190 passages added), 1788 (4 vols., after Kames's death in 1782, "considerably enlarged by the last additions and corrections of the author": 42 passages added; the editor adds English translations of the quotations, in square brackets).

Options:

1. Edinburgh 1774. The row of `docs/NLEC_PLAN.md` named it. Not chosen: Liberty Fund prints 1788, and 1774 lacks the passages Kames added in 1778 and those of 1788. No text of 1774 is keyed but the Dublin reprint of 1774-75 (ECCO-TCP), whose page breaks are not those of Edinburgh.
2. Edinburgh 1788 in Harris's text. Chosen. It is Liberty Fund's copy text and Kames's last text. Harris's notes record the changes between the three editions; they are the variants layer. Two copies of 1788 are on archive.org with OCR, so every page break gets a scan link and the XML can be checked against the print.
3. 1788 transcribed from a scan. Not needed: Harris's text is a transcription of 1788, and the two OCR copies check it.

The cost of the choice: the reader of 1774 sees it only through Harris's notes, which do not record every change.

## Witnesses

- Base: Harris's text in the Online Library of Liberty XML, titles 2032, 2033, 2034 (`Home_1400.01.xml`, `.02.xml`, `.03.xml`), from `oll-resources.s3.us-east-2.amazonaws.com/oll3/store/titles/`, saved in `work/kames_sketches/oll/` with the PDFs. The XML gives the page numbers of 1788 in its page anchors.
- Check texts: 1788 in the djvu OCR of two copies (`work/kames_sketches/ia/`); 1774 in the keyed text of the Dublin reprint (`work/kames_sketches/tcp/`, raw.githubusercontent.com/textcreationpartnership).
- The square brackets of 1788 stay: the editor's translations ("[In English thus: …]") and his words in the quotations ([que], [Frosty Mane]). The OCR of both copies has them.
- Left out: Harris's introduction, note on the text, acknowledgments, numbered notes (282; 63 of them on the text become the variants layer), additions in double square brackets (44 cut from Kames's notes), the contents lists of the Liberty Fund volumes, the bibliography and the index.

## Units

- Vol. I: the title page (Tit1), the preface (Pref), the address to the reader (Read), the contents (Cn), the introduction (Int), the Preliminary Discourse (PD). Book I, Sketches I-VII (I1 to I7; Sketch VI's appendix I6A). Sketch IV by section and paragraph (I4.2.10), section 0 its introduction.
- Vols. II-III: the title pages (Tit2, Tit3); Book II, the preface (PrefII), Sketches I-XII (II1 to II12). Sketch VIII, *Finances*, by section and paragraph (II8.3.2).
- Vol. III-IV: Book III, the preface (PrefIII); Sketch I, *Principles and Progress of Reason* (III1), by chapter (III1.2.13; the appendix III1.A); Reid's *Brief Account of Aristotle's Logic* by chapter and section (R1 to R6); the title page of vol. IV (Tit4); Sketch II, *Principles and Progress of Morality* (III2), by part, section and paragraph (III2.5.4, the appendix III2.A, the second part III2.P2); Sketch III, *Principles and Progress of Theology* (III3), by chapter and section (III3.3s1.17). The Appendix of three sketches concerning Scotland (S1 to S3).
- A paragraph under 300 characters joins the next; a print paragraph is never split. 1421 units; 735 notes of Kames.
- Page breaks: 1744, each with the page of 1788 and a link to the leaf of the John Carter Brown Library copy. The leaf of each page is found by matching the XML's words of the page with the OCR of the copy: 1900 pages placed, 2 placed between their neighbours (vol. II p. 439, vol. IV p. 446), none with a weak match.

## Step 1: extraction and QC (2026-12-22)

- `tools/transcription/ksk_data.py` reads the XML: Kames's notes (with 4 notes on notes, kept inside their note); the page anchors; small capitals as capitals; a word divided at a page break joined (426) or kept with its hyphen (2). A space before a note reference that stands before punctuation goes (355).
- QC (`tools/transcription/ksk_qc.py`): each unit and note is found in the OCR of both copies of 1788 (long s and f read as one letter) and aligned word by word. Mean share of words matched: 0.87 to 0.94 a copy and volume. 126 places where both copies agree against the text were listed and read with the OCR and with 1774: 12 slips of the XML (a word or a spelling of 1788 changed: "deserves that name" for "the name", "the expense" for "the expence", "Janissaries" for "Janisaries", "warlike intruder" for "invader", "engenders" for "engender"). The rest are OCR errors, accents the OCR drops, hyphens, and three misprints of 1788 that Harris corrects ("Diety" twice, "effect" for "effects"), left as Harris has them. "Johnston" in the line of Dryden (I4.2.16) is the reading of 1788 and of Harris and stays; 1774 reads "Johnson".
- Vocabulary screen (`tools/transcription/ksk_slips.py`): words in no English text of the collection, the OCR of 1788 or the TCP of 1774. 107 candidates read; 19 slips (word divisions such as "pro nouncing", "Emperorelect", "Deumad", hyphens dropped by the XML, "liquers", "similiar", Latin "feturam", "exfugere", "sudistis" for the print's "futuram", "exsugere", "fudistis"). One more seen in the viewer: "I am vero" for "Jam vero". 32 corrections in all (`FIX` in `ksk_data.py`).
- Two readings of the whole text for slips are prepared as batches (`work/kames_sketches/slips/`, `tools/transcription/SLIPS_PROMPT_KSK.md`).

## Step 1b: the readings for slips (2026-12-23)

- The main session had the 55 batches read twice: by Claude Sonnet (`slips/out_01.json` to `out_55.json`, 112 proposals) and by Claude Opus (`out2_01.json` to `out2_55.json`, 46). Each proposal was read in the OCR of both copies of 1788 and in the TCP of 1774 (a script set the three texts side by side at the passage), and, where the OCR is in doubt (long s, a hyphen, a mark), in the page images of both copies. A proposal was accepted only where the print reads so.
- Accepted 35:
  - Long s and f confused by the XML: Latin "quid fit invidia" for the print's "sit"; French "ne sera plus tarir" ("fera"), "qu'on fait maintenant" and "On fait que" ("sait"), "qui se sont par" ("font"); English "to favour more" and "favour that" ("savour").
  - Letters: "impossible" for the print's "impossibile" in the Latin "quia impossibile est" and "per impossibile" (4), "syllogisins", "that the slew" ("he slew"), "1. 8." for the law cited "l. 8.", ";st 45." for "§ 45.".
  - Word divisions and hyphens: "situa- tion", "majore ad- parari", "[de ira ]", "af-ford", "cap. 11.§ 26."; compounds the XML joins, hyphened in the print ("pasture-fields", "franc-archers", "public-spirited", "corn-country", "ground-work").
  - Marks: "My dear. I must." (a comma in the print), a closing quotation mark for an opening one, "and=" and "on=", "defence,-" and "importation-".
  - A word the XML drops: "being taken storm" (II6.2, a note): the page ends with the catchword "by", the next page begins "storm". The catchword is read as the word.
  - A copy difference: I5.38 "to make then run" is in the John Carter Brown copy; the ECCO copy reads "them". I6.61 (Rousseau) "le monde en n'a plus" is in the ECCO copy; the John Carter Brown copy reads "on". The sense reading is taken.
  - A double period ("10 s.. As", II8.7.25) left where a note reference stood between an abbreviation and the end of the sentence; dropped by a rule of `ksk_data.py`.
- Rejected 123: the readings of 1788, among them its spellings ("tyranically", "stubborness", "resistence", "hundreth", "effeminancy", "langour", "wild-foul"), its misprints ("delunt", "établer", "Vaubhan"), the French of the quotations with its spaces and accents ("juſqu' à", "chacque", "d'une rayon", "faudroit"), Tassoni's Italian, the Latin and the Bible as Kames quotes them, Ossian's names, and a compound the print gives in one word ("halfpay", mid-line).
- 66 corrections in all (`FIX` in `ksk_data.py`). The units whose text or notes changed: I4.2.9, I5.38, I5.51, I5.62, I6.61, I7.13, II1.7, II1.38, II1.41, II6.2, II6.4, II6.9, II8.1.5, II8.7.25, II8.7.28, II9.7, II9.16, II9.49, III1.2.33, III1.2.36, R4.2.6, R5.1.2, III2.6.11, III2.8.24, III2.P2.13, III3.2.36, III3.3s1.13, III3.3s1.34, S2.1.

## Step 2: build (2026-12-22)

- `tools/transcription/ksk_edition.py` writes `edition.json` (divisions, go-to patterns, the four volumes and their scan links); `tools/convert_kames_sketches.py` writes `text.json`, the variants layer and the reuse tables.
- Variants (`ksk_data.py`): Harris's notes on the text, read by pattern ("Added in 2nd edition", "This paragraph added in 3rd edition", "In the 1st edition, the following paragraph begins …", "In the 1st edition: …"). 289 items: added in 1778 190, added in 1788 42, dropped after 1774 19, dropped in 1788 4, rewritten in 1778 13, rewritten in 1788 2, a reading of 1774 7, a title of 1774 5, the order of 1774 7. 12 (titles and order) are not placed and show under their unit. A passage over two units has an item in each (10 added). A reading of 1774 Harris quotes links to its page in the ECCO film of 1774. 44 quotations of 1774 of eight words or more agree with the TCP text in 0.92 to 1.00 of their words.
- Three statements of Harris are not read by a pattern; they are in items shown with his full words.

## Steps 3-5: sources, reuse, divergences (2026-12-22)

- `tools/transcription/ksk_reuse.py`: the screen of `km_reuse.py` (4-grams, one shared 4-gram, runs of four words) against every edition of the collection, the Latin of Cicero and Seneca, Justinian's Digest and Code, Tacitus's Germania and Annals I and Caesar's Gallic War VI (The Latin Library pages saved by the Law-Tracts screen, the texts of the collection's records `tacitus-latin` and `caesar-latin`), and the French corpora. 478 candidates, read by Claude Opus. Kept 76 rows from 61 candidates:
  - Latin quotations: Cicero 6, the Digest 3, the Code 2, the Germania 8, the Gallic War 3. Kames names the author or cites the place, except three (De officiis 1.57, Germania 15, De fato 28: the ignava ratio of Chrysippus).
  - Kames's own books: the Essays 29, the Elements of Criticism 14, the Historical Law-Tracts 11. Each reason gives the share of the passage in the first edition of that book (ECCO-TCP: 1751, 1762, 1758) and in the Sketches of 1774.
- Dropped: Ossian, the Bible, Quintilian, Virgil, Horace, Terence, Shakespeare and Pope's Homer where another book quotes them too; Hume's story of Leolf and King Edmund, which Millar's Historical View (1787) also tells; references by title; set phrases.
- The writers Kames draws on most (Montesquieu, Hume, Robertson, Buffon, Rousseau, the travel writers) are not in the collection. Rousseau's French is quoted, but no edition or corpus holds it.
- No divergence screen: the rows are quotations Kames names and his own words.
- Rerun (2026-12-23) on the text after step 1b and on the final texts of the Elements (`kames-criticism-1785`) and the Law-Tracts (`kames-law-tracts-1792`): 812 candidates. The new candidates come from the Principles of Equity (325; `kames-equity-1778` records the passages it shares with the Sketches in its own table, 188 rows) and Mackintosh (7: references to *L'Esprit des loix* by title and a set phrase), and from ties among units, now broken in id order. All read; none kept. The same 76 rows. The source passage of each of the 54 rows from Kames's other books stands verbatim in that book's final text.

## Step 6: glosses (2026-12-22, 2026-12-23)

- `tools/transcription/ksk_gloss.py work/kames_sketches/gloss` runs `sys_gloss.py batches` (417 Latin runs) and rewrites its batches. Latin runs are extended over the next Latin words and joined where a quotation was cut. 54 runs are dropped: names (Saxo Grammaticus, Joannes Magnus), titles cited, English phrases and the imprints of the title pages. Latin runs that fall inside a French quotation become part of the French run. French has no finder in `sys_gloss.py`: `ksk_gloss.py` finds French stretches by the vocabulary of the French editions of the collection and leaves out the titles of works cited. 15 spans are set by hand (the Italian of Tassoni, Latin quotations the finder cut). Nine runs lose an English word or a name glued to verse.
- Result: 160 runs (Latin 138, French 21, Italian 1; 35,386 characters) in 3 batches (`work/kames_sketches/gloss/in/g000` to `g002`). No Greek in the text. The prompt is `tools/transcription/GLOSS_PROMPT_KSK.md`. The reading is run by the main session; then `sys_gloss.py merge work/kames_sketches/gloss <date> --ed kames-sketches-1788` and the converter, which adds the layer.
- The main session had the 3 batches translated by Claude Sonnet (`work/kames_sketches/gloss/out/g000.json` to `g002.json`): 160 of 160, none skipped. `python3 tools/transcription/sys_gloss.py merge work/kames_sketches/gloss 2026-12-23 --ed kames-sketches-1788` writes `layers/glosses.json`: Latin 138, French 21, Italian 1; 4 sources not found in the context (kept).
- The batches were made before the corrections of step 1b. `python3 -I tools/transcription/ksk_glossfix.py` places each gloss whose passage is not at its offsets at the nearest place where it stands (6 moved), and a passage that a correction changed by its best match (7, the new text taken: "en" to "on", "fit" to "sit", "fera", "sait", "font", "impossibile", a hyphen). Five notes of the translator named readings since corrected; three are taken out, two rewritten. One gloss is dropped: the title *L'esprit des loix* (II9.10). 159 glosses (Latin 138, French 20, Italian 1; 39 in Kames's notes); 74 name a source; 17 carry a note. Every gloss matches `text.json`. `tools/convert_kames_sketches.py` adds the layer entry "Translations".

## Step 7: checks (2026-12-23)

- `node tools/check_edition.js kames-sketches-1788 work/kames_sketches/data.json`: OK (1421 units; 76 reuse rows).
- `node tools/check_links.js`: no problem in this edition or in the tables into it. The 188 rows of `kames-equity-1778` into this text still match: one stands in a changed unit (III2.6.11), and the correction is in its note, not in the passage.
- Viewer: I6.61 with the glosses layer (the Rousseau passage, the French gloss below it) and II1.17 with the Caesar row; no console errors.

## Step 8: collation of 1774, Harris's statements (2026-12-24)

- `tools/transcription/kames_collate.py ksk` aligns each unit of 1788 with the keyed text of the Dublin reprint of 1774 (ECCO-TCP K059867.001-.004) and writes the differences as items c74 into `work/kames_sketches/data.json` and `work/kames_sketches/collation.json`; `tools/convert_kames_sketches.py` adds them to the variants layer after Harris's items (`tools/kames_collation.py`). Each difference is looked up in the OCR of two copies of the Edinburgh print of 1774 (the ECCO film; the Wellcome copy, b30413679_0001 and _0002): 455 where the Edinburgh print reads as 1788 are readings of the reprint only and are left out. Set aside: spelling or word division only (902), 330 places inside a passage Harris reports.
- Dating: each place is looked up in the OCR of 1778 (the ECCO film). 1778 reads as 1788: "in 1778"; as 1774: "in 1788"; not decided: "after 1774". 3901 items: 2946 in 1778, 224 in 1788, 731 after 1774. The link opens the Edinburgh page where the OCR places the words, else the Dublin page.
- Harris's notes (`ksk_data.py`): the three statements left unread are read by patterns written for them: the title of 1778 (I1~1, "title in 1774 and 1778"), the order of Sketches V and VI in 1774 (new item I5~1), Harris's inference on the stages of religion (III3~5). The stages (III3~5, 7, 8, 10) are placed by hand on the number of 1788, with the number of 1774 (the keyed text agrees). 290 items; 9 not placed (titles and order of 1774, which have no words in 1788 to mark).
- Screens (`tools/transcription/kames_screens.py`): Harris's items against the OCR of 1774 and 1778 (`screens/harris.json`: 242 agree, 14 not decided, 15 disagree); the two 1788 copies word by word (46 candidates kept of 3704, `screens/copies.json`); words where long s and f give two words (269, `screens/longs.json`).
- Pending (prepared, not run; run in the next step): readings on page images by reader agents, listed in `work/open_problems/readers/kames_jobs.md` (built by `python3 -I tools/transcription/kames_screens.py batches`; prompt `tools/transcription/KAMES_READ_PROMPT.md`). The resume note is `work/open_problems/RESUME_kames.md`. Here: Harris's items that the screen did not confirm (`harris_*`), the copies (`copies`), long s and f (`longs_*`, read twice), a sample of 50 collation items (`sample_ksk_*`), and the first lines of vol. II p. 439 and vol. IV p. 446 (misc M7, M8).

## Step 9: the reader round (2026-12-30)

- The readers: `python3 -I tools/transcription/kames_screens.py batches` wrote the first round (jobs `work/open_problems/readers/kames_jobs.md`, prompt `tools/transcription/KAMES_READ_PROMPT.md`, outputs `work/open_problems/readers/out/<batch>_<sonnet|opus>.json`). `python3 -I tools/transcription/kames_round2.py` wrote the second round for the places the first could not see, on whole pages where a crop missed (batch `work/open_problems/readers/kames_round2.json`, prompt `tools/transcription/KAMES_READ2_PROMPT.md`, one Claude Opus agent, output `out/kames_round2_opus.json`).
- `python3 -I tools/transcription/kames_readings.py <key>` takes the place of `kames_collate.py <key>`. It wraps `kames_collate.build` and changes the items after they are numbered, so the ids stay. `kames_collate.py` reads no word for a standalone "&" of the keyed text: an item "added" whose words are "and" or "et", where the keyed text has "&" between the words either side, is set aside, and its id is left unused. otherPassage and otherReadings are given with the "&". The sample is written into `collation.json` ("sample", "amp") for the layer's description.
- `kames_readings.py ksk`: no item is set aside by the "&".
- Harris's items (`harris_1` to `_5`, Claude Opus; round 2 for five pages of 1778): the 29 items the screen did not confirm, on whole pages of 1774 and 1778. HREAD in `ksk_data.py` adds what the pages show to content. At 24 they agree with Harris's type; at 5 not, or not in full (I7~1, II1~2, II8~8; II1~17 and I6~11 in part).
- Links of 1774: `leaf74` in `ksk_data.py` takes the leaf from the page heads of the OCR (`kames_collate.film_heads`) where they lie within four leaves of archive.org's page number. Six links of vol. I move two leaves (pp. 93, 169, 180, 190, 206, 213).
- Sample (`sample_ksk_1`, `_2`, Claude Opus; round 2 for 1 not seen): 50 items on the Edinburgh film of 1774, all with the words of the keyed text. Error 0 of 50. At 3 the Dublin reprint has other stops or spelling.
- Long s and f (`longs_1`, `_2`, Claude Sonnet, then Claude Opus; round 2 for 5): all 269 as the XML. Copies (`copies`, Claude Opus; round 2 for 2): the two 1788 copies are the same at all 46. FIX does not change.
- Vol. II p. 439 and vol. IV p. 446 (misc M7, M8): leaves 454 and 461, as placed. `READ_LEAF` in `ksk_data.py` asserts them.
- Build order: `python3 -I tools/transcription/ksk_data.py work/kames_sketches`, then `python3 -I tools/transcription/kames_readings.py ksk`, then `python3 tools/convert_kames_sketches.py work/kames_sketches/data.json work/kames_sketches/vars.json`.

## Checklist

- [x] 0. Witness: base, Liberty Fund's copy text, the earlier editions
- [x] 1. Extraction from the XML; QC against two copies of 1788 and the TCP of 1774; vocabulary screen
- [x] 2. Units, ids, title pages, page links; variants layer from Harris's notes
- [x] 3. Sources
- [x] 4. Reuse passes
- [x] 5. Divergences (none: no screen needed)
- [x] 6. Slips reading and glosses
- [x] 7. Changelog, catalogue, checks, PR (the main session commits)
- [x] 8. Collation of the keyed first edition, as items of the variants layer
- [x] 9. Reader checks: Harris's items, the sample of 50, long s, the copies, two pages (step 9)
