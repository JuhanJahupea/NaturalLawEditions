# Plan: Mackintosh, *A Discourse on the Study of the Law of Nature and Nations* (2nd ed., London 1799)

Rank 39 of `docs/NLEC_PLAN.md`, series no. 19. Liberty Fund prints the Discourse in James Mackintosh, *Vindiciae Gallicae and Other Writings on the French Revolution*, ed. Donald Winch (Indianapolis: Liberty Fund, 2006), from the *Miscellaneous Works* (1846), with notes from the third edition of 1800, and the extracts from the lectures that the *Memoirs* (1836) print. The reasons for one edition for each of the four writings of the volume are in `editions/mackintosh-vindiciae-1791/provenance/PLAN.md`.

## Step 0: the base (2026-12-22)

Editions: the first and the second (London: Cadell and Davies, 1799); the third, "corrected and enlarged" (1800); Henry Goode's reprint (London 1828); the *Miscellaneous Works*, ed. Robert James Mackintosh (London 1846), whose text the son revised. Winch prints the text of 1846 and gives in his notes the passages of 1800 that 1846 lacks ("omitted in son's edition").

What the copies show: the third edition (1800) rewords many sentences of 1799 ("add" to "give", "furnish" to "afford", "commence the undertaking" to "begin the course of lectures", "regulations" to "laws") and adds notes. The reprint of 1828 and the Works of 1846 follow the wording of 1799. Every passage Winch quotes as "omitted in son's edition" is an addition of 1800.

Options:

1. The *Miscellaneous Works* (1846) in Winch's text. Not chosen: the son revised it; it is neither Mackintosh's text of 1799 nor of 1800.
2. The third edition (1800). Not chosen: one copy only (an ECCO film with poor OCR, `bim_eighteenth-century_a-discourse-on-the-study_mackintosh-james-sir_1800`), no keyed text, and Liberty Fund does not print it.
3. The second edition (1799), from the keyed reprint of 1828 corrected on two copies of 1799. Chosen. It is the wording Liberty Fund prints (less the son's changes). A keyed text exists (Project Gutenberg 29372, Goode's reprint of 1828) and two scanned copies of 1799 to correct it on.

The cost of the choice: the rewording of 1800 is not recorded. The notes and passages that 1800 adds are given as the layer "1800 edition", from Winch's quotations of them; their wording was checked against the 1800 film's OCR only.

## Witnesses

- Base: the keyed text of Goode's reprint (London 1828), Project Gutenberg no. 29372 (`work/mackintosh/ia/gut29372.txt`), corrected to 1799.
- The second edition, two copies: Queen's University (Kingston), CIHM microfiche 46536, archive.org `cihm_46536` (page links; every page); the University of Michigan copy, `adiscourseonstu01mackgoog` (lacks pp. 10, 11 and 68). Djvu OCR of both in `work/mackintosh/ia/`.
- The third edition (1800): the ECCO film `bim_eighteenth-century_a-discourse-on-the-study_mackintosh-james-sir_1800`, used for the layer.
- Winch's text of 1846 in the Online Library of Liberty XML, title 1665 (`Mackintosh_1301.xml`), used as a third witness in the QC and for his notes on 1800.
- The extracts from the lectures: Winch's text of the *Memoirs of the Life of Sir James Mackintosh*, vol. I (London 1836), pp. 111 to 122, checked against the University of Toronto copy (`memoirsoflifeofr01mackuoft`, page links) and the New York Public Library copy (`memoirslifesirj02mackgoog`).
- Other copies seen: `cihm_46040`, `cihm_47271`, `discourseonstud00mack`, the ECCO film `bim_eighteenth-century_a-discourse-on-the-study_mackintosh-james-sir_1799`, `cihm_42640` (1828), `adiscourseonstu02mackgoog` and `adiscourseonstu03mackgoog` (later reprints), the *Miscellaneous Works* (`miscellaneouswor01mackuoft` to `03`).
- ECCO-TCP: no keyed text of Mackintosh.
- Left out: Winch's introduction and notes (35, arabic numbers), his additions in square brackets (46 in the notes) and the index. Two brackets of the editor of the *Memoirs* in the lectures are kept ("[of one grand]", "[my theory of]").

## Units

- The title page of 1799 (Tit, read from the two copies; the XML has none), the Discourse by paragraph (D), the extracts from the lectures by paragraph (Lec). A paragraph under 300 characters joins the next.
- 60 units: Tit 1, D 49, Lec 10. 33 notes of Mackintosh. The note marks \*, †, ‡ run anew on each page, as in 1799.

## Step 1: extraction and QC (2026-12-22)

- `tools/transcription/mvg_data.py ds` takes the Discourse from the keyed text of 1828 and the lectures from Winch's XML. Each leaf of the Queen's copy is placed in the text by its first words (68 leaves; one by the Michigan copy). The pages of the Memoirs come from Winch's page breaks (12 pages).
- QC (`tools/transcription/mvg_qc.py ds`): each unit and note aligned word by word with the OCR of both copies of 1799 and with Winch. Lists: 5 places where both copies agree against the text (4 "shall" read "hall" by both OCRs; D.45, where both copies print "than" for "that": a misprint, and the text keeps "that"), 13 stretches not found, 33 figures, 6 spellings. All were read.
- Corrections of the keyed text to 1799 (FIX in `mvg_data.py`): 112 (and 2 from the slips reading, step 4), each read on the page images of the Queen's copy. Punctuation where both copies agree against 1828: 31. Words: 7. Capitals: 5. The notes, read whole on the images: 53. Latin and French in the text: 10. The lectures, where both copies of the Memoirs agree against Winch: 6. Spellings of 1828 that 1799 does not use: 9 kinds ("civilised" to "civilized", "shew" to "show"; RESPELL in `mvg_data.py`).
- Two words the print divides at the end of a page are joined, with the page break inside.

## Step 2: build (2026-12-22)

- `tools/transcription/mvg_edition.py ds` writes `edition.json`; `tools/convert_mackintosh.py ds` writes `text.json`, the layer, the reuse tables and the catalogue entry.
- Layer "1800 edition" (`tools/transcription/mvg_variants.py`): Winch's notes 2, 3, 4, 7, 10, 12, 13, 17, 18, 19, 22, 23, 26, 27 and 28 quote the additions of 1800. 15 items, all placed on the clause before Winch's mark. Share of each quotation's word pairs found in the 1800 film's OCR: 0.40 to 0.96 (notes 4 and 12 at 0.40, where the OCR is poor).
- `node tools/check_edition.js mackintosh-discourse-1799 work/mackintosh/ds/data.json`: OK. Screenshot of D.7 with the layer on.

## Step 3: reuse (2026-12-23)

- `tools/transcription/mvg_reuse.py ds` (the screen of `editions/mackintosh-vindiciae-1791/provenance/PLAN.md`, step 3, with Justinian and Montesquieu). 61 candidates, every one read by Claude Opus. Kept 16:
  - Cicero, 9 rows: *Pro Balbo* 15, *De inventione* 1.3, *De re publica* 2.70 and 3.33, *Tusculanae disputationes* 4.5, *De officiis* 1.36, *De legibus* 1.17 (twice) and 1.25. Mackintosh cites each.
  - The Digest, 2 rows: D. 1.1.1.3 (Ulpian) and D. 1.1.9 (Gaius), cited "D. 1. 1. 1. 3." and "D. 1. 1. 9.".
  - Montesquieu, *De l'esprit des loix*, 3 rows: I.3 (D.41, D.42) and V.14 (D.32 note), cited by book and chapter.
  - Burke, *Reflections* (1790), 2 rows: pp. 141 and 230 (D.36, D.49), quoted as Burke's.
- Dropped: the Institutes, which repeat the Digest that Mackintosh cites; the same Latin as Grotius, Suarez, Cumberland, Pufendorf, Carmichael, Culverwell, Heineccius, Turnbull, Burlamaqui and Vattel quote it; Horace, *Satires* 1.3 (D.24), not in the collection's Latin; set phrases.

## Step 4: slips reading (2026-12-23)

- 3 batches, `work/mackintosh/ds/slips/batch_01.json` to `batch_03.json` (`tools/transcription/mvg_slips.py`). Prompt: `tools/transcription/SLIPS_PROMPT_MVG.md`.
- Two readings: Claude Sonnet (3 proposals), then Claude Opus (2). Each checked on the page images of both copies of 1799, or of the Memoirs.
- Accepted 2: the closing quotation mark after "subjects." (D.32; the text had an opening mark before "Such", where both copies close the quotation); "only take to pieces" (Lec.2; Winch has "only to take", both copies of the Memoirs "only take").
- Rejected 3: "id que" (D.4 note: both copies print "id" at the end of a line and "que" at the start of the next, without a hyphen); "MISERIER" (D.27 note, Lucretius, as both copies print it); "the intention of the ship" (Lec.7: both copies of the Memoirs; Bacon wrote "invention").
- Corrections now 114 (FIX in `mvg_data.py`) and 9 spellings.

## Step 5: glosses (2026-12-23)

- `sys_gloss.py batches work/mackintosh/ds/gloss --ed mackintosh-discourse-1799`, then `tools/transcription/mvg_gloss_prep.py ds`. 30 runs (22 Latin, 6 French, 2 Greek), one batch. Prompt: `tools/transcription/GLOSS_PROMPT_MVG.md`.
- Translated by Claude Sonnet, 30 of 30. `sys_gloss.py merge work/mackintosh/ds/gloss 2026-12-23 --ed mackintosh-discourse-1799` writes `layers/glosses.json`: 30 glosses, 12 with a source that the context names; 7 sources dropped because the context does not name them.
- `tools/transcription/mvg_gloss_check.py ds`: every gloss and reuse row stands on its words.

## Step 6: checks (2026-12-23)

- `node tools/check_edition.js mackintosh-discourse-1799 work/mackintosh/ds/data.json`: OK. `node tools/check_links.js`: OK. Screenshots of D.4 (Cicero and Digest rows) and D.27 (glosses), no page errors.

## Checklist

- [x] 0. Witness: base debate (1799, 1800, 1846), two copies of 1799
- [x] 1. Extraction from the keyed text and the XML; QC against two copies and Winch; corrections
- [x] 2. Units, ids, title page, page breaks on the Queen's copy; layer of 1800
- [x] 3. Sources
- [x] 4. Reuse passes
- [x] 5. Slips reading
- [x] 6. Glosses
- [x] 7. Changelog, catalogue, checks
