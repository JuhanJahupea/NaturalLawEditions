# Plan: Kames, *Essays on the Principles of Morality and Natural Religion* (3rd ed., Edinburgh 1779)

Rank 27 of `docs/NLEC_PLAN.md`, series no. 12. Liberty Fund prints: Henry Home, Lord Kames, *Essays on the Principles of Morality and Natural Religion*, Corrected and Improved, in a Third Edition. Several Essays Added Concerning the Proof of a Deity, ed. Mary Catherine Moran (Indianapolis: Liberty Fund, 2005). One edition of the collection, `kames-essays-1779`:

| Siglum | Text | Witness | Copy for QC |
|---|---|---|---|
| KAM79 (Moran's C) | *Essays on the Principles of Morality and Natural Religion*, 3rd ed. | Edinburgh: John Bell; London: John Murray, 1779 | none found |
| KAM51 (Moran's A) | the same, 1st ed. | Edinburgh: R. Fleming, for A. Kincaid and A. Donaldson, 1751 | ECCO-TCP keyed text K059833.000 (CC0); ECCO film on archive.org `bim_eighteenth-century_essays-on-the-principles_kames-henry-home-lord_1751` |
| KAM58 (Moran's B) | the same, 2nd ed. | London: C. Hitch and L. Hawes, R. and J. Dodsley, J. Rivington and J. Fletcher, and J. Richardson, 1758 | ECCO film on archive.org `bim_eighteenth-century_essays-on-the-principles_kames-henry-home-lord_1758` (djvu OCR) |

## Step 0: the base (2026-12-22)

Editions: 1751 (anonymous), 1758 (revised, with the essay on liberty and necessity recast after the attacks on it) and 1779 (Kames's last revision, with Part II's Essays II and VIII on the proof of a Deity rewritten and enlarged, and a new preface).

Options:

1. Edinburgh 1751. The row of `docs/NLEC_PLAN.md` named it. Not chosen: Liberty Fund prints 1779, and 1751 lacks the essays and the preface Kames added. 1751 is in the variants layer as Moran reports it.
2. Edinburgh 1779 in Moran's text. Chosen. It is Liberty Fund's copy text and Kames's final revision. Moran's appendix of significant variants of 1751 and 1758 is the variants layer.
3. 1779 transcribed from a scan. Not possible: no scan of 1779 was found on archive.org; HathiTrust and Google Books refuse this session.

The cost of the choice: no 1779 page breaks (the XML has none), and no 1779 copy to check the XML against. The checks against 1751 and 1758 find slips only where Kames did not revise.

## Witnesses

- Base: Moran's text in the Online Library of Liberty XML, title 1352 (`Home_0995.xml`), from `oll-resources.s3.us-east-2.amazonaws.com/oll3/store/titles/1352/`, saved in `work/kames/oll/` with the PDF. The XML keeps Kames's notes (*, †, ‡) and Moran's marks of the appendix (superscript roman numerals).
- Check texts: 1751 in the keyed text of ECCO-TCP, `work/kames/tcp/K059833.000.xml` (raw.githubusercontent.com/textcreationpartnership); 1751 and 1758 in the djvu OCR of the ECCO films, `work/kames/ia/`.
- Left out: Moran's introduction, note on the text, acknowledgments, numbered notes, additions in square brackets (49 cut from Kames's notes and text), bibliography and index.

## Units

- The title page (Tit), the preface to the former editions (PrefA), the preface to the present edition (PrefB), the contents (Cn).
- Part I: Essays I, III and IV and the Appendix (I1, I3, I4, IA) by paragraph (I3.12). Essay II, *Foundation and Principles of the Law of Nature*, by chapter and paragraph (I2.5.4), chapter 0 its introduction.
- Part II: Essays I and III–VII (II1, II3–II7) by paragraph. Essay II, *Our Knowledge of Future Events*… and Essay VIII, *Knowledge of the Deity*, by section and paragraph (II2.3.1, II8.3.15), section 0 the introduction.
- A paragraph under 300 characters joins the next. 394 units; 77 notes of Kames.

## Step 1: extraction and QC (2026-12-22)

- `tools/transcription/km_data.py` reads the XML: Kames's notes; Moran's marks, placed on their paragraph; small capitals as capitals. Moran's numbered notes (66) and her square brackets (49) are left out.
- QC (`tools/transcription/km_qc.py`): each unit is found in 1751 (TCP) and 1758 (OCR, long s folded) by 5-grams and aligned word by word. Mean share of words matched: 0.51 in 1751, 0.61 in 1758 (Kames rewrote much). 306 places where 1751 and 1758 agree against the text were listed; all were read. They are Kames's revisions ("talents" → "genius", "removing" → "taking off"), but for the slips below.
- Slips of the XML: two readings of the whole text for word divisions and letters that leave a non-word (`SLIPS_PROMPT_KM.md`): first by Claude Sonnet (12 batches), then by Claude Opus after the first corrections (12 batches). The first reading proposed 87, the second 22. Each proposal was checked against 1751 and 1758 where the passage stands there. Corrected: a non-word, a long-s or OCR confusion of letters ("found" for "sound", "subborn", "Magnitism"), and a division that gives real words where both earlier editions join them ("sub-stance" → "substance", "out setting" → "outsetting"). Kept: divisions an earlier edition prints or that give real words ("where ever", "other ways", "over balance", "counter motives", "Stock-bridge", "anything", "tomorrow"), and spellings of the time or of Scotland ("win", "effects the mind", "furth", "Bolinbroke", "remembred", "forgoing"). 90 corrections in all (FIX in `km_data.py`), the title page and Moran's "promp[t]ed" among them.
- Title page: the XML reads "CORRECTED AND APPROVED"; the title of the 1779 edition reads "Corrected and Improved" (Moran's title page and every catalogue). Corrected.

## Step 2: build (2026-12-22)

- `tools/transcription/km_edition.py` writes `edition.json` (divisions, go-to patterns); `tools/convert_kames.py` writes `text.json`, the variants layer and the reuse tables.
- Variants (`tools/transcription/km_variants.py`): Moran's appendix (pp. 237–64 of her edition), 23 notes, each placed by its mark. Her sigla A, B, C are given as 1751, 1758, 1779. A mark on a title (an essay or a section new in 1779) is not placed and shows under the first paragraph. Her quotations of 1751 agree with the TCP text in 0.93 to 1.0 of their words.

## Steps 3–5: sources, reuse, divergences (2026-12-22)

- `tools/transcription/km_reuse.py`: the screen of `fd_reuse.py` (4-grams, one shared 4-gram, runs of four words) against every edition of the collection, the Latin of Cicero and Seneca and the French corpora. 30 candidates, read by Claude Opus. Kept 5:
  - Cicero, *De fato* 13 and 28 (I3.36, note) and *De natura deorum* 1.84 (II3.2, note): Kames names Cicero.
  - Hutcheson, *Inquiry* (1726) II.0.0, the definition of moral goodness (I2.3.3), and II.7.1, the definition of obligation (I2.3.4): Kames names Hutcheson and quotes him.
- Dropped: Terence's lines (I2.9.28; Kames quotes the *Heautontimorumenos*, the Latin segments hold them as Cicero's quotation), Horace's "naturam expellas furca" (also in Heineccius), Shaftesbury's "virtue is the good, and vice the ill of every one" (also in Turnbull), the title of Berkeley's *Principles*, set phrases ("sense of right and wrong", "a fortuitous concourse of atoms").
- The writers Kames argues with most (Hume, Clarke, Wollaston, Butler, Locke, Shaftesbury, Bayle's *Dictionnaire*) are not in the collection, or not the works he uses. Bayle's *Commentaire philosophique* shares no wording.
- No divergence screen: the rows are short quotations Kames names.

## Step 6: glosses (2026-12-22)

- `sys_gloss.py --ed kames-essays-1779`: 24 runs found; joined and completed by hand in the batch file where the finder cut a quotation (Livy, Terence, Cicero, "cogito, ergo sum"), one English run dropped. 17 runs, one batch read by a Claude Sonnet agent (`GLOSS_PROMPT_KAM.md`). 17 kept.

## Step 7: collation of 1751 (2026-12-24)

- `tools/transcription/kames_collate.py km` aligns each unit of 1779 with the keyed text of 1751 (ECCO-TCP K059833.000) and writes the differences as items c51 into `work/kames/data.json` and `work/kames/collation.json`; `tools/convert_kames.py` adds them to the variants layer after Moran's items (`tools/kames_collation.py`). An item inside a paragraph that one of Moran's notes marks is not placed but listed under its unit (124). Differences of spelling or word division only (133) are set aside.
- Dating: each place is looked up in the djvu OCR of 1758 (the ECCO film). 1758 reads as 1779: "in 1758"; as 1751: "in 1779"; not decided: "after 1751". 2238 items: 902 in 1758, 975 in 1779, 361 after 1751.
- Page links: the leaf of a page of 1751 is taken from the page heads of the film's OCR, then from archive.org's page numbers.
- Pending (prepared, not run; run in the next step): readings on page images by reader agents, listed in `work/open_problems/readers/kames_jobs.md` (built by `python3 -I tools/transcription/kames_screens.py batches`; prompt `tools/transcription/KAMES_READ_PROMPT.md`). The resume note is `work/open_problems/RESUME_kames.md`. Here: the readings of 1758 that differ from both 1751 and 1779 (38 places, `third_*`) and a sample of 50 items on the 1751 film (`sample_km_*`).

## Step 8: the reader round (2026-12-30)

- The readers: `python3 -I tools/transcription/kames_screens.py batches` wrote the first round (jobs `work/open_problems/readers/kames_jobs.md`, prompt `tools/transcription/KAMES_READ_PROMPT.md`, outputs `work/open_problems/readers/out/<batch>_<sonnet|opus>.json`). `python3 -I tools/transcription/kames_round2.py` wrote the second round for the places the first could not see, on whole pages where a crop missed (batch `work/open_problems/readers/kames_round2.json`, prompt `tools/transcription/KAMES_READ2_PROMPT.md`, one Claude Opus agent, output `out/kames_round2_opus.json`).
- `python3 -I tools/transcription/kames_readings.py <key>` takes the place of `kames_collate.py <key>`. It wraps `kames_collate.build` and changes the items after they are numbered, so the ids stay. `kames_collate.py` reads no word for a standalone "&" of the keyed text: an item "added" whose words are "and" or "et", where the keyed text has "&" between the words either side, is set aside, and its id is left unused. otherPassage and otherReadings are given with the "&". The sample is written into `collation.json` ("sample", "amp") for the layer's description.
- `kames_readings.py km`: no item is set aside by the "&".
- Third readings (`third_1`, `third_2`, Claude Sonnet, then Claude Opus): 38 places of 1758. At 20 no difference of words (the OCR misread the print, or its words were set against other words of the page). At 18, 1758 has its own words: THIRD in `kames_readings.py` gives them in the content of 10 items, 7 of them dated anew "in 1779"; NEW gives 4 new items, c51.t01 to c51.t04, type "1758 only", placed on the 1779 word, linked to the page of 1758. An item inside a paragraph that one of Moran's notes marks would be listed under its unit, as `kames_collate.build` does; none of the four is.
- Sample (`sample_km_1`, `_2`, Claude Opus; round 2 for 6 not seen or missed by the crop): 50 items on the 1751 film, all as the keyed text. Error 0 of 50.
- Not compared: 1758 with 1779 in the 135 units 1751 lacks.
- Build order: `km_data.py`, `km_variants.py`, then `python3 -I tools/transcription/kames_readings.py km`, then `python3 tools/convert_kames.py work/kames/data.json work/kames/variants.json`.

## Checklist

- [x] 0. Witness: base, Liberty Fund's copy text, the earlier editions
- [x] 1. Extraction from the XML; QC against 1751 and 1758; two readings for slips
- [x] 2. Units, ids, title page; variants layer from Moran's appendix
- [x] 3. Sources
- [x] 4. Reuse passes
- [x] 5. Divergences (none: no screen needed)
- [x] 6. Glosses
- [x] 7. Changelog, catalogue, checks, PR
- [x] 8. Collation of the keyed first edition, as items of the variants layer
- [x] 9. Reader checks: third readings of 1758, sample of 50 (step 8)
