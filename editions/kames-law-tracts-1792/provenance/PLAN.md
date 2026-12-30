# Plan: Kames, *Historical Law-Tracts* (4th ed., Edinburgh 1792)

Rank 33 of `docs/NLEC_PLAN.md`, series no. 40. Liberty Fund prints: Henry Home, Lord Kames, *Historical Law-Tracts*, The Fourth Edition with Additions and Corrections, ed. James A. Harris (Indianapolis: Liberty Fund, 2019). One edition of the collection, `kames-law-tracts-1792`:

| Siglum | Text | Imprint | Copy |
|---|---|---|---|
| KLT92 | *Historical Law-Tracts*, 4th ed., "with additions and corrections" | Edinburgh: printed for T. Cadell, London; and Bell & Bradfute, and W. Creech, Edinburgh, 1792 | ECCO film on archive.org `bim_eighteenth-century_historical-law-tracts_kames-henry-home-lord_1792`, 506 leaves (page links, OCR for the QC) |
| KLT61 | the same, 2nd ed. | Edinburgh: A. Kincaid, for A. Millar, London; and A. Kincaid and J. Bell, Edinburgh, 1761 | Boston Public Library (John Adams Library), archive.org `historicallawtra00kame`, 488 leaves (OCR for the QC) |
| KLT58 | the same, 1st ed., 2 vols. | Edinburgh: printed for A. Millar, London; and A. Kincaid and J. Bell, Edinburgh, 1758 | ECCO-TCP keyed texts K057665.001 and K057665.002 (CC0); ECCO films `bim_eighteenth-century_historical-law-tracts-_home-henry-lord-kames_1758_1` and `_2` |

## Step 0: the base (2026-12-22)

Editions: Edinburgh 1758 (2 vols.), 1761 (2nd ed., one volume), 1776 (3rd ed., "with additions and corrections"), 1792 (4th ed., "with additions and corrections", ten years after Kames's death in 1782). Harris: the 1792 edition "incorporates Kames's final alterations"; 1758 and 1761 are mostly identical, as are 1776 and 1792. The table of contents was added in 1776. In 1758 and 1761 the title of every tract but the fourteenth begins "History of".

The handoff of this rank said that the OLL XML was not in the S3 key list. It is there: title 2793, `Kames_1676.xml` (2019-05-14), with the PDF `Kames_Law Tracts_linked PDF.pdf`. The XML marks the 1792 page breaks (`<pb ed="orig">`, pp. iv–xiv and 1–487).

Options:

1. Edinburgh 1758 from the ECCO-TCP keyed text. The row of `docs/NLEC_PLAN.md` named 1758. A clean CC0 text of the first edition, with its own page breaks. Not chosen: Liberty Fund prints 1792, and 1758 lacks the revisions of 1776 and 1792 (new paragraphs and notes, rewritten passages, the table of contents, the letter of slains in the appendix).
2. Edinburgh 1792 in Harris's text (OLL XML). Chosen. It is Liberty Fund's copy text and the last revision. The XML keeps Kames's notes and the 1792 page breaks. Harris's notes that report the readings of 1758, 1761 and 1776 become the variants layer, as Moran's appendix did for rank 27. A scan of 1792 exists (the ECCO film), so the edition has page links and the XML can be read against the OCR of the same edition.
3. Edinburgh 1792 from the OCR of the film, with a reading pass. Not needed: the XML is a keyed text of the same edition, and the OCR serves as its check.

The cost of the choice: Harris reports the major differences only, not every change; the 1776 edition is not on archive.org, so his 1776 readings cannot be checked; the QC against 1758 and 1761 finds slips only where Kames did not revise, and the QC against the 1792 OCR is limited by the OCR (long s, broken letters of a film).

The edition id is `kames-law-tracts-1792`.

## Witnesses

- Base: Harris's text in the Online Library of Liberty XML, title 2793 (`Kames_1676.xml`), from `oll-resources.s3.us-east-2.amazonaws.com/oll3/store/titles/2793/`, saved in `work/kames_tracts/oll/` with the PDF and the table of contents (`Kames_1676_toc.json`).
- Check texts: 1792 in the djvu OCR of the ECCO film; 1761 in the djvu OCR of the Boston copy; 1758 in the keyed text of ECCO-TCP. All in `work/kames_tracts/ia/` and `work/kames_tracts/tcp/`.
- Left out: Harris's introduction, editorial principles, acknowledgments, the explanatory notes (arabic numbers) and his additions in double square brackets in Kames's notes, the glossary, bibliography and index; Liberty Fund's frontispiece.
- Not kept: the 1792 table of contents (film leaves 14–15). The XML does not have it. The edition's contents panel serves.

## Units

- Books: the title page (`Tit`), the preface (`Pref`), Tracts I–XIV (`T1`–`T14`), the Appendix (`App`, its eleven Numbers as chapters). Ids: `T7.29` is Tract VII, paragraph 29; `App.9.2` is Number IX of the appendix, paragraph 2.
- A paragraph under 300 characters joins the next. Verse, letters and the lines of a table (the assize of 1481 in Number VI) stay in their unit, with a line break.
- 486 units: title page 1, preface 9, Tracts 461 (65, 21, 57, 33, 22, 23, 67, 17, 21, 24, 21, 40, 16, 26), appendix 23.
- 362 notes of Kames: the marked notes (*, †, ‡, ‖, §, ¶, **) and the numbered notes, (1), (2) and so on. Harris's notes are left out, except those on the earlier editions (the variants layer).
- Note nt176 (Tract III) has a passage in single square brackets. They are Kames's: 1758 has the same brackets. Kept.

## Step 1: extraction (2026-12-22)

`tools/transcription/klt_data.py` reads the XML. The 1792 page breaks are Harris's `<pb ed="orig">`: pp. iii–xiv and 1–487; with the title page, 500 pages. Each page is placed on its leaf of the film by word pairs shared with the djvu OCR of the leaf. Leaf steps other than one: xiv to 1 (the two leaves of contents between) and 21 to 22 (the film has pp. 20 and 21 twice, leaves 35–38; the page images were read). Page 318 has a weak OCR match and is placed between its neighbours. A word hyphenated across a page is joined and the break moves after it (106 words). The space the XML leaves before a note reference is dropped before punctuation (34 places).

Harris's notes: 47 report readings of 1758, 1761 or 1776 and make the variants layer, 48 are explanatory and are dropped. 73 additions of his in double square brackets inside Kames's notes are cut; where they state that a note or a quotation was added in 1776 or 1792, they make a whole-note item of the layer. The layer has 55 items: 23 other readings of 1758 and 1761; 16 passages found in 1758 and 1761 only and 1 in 1758 only; 9 passages added in 1776, one of them Number I of the appendix (the letter of slains; the appendix of 1758 begins with the seisin, Number II here); 4 notes added in 1776 and 1 in 1792; 1 note found in 1758 and 1761 only. 54 are placed. T3~8 (a note of 1758 and 1761 on the coins of a Roman emperor) has no call Harris names in the 1792 text; it is listed, not placed.

Kames's cross-references: Harris gives the pages of his own edition. The heads of the eleven Numbers of the appendix ("referred to p. ...") and the note "See p. 20" of Tract VIII take the 1792 page numbers, read in the page images (leaves 36 and 474–502).

## Step 2: QC (2026-12-22)

`tools/transcription/klt_qc.py` aligns each unit's text, and its notes apart, with the 1792 OCR, the 1761 OCR and the 1758 keyed text (5-word anchors, then difflib; long s folded). It lists the places where the 1792 OCR agrees with 1761 or 1758 against the XML, and the places where the 1792 OCR alone differs. Mean match, text: 1792 0.913 (2 units under 0.5: T11.19, a table, and App.6.1, the assize list), 1761 0.859, 1758 0.951 (6 under 0.5, all passages added in 1776). Notes: 1792 0.72, 1761 0.56, 1758 0.83 (the OCR of footnotes is weaker).

First run: 90 places where the 1792 OCR agrees with an earlier edition against the XML (70 not of 1761 alone), and 37 where it alone differs. Each was read in the OCR lines and, where needed, in the page images. After the corrections: 30 and 26. The 30 are OCR noise of 1761, and five hyphens at a line end of the source where 1792 and the earlier text can be read either way: "paterfamilias" (T3.18), "withheld" (T6.2), "birth-right" (T6.6), "market-cross" (T7.35, note), "jury-trial" (T7.59). Kept as Harris prints them. The 26 are errors of the 1792 OCR.

Harris's quotations of 1758 and 1761 in his notes: 38 checked against the keyed 1758 text, mean match 0.982. Two slips of his corrected ("pretentions", "orextents"). The lowest, T3~8 (0.64), quotes 1761 where 1758 differs.

`tools/transcription/klt_slips.py` screens the text for words run together and words unknown to 1758, the 1792 and 1761 OCR and the English editions of the collection. 19 more slips found, all words run together. Left: 4 joined forms and 24 unknown words, all right (proper names, Latin, Scots).

Corrections (`FIX` in `klt_data.py`): 112, each read in the 1792 OCR and in 1758 or 1761. 111 are slips of the XML: words run together (most, in English and in the Latin and Scots of the appendix), hyphens kept from a line end of Harris's source or lost ("dis-approbation", "man-slaughter", "justice-airs"), and wrong words ("constructed" for "construed" T6.13, "The said defenders" for "The saids defenders" T4.25, "finding burghs" for "finding borghs" T7.44, "as is said" for "as said is" T13.8, "Aberbrothock" for "Aberbrothick" T14.19 and T14.22, "Kirkoudbright" for "Kirkcudbright" T7.10, "halff" for "haiff" App.9.1, "l<i>mo</i>" for "1<i>mo</i>" T7.29, "Geo. ll." for "Geo. II." T7.33, "insert" for "infert" in the quotation of Caesar, T8.2, note, read in the page image). One is the page reference of Tract VIII.

Read in the page images and kept: "says slightly" (T7.49, p. 279), "slighter and slighter" (T10.17, p. 349), "Forswameikleas" (App.9, p. 457, as printed). "condictia furtiva" (T3.5, note, p. 95): the print is not clear; Harris's reading kept. "au audiendum" (App.10.1): both OCRs have it; kept.

## Step 3: build (2026-12-22)

`tools/transcription/klt_edition.py` writes `edition.json`; `tools/convert_kames_tracts.py` writes `text.json`, the variants layer, the reuse tables and the catalogue entry. `node tools/check_edition.js` prints OK. Citation: "Kames, Historical Law-Tracts (4th ed., Edinburgh 1792), ed. Harris (Liberty Fund 2019), tract VII, ¶ 29, p. 249." Go-to: "7.29", "VII.29", "tract 7 ¶ 29", "app 9.2", "pref 3", "title".

## Step 4: reuse (2026-12-22)

`tools/transcription/klt_reuse.py`: the Latin of Kames's quotations against Justinian (Digest, Code, Institutes), Cicero and Seneca, Tacitus (*Germania*, *Annals* I) and Caesar (*Gallic War* VI) from The Latin Library, and every edition of the collection. 90 candidates, read by Claude Opus. 15 kept, all quotations Kames cites or names: Digest 7, Code 3, *Germania* 3, *Gallic War* 1, *De oratore* 1. Dropped: the same Latin where Grotius, Heineccius or Millar quote it too; Institutes 2.19.2, which repeats the Digest place Kames quotes; a five-word formula of the Twelve Tables; Kames's references to his own *Essays*; Millar's later wording; set phrases. Five pass files in `passes/`.

## Step 5: reading passes (prepared 2026-12-22)

Slips: 18 batches of about 40,000 characters (485 units, the title page left out), `work/kames_tracts/slips/batch_01.json` to `batch_18.json`, written by `python3 -I tools/transcription/klt_slips.py work/kames_tracts --batches`; the notes follow the text as "[n0] ...", and the line breaks of verse and documents are new lines. Prompt: `tools/transcription/SLIPS_PROMPT_KLT.md`.

Glosses: `python3 -I tools/transcription/klt_gloss.py work/kames_tracts/gloss` runs the finder (`sys_gloss.py batches`, 479 runs) and rewrites its batches. Runs the finder cut at punctuation, names, numbers or unknown words are joined (273 joins); 32 runs are dropped (titles and names used as references, Scots, English, two pieces of the French); 37 spans read by hand make whole quotations and whole documents of the Appendix (Number VII in two parts, around the Scots letter it confirms); the French of Racine (Tract I) is a run of its own. 212 runs (211 Latin, 1 French) in 3 batches, `work/kames_tracts/gloss/in/g000` to `g002`. Prompt: `tools/transcription/GLOSS_PROMPT_KLT.md`.

The main session runs both readings.

## Step 6: slips readings (2026-12-23)

The main session ran two readings of the batches: Claude Sonnet (`work/kames_tracts/slips/out_01.json` to `out_18.json`, 45 proposals), then Claude Opus (`out2_01.json` to `out2_18.json`, 24 proposals). Each proposal was looked up in the 1792 OCR, the 1761 OCR and the 1758 keyed text. Where the OCR could not decide, the place was read in the 1792 page image (archive.org, 3000 pixels wide): long s or f, l or I or 1, a space or a hyphen, and every place where 1792 was kept against an earlier edition. A proposal was accepted only where the 1792 film reads so.

Accepted, 15 (FIX in `klt_data.py`, now 127 entries, 126 of them slips of the XML):

- Spaces lost in the XML: "moveables, &c." (T3.1, note), "notification; and" (T7.40), "court, obtorto collo" (T9.3), "animatus: caeterum" (T9.16), "book 1." (T1.54, note), "witnesses, &c." (App.9.4, at a line end in 1792).
- A space added in the XML: "moveable" (T3.38).
- A hyphen lost: "man-slayer" (T1.28). The proposal was "manslayer"; 1792 prints the hyphen in mid-line.
- Letters: "sell" (T4.13, p. 169, long s), "Durie" (T4.24, note, p. 178), "practice" (T7.54, p. 287), "aut" (App.5.1, p. 467).
- l, I and 1: "Henry I." (T1.40, note, p. 36), "Glanvil, l. 10." (T2.13, note, p. 76), "Edw. I." (T10.3, p. 339).

Kept, 54. The film reads as the XML.

- Slips of 1792 where 1758 or 1761 reads otherwise, 20: "particular state" (Pref.7, p. ix; "states"), "fordentibus" (T1.16, p. 13; f with a full cross-bar; "sordentibus"), "Offibus" (T1.22, p. 17; ff; "Ossibus"), "pefidious" (T1.32, p. 29; "perfidious"), "obstringet" (T1.59, p. 60; "obstringit"), "such an irritancy" (T2.10; "such as an"), "prevelancy" (T2.17, note, and T4.21; "prevalency"), "condictia furtiva" (T3.5, note, p. 95; "condictio"), "De inoff test." (T3.26, note, p. 117; 1761 "inoff."), "tenents" (T5.18, p. 198, broken "te-nents"; "tenants"), "over match" (T6.1, p. 203, in mid-line; "overmatch"), "Colvil, 7th March 1759" (T7.41, note, p. 271; 1758 "1579"), "territority" (T8.9, p. 310; "territory"), "vél" (T9.4, note, p. 322; "vel"), "writ out to issue" (T14.2, p. 432; 1758 "ought"), "revolution" (T14.14, p. 441; "re-valuation"), "Henry IV." (T14.17, p. 445; "Henry VI."), "au audiendum" (App.10.1, p. 484; 1761 the same, 1758 "ad"), "de eadam" (App.10.1, p. 485; "eadem").
- Readings of 1792 and of the earlier editions, 23: Kames's Latin and references as he gives them ("leguleius quidem", Pref.7; "Erebique liberet", T1.21; "De destruct. pignor.", T4.4, note; "L. 3. dieg. 7.", T8.8, note; "quae summum 40 s.", T8.12), his usage ("Ouvert acts", T2.3, note; "in the 1386", T6.3; "in the 1607", T10.20; "laburrows", T7.38; "in the record luckily", T7.59; "the first statutes Robert I.", T4.5), his statements ("ten years", T3.6; "a false witness", T1.54; "None of the present European nations", T1.57, note; "Black Acts, p. 1624.", T14.17, note), and the Scots and Latin of the documents ("hieris", T14.25; "anno Dei mense", App.2.1; "FORASMUCHAS" and "wido", App.4.1; "ex tam", App.5.1; "consanguiniis" and "deculture", App.7.1; "letteris thrie", App.9.5).
- Readings of 1792 where the earlier text was not found or not read, 11: "L. 5 tit. 1." (T3.21, note, p. 114), "De acquir, vel" (T3.27, note), "Reg. Maj. I. 2." (T5.13, note, p. 194; the same capital as "Rob. I." in the same note), "L. 4. cap. § 31." (T7.46, note, p. 274), "inquity" (T7.48, p. 278), "ad distrinzying" (App.4.1), "hujusmodo" (App.5.1), "per eundum" (App.6.3), "the yᵉ quhilks" (App.7.1, p. 471), "sylyke" (App.9.2), "consiliarumque" (App.11.1).

The reuse passes were written again (`klt_reuse.py --write`): two rows of the Digest moved by one character (T9.3, T9.16). `node tools/check_edition.js` prints OK.

## Step 7: glosses (2026-12-23)

The main session had the 3 batches translated by Claude Sonnet (`work/kames_tracts/gloss/out/g000.json` to `g002.json`): 212 of 212, none skipped. `python3 -I tools/transcription/sys_gloss.py merge work/kames_tracts/gloss 2026-12-22 --ed kames-law-tracts-1792` writes `layers/glosses.json`: 212 glosses, 211 Latin and 1 French; 9 name a source; 10 carry a note. The batches were made before the corrections of step 6, so `python3 -I tools/transcription/klt_glossfix.py` moves each gloss through a character alignment of the old text (`work/kames_tracts/text_at_batches.json`) to the new one. 3 glosses moved; 2 passages changed by a space (T9.16) and a letter ("aut", App.5.1). The note of the App.5.1 gloss named "ant" as read "aut"; that phrase is taken out. Every gloss matches `text.json`. The notes of the glosses on "fordentibus" and "Offibus" read the words as "sordentibus" and "Ossibus"; the text keeps 1792. `tools/convert_kames_tracts.py` adds the layer entry "Translations".

## Step 8: collation of 1758, compounds at a line end (2026-12-24)

- `tools/transcription/kames_collate.py klt` aligns each unit of 1792 with the keyed text of 1758 (ECCO-TCP, long s folded, 5-gram index, then word by word) and writes the differences as items c58 into `work/kames_tracts/data.json` and `work/kames_tracts/collation.json`. `tools/kames_collation.py` hands them to `tools/convert_kames_tracts.py`, which adds them to the variants layer after Harris's items. Differences of spelling or word division only (441) are set aside; so are 60 places inside a passage one of Harris's notes reports.
- Dating: each place is looked up in the djvu OCR of 1761 (the Boston copy, historicallawtra00kame). 1761 reads as 1792: "in 1761"; as 1758: "after 1761"; not decided: "after 1758". 2197 items: 91 in 1761, 1664 after 1761, 442 after 1758. A dropped passage of more than 40 words is listed under its unit (12).
- Page links: the leaf of a page of 1758 is taken from the page heads of the film's OCR (`djvu_heads`), as archive.org's page_numbers.json is off by two to six leaves on parts of some films.
- Compounds (`kames_collate.compounds`): every compound of 1792 that the 1792 OCR shows divided at a line end (the lines of the notes included), with the form 1758 prints in mid-line at the place, and 1761 by its OCR. Four differ and take the form of 1758 and 1761 (LINE_END in `klt_data.py`): "with-held" (T6.2), "birthright" (T6.6), "new-comers" (T3.11), "land-rent" (T14.24). Kept: "market-cross" (T7.35, note; 1758 divides it at a line end too), "jury-trial" (T7.59), "paterfamilias" (T3.18; the reuse row and the gloss stand on it), "admiral-court" (1792 prints it in mid-line; 1761 has "admiral court"). T14.23 "landrent": not in 1758; the 1761 OCR reads "land rent" in mid-line; to be read on the image (misc M9).
- The 1792 contents (film leaves 14-15) stay out: Liberty Fund prints its own contents, not those of 1792.
- Pending (prepared, not run; run in the next step): readings on page images by reader agents, listed in `work/open_problems/readers/kames_jobs.md` (built by `python3 -I tools/transcription/kames_screens.py batches`; prompt `tools/transcription/KAMES_READ_PROMPT.md`). The resume note is `work/open_problems/RESUME_kames.md`. Here: the readings of 1761 that differ from both 1758 and 1792 (14 places, `third_*`), a sample of 50 items on the 1758 film (`sample_klt_*`), page 318 on the leaves 334-336 (misc M6), and T14.23 (misc M9).

## Step 9: the reader round (2026-12-30)

- The readers: `python3 -I tools/transcription/kames_screens.py batches` wrote the first round (jobs `work/open_problems/readers/kames_jobs.md`, prompt `tools/transcription/KAMES_READ_PROMPT.md`, outputs `work/open_problems/readers/out/<batch>_<sonnet|opus>.json`). `python3 -I tools/transcription/kames_round2.py` wrote the second round for the places the first could not see, on whole pages where a crop missed (batch `work/open_problems/readers/kames_round2.json`, prompt `tools/transcription/KAMES_READ2_PROMPT.md`, one Claude Opus agent, output `out/kames_round2_opus.json`).
- `python3 -I tools/transcription/kames_readings.py <key>` takes the place of `kames_collate.py <key>`. It wraps `kames_collate.build` and changes the items after they are numbered, so the ids stay. `kames_collate.py` reads no word for a standalone "&" of the keyed text: an item "added" whose words are "and" or "et", where the keyed text has "&" between the words either side, is set aside, and its id is left unused. otherPassage and otherReadings are given with the "&". The sample is written into `collation.json` ("sample", "amp") for the layer's description.
- `kames_readings.py klt`: 16 items set aside by the "&" (c58.0058, c58.0059, c58.0076, c58.0078, c58.0193, c58.0195, c58.0196, c58.0312, c58.0313, c58.0592, c58.0913, c58.1205, c58.1829, c58.2138, c58.2139, c58.2141). At c58.0418 the "&" is given. 2181 items.
- Third readings (`third_1`, `third_2`, Claude Sonnet, then Claude Opus): at all 14 places of 1761 both readers read the words of the text (at t-klt-03 the frame holds the note mark "†"). No date changes.
- Sample (`sample_klt_1`, `_2`, Claude Opus; round 2 for 3 not seen): 50 items on the 1758 film. 48 as the keyed text; 2 wrong by the "&" (c58.0196, c58.0418), right now. Error 2 of 50 (4%) before the fix, 0 of 50 after.
- P. 318 (misc M6): leaf 335, as placed between its neighbours. `READ_LEAF` in `klt_data.py` asserts it.
- T14.23 (misc M9): 1761 prints "land rent" in mid-line, as 1758 does; it also reads "to" for "till" (item c58.2114, "changed after 1761"). "landrent" becomes "land-rent" (LINE_END in `klt_data.py`). The word stands after c58.2114, the one item of the unit; no gloss, reuse row or pass stands on T14.23.
- Build order: `python3 -I tools/transcription/klt_data.py work/kames_tracts`, then `python3 -I tools/transcription/kames_readings.py klt`, then `python3 tools/convert_kames_tracts.py work/kames_tracts/data.json`.

## Checklist

- [x] 0. Base: 1792 in Harris's text; witnesses 1792 (ECCO film), 1761 (OCR), 1758 (ECCO-TCP)
- [x] 1. Extraction from the XML; page breaks linked to the 1792 film
- [x] 2. QC against 1792, 1761 and 1758; slip screen; two readings for slips, each proposal read in the 1792 film
- [x] 3. Units, ids, title page; variants layer from Harris's notes
- [x] 4. Sources and reuse passes (15 rows)
- [x] 5. Divergences (none: the rows are short quotations Kames names)
- [x] 6. Glosses (212)
- [x] 7. Changelog, catalogue, checks (`check_edition`, `check_links`, screenshots); PR by the main session
- [x] 8. Collation of 1758 (items c58), dated by 1761; compounds at a line end
- [x] 9. Reader checks: third readings of 1761, sample of 50, p. 318, T14.23 (step 9)
