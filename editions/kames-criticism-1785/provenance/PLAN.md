# Plan: Kames, *Elements of Criticism* (6th ed., Edinburgh 1785)

Rank 37 of `docs/NLEC_PLAN.md`, series no. 13. Liberty Fund prints: Henry Home, Lord Kames, *Elements of Criticism*, the sixth edition, ed. Peter Jones, 2 vols. (Indianapolis: Liberty Fund, 2005). One edition of the collection, `kames-criticism-1785`:

| Siglum | Text | Witness | Copy for QC and page images |
|---|---|---|---|
| KEC85A, KEC85B | *Elements of Criticism*, 6th ed., "with the author's last corrections and additions", vols. I and II | Edinburgh: John Bell and William Creech; London: T. Cadell and G. Robinson, 1785 | ECCO films on archive.org `bim_eighteenth-century_elements-of-criticism-t_home-henry-lord-kames_1785_1` and `_2` (page links, djvu OCR); Bayerische Staatsbibliothek copy `10574056bsb`, `10574057bsb` (djvu OCR) |
| KEC62 | the same, 1st ed., 3 vols. | Edinburgh: A. Millar, London; A. Kincaid and J. Bell, Edinburgh, 1762 (ESTC T32597) | ECCO-TCP keyed text K035616.001, .002, .003 (CC0) |

## Step 0: the base (2026-12-22)

Editions in Kames's lifetime: 1762 (3 vols.), 1763 (2nd, with a new preface), 1765, 1769, 1774. The sixth edition (1785, 2 vols.) came out after Kames's death in December 1782. Its title page says "with the author's last corrections and additions". Kames revised the book at every edition. Chapters and sections were added, rewritten and moved; the appendix of terms defined grew.

Options:

1. Edinburgh 1762. The row of `docs/NLEC_PLAN.md` named it. A keyed text exists (ECCO-TCP). Not chosen: Liberty Fund prints 1785, the last text Kames prepared. 1762 lacks much of what Kames added. It serves here as a check text.
2. Edinburgh 1785 in Jones's text. Chosen. It is Liberty Fund's copy text and Kames's last revision. The XML keeps the 1785 page numbers ("<112>"), Kames's notes and his index. Two 1785 copies are on archive.org with OCR, so every unit can be checked against the print and linked to its page image.
3. 1785 transcribed from the scans. Not chosen: some 1,100 pages; the XML with the check against two copies gives the same text at a fraction of the cost.

The cost of the choice: Jones corrected "printer's errors" and does not list them. Where the QC finds a correction of a plain misprint, it is kept (below). His other changes are undone where found.

Jones notes some readings of 1762 in his numbered notes (about 17, many of them "this section is not in the first edition"). They are too few to make a variants layer and are left out with his other notes.

## Witnesses

- Base: Jones's text in the Online Library of Liberty XML, titles 1430 and 1431 (`Home_1252-01.xml`, `Home_1252-02.xml`), from `oll-resources.s3.us-east-2.amazonaws.com/oll3/store/titles/`, saved in `work/kames_criticism/oll/` with the PDFs. Title 1860 (the one-file set) has only images.
- Page breaks: `<pb ed="1785ed">` in the XML, 532 in vol. I (pp. iii–xvi, 1–518) and 575 in vol. II (pp. 1–574 and the index). None is missing or doubled.
- Page images: the ECCO film of each volume. The page of each 1785 page number on the film was found by the OCR (word pairs of the XML page against each leaf). Vol. I: p. 16 is blank, leaves 435–438 repeat pp. 422–423. Vol. II: pp. 113 and 115 are shot twice. No page is unplaced. The BSB copy places worse (10 weak pages) and serves only for QC.
- Check texts: the OCR of both 1785 copies (long s folded with f); 1762 in the keyed text of ECCO-TCP, `work/kames_criticism/tcp/`.
- Left out: Jones's introduction, editor's note, acknowledgments, numbered notes (667), additions in square brackets (86 cut from Kames's notes, one from the text), bibliography and his index; the repeated contents at the head of vol. II, the list of books by the same author and the colophon. Kames's own brackets are kept: "[Better thus]" and "[Or, better]" (1785, checked on the page image), the stage directions ("[*Lays down the sword.*"), the index's head note.

## Units

- Vol. I: the title page (TitA), the dedication to the King (Ded), the preface to the second edition (Pref), the contents of both volumes (Cn), the Introduction (In), Chapters I–XVII (C1–C17) and the appendix to Chapter IX (C9A). Chapter II is by part and section: C2.0 (its opening), C2.p1s1–C2.p1s7 (Part I, sections 1–7), C2.p2–C2.p7, C2.p5a (the appendix to Part V).
- Vol. II: the title page (TitB), Chapters XVIII–XXV (C18–C25), the Appendix, terms defined or explained (App), and Kames's index (Ix). Chapters XVIII and XX are by section (C18.s1, C20.s7), C18.0 and C20.0 their openings.
- A paragraph of the print, with the verse, quotations and dialogue that follow it before the next paragraph, is the base of a unit. A unit under 300 characters joins the next. The index is one unit per letter (Ix.A), I with J and U with V as printed.
- Verse lines, speeches and the lines of the title pages are kept as lines. Speakers' names stay at the head of their speech.
- A word divided at a page break is joined; the break stands before the word (181 words).

## Step 1: extraction and QC (2026-12-22)

- `tools/transcription/kec_data.py` reads the XML: Kames's notes (*, †, ‡, §, ∥, ¶), small capitals as capitals, 1785 page numbers, the page of each on the film. Jones's numbered notes and square brackets are left out.
- QC (`tools/transcription/kec_qc.py`): each unit and each note is aligned word by word with the OCR of its own leaves (plus one either side) in each 1785 copy, and with 1762 where it stands there (5-grams). Mean share of words matched: ECCO copy 0.94, BSB copy 0.85 (poorer OCR), 1762 0.84 (Kames's revisions). 568 places where the two 1785 copies agree against the text were listed; 25 more where the ECCO copy and 1762 agree. All were read. Most are OCR (the ct and long-s ligatures, words split at the line end, accented letters). The rest were read on the page image.
- Corrected in Step 1 (30, FIX in `kec_data.py`):
  - Jones's slips and additions: "banished [in] France", "altogether together artificial", "amanner", "inv", "trivia", "acomposition", "processes" for "professes", "treesy", "as sense of order", "the every slightest", "makes us with others", "tonjours", "What are thou", "the talk to guide", "Sorround", "Octe" for "Oete", "auris" for "aures", "draw'st his wheels" for "draw'st his triumphant wheels".
  - Jones's spelling or hyphens where the print differs: "depretiate", "wo", "scatter'd", "Progne", "Hereof", "book-oath", "co-operates", "water-fall", "overvalue", "fourscore", "unnecessary" (a line-end hyphen kept).
  - "pa rent" at a page break joined.
- Kept: Jones's corrections of plain misprints of 1785, seen on the page image: "with" for "which" (Ch. XVIII), "at there is" for "as there is", "than is mortals" for "than his mortals", "at a distant" for "at a distance", "two many" for "too many", "one or twice" for "once or twice", "These madmen ever hurt" for "never" (Pope's line; 1762 reads "never").

## Step 2: the edition (2026-12-22)

- `tools/transcription/kec_edition.py` writes `edition.json`: 34 divisions, citation forms, "go to" patterns, page links to the ECCO film of each volume (`/page/n{leaf}`, checked on the images). `tools/convert_kames_criticism.py` writes `text.json`, the catalogue entry and `provenance/README.md`.
- 1123 units, 351 notes, 968 page breaks inside units. `node tools/check_edition.js kames-criticism-1785 work/kames_criticism/data.json`: OK. `node tools/check_links.js`: no problem in this edition. Screenshots of the viewer (the Introduction; Chapter II, Part IV) show the notes, the verse lines, the speakers and the page marks.
- Word divisions of the XML: `tools/transcription/kec_slips.py` lists words not in the vocabulary of the collection, 1762 and the 1785 OCR, and pairs of words that stand as one word there. The QC list was read again for words joined or split. 46 more places corrected, each against the 1785 OCR and, where the OCR was unclear, the page image: "abrutal", "improvesdaily", "in ternal", "be holders", "render sit in different" ("renders it indifferent"), "there quisites" ("the requisites"), "follow simplicitly" ("follows implicitly"), "Lestrésors", "bellu aimmanis", "Engénéral", "son- gent", "Phaé- ton", "Corisea" ("Corisca"), and others. "Above mentioned", "every thing", "every one", "within", "into", "tirewoman", "overstraining" follow the print. FIX holds 76 places in all.

## Step 3: reuse (2026-12-22)

- `tools/transcription/kec_reuse.py` screens the text against the English and Latin texts of the collection (content-word 4-grams, runs of four words or more). 281 candidates: Kames's *Sketches* 119, his *Essays* 67, the Latin texts 24, his *Law Tracts* 20, Turnbull's *Principles* 14, Millar's *Observations* 7, Fordyce 5, others.
- Kept: 11 rows from 10 candidates, the Latin of Cicero that Kames quotes and names (`passes/cicero-latin.json`, table `cicero-latin`).
- Dropped: Kames's own later books (the *Sketches*, here in the edition of 1788, repeat passages of the *Elements*; the passages the *Essays* of 1779 share with the *Elements* are mostly absent from the *Essays* of 1751 and stand in the *Elements* of 1762, so the *Essays* took them from the *Elements*); Terence, Catullus and Virgil quoted by Cicero or Seneca; Cicero's *De officiis* 1.14 also in Hutcheson and Turnbull; Addison in Turnbull; Swift and Milton in Millar; set phrases.

## Step 4: batches for the readers (2026-12-22)

- Slips: `python3 -I tools/transcription/kec_slips.py work/kames_criticism --batches` writes 37 batches (`work/kames_criticism/slips/batch_NN.json`, 1121 units; the two title pages left out; line breaks as new lines; notes as "[n0] ..."). Prompt: `tools/transcription/SLIPS_PROMPT_KEC.md`. Answers: `work/kames_criticism/slips/out_NN.json`.
- Glosses: `python3 -I tools/transcription/kec_gloss.py work/kames_criticism/gloss` runs `sys_gloss.py batches` (584 Latin runs) and rewrites the batches. The Latin, French and Italian set off in lines of their own are found line by line (word frequencies of the English, French and Latin texts of the collection; a list of Italian words) and make one run a quotation (275 runs). 18 spans were set by hand: French and Italian in the prose and the notes (Rousseau, Racine, Tasso), quotations the line finder cut or ran together, Latin the finder cut short. 20 finder runs were dropped (titles, names, English, words given as examples of metre). The title pages, the contents and the index are left out. 325 runs (Latin 237, French 68, Italian 20) in 5 batches (`work/kames_criticism/gloss/in/g000.txt` to `g004.txt`). Prompt: `tools/transcription/GLOSS_PROMPT_KEC.md`. Merge: `python3 tools/transcription/sys_gloss.py merge work/kames_criticism/gloss <date> --ed kames-criticism-1785`.

## Step 5: readings for slips (2026-12-23)

- Two readings of the whole text (37 batches, `SLIPS_PROMPT_KEC.md`): Claude Sonnet proposed 119 changes (59 marked sure), Claude Opus 55 (6 marked sure). Each proposal was checked against the OCR of the two 1785 copies (the ECCO OCR keeps the long s apart from f) and, where the OCR was unclear or the question was long s or f, on the page image of both copies. A proposal was accepted only where the 1785 print reads so. A word joined at a line break of the text (a `para` offset) is not a slip.
- Corrected: 33 places (27 from the first reading, 5 from the second, 1 found in the checking). FIX in `kec_data.py` holds 109 places in all.
  - The long s of the print read as f in the XML: "male sit" (Catullus), "M'assale" (Guarini), "The slow and reiterated acts", "our general sire" (Milton, C4.13 and C19.11), "grows to seed" (Hamlet), "my life should sail" (King John), "tabulâ sacer" (Horace), "sour grapes", "sata laeta" (Virgil). The reverse: "Un fou rempli d'erreurs" (Boileau), where the XML has "sou".
  - Words joined, split or shifted: "to a spectator", "within a narrow compass", "to be encountered" ("en-" at a line end), "form any idea", "superba civium", "coeperis translationis", "tuorum" (divided at a line end, "tu." | "orum"), "twofold", "pû dérober", "Change-alley", "Euripides, Hippolytus" (the space after the note mark).
  - Letters and marks: "an oath", "Fra l'ire", "quae" (the print: "quæ"), "tho'", "Is seen" (the head of a verse line), "VOLUME I", "l." (liber) for "1." in three references (Livy, *De oratore*, *Aeneid*), a broken character entity of the XML ("#x2014;" before the dashes after "Helena.") in C20.s2.1.
  - "Fortune's scar)" (C17.9, note): the print reads "ſcar". The XML has "fear"; the reader proposed Shakespeare's "star".
- Kept as printed: 142 proposals.
  - Kames's misquotations and the slips of the print, read in both OCRs or on the page image: "Centention", "alabastar", "walking hours", "langour", "dipththong", "Shadow." for Shallow, "Slender." for Silence, "Tremor" for Trenmor, "Hubibras", "My mingled body", "curled by the frost", "The stings and arrows", "Esteem a soil", "the silent night", "on herbs", "fitted against the foe", "but now worth this", "the wrath of man's eternal soul", "your brave", "Henry VI." for Henry IV, "Carm. l. 5.", "Heicyra", "Logio", "Hippobachius", "Phyrrhichius", "Essays on man", "unatural", "aplicable", "comformable", "suceptible", "inserted" for "inferred", "no moral author", "sibi Roman", "dete tela", "Inter hac", "afficit", "Janivarius", "the former is more distinct". The French and Italian of the print: "plaisible", "pouissiez", "conservir", "le Dieu de combats", "Ses superbs coursiers", "Retentir", "qui vois est dûe", "Le terre", "cédar", "server", "tenez-vous centre", "qui vous alliez", "d'aspeto", "inefficabil".
  - The space after an elided article or pronoun in French and Italian ("qu' on", "J' exécute", "d' esquif", "l' ape", "s' asconde", "advent' rous"), words the print joins ("dechoir", "E'dolce", "brandyshop", "Fleetstreet", "plusquam") or divides ("Au de la"), accents of the print ("dé l'Alphée", "armée").
  - "d'inefficabil vena" (C16.19; Tasso: "inessicabil"): both copies show the ffi ligature, not long s.
  - out_16 named C16.7 for a line of C16.8 ("à present governeur"). The print reads "governeur".
- The rows of other editions that quote this text (`reuse/kames-sketches-1788__kames-criticism-1785.json`, 14 rows; `reuse/kames-equity-1778__kames-criticism-1785.json`, 12) carry no offsets into it; each row's quoted passage stands in its unit at the same place before and after the corrections. None of the 31 corrected units is quoted there. The 11 rows of `cicero-latin` match the text at their offsets.

## Step 6: glosses (2026-12-23)

- 325 runs in 5 batches, translated by Claude Sonnet (`GLOSS_PROMPT_KEC.md`). All 325 came back; none was skipped.
- The runs were cut before the corrections of step 5. `python3 -I tools/transcription/kec_gloss_shift.py work/kames_criticism/gloss <text.json of the batches>` carries each run to the corrected text (difflib on the part): 9 runs moved, the text of 10 changed ("sit", "M'assale", "tuorum", "pû dérober", "superba", "quae", "Fra l'ire", "fou", "sacer", "sata laeta").
- Merge: `python3 tools/transcription/sys_gloss.py merge work/kames_criticism/gloss 2026-12-23 --ed kames-criticism-1785`, then `python3 -I tools/transcription/kec_gloss_shift.py work/kames_criticism/gloss --notes`, which drops the 5 translator's notes on a reading that step 5 corrected ("'superb a' read as 'superba'") and names `kec_gloss.py` and the passages added by hand in the layer's description. 325 glosses: Latin 237, French 68, Italian 20; 29 notes (readings of the print such as "plaisible" read as "paisible"). Each gloss matches `text.json` at its offsets.
- Sources: the merge keeps the translator's source where its first word, or any capitalized word of it cut to four letters, stands in the run's context. Kames names the work ("Aeneid. iv. 158", "Esther, act 3. sc. 5.") or shortens the author ("Virg.", "Horat."). The first merge tested the first word only and kept 110 of 233. The second merge, the same day, keeps 206; 27 fall.
- Quintilian in C20.s6.12 is glossed in two runs that leave out "translationis, hoc definas" and "quae est inconsequentia rerum foedissima": the finder cut at the XML's "translation is".
- The converter adds the layer entry `glosses` to `edition.json`.
- Checks after the corrections and the merge: `node tools/check_edition.js kames-criticism-1785 work/kames_criticism/data.json` OK; `node tools/check_links.js`: no problem in this edition. Screenshots of C16.30, C18.s4.74 and C21.31 show the corrected text and the glosses, with no page error.

## Step 7: collation of 1762, compounds, index links (2026-12-24)

- `tools/transcription/kames_collate.py kec` aligns each unit of 1785 with the keyed text of 1762 (ECCO-TCP K035616.001-.003) and writes the differences as items c62 into `work/kames_criticism/data.json` and `work/kames_criticism/collation.json`. `tools/convert_kames_criticism.py` writes them as a new variants layer, "1762 edition" (`layers/editions.json`). The headings of 1762 are compared with those of 1785 (11 worded otherwise). Differences of spelling or word division only (545) are set aside. The editions between (1763 to 1774) were not read.
- Jones's notes on the readings of 1762 are editor's notes and stay out. `kames_collate.py --jones` checks that each of the 19 places they name has items of the collation; the two that name a heading have the heading items.
- Page links: the leaf of a page of 1762 is taken from the page heads of the film's OCR; archive.org's page numbers are off by four to six leaves on most of vol. I and by two on vol. II.
- Compounds (`kames_collate.compounds`): every compound that the 1785 OCR shows divided at a line end (the lines of the notes included) was compared with the form 1762 prints in mid-line. Four differ and take the form of 1762 (LINE_END in `kec_data.py`): "Whitsun-week" (C1.6), "over-rate" (C18.s2.20), "fairy-land" (C24.29), "sign-post" (C25.1). "semi-pause" (C18.s4.12) stays: nine glosses of the unit stand after it. The others agree with 1762 or are not in 1762 in mid-line; they stay as Jones prints them.
- Index: `kec_data.py` links each page number that follows a volume ("i.", "ii.") to the unit in which that page of 1785 begins (1890 links); `citedBy` lists the index letters that cite a unit (588 units).
- Pending (prepared, not run; run in step 9): readings on page images by reader agents, listed in `work/open_problems/readers/kames_jobs.md` (built by `python3 -I tools/transcription/kames_screens.py batches`; prompt `tools/transcription/KAMES_READ_PROMPT.md`). The resume note is `work/open_problems/RESUME_kames.md`. Here: a sample of 50 items on the 1762 film (`sample_kec_*`) and the five readings of step 5 on both 1785 copies (misc M1 to M5).

## Step 8: dating the changes, 1763 to 1769 (2026-12-29)

- `python3 -I tools/transcription/kec_dating.py write` takes the place of `kames_collate.py kec`. It runs the collation unchanged and dates each item by the OCR of the editions between: 1765 (3rd ed.) in two copies, the ECCO film (`bim_eighteenth-century_elements-of-criticism-_kames-henry-home-lord_1765_1`, `_2`) and the Google copy (`elementscritici16kamegoog` vol. I, `elementscritici05kamegoog` vol. II); 1769 (4th ed.), the ECCO film (`..._1769_1`, `_2`). The OCR files are in `work/open_problems/dl/<id>/`. The item ids and marks are those of `kames_collate.py`; the type becomes "<kind> in 1763 or 1765", "in 1769", "after 1769", "after 1765", "in 1763, 1765 or 1769" or "after 1762" (method and counts: `CHANGELOG.md`, 1.2).
- Not read: 1763 (2nd ed.) and 1774 (5th ed.). No copy is on archive.org (search API, 2026-12-29). `elementsofcritic0003unse`, dated 1763 there, is vol. III of the Johnson Reprint (New York 1967) of 1762. It serves as a third control OCR of 1762 for vol. III.
- Dublin 1772 (`elementsofcritic02inkame`, `elementscritici09kamegoog`), "The fifth edition. With additions and improvements", Charles Ingham: a Dublin reprint of 1769 (`kec_dating.py checks`: it agrees with 1769 at 2366 of 2401 places where both decide; of the items dated after 1769 it has the 1785 words at 2 of 467). Not an edition Kames revised; not used.
- Controls: the OCR of 1762 (ECCO film, Google copy `elementscritici19kamegoog`, `08kamegoog`, `07kamegoog`, Johnson Reprint) and of 1785 (ECCO film, BSB copy). Two 1762 OCRs reading as 1785 at a difference mark a slip of the keyed text: 8 differences set aside. One control OCR reading otherwise than its print leaves the item undated (38).
- A third wording: where neither copy of 1765 decides and both OCRs read the same known words at the place, words of neither text, 1765 has a third wording (113 items; 115 with the two the readers found). It counts as not yet the words of 1785, and content quotes it.
- Links: `otherLink` opens the page of the earliest print read that has the words of 1785; `otherPages` names it. Printed page numbers come from the page heads of the OCR, or from archive.org's `page_numbers.json` where it agrees with the nearest head (three checked on the image: 1769 vol. II leaf 109, p. 110; 1765 vol. I leaf 300, p. 285; Google 1765 vol. I leaf 200, p. 176).
- Sample on crops for Claude Opus: `python3 -I tools/transcription/kec_dating.py batches` writes 56 items, 72 crops (`work/kames_criticism/dating/sample/`), stratified by date and by how the date was found; the script's verdicts in `work/kames_criticism/dating/sample_key.json`; batches `work/open_problems/readers/kec_dating_1.json` to `_4.json`; jobs file `work/open_problems/readers/kec_dating.json`; prompt `tools/transcription/KEC_DATING_PROMPT.md`. Readings that differ from the script go into `READ` in `kec_dating.py`, the others into `CHECKED`.
- Sample read (2026-12-29, 4 Claude Opus agents, outputs `work/open_problems/readers/out/kec_dating_1_opus.json` to `_4`): all 72 crops opened. At 68 of the 71 crops where the script decided, the print reads as it found; at 3 the print has a third wording (c62.2114, c62.2198, c62.1820); none reads the reverse. One date moved (c62.2995, after 1765 to after 1769). The 515 items that no print decides were not put to readers (cost above the budget).
- Build order: `kec_data.py`, then `kec_dating.py write`, then `tools/convert_kames_criticism.py work/kames_criticism/data.json`.

## Step 9: the reader round (2026-12-30)

- The readers: `python3 -I tools/transcription/kames_screens.py batches` wrote the first round (jobs `work/open_problems/readers/kames_jobs.md`, prompt `tools/transcription/KAMES_READ_PROMPT.md`, outputs `work/open_problems/readers/out/<batch>_<sonnet|opus>.json`). `python3 -I tools/transcription/kames_round2.py` wrote the second round for the places the first could not see, on whole pages where a crop missed (batch `work/open_problems/readers/kames_round2.json`, prompt `tools/transcription/KAMES_READ2_PROMPT.md`, one Claude Opus agent, output `out/kames_round2_opus.json`).
- `python3 -I tools/transcription/kames_readings.py <key>` takes the place of `kames_collate.py <key>`. It wraps `kames_collate.build` and changes the items after they are numbered, so the ids stay. `kames_collate.py` reads no word for a standalone "&" of the keyed text: an item "added" whose words are "and" or "et", where the keyed text has "&" between the words either side, is set aside, and its id is left unused. otherPassage and otherReadings are given with the "&". The sample is written into `collation.json` ("sample", "amp") for the layer's description.
- `kames_readings.py kec` runs `kec_dating.py write` with the wrapped build. 3 items set aside by the "&" (c62.5277, c62.5283, c62.5431). 6869 items.
- Sample (`sample_kec_1`, `_2`, Claude Opus): 50 items on the 1762 film. 48 read as the keyed text; 2 not seen. Round 2: c62.3834 as the keyed text; c62.4795 not seen (the page image given was p. 459, not p. 461). Error 0 of 49 seen.
- Readings decided on the page image (misc M1 to M5, Claude Opus, both 1785 copies): all five read as the text. FIX in `kec_data.py` does not change.
- Build order: `kec_data.py`, then `python3 -I tools/transcription/kames_readings.py kec`, then `tools/convert_kames_criticism.py work/kames_criticism/data.json`.

## Checklist

- [x] 0. Witness: base, Liberty Fund's copy text, the 1785 copies, 1762
- [x] 1. Extraction from the XML; QC against two 1785 copies and 1762
- [x] 2. Units, ids, page links; edition.json, text.json
- [x] 3. Reuse passes
- [x] 4. Batches for the readings for slips and for the glosses
- [x] 5. Changelog, catalogue, checks
- [x] 6. Readings for slips (Claude Sonnet, then Claude Opus); corrections to FIX
- [x] 7. Gloss translations (Claude Sonnet); merge into `layers/glosses.json`
- [x] 8. Checks after the corrections; changelog 1.0
- [x] 9. Collation of the keyed first edition, as items of the variants layer
- [x] 10. Reader checks: the sample of the collation and the five readings on the page image (step 9)
- [x] 11. Dating of the changes by 1765 and 1769 (`kec_dating.py`)
- [x] 12. Claude Opus sample of the dating on crops (56 items)
