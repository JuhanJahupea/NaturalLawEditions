# Plan: Mackintosh, *On the State of France in 1815* (Edinburgh Review, February 1815)

Rank 39 of `docs/NLEC_PLAN.md`, series no. 19. Liberty Fund prints the piece in James Mackintosh, *Vindiciae Gallicae and Other Writings on the French Revolution*, ed. Donald Winch (Indianapolis: Liberty Fund, 2006): the text of the *Miscellaneous Works* (1846), under the title the Works give it, and the end of the article from the *Edinburgh Review* as an appendix. The reasons for one edition for each of the four writings of the volume are in `editions/mackintosh-vindiciae-1791/provenance/PLAN.md`.

## Step 0: the base (2026-12-22)

Editions: the *Edinburgh Review*, vol. 24, no. 48 (February 1815), art. XIV, pp. 505 to 537, unsigned: a review of tracts by Benjamin Constant, John Scott's *A Visit to Paris in 1814* and Morris Birkbeck's *Notes on a Journey through France*. The *Miscellaneous Works* (1846) reprint part of it under the title "On the State of France in 1815". The son cut the quotations from Birkbeck and Scott and the Review's comments on them, dropped four clauses, and restyled the punctuation.

Options:

1. The *Miscellaneous Works* (1846) in Winch's text. Not chosen: the son's cuts and restyling are not Mackintosh's text of 1815.
2. The *Edinburgh Review* (1815), from pp. 518 to 537, the stretch Winch prints. Chosen. It is the text Mackintosh published. Winch's text, collated with two copies of the Review, gives it with few readings left to the images.
3. The whole article, pp. 505 to 537. Not chosen: Liberty Fund prints from p. 518 on. The opening pages review Constant's tracts and are not in the volume.

The cost of the choice: the title is the Works' title, not the Review's (the Review heads the article with the titles of the books reviewed). The text is Winch's keying corrected at 174 places; a reading the collation did not catch stands as Winch keyed it.

## Witnesses

- Base: Winch's text in the Online Library of Liberty XML, title 1665 (`Mackintosh_1301.xml`), saved in `work/mackintosh/oll/`: the Works' text (div 045) and the end of the article from the Review (div 046).
- The *Edinburgh Review*, two copies: the University of Toronto copy of vol. 24, archive.org `edinburghreviewo24londuoft` (page links); the microfilm copy of no. 48, `sim_edinburgh-review-critical-journal_1815-02_24_48`. Djvu OCR of both in `work/mackintosh/ia/`; page images read in `work/mackintosh/img/`.
- The *Miscellaneous Works* (`miscellaneouswor01mackuoft` to `03`): seen, not used.
- Left out: Winch's introduction and notes (10, arabic numbers), his additions in square brackets and the index.

## Units

- One division (F), by paragraph; a paragraph under 300 characters joins the next. The Works' text and Winch's appendix run on as the Review prints them.
- 38 units. 2 notes of the Review, both in the restored passage.

## Step 1: extraction and QC (2026-12-22)

- `tools/transcription/mvg_data.py sf` reads the XML. Each leaf of the Toronto copy is placed in the text by its first words (20 leaves, pp. 518 to 537).
- Collation (`tools/transcription/mvg_collate.py sf`): Winch's text against the OCR of both copies of the Review, word by word. 157 places where both copies agree against Winch were read on the page images and corrected (punctuation, capitals, "Mr" for "Mr.", words). One place is left: "THE ARMY!" in small capitals.
- By hand, on the page images: 17 more corrections. The clauses the Works drop are put back ("Wherever it is not the companion of democracy, it naturally tends to produce despotism"; "But all gentlemen renounced them on their own part, and laughed at them in others"; "The King of France could not be restored"; "the contemptible folly of some powers in their internal administration, and by the detestable"). The Review's spellings and italics are restored ("Prince of Benevente", "M. Candolles", "one-fifth").
- The passage the Works leave out (pp. 519 to 522: the quotations from Birkbeck and Scott, the Review's comments, a line of verse from *King John* and two notes) is put back from the page images after the paragraph that ends "of high value." Unsure: "pains-taking", divided at the end of a page.
- QC (`tools/transcription/mvg_qc.py sf`): after the corrections, no place where both copies agree against the text; 10 figures and 2 spellings, all OCR noise.

## Step 2: build (2026-12-22)

- `tools/transcription/mvg_edition.py sf` writes `edition.json`; `tools/convert_mackintosh.py sf` writes `text.json` and the catalogue entry.
- `node tools/check_edition.js mackintosh-state-of-france-1815 work/mackintosh/sf/data.json`: OK. Screenshot of F.3 with its notes.

## Step 3: reuse (2026-12-23)

- `tools/transcription/mvg_reuse.py sf` (the screen of `editions/mackintosh-vindiciae-1791/provenance/PLAN.md`, step 3): no candidate. No reuse table.

## Step 4: slips reading (2026-12-23)

- 2 batches, `work/mackintosh/sf/slips/batch_01.json` and `batch_02.json` (`tools/transcription/mvg_slips.py`). Prompt: `tools/transcription/SLIPS_PROMPT_MVG.md`.
- Two readings: Claude Sonnet (2 proposals), then Claude Opus (none).
- Rejected 2: both copies of the Review read as the text ("corveés", F.6; "with most rigour and spirit", F.34).

## Step 5: glosses

- `sys_gloss.py` finds no Latin or Greek, and no French quotation was found. No gloss layer.

## Step 6: checks (2026-12-23)

- `node tools/check_edition.js mackintosh-state-of-france-1815 work/mackintosh/sf/data.json`: OK. `node tools/check_links.js`: OK.

## Step 7: second reading of the restored passage; the notes collated (2026-12-24)

The triage job J09 (`work/open_problems/TRIAGE.md`). No change to the text; the version stays 1.0.

- `tools/transcription/mvg_sf_read.py`: the passage of pp. 519 to 522 (SF_INSERT in `mvg_data.py`) read again by Claude Opus on the crops of both copies of the Review, the Toronto copy and the microfilm (`sim_edinburgh-review-critical-journal_1815-02_24_48`, leaves 246 to 249, `work/mackintosh/dl_sf/`). Prompt: `tools/transcription/SF_READ_PROMPT_MVG.md`. Output `work/mackintosh/sfread/out.json`. No difference of wording. "KING JOHN." is set in small capitals, given as capitals.
- Hyphens: "self-willed", "game-laws", "dark-visaged", "over-clouded" and "broken-up" stand inside lines, as the text has them. "pains-taking", "poor-rates", "inasmuch" and "therefore" occur only divided at a line or page end, so the print does not settle them. The text keeps "pains-taking" (KEEPHY) and "poor-rates" with the hyphen, "inasmuch" and "therefore" closed up.
- The collation (`mvg_collate.py sf`) read the OCR lines with the pattern `<LINE>` and so missed the notes, which the OCR marks `<LINE x-struct="caption">`. With every line read, both notes align with both copies (133 and 135, 50 and 64 shared 4-grams); no place in them where both copies agree against the text. The run proposes 2 places, both in the text and read before: "pains-taking" (the OCR reads "taking" after the page break) and "THE ARMY!" in small capitals.
- `node tools/check_edition.js mackintosh-state-of-france-1815 work/mackintosh/sf/data.json`: OK.

## Step 8: the Miscellaneous Works (1846) as a layer (2026-12-30)

Job 22 of `docs/handoff-open-problems/CHANGES_LAYERS.md`: the text Liberty Fund prints, against this one.

- `tools/transcription/mkw_1846.py collate sf`: Winch's keyed text of 1846 (div 045; div 046, his appendix, is the end of the article, which 1846 leaves out) aligned with this text word by word, as for the Discourse (`editions/mackintosh-discourse-1799/provenance/PLAN.md`, step 8). 48 places.
- The OCR of the 1846 scan (`miscellaneouswor03mackuoft`, vol. III, pp. 185 to 202) confirms every place. Each paragraph 1846 leaves out is one item: the extracts from Birkbeck's *Notes on a Journey through France* and the comment on them (F.3 to F.9, with "to return" of F.10 a separate item), and the end of the article (F.32 to F.38).
- Check by Claude Opus on crops of the 1846 pages (the round of the Discourse): a sample of 9 items, none wrong; the slip of Winch's at F.29 (the print reads "they"); the misprint "desposed" (F.14). Both ends of the cuts read on the page images: p. 186 reads "of high value." and then "But whatever may have been the benefits conferred"; p. 202 ends with "regular government." and blank paper, and the next leaf is the half-title of "On the Right of Parliamentary Suffrage".
- Result: 44 items (14 changed, 20 dropped, 10 added). Left out: the misprint "desposed" (F.14) and the slip "then" (F.29). The editor's note of 1846 ("From the Edinburgh Review ... — ED.") stays out.
- `mkw_1846.py write sf` writes the layer, its marks in `data.json` and the version; `tools/convert_mackintosh.py` reads the marks back and asserts they match the layer.
- Build order: `mvg_data.py sf work/mackintosh/sf`; `mvg_qc.py sf`; `mvg_edition.py sf work/mackintosh/sf/data.json`; `mkw_1846.py write sf`; `tools/convert_mackintosh.py sf work/mackintosh/sf/data.json`.
- `node tools/check_edition.js mackintosh-state-of-france-1815 work/mackintosh/sf/data.json`: OK. `node tools/check_links.js`: OK. Screenshot of F.15 with the layer on, no page errors.

## Checklist

- [x] 0. Witness: base debate (Review, Works), two copies of the Review
- [x] 1. Extraction from the XML; collation with two copies; restored passages
- [x] 2. Units, ids, page breaks on the Toronto copy
- [x] 3. Sources
- [x] 4. Reuse passes (none found)
- [x] 5. Slips reading
- [x] 6. Glosses
- [x] 7. Changelog, catalogue, checks
- [x] 8. The Miscellaneous Works (1846): the layer "1846 Works" (version 1.1)
