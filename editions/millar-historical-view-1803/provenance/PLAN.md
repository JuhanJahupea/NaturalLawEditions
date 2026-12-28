# Plan: Millar, *An Historical View of the English Government* (London 1803)

Rank 35 of `docs/NLEC_PLAN.md`, series no. 22. Liberty Fund prints: John Millar, *An Historical View of the English Government, from the Settlement of the Saxons in Britain to the Revolution in 1688*, ed. Mark Salber Phillips and Dale R. Smith (Indianapolis: Liberty Fund, 2006). Their text is that of the posthumous edition in four volumes (London 1803), in one volume. One edition of the collection, `millar-historical-view-1803`:

| Siglum | Text | Witness | Copy for QC |
|---|---|---|---|
| MHV03 | *An Historical View of the English Government*, 4 vols. | London: J. Mawman, 1803 (printed by T. Gillet) | Bayerische Staatsbibliothek copy, archive.org `10280980bsb`, `10280981bsb`, `10280982bsb`, `10280983bsb` (page links); second copies `in.ernet.dli.2015.41277` (vol. I), `historicalviewof02milluoft` (vol. II), `in.ernet.dli.2015.41275` (vol. III), `anhistoricalvie03millgoog` (vol. IV) |
| MHV87 | the same, 1st ed., one volume (Books I and II) | London: A. Strahan and T. Cadell; J. Murray, 1787 | ECCO film, archive.org `bim_eighteenth-century_an-historical-view-of-th_millar-john_1787` (djvu OCR) |
| MHV90 | the same, "The Second Edition" | London: A. Strahan, T. Cadell and J. Murray, 1790 | archive.org `historicalviewof00milluoft` (djvu OCR) |

## Step 0: the base (2026-12-22)

Editions:

- London 1787, one volume. Books I and II: from the settlement of the Saxons to the accession of the House of Stewart. Dublin reprint 1789 (archive.org `historicalviewof00mill`).
- London 1790, "The Second Edition", the same two books.
- London 1803, four volumes, after Millar's death (1801). John Craig prepared it. Vols. I and II are the text of 1787. Vols. III and IV are new: Book I, from James I to the Revolution, and Book II, dissertations from William III to the present time, left unfinished.
- London 1812, corrected; reprinted 1818 (archive.org `historicalviewof01milliala` to `04milliala`, `anhistoricalvie00millgoog` and others).

Options:

1. London 1787. The row of `docs/NLEC_PLAN.md` named it. Not chosen: it holds only Books I and II, and Liberty Fund does not print it.
2. London 1803 in Phillips and Smith's text. Chosen. It is Liberty Fund's copy text and the only text of vols. III and IV. The OLL XML marks the 1803 page breaks, and four scanned volumes of 1803 are on archive.org, so the edition has page links.
3. London 1812, the corrected edition. Not chosen: Liberty Fund does not print it, and its changes are small.

The cost of the choice: Books I and II stand in the form of 1803, not of 1787. Since 1.1 the readings of 1787 and 1790 where they differ from 1803 are a variants layer, `changes-1787-1790` (step 8). Liberty Fund silently corrects misprints; the edition keeps those corrections of misprints and restores wording and spellings they changed (below).

Id: `millar-historical-view-1803`.

## Witnesses

- Base: Phillips and Smith's text in the Online Library of Liberty XML, title 1886 (`Millar_1365.xml`), from `oll-resources.s3.us-east-2.amazonaws.com/oll3/store/titles/1886/`, saved in `work/millar_view/oll/` with the PDF. The XML marks the 1803 page breaks (`<pb ed="1803ed">`, 1,748 of them, numbered by volume) and keeps Millar's notes (*, †, ‡, §, ‖).
- Scans and OCR: the BSB copy of 1803 (base of the page links), a second copy of each volume, the ECCO film of 1787 and the Toronto copy of 1790, all from archive.org, in `work/millar_view/ia/`.
- ECCO-TCP: no keyed text of Millar (`work/tcp/TCP.csv`).
- Left out: the editors' introduction, note on the text, numbered notes (640), their additions in double square brackets inside Millar's notes (120) and one in the text ("[from]"), the appendices and the index; the printer's "END OF VOL." lines.

## Units

- Each volume: its title page (Tit1 to Tit4) and contents (Cn1 to Cn4). Vol. I also: the advertisement of 1803 (Adv), the dedication to Charles James Fox (Ded), the introduction (Int). Vol. III also: the introduction to the history from the accession of the House of Stuart (Int3).
- Vol. I, Book I: chapters I to XIV and the conclusion of the Saxon period, by chapter and paragraph (I.3.12). Vol. II, Book II: chapters I to XI and the conclusion of the period (II.8.4). Vol. III, Book I: chapters I to VII (III.2.5). Vol. IV, Book II: chapters I to VIII (IV.7.21).
- A chapter divided into sections is a division of its own, with chapter 0 its opening paragraphs and the sections numbered from 1: Ic5.1.3 (vol. I, chap. V, sect. 1, ¶ 3), IIc6, IIc7, IIIc1, IIIc4, IVc6, IVc8. The conclusion of a period is section 1 of the chapter before it (Ic14.1, IIc11.1), shown as "I.concl." and "II.concl.". Vol. IV, chap. VIII, sect. I is divided into Part I (epic) and Part II (dramatic poetry): IVc8s1.1, IVc8s1.2.
- Vol. II, Book II opens with a paragraph of Millar's before chapter I (pp. 1 and 2): unit II.0.1 (since 1.1; step 9).
- A paragraph under 300 characters joins the next. 1,765 units (1,764 in 1.0); 388 notes of Millar.

## Step 1: extraction (2026-12-22)

- `tools/transcription/mhv_data.py` reads the XML. Small capitals as capitals. A page break inside a hyphenated word: the hyphen is dropped (289); "canon-law" kept. The 1803 page numbers come from the XML; each page is placed on its BSB leaf by the OCR (word pairs), so the page links open the right scan. Vol. I, pp. 96 and 97 are wanting in the BSB copy; they link to the DLI copy (scan numbers 1113 and 1114 keep them apart from the BSB scans). Vol. I, p. x is blank. Title pages are numbered back from the contents.
- Millar's note on the English landholders after the conquest (vol. II, pp. 31 to 33) stands once in 1803, marked at "believe.*". The XML gives it a second time at "When,". The second is dropped.

## Step 2: QC (2026-12-22)

- `tools/transcription/mhv_qc.py`: each unit (text and notes) is aligned word by word with the OCR of its BSB leaves and with a second copy of 1803 (found by 5-grams); Books I and II also with 1787 and 1790. Long s is read as f by the OCR, so s and f are one letter. Mean share of words matched: BSB 0.90, second copy 0.90, 1787 0.96, 1790 0.93.
- 583 places where both copies of 1803 agree against the text (one or two words). Most are OCR confusions both copies share ("neceflary", "vaflal", "fubjefted"). The rest (about 135) were read, and 62 were looked at on the BSB scans (`tools/transcription/mhv_look.py`, crops of the lines from the OCR coordinates).
- Restored (the print, where Liberty Fund changed it): "Great part" (not "A great part"), "expelled the kingdom" (the editors' "[from]" dropped), "lived most part", "chace", "contemn" (not "condemn"), "the great mean of", "Non te conturbet", "at the head of a Ludlow", "neither the ambition to desire", "the immediate fear of popery", "half the nations" (Milton), "have occurred ... have been dressed", "renders us", "Frith of Forth". Period spellings: "villains" (5 places; the print has "villeins" elsewhere), "pretorian" (vol. II), "preheminence", "develope", "confident" (for confidant), "indispensible", "reigns of government", "counterballance", "Vanburgh".
- Kept (Liberty Fund's correction of a plain misprint of 1803): "or al" to "earl", "into a old rule" to "an old rule", "in which never failed" to "in which he never failed", "repay, ministry" to "repay, the ministry", "that number of" to "that a number of", "Walter's Verses" to "Waller's", "blended and misled" to "blinded", "unparrelled", "usuage", "were it was held" to "where", "immemoral", "judical", "tranferred", "aristrocacy", "stricking", "intercouse", "venration", "seveveral", "remain" to "remains" (IV.7.32).
- Kept: "ae" for the ligature (the XML writes it so throughout, "Caesar", "curiae").
- Slips of the XML found by a screen for words split by a space: "ob served", "extra ordinary". 31 corrections at this step (FIX in `mhv_data.py`); 13 more after the reading for slips (step 5).
- After the corrections: 557 places where both copies agree against the text; the rest are OCR confusions.

## Step 3: build (2026-12-22)

- `tools/transcription/mhv_edition.py` writes `edition.json` (divisions, go-to patterns, page links by volume); `tools/convert_millar_view.py` writes `text.json`, the reuse tables and the catalogue entry.
- `node tools/check_edition.js millar-historical-view-1803 work/millar_view/data.json`: OK.

## Step 4: reuse (2026-12-22)

- `tools/transcription/mhv_reuse.py`: the screen of `km_reuse.py` (content-word 4-grams, runs of four words or more) against every edition of the collection, the Latin of Cicero and Seneca and the French corpora. 198 candidates, read by Claude Opus. Kept 19 rows:
  - Cicero, *De officiis* 1.150 and 1.151 (IVc6.3.10, note): Millar quotes Cicero on merchants and names him.
  - Millar's own *Origin of the Distinction of Ranks* (1771; the collection holds the edition of 1806): Book I, chap. XI (I.11.5 to 9) gives the feudal incidents in the words of Ranks ch. IV sect. 2; I.4.20, I.4.31, II.5.9, II.10.5, IIIc1.1.8 and IVc6.2.19 repeat sentences of Ranks ch. I, IV and V. 17 rows.
- Dropped: Craig's "Account of the Life and Writings" in Ranks 1806, which quotes the Historical View (a later text); Tacitus, Milton, Swift, the Bill of Rights, Magna Carta and statutes, which other editions also quote; set phrases.

## Step 5: reading for slips (2026-12-22)

- `tools/transcription/mhv_slips.py` writes 49 batches (`work/millar_view/slips/batch_01.json` to `batch_49.json`, about 40,000 characters each, notes as `notes`). Prompt: `tools/transcription/SLIPS_PROMPT_MHV.md`. The first reading, by Claude Sonnet, proposed 65 slips. The second, by Claude Opus, proposed 39, most marked unsure.
- `tools/transcription/mhv_slipcheck.py` checks each proposal. "old" must occur once in its unit. A "joined" proposal must not fall at a paragraph offset (none did). The words of the unit are aligned with the OCR of both copies of 1803, and for Books I and II with 1787 and 1790. The doubtful places were looked at on the BSB scans (`mhv_look.py`).
- Accepted where the 1803 print reads the proposal:
  - "=" after a word ("obscurity; and= we"), 24 places, 17 of them proposed. It is an artefact of the XML (`&#x003D;`) and is dropped where the XML is read (`mhv_data.py`).
  - 12 slips: "quadringenties" (the XML "quadrinenties"; the letter after "g" is faint in both copies, 1787 reads "e"), "church-discipline", "folc-land", "recommendation", "11 Henry IV." and "1 Rich. II." (the XML "II" and "I"), "The settlement", "Whensoever", "sheriff’s" (no space), "it savours of the sword" and "his adust complexion" (long s read as f and as l), "manufactures".
  - From the gloss reading: "profiteantur" (the XML "prositeantur"; 1803 prints f).
- Rejected where the 1803 print reads the text. Misprints of 1803 stand: "thoses", "herished", "admited", "commiting", "anvantages", "inquistorial", "brillant", "caurse", "bufoonery", "Plantagenate", "divised", "conquerer", "coegite", "erie", "cenie", "Larmayante", "Bogardo’s", "Magistatem", "Vitulis", "quadrigenties", "ricfar". Readings of 1803 that differ from 1787 and 1790 stand: "that latter district" (1787 "larger"), "public bargains" ("burdens"), "investure" ("investiture"), "those matters" ("latter"), "in this reign, by tending" (1787 "reign, which, by tending"), "Ladrone island" ("islands"), "come to be" ("came"), "this national counsel" ("council"). Guesses at wording that no copy supports were rejected: "parity" for "purity", "pirate" for "private", "45,000 l." for "450,000 l.", "exaltation", "rational theology", "make any use", "derived from" and others.
- Vol. I, p. 127 ends with the catchword "and"; p. 128 begins "a landed territory" (Ic5.0.2). 1787 and 1790 read "captives, and a landed territory". The text follows the page.
- The Latin misprints of Millar's notes stand in 1803 and are kept: "Mercatura antem, si tennis", "mentcantur", "cupictus", "roceribus", "constitutentis", "potuis", "inertium", "pulveres", "videlicit", "quamplurimus", "tinerent".
- A screen for long s and f (a rare word that gives a common one when an s and an f are exchanged) found only "prositeantur".
- 44 corrections in FIX in all, and the 24 "=" dropped. After them, the QC lists 556 places where both copies of 1803 agree against the text. All are OCR confusions.

## Step 6: glosses (2026-12-22)

- `sys_gloss.py batches work/millar_view/gloss --ed millar-historical-view-1803` found 207 runs (206 Latin, 1 Greek). `tools/transcription/mhv_gloss_prep.py` joined runs of one quotation (80), carried runs to their quotation marks, and dropped titles, names and English legal terms (17). 110 runs in 2 batches, read by Claude Sonnet (`tools/transcription/GLOSS_PROMPT_MHV.md`).
- `tools/transcription/mhv_gloss_align.py` moved the runs to the corrected text. One run changed (I.2.5, "profiteantur"). `sys_gloss.py merge work/millar_view/gloss 2026-12-22 --ed millar-historical-view-1803` wrote `layers/glosses.json`: 110 glosses, 109 Latin and 1 Greek. The translator's note on "prositeantur" was dropped, since the slip is corrected (`mhv_gloss_align.py --notes`). Every gloss matches its text.

## Step 7: checks (2026-12-22)

- `node tools/check_edition.js millar-historical-view-1803 work/millar_view/data.json`: OK. `node tools/check_links.js`: nothing for this edition. Every reuse row matches its text. Viewer screenshots of units with notes, glosses and a reuse row.

## Step 8: the readings of 1787 and 1790 (2026-12-24 to 2026-12-28, version 1.1)

- `tools/transcription/mhv_early.py`, with the helpers of `tools/transcription/mil_collate.py`. Each unit and note of the dedication, the introduction and Books I and II is aligned word by word with the djvu OCR of the 1787 film (ECCO) and of the 1790 copy (Toronto), s and f one letter, accents dropped. The OCR marks many lines of the notes `<LINE x-struct="caption">`; the first collation read only `<LINE>`. With them, the share of the words of the notes matched in 1787 is 0.981 (0.831 before).
- A place is a candidate where a print differs from the text in one to three words, or in four to twelve words that look like a revision (words of the collection, on one page of the print). Candidates are sorted by rule: long s, word division, figures, OCR letter confusions, words that are no words, and differences found in one print only where its words are not words of the collection, are set aside. 9,432 candidates; 594 to read.
- Round 1 (2026-12-24, `work/millar_view/early/`): 581 places read on crops of the lines of 1787 and 1790 by Claude Sonnet (`READ_EARLY_PROMPT_MHV.md`). Round 2 (`earlyn/`): 492 readings of round 1 kept where the place is the same; 102 places new or flagged by the readers, read by Claude Sonnet with whole pages; Claude Opus checked 152 readings of round 1 (`CHECK_EARLY_PROMPT_MHV.md`): 82 in full (every reading that differs from the OCR of its print), 40 of the 212 that read the text against one print's OCR, 30 of the 209 that the OCR confirms. 2 corrected: h7625 (both prints, "Westminster-hall, was the effect of") and h7708 (1787); h7695 (1790) unsure, damaged type: no reading. Round 3 (`earlyn/round3/`): Claude Opus checked the 102 readings of round 2: 11 corrected; e6690 (1787) unsure, no reading; 1787 lacks the sentences of e1588, e9192 and e9193 (verdict "absent"); "tie" (e2487, 1790) is a misprint and stays.
- Four places round 3 could not see, read by Claude Opus on the pages (`SELF` in `mhv_early.py`): e7341, 1790 p. 451 (leaf 472), reads as 1803; e9261, e9264 and e9265, 1787 p. 558 (leaf 573): the note on Mulcaster's translation ends at "Common Pleas."; 1787 lacks the sentence "From the dedication, it should seem ... of that reign."
- `mhv_early.py write` writes `layers/changes-1787-1790.json`: 279 items. The words of each print at the place are compared with the text by their letters. Prints that read alike share an item: "changed after 1790" (1787 and 1790 agree against 1803), "changed after 1787" (1790 reads as 1803), "1790 reads otherwise" (1787 reads as 1803), "added", "dropped" likewise. Where 1787 words a whole stretch otherwise (30 readings), the item covers the stretch and gives 1787's words; overlapping stretches are one item (18); the items of single words inside them are dropped (9), and an item that such a stretch overlaps in part is cut to the words outside it (an addition) or joined to it (3 in all). An absent sentence is one item ("added after 1787"). Each item names the prints that differ and those not read, with their pages (1787: leaf minus 15; 1790: leaf minus 21) and a link to the first print's page. The viewer shows one variants layer, so both prints share it: `otherTag` is "1787/1790", and the card names the print. `tools/convert_millar_view.py` adds the layer to `edition.json`. The command also marks `work/millar_view/data.json` with the items (spans v73 and d58, `mil_collate.mark_data`), as `hoc_variants.py` and `kames_collate.py` do, so that `check_edition.js` rebuilds the HTML with the layer; the converter reads the marks back and checks them against the layer.
- Misprints stay as printed. h8209: 1803 prints "herished" (II.8.27); 1787 and 1790 read "cherished": an item of the layer; the text keeps the misprint.

## Step 9: the contents and the opening of Book II (2026-12-28, version 1.1)

- The pages of the contents and vol. II, pp. 263 and 482, were read on the BSB scans by Claude Opus (`tools/transcription/mhv_pages.py`, `PAGES_PROMPT_MHV.md`, `work/millar_view/pages13/out/pages.json`). Leaves 270 and 489 print pp. 263 and 482: their placement between neighbours (step 1) is right.
- `CN_PB` in `mhv_data.py` sets the page breaks inside the contents, before the words that open each page: vol. I, p. xii; vol. II, pp. vi and vii (leaf 7, p. viii, is blank); vol. III, p. iv; vol. IV, p. iv, inside "contri-buted" (the hyphen goes, as at other breaks). Their leaves follow the first page of each contents.
- `BOOKOPEN` in `mhv_data.py`: the head of Book II (div 040 of the XML) holds Millar's opening paragraph of the book, before chapter I. 1.0 put it, with the label "BOOK II", at the end of the contents of vol. II (Cn2), and dropped its page breaks there. It is now unit II.0.1, titled with the head of the book, with the breaks of pp. 1 and 2. The head of vol. IV ("BOOK II") no longer ends Cn4. The editors' note on the paragraph is dropped, as the others are.
- No unit id is retired; Cn2 and Cn4 are shorter. Version 1.1.

## Build order

`mhv_data.py work/millar_view` → `mhv_early.py write` → `mhv_edition.py work/millar_view/data.json` → `convert_millar_view.py work/millar_view/data.json` → `mhv_reuse.py --write` → `convert_millar_view.py` again. The 1787 and 1790 layer: `python3 -I tools/transcription/mhv_early.py write` (from the readings in `work/millar_view/early/` and `earlyn/`), after `mhv_data.py` and before `convert_millar_view.py`: it writes the layer and its marks in data.json. `mhv_qc.py`, `mhv_slips.py` and `mhv_look.py` read data.json as `mhv_data.py` writes it, without the marks: run them before `mhv_early.py write`. Do not rerun `mhv_early.py cands` or `round2`: they rewrite the batches of the readings.

## Checklist

- [x] 0. Witness: base, Liberty Fund's copy text, the earlier editions
- [x] 1. Extraction from the XML, page links to the BSB copy
- [x] 2. QC against two copies of 1803, and 1787 and 1790 for Books I and II
- [x] 3. Build: edition.json, text.json, catalogue entry, check_edition
- [x] 4. Reuse passes
- [x] 5. Two readings for slips, checked on the scans of 1803
- [x] 6. Glosses
- [x] 7. Divergences (none: the rows are Millar's own text and one quotation)
- [x] 8. Changelog, catalogue, checks
- [x] 9. The readings of 1787 and 1790 (`changes-1787-1790`), the contents breaks, unit II.0.1 (1.1)
