# Plan: Tyrrell, *Patriarcha non monarcha. The Patriarch Unmonarch'd* (London 1681)

Wave 1 of `docs/OLL_PLAN.md`: Online Library of Liberty title 2168 (`Tyrrell_1453.xml`). Edition id `tyrrell-patriarcha-1681`. Scripts `tools/transcription/tyr_*.py` and `tools/convert_tyrrell.py`; work folder `work/tyrrell/`.

## Step 0: the base

Choice: the 1681 print in the EEBO-TCP keyed text (A64092), its gaps read on the page images.

Editions: London: printed for Richard Janeway, 1681 (Wing T3591, ESTC R12162), octavo, [8], 260 [i.e. 252], [4] pp., with a frontispiece. It is the only edition. The preface is signed "Philalethes". The Online Library of Liberty text is a transcription of the same print.

One edition only, so there is no changes layer (`docs/NLEC_PLAN.md`, decision 7).

Options:

1. The OLL text (title 2168, `work/tyrrell/oll/Tyrrell_1453.xml`). Not chosen as base. It keeps the spelling of 1681, but it has 52 "[Editor: illegible character]" marks and one "[Editor: illegible word]", it garbles the Greek, and it modernizes long s and some letter forms.
2. The EEBO-TCP text A64092 (Phase II, CC0), keyed from EEBO image set 50833, the Library of Congress copy. Chosen, by the coordinator's rule for wave 1 (2026-12-29): where the OLL text has transcriber's gaps and a complete keyed TCP text of the base print is open, the TCP text is the base; the OLL text and the OCR of the film are check witnesses; readers see the page image only where the TCP text disagrees with both. The TCP text is complete: 266 pages, every side-note keyed, italics marked. It marks 322 places it could not key: 298 illegible (245 of one letter, 49 of one word, 16 of several letters, 12 longer) and 24 in Greek.
3. Transcription from the film. Not needed.

## Witnesses

- Base: EEBO-TCP A64092 (`work/tyrrell/tcp/A64092.xml`), from github.com/textcreationpartnership/A64092.
- Check: the OLL text (`work/tyrrell/oll/`, from the OLL S3 bucket).
- Check and page images: the EEBO film on archive.org, `bim_early-english-books-1641-1700_patriarcha-non-monarchia_tyrrell-sir-james_1681` (265 leaves), with its djvu OCR (`work/tyrrell/ia/`). TCP page k is leaf k+1 (leaf 0 for the frontispiece). The page links open the leaf.
- Left out: the OLL editor's front matter and notes; the TCP header and its editorial notes.

## Units

- Fr: the frontispiece caption. Tit: the title page. Pref.1–8: the preface to the reader. C1.1–63, C2.1–42, C3.1–10, C4.1–90: the four chapters by paragraph; a paragraph longer than 5,000 characters is cut at the end of a sentence after a page break (25 cuts); a paragraph shorter than 300 characters joins the next. Err.1–2: the errata. Add.1: the addenda. 218 units.
- Side-notes: 103, as notes of their unit, at their place in the line (mark "marg.", or the print's * or †).
- Page breaks: 253 in the text. The print numbers pp. 97–136 twice (chapter IV begins on the second p. 97), jumps from p. 160 to p. 209, and prints 158 and 159 the wrong way round; the breaks carry the numbers as printed. The front pages are [Fr], [Tit], [Tit v], [Pref. 1]–[Pref. 6]; the errata and addenda pages are [Err. 1]–[Err. 5].
- The swash italic capital V that the print uses for U ("Vsurper") is in the print (checked on leaf 73) and stays.

## Step 1: collation (2026-12-29)

`tools/transcription/tyr_data.py --raw` writes the TCP text as keyed (`work/tyrrell/plain_raw.json`). `tools/transcription/tyr_qc.py` collates it with the OLL text and the OCR, division by division and note by note (103 notes in both), and writes `work/tyrrell/qc/collation.json`. 851 places differ:

- tcp 359: the OCR agrees with the TCP text, or the difference is spacing, an OLL illegible mark, the swash V, or an OLL omission. The TCP text stands.
- gap-auto 187: a TCP gap the OLL text fills with letters that fit the keyed letters and agree with the OCR. Filled from the OLL text (189 gap readings).
- sf-auto 8: a long s keyed as f (or f as long s) in one word, where the TCP form occurs once and the other form at least twice. Corrected as keying slips: sacrisice, inserior, likewife, Lawsul, fay, Pusendorf, thofe, ususructuary.
- read 165 and gap-read 132: the TCP text disagrees with both witnesses, or a gap the witnesses do not fill (the 24 Greek places among them). These go to the readers.

## Step 2: the readers

- `tools/transcription/tyr_read.py prep`: 297 places on 139 crops of the page images (125 leaves at 1,800 px; the Greek from the full-size leaves, zoomed), 12 batches (`work/tyrrell/read/in/`), prompt `READ_PROMPT_TYR.md`. Claude Sonnet reads each batch (`out_s/`), Claude Opus reads it again (`out_o/`). A reading both give, and both are sure of, is applied; the rest go to a check by Claude Opus.
- Misprints of the print stay as printed. A keying slip is corrected and recorded in `provenance/readings.json` and the corrections layer.
- Result of the two readings (2026-12-30, `tyr_read.py apply`, counted by reading): 239 stand on the two readings (they agree, both saw the place, and one is sure or the reading is the OLL's or the TCP's); 3 are kept as the TCP text marks them, because the two readers differ, neither is sure and the gutter hides the letters (q82, q301, q348); 53 go to a check by Claude Opus on the full-size leaves (`tyr_read.py check`: 75 crops of full-width bands; 2 batches, `work/tyrrell/read/check_in/`, prompt `CHECK_PROMPT_TYR.md`).
- Result after the check (2026-12-30): 34 readings of the check stand (sure, or the reading of one of the first readers); 1 stands where the letters are hidden but the three readers and the OLL text agree (the coordinator's rule); 1 Greek passage (q275, Aristotle, Politics V.10) takes the check's reading of the full-size leaf, its doubts in the note; 3 are decided by the editor (q449, q817, and q273, the Greek of p. 128, which the check's crop missed and the editor read on the full-size leaf 137); in 92 the TCP text stands; 19 stay as the TCP text marks them (12 gaps, 7 words), because the gutter hides the letters or the readers disagree. The corrections layer marks these as "illegible on the film" or "doubtful on the film" with the readings in the note.
- Misprints kept: the Greek of C4.33 reads ἀβύστατα for ἀσύστατα (q449); the errata print "p. 223" for p. 233 (q817). Two misprints the TCP keyers had corrected silently are restored, found while placing the errata: Pref. p. 2 "but hy creating" and p. 243 "degrees bf Liberty" (`EDITOR` in `tyr_read.py`).

## Errata and addenda

- The print's errata (4 pp.) are a layer, `layers/errata.json`, and are not applied. `tools/transcription/tyr_errata.py prep` cuts them into 108 groups by page, with the text, side-notes and OCR lines of the page cited (5 batches, `work/tyrrell/errata/in/`, prompt `ERRATA_PROMPT_TYR.md`, Claude Sonnet). The reader finds each erratum's words on the page. Two groups have a page number the TCP could not key (e062 "p. 14◊", e094 "p. 24◊"); they are placed after the gap readings.
- The addenda (4 items) stay as unit Add.1 and are placed by hand in the errata layer.
- Result (2026-12-30, `tyr_errata.py apply`): 186 errata. The reader placed 166; the editor placed 14 more on the OCR and the scan (`MANUAL`: wrong page numbers in the errata, "p. 37. 57.", "p. 133" for p. 130, "p. 223" for p. 233; the two misprints the keyers had corrected; words spaced differently). 6 are not placed (`LEFT`): e001.1 names no words; e055.1 and e055.2 ("p. 129. l. 3. d. & l. 4. d &", read on the scan of the errata page) find no "&" on p. 129 of the second run; e069.2 finds no "he" on p. 149; e073.1 and e094.3 correct words that this copy already prints correctly. The mark covers only the words the erratum changes. The 4 addenda are placed at the place each names (the Mezeray side-note of p. 50; after "his life if occasion be", p. 117; after "have not power to sell or give it away", p. 123 of the second run; after "limited by Law,", p. 151).
- `tyr_data.py` marks the errata in `data.json` after the corrections (the longer mark first, where one erratum lies inside another), so that the viewer's as-built check holds.

## Step 3: sources

- Filmer: *Patriarcha* (London 1680), the collection's edition `filmer-patriarcha-1680`, whose pages Tyrrell cites; the other tracts in the source text `filmer-tracts-1679` (the volume of 1679, whose pages Tyrrell cites: the Free-holders Grand Inquest, the Observations upon Aristotle, the Directions for Obedience, the Observations on Hobbes, Milton and Grotius, the Anarchy).
- Grotius, *De iure belli ac pacis* (`grotius-de-jure-belli-1646`), and Pufendorf, *De iure naturae et gentium* (`pufendorf-de-jure-naturae-1688`; Tyrrell read the first edition, Lund 1672; the edition gives the 1684 additions as a layer).
- Cumberland, *De legibus naturae* (`cumberland-de-legibus-1672`): Tyrrell does not name a place, and no wording is shared.
- Hobbes, *Leviathan* (`hobbes-leviathan-1651`): not in the collection yet. Tyrrell names Hobbes and *De cive* (5.6, 6.17) and the *Leviathan* without a place. Open.

## Step 4: reuse

- Screen against every edition of the collection, the Latin segments and the French corpora (`tools/transcription/tyr_reuse.py`, content-word 4-grams, runs of four words or more): 639 candidates. Verdict in the script: Filmer's are taken up by `tyr_filmer.py`; the rest (Locke and Sidney, later works quoting the same Filmer, Bible, Bracton, Fortescue and Tacitus; stock phrases) make no row.
- Filmer (`tools/transcription/tyr_filmer.py prep`): S, shared wording against each unit of *Patriarcha* and each page of the tracts: 305 candidates (Patriarcha 101, tracts 204). 156 of 12 words or more are kept unread; 149 are read by Claude Sonnet (5 batches, `work/tyrrell/filmer/check/in/`, prompt `LEAN_CHECK_PROMPT_TYR.md`). C, Tyrrell's page references to Filmer: 94; 71 have an S row on the page cited, 1 has no page of that number in any Filmer text (C2.8 "p. 155"), 22 are read by Claude Sonnet against the page (2 batches, `work/tyrrell/filmer/cite/in/`, prompt `LEAN_CITE_PROMPT_TYR_FILMER.md`).
- Grotius and Pufendorf (`tools/transcription/tyr_cite.py`): the 13 places Tyrrell names (Grotius 11, Pufendorf 2), read against the cited § by Claude Sonnet (1 batch, `work/tyrrell/cite/in/c000.txt`, prompt `LEAN_CITE_PROMPT_TYR.md`). C4.27 cites "Lib. IV. Cap. 7. §. 9.–13." of Pufendorf: IV.7 has 12 §§ and is on accession; VII.7, on supreme power, is given too.
- Result (2026-12-30): 12 rows from the reader (Grotius 11, Pufendorf 1). Ids: Grotius 1000+, Pufendorf 2000+, Patriarcha 4000+, the tracts 5000+. The reader found the point of c12 in neither IV.7 nor VII.7. The editor read it as a misprint for Lib. VII. Cap. 4 (De partibus summi imperii): the last sentence of C4.26 translates VII.4.11, and Tyrrell's reply to Grotius in C4.27 translates VII.4.14, sentence by sentence, without naming Pufendorf there. The numbering of §§ in Lund 1672 is the same (leaves n940–n944 of the 1672 scan), so § 14 lies just after the §§ cited. One sentence renders words of Lund 1672 that the 1684 revision dropped ("non statim inferri debere, istud plane non posse dari. Jus quippe"; the Pufendorf edition's layer "1684 changes", VII.4.14~0). Rows: the citation (step C) and four translations (step E, `EDITOR` in `tyr_cite.py`). The Grotius row on I.3.17 notes that Tyrrell has the words from Pufendorf.
- Filmer rows (`tyr_filmer.py write`): *Patriarcha* 82 rows (S 75, C 7), the tracts 166 rows (S 158, C 8). Of the S candidates, 156 are kept by the screen (12 matched words or more; label quotation where the matched words are four fifths of Tyrrell's span), 77 kept by the reader (one, s243, which the reader passed over, read by the editor), 72 dropped. Of the C references, 15 rows; 6 the reader found no row for; f006 (p. 60) is left out: no candidate page holds it (open).

## Step 5: divergences

- Filmer (`tools/transcription/tyr_filmer.py divprep`): one item for each Tyrrell unit that quotes or cites Filmer, with the Filmer passages it answers (at most four). 120 items, 232 pairs, 12 batches (`work/tyrrell/filmer/div/in/`). Screen by Claude Sonnet (`LEAN_DIV_SCREEN_PROMPT_TYR.md`); the pairs marked diverges or partly go to Claude Opus at the next stop.
- Screen result: of 232 pairs, 149 diverges, 11 partly, 22 follows, 50 not the same question. `tyr_filmer.py divverify`: the 160 pairs marked diverges or partly, grouped by Tyrrell unit (100 units), 13 batches (`work/tyrrell/filmer/divv/in/`), prompt `DIV_VERIFY_PROMPT_TYR.md`, Claude Opus: keep or reject, relation, severity, question, a comment for a footnote, and the two passages. The layer `layers/divergences.json` follows from the kept items.
- Verify result (2026-12-30, `tyr_filmer.py divwrite`): 114 kept, 46 rejected. Kept: diverges 86 (severity 3: 51, 2: 35), partly 28 (severity 2: 24, 1: 4). *Patriarcha* 33 items, the tracts 81. Every passage placed. Passes `passes/divergences-filmer-patriarcha-1680.json` and `passes/divergences-filmer-tracts-1679.json`; the converter makes the layer.

## Step 6: glosses

- `tools/transcription/sys_gloss.py batches` and `tools/transcription/tyr_gloss.py prep`: 71 runs (Latin 66, French 5), 2 batches (`work/tyrrell/gloss/in/`), prompt `GLOSS_PROMPT_TYR.md`, Claude Sonnet. Result: 71 translations (Latin 66, French 5); 19 carried over to the whole quotation, 3 placed by their ends after a reading of the page image changed a letter. `layers/glosses.json`.
- Greek (`tyr_gloss.py prep --greek`): one run for each of the 24 places of Greek the readers read, keyed by its gap; 9 of them wait for the Claude Opus check, and the first reading stands in. 1 batch (`work/tyrrell/gloss_grc/in/g000.txt`), Claude Sonnet. Each gloss is placed on its gap's reading in the corrections layer. Result: 24 Greek glosses, all placed. The layer holds 95 (Latin 66, French 5, Greek 24).

## Checks (2026-12-30)

- `tools/transcription/tyr_data.py` writes the HTML of `work/tyrrell/data.json` as the viewer composes a unit (`viewer/compose.js`), with the corrections as v73 spans; the converter checks that the layer marks the same words.
- The errata are marked the same way, after the corrections; the converter checks them against the layer.
- `node tools/check_edition.js tyrrell-patriarcha-1681 work/tyrrell/data.json`: OK, 218 units, 265 pass rows, 114 divergence items.
- `node tools/check_links.js`: no problem in this edition.

## Checklist

- [x] Step 0: base (TCP A64092), witnesses, page mapping
- [x] Step 1: collation with the OLL text and the OCR; 189 gaps filled, 8 keying slips corrected
- [x] Step 2: readers: two readings and the Claude Opus check applied; 19 places left as the TCP text marks them
- [x] Errata layer: 180 errata and 4 addenda placed, 6 not placed
- [x] Step 3: sources
- [x] Step 4: reuse: Filmer 248 rows, Grotius 11, Pufendorf 6; screen verdict written
- [x] Step 5: divergences against Filmer: 114 items
- [x] Step 6: glosses: 95 (Latin 66, French 5, Greek 24)
- [x] Checks
- [ ] Costs

## Costs

Measured at the end.
