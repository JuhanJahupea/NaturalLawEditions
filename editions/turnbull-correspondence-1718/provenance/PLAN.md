# Plan: Turnbull, *Education for Life: Correspondence and Writings on Religion and Practical Philosophy*

Rank 29 of `docs/NLEC_PLAN.md`, series no. 36. Liberty Fund prints: George Turnbull, *Education for Life: Correspondence and Writings on Religion and Practical Philosophy*, ed. M. A. Stewart and Paul Wood, Latin texts translated by Michael Silverthorne (Indianapolis: Liberty Fund, 2014). This file is the plan for the whole volume. Each edition made from it has a short `provenance/PLAN.md` of its own that points here.

## Step 0: the shape and the base (2026-12-22)

### What the volume holds

| LF pages | Piece | Kind | Liberty Fund's copy text |
|---|---|---|---|
| 1–41 | Correspondence, 1718–1741: 20 letters of Turnbull, with a postscript of Andrew Millar to letter 15 | manuscripts (BL, EUL, NLI) | Stewart and Wood's transcription, first printing |
| 43–74 | Two graduation theses: *Theses philosophicae de scientiae naturalis cum philosophia morali conjunctione* (Aberdeen 1723) and *Theses academicae de pulcherrima mundi cum materialis tum rationalis constitutione* (Aberdeen 1726) | Latin prints | Silverthorne's English only; the Latin is not printed |
| 75–90 | "The Religion of the State" (c. 1723), with a postscript | manuscript (AUL MS 3107/6/14), first leaf lost; title supplied by the editors | Stewart and Wood's transcription, first printing |
| 91–170 | *A Philosophical Enquiry concerning the Connexion between the Miracles and Doctrines of Jesus Christ* | print | the third edition, London: R. Willock, 1739 |
| 171–216 | *Christianity Neither False nor Useless, Tho' Not as Old as the Creation* | print | London: R. Willock, 1732 (the only edition) |
| 217–74 | *An Impartial Enquiry into the Moral Character of Jesus Christ* | print | London: J. Roberts, 1740 |
| 275–96 | From *Three Dissertations* (London: R. Dodsley, 1740): the dedication to Richard Mead and the preface to the reader | print, extract | 1740 (the only edition) |
| 297–324 | From *The History of the World Translated from the Latin of Justin*: the Prefatory Discourse | print, extract | the second edition, London: S. Birt and B. Dod, 1746 |
| 325–430 | From *A Treatise on Ancient Painting* (London: A. Millar, 1740): the dedication to Lord Lonsdale, the Epistle, the Preface and chapter VII | print, extract | 1740 (the only edition) |

The editors keep the spelling, punctuation and capitals of the prints and the manuscripts, mark the original pagination in angle brackets, correct obvious misprints silently, and put their additions to Turnbull's notes in square brackets. In the manuscripts they expand contractions, print superscripts on the line, drop repeated syllables, and put their own supplements of letters, words and punctuation in angle brackets.

### Options

1. One edition, `turnbull-education-for-life`, with a division for each piece. Not chosen. The collection's edition stands on one base witness with one date (`docs/FORMAT.md`: the id is author, short title, date; the heritage graph places a text by its year; `tools/source_dating.py` dates tables by it). The pieces run from 1718 to 1746 and come from nine witnesses. *Observations upon Liberal Education* (1742, rank 28) draws on the *Treatise on Ancient Painting* (1740) and the Justin discourse; one edition dated 1718 or 1746 would put those links at the wrong date.
2. One edition for each printed work, one for the letters and one for the manuscript treatise. Chosen. The model is rank 21 (Thomasius's six essays, one edition each) and Hutcheson's *Logic, Metaphysics, and the Natural Sociability of Mankind* (three editions). Each edition has its own base, date, scan and page links. The extracts are editions of the parts Liberty Fund prints, as `docs/NLEC_PLAN.md` proposes for collections and selections ("what Liberty Fund prints, no more").
3. The theses with the Latin as base and Silverthorne's English as an English layer (the model of `hutcheson-logicae-compendium-1778`). Not possible now: Liberty Fund prints only the English, and no copy of either Latin print was found on archive.org or in ECCO-TCP (searches of 2026-12-22 by title, printer, year and Marischal College). An English layer needs a Latin text to stand on, and the collection stores Liberty Fund's translations as layers only (`docs/NLEC_PLAN.md`, Decisions 3). The theses are left out. They go in when a scan of the Latin is found (AUL holds copies; ESTC lists them). Recorded for `docs/OPEN_PROBLEMS.md`.

### The editions

| Edition | Base | Witness for page links and QC | Second witness |
|---|---|---|---|
| `turnbull-correspondence-1718` | Stewart and Wood's transcription of the manuscripts (1718–1741) | none: the manuscripts are not open | none |
| `turnbull-religion-of-the-state-1723` | Stewart and Wood's transcription of AUL MS 3107/6/14 (c. 1723) | none | none |
| `turnbull-miracles-1739` | London: R. Willock, 1739, the third edition | ECCO film `bim_eighteenth-century_a-philosophical-enquiry-_turnbull-george_1739` | the second edition (1732), whose sheets of pp. 1–86 the third edition reissues: ECCO film `bim_eighteenth-century_a-philosophical-enquiry-_turnbull-george_1732`; the first edition (1731), `..._1731`, for the passages Turnbull kept |
| `turnbull-christianity-1732` | London: R. Willock, 1732 | ECCO film `bim_eighteenth-century_christianity-neither-fal_turnbull-george_1732` | none |
| `turnbull-impartial-enquiry-1740` | London: J. Roberts, 1740 | ECCO film `bim_eighteenth-century_an-impartial-enquiry-int_turnbull-george_1740` | none (the reissue of 1742 was not found) |
| `turnbull-three-dissertations-1740` | London: R. Dodsley, 1740 | ECCO film `bim_eighteenth-century_three-dissertations-one_turnbull-george_1740` | University of Michigan copy, Google scan `threedissertati00turngoog` |
| `turnbull-justin-1746` | London: S. Birt and B. Dod, 1746, the second edition | ECCO film `bim_eighteenth-century_the-history-of-the-world_justinus-marcus-junianu_1746` | the first edition, London: T. Harris, 1742, the same text: ECCO film `bim_eighteenth-century_justins-history-of-the-_justinus-marcus-junianu_1742` |
| `turnbull-ancient-painting-1740` | London: A. Millar, 1740 | Getty Research Institute copy, `gri_33125008696383` | none |

Liberty Fund's text is the base of every edition. For the prints it is the copy text Liberty Fund chose, the last edition Turnbull saw through the press or the only one (the Justin of 1746 is set as the edition of 1742: each page begins and ends with the same words; Liberty Fund prints the title of 1746). For the manuscripts it is the only witness open. The OLL XML serves as the transcription; the scans check it (step 2). No ECCO-TCP keyed text of any of these works exists (`work/tcp/TCP.csv`).

The cost of the choice: eight small editions in place of one; the letters and the treatise have no scan, so no check beyond reading and no page links; the theses are not in the collection.

## Witnesses

- Base: the Online Library of Liberty XML, title 2830 (`Turnbull_1640.xml`), from `oll-resources.s3.us-east-2.amazonaws.com/oll3/store/titles/2830/`, saved in `work/turnbull_life/oll/` with the PDF and the figures. The XML marks the original pagination (`<pb ed="orig">`), Turnbull's notes (symbols and letters), his marginal summaries (*Ancient Painting*, chapter VII) and the editors' notes (numbered).
- Check copies: the archive.org items in the table, their djvu OCR in `work/turnbull_life/ia/`.
- Left out: the editors' introduction, editorial principles, abbreviations, acknowledgments, notes on the texts, the half-titles of the pieces, the editors' notes, their bracketed additions to Turnbull's notes, the heads of the letters ("MS: …"), the bibliography and the index; the map of Aberdeen and the plates; the two graduation theses (above).

## Step 1: extraction (2026-12-22)

`tools/transcription/tel_data.py` reads the XML and writes `work/turnbull_life/<key>/data.json` for each edition (keys: cor, rs, mir, chr, imp, td, jus, pai) and `work/turnbull_life/report.json`.

- The XML nests its divisions wrongly: each letter holds the next. A listed division runs to the next listed one; a division left out ends the stream.
- Units: one paragraph each; a paragraph under 300 characters joins the next. Ids are division, chapter and paragraph (`P2.7.2`); a division without chapters has paragraph ids only (`E.42`). The letters are `L.<number>.<paragraph>`; the head of each letter (number, addressee, place, date and the manuscript's reference) is its title.
- Counts: correspondence 42 units, no notes; Religion of the State 17 units (essay 14, postscript 3); Miracles 160 units, 58 notes; Christianity 60 units, 12 notes; Impartial Enquiry 60 units, 39 notes; Three Dissertations 21 units, 8 notes; Justin 17 units, no notes; Ancient Painting 139 units, 38 notes, 55 side-notes on 51 units (joined by " · "). 516 units in all.
- Turnbull's notes are kept (marks *, †, ‡, § and letters). The editors' 335 numbered notes are left out, and 166 additions of theirs in square brackets inside Turnbull's notes are cut.
- The editors' angle brackets in the manuscripts are kept as printed: 33 in the letters, 37 in the essay. They mark letters and words the editors supply where the manuscript is damaged or the writer left them out. The one conjecture in square brackets in a letter's text, "[Utrecht]" in letter 8, is cut and kept in the title.
- Page breaks come from `<pb ed="orig">`. Each printed page is placed on its leaf of the scan by the words it shares with the leaf's OCR: Miracles 101 pages, Christianity 60 (pp. viii and 56 placed between their neighbours: the OCR is poor), Impartial Enquiry 64, Three Dissertations 20 (p. xii is blank), Justin 22, Ancient Painting 46 (the extract jumps from p. xxvi to p. 129). The essay's pages are the manuscript's, with no scan and no page link.
- 53 words divided by a hyphen at a page break are joined; the break follows the word.

## Step 2: QC (2026-12-22)

`tools/transcription/tel_qc.py` aligns each unit, text and notes, with the OCR of the base scan's leaves (long s read as s) and, where there is one, with a second copy. It lists the places where both copies agree against the text, the places where the OCR has a known word of like shape for a rare word of the text, and the places that differ in spelling only. It writes `work/turnbull_life/<key>/qc.json`.

| Edition | Words matched | Both copies against the text | Like-shaped words | Spelling only |
|---|---|---|---|---|
| Miracles | 0.892 | 54 | 6 | 7 |
| Christianity | 0.635 | 0 | 8 | 2 |
| Impartial Enquiry | 0.965 | 0 | 6 | 1 |
| Three Dissertations | 0.918 | 3 | 3 | 1 |
| Justin | 0.928 | 11 | 7 | 2 |
| Ancient Painting | 0.935 | 0 | 17 | 29 |

All were read. Almost all are OCR noise or the editors' silent corrections of misprints ("anologous", "whicch", "morse" for "more" on p. xxii of the Three Dissertations). The corrections are kept. The editors' ae and oe for æ and œ are kept. Read on the page images: Acts xviii. 30, "lower sort", "talk-ed", "scientifick" and "merus quidam quasi" stand in the print; the print heads Part III of the Miracles "PART II." on p. 39, and the editors' numbering is kept.

FIX in `tel_data.py`, each old string found once: 4 slips of the XML restored from the print.
- Impartial Enquiry E.19 "expressly" to "expresly"; E.23 "solicitude" to "sollicitude".
- Justin, title page, "M.DCC.LXVI." to "M.DCC.XLVI.".
- Ancient Painting, title page, "M.DDC.XL." to "M.DCC.XL.".

The letters and the essay have no witness beyond the editors' text.

## Step 3: build (2026-12-22)

`tools/transcription/tel_edition.py` writes the eight `edition.json` files (divisions, citation forms, page links, the witness and transcription notes). `tools/convert_turnbull_life.py` writes `text.json`, the reuse tables, the provenance and the catalogue entries. `node tools/check_edition.js` prints OK for all eight. `node tools/check_links.js` reports no problem in these editions beyond the missing changelogs, now written.

## Step 4: reuse (2026-12-22)

`tools/transcription/tel_reuse.py` screens the eight editions against every edition of the collection, the Latin of Cicero and Seneca and the French corpora GRO24, PUF34 and DEV56 (content-word 4-grams, then word alignment; runs of four words or more). 423 candidates were read with both passages (Claude Opus). The verdict is in the script's header. A table goes from the later text to the earlier.

Kept, 63 rows:
- Ancient Painting: Cicero 49 (*De oratore*, *Orator*, *Partitiones oratoriae*, *De finibus*, *Tusculanae disputationes*, *De natura deorum*, *De senectute*, *De officiis*, *De legibus*, *Lucullus*); Hutcheson's *Passions* (1728) 1, the phrase "the various natural Principles or natural Dispositions of Mankind" from its preface.
- Three Dissertations: Cicero 5 (*In Verrem* 2.4, *Pro Archia* 16); the *Ancient Painting* 1, the plea for ancient art as a help to read the poets. The preface says the print of Augustus "is already publish'd in my Treatise on Ancient Painting".
- Christianity: Cicero 1 (*Tusculanae disputationes* 3.2); the Miracles 1 (E.15 names the Philosophical Enquiry).
- Miracles: Cicero 1 (*De senectute* 85).
- Justin: Cicero 1 (*De officiis* 1.62).
- Impartial Enquiry: the Miracles 2 (E.42, the fig-tree and the swine); the Principles 1 (E.29, a paraphrase of Matthew 5.46–48). Both appeared in 1740; which came first is not known.

The catalogue entries of the Miracles and the Justin carry `first` (1731, 1742): the heritage graph places them by it. The rows to the Miracles name the edition of 1731 and the third edition of 1739. The Latin Library numbers the paragraphs of *De legibus*; its "1 § 56", "2 § 5" and "2 § 8" are given as 1.22, 2.2 and 2.4.

Dropped: Bible wording, set phrases, quotations of a third text found in both texts (Persius, Pope, Newton, Addison, Longinus, Cicero quoted also by later authors), the Impartial Enquiry E.55–56 and the Principles C3.6.38–42, which both abridge James Foster's sermon, and rows towards later texts.

Not written: rows from the Principles (1740) to the Miracles and the Ancient Painting, which it repeats. They belong to `turnbull-principles-1740`. The 12 runs are in `work/turnbull_life/reuse/principles_suggested.json` (`tel_reuse.py --suggest`).

## Step 5: batches for the readers (2026-12-22)

- Slips: `tools/transcription/tel_slips.py` writes `work/turnbull_life/slips/batch_01.json` to `batch_19.json`, 510 units (the title pages left out), about 40,000 characters each. A unit id is `<key>:<unit>`; the notes are under `notes` (`n0` …, `m` for the side-notes). Prompt: `tools/transcription/SLIPS_PROMPT_TEL.md`.
- Glosses: `sys_gloss.py batches work/turnbull_life/gloss/found/<key> --ed <id>` found 309 runs. `tools/transcription/tel_gloss.py` joins the Latin runs the finder cut inside one quotation and applies the hand edits of `tel_gloss_edits.py`: names, book titles and French dropped, cut runs completed, the mottoes of three title pages and two missed quotations added. 96 runs in 9 batches: `work/turnbull_life/gloss/<key>/in/gNNN.txt` (cor 3 runs, rs 1, mir 10, chr 3, imp 3, td 13, jus 3, pai 60 in two batches). Prompt: `tools/transcription/GLOSS_PROMPT_TEL.md`. Merge: `sys_gloss.py merge work/turnbull_life/gloss/<key> <date> --ed <id>`.

## Step 6: slips of the XML (2026-12-22)

Two readings of the 19 batches (`SLIPS_PROMPT_TEL.md`): first by Claude Sonnet (15 proposals), then by Claude Opus (19 proposals, 18 marked unsure). Each proposal in a print was read on the page image: the line is cut from the archive.org leaf by the OCR's word boxes. The one proposal in the letters was read in Liberty Fund's printed text (the OLL PDF). A proposal is taken only where the print reads so. The two "joined" proposals ("rationeillas", "GODwould") stand inside a line of the XML, not at a paragraph or verse break.

Corrected, 14 (FIX in `tel_data.py`, 18 in all):
- Miracles: "rationeillas" to "ratione illas" (P1.0.4, the Latin of Polybius in a note); "talk" to "task" (P1.2.2); "Mark xiii. II" to "11" (P2.5.2, note); "GODwould" to "GOD would" (Q.3.1).
- Impartial Enquiry: "favours" to "savours" (E.6, E.48: the print has the long s). The Greek of the note to E.13, "ὰνἁςαςις", to "ἀνάστασις" (the print has the στ ligature).
- Ancient Painting: "sounded" to "founded" (Ep.6); "the manner which" to "the manner in which" (C7.14); "not withstanding" to "notwithstanding" (C7.47: the print divides the word at a line end); "the Men arraign" to "that Men arraign" (C7.47). In the notes: "progresslus" to "progressus" (C7.23), "Aesluat" to "Aestuat" (C7.36), the Greek "ὐϕέλεια" to "ἀϕέλεια" (C7.38).
- Sources of these: the slips readers 10; the three Latin non-words seen while the gloss runs were read in step 5 ("rationeillas", also proposed by Claude Sonnet, "progresslus", "Aesluat"); the two Greek words flagged in the notes of the gloss readers.

Not taken, 24:
- The print reads so. Miracles: "sufficent", "obsure", "forciby", "Disperates", "Werinfelsius", "exemplified, Or". Christianity: "intirely very ignorant", "recover man out of their", "proves to be so". Impartial Enquiry: "wordly", "seting", "husbandman", "adapted", "preaches", "equal for it". Three Dissertations: "suitted" (p. iii ends "suit-", p. iv begins "ted"), "owe". Justin: "gew gaws", "hands of Laconia", "rendered capable". Ancient Painting: "En fin" (a French quotation).
- Ancient Painting, side-note to C7.76: the print repeats a syllable across the line ("consi-|sidered"). Kept as printed.
- Justin, Disc.5, "over clouds": the print has a dot between the words, smaller than a hyphen. Kept as two words.
- Letter 16, "other wise": Liberty Fund's printed text reads so.

The gloss readers' other notes were read too: "tubos" for Cicero's "Nilos" (C7.76) and "animi adversionem" (Three Dissertations, Pref.11) stand in the print. Kept.

## Step 7: glosses (2026-12-22)

- 96 runs, read by Claude Sonnet (`GLOSS_PROMPT_TEL.md`). Each run has an answer with a translation in `work/turnbull_life/gloss/<key>/out/`; none is missing or skipped.
- `tel_gloss.py --refresh` places the runs again on the corrected text, keeping their ids: 11 runs moved (Miracles 2, Impartial Enquiry 1, Ancient Painting 8).
- Merge per edition: `sys_gloss.py merge work/turnbull_life/gloss/<key> 2026-12-22 --ed <id>`. Kept 96: Latin 86, Greek 10. Correspondence 3, Religion of the State 1, Miracles 10, Christianity 3, Impartial Enquiry 3, Three Dissertations 13, Justin 3, Ancient Painting 60.
- The merge keeps a reader's source only where its first word stands next to the run. It dropped 35, because Turnbull abbreviates the author ("Cic.", "HOR.", "PERS.", "Per:") or names him once for several quotations. `convert_turnbull_life.py` (`gloss_sources`) puts a source back where the author's name or its first three letters stand in the same text or note, or a word of the title stands next to the run: 35 put back. It cuts from a reader's note a sentence that quotes a reading since corrected (3 notes: E.13, C7.36, C7.38). Where an edition's glosses stand in the text only, the layer's description says so.
- Every gloss and every reuse row was compared with its text after the corrections: 96 glosses and 63 rows match.
- The converter adds the layer entry `glosses` ("Translations", on by default) to each `edition.json`; its tooltip names the languages present.

## Step 8: checks (2026-12-23)

- `node tools/check_edition.js` prints OK for all eight.
- `node tools/check_links.js`: OK, 196 tables, 18,012 rows, 6,284 link targets opened in the viewer.
- Screenshot of the Ancient Painting at C7.36: the Translations list follows the paragraph's notes, with the sources.

## Checklist

- [x] 0. Shape and base: eight editions; the theses left out
- [x] 1. Extraction from the XML
- [x] 2. QC against the scans; FIX
- [x] 3. Build and checks
- [x] 4. Reuse passes
- [x] 5. Batches for the slips and glosses readings
- [x] 6. Slips checked against the scans and added to FIX
- [x] 7. Glosses merged; layers entry
- [x] 8. Changelog 1.0, catalogue, checks

