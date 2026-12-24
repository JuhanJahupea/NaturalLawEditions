# Resume note: Kames, jobs J03, J10, J29 (2026-12-24)

Stopped at the reader round, at the user's request. No reader has run. The four editions are built, checked and at version 1.1.

## Done

- J03, collation of the keyed first editions (items 7.1, 8.1, 9.1, 19.1, 19.5): `tools/transcription/kames_collate.py` writes the items c74 (Sketches, 3901), c62 (Criticism, 6880), c58 (Law-Tracts, 2197), c51 (Essays, 2238) into `work/<dir>/data.json` and `work/<dir>/collation.json`; `tools/kames_collation.py` hands them to the converters. Criticism has a new variants layer, "1762 edition". Dating by OCR: Law-Tracts by 1761, Essays by 1758, Sketches by 1778 (and the Edinburgh 1774 OCR screens the Dublin reprint).
- Page links of the first editions come from the page heads of the djvu OCR (`djvu_heads`); archive.org's page_numbers.json is off by 2 to 6 leaves on parts of the 1762, 1751, 1758 Essays and Edinburgh 1774 films.
- J03, compounds at a line end (8.6, 9.5), over all OCR lines (the `<LINE x-struct="caption">` lines of the notes included): Criticism "Whitsun-week", "over-rate", "fairy-land", "sign-post" (LINE_END in `kec_data.py`); Law-Tracts "with-held", "birthright", "new-comers", "land-rent" (T14.24) (LINE_END in `klt_data.py`).
- J29, index links (8.8): 1890 page references in the Criticism index link to units (`kec_data.py`).
- J29, 1792 contents (9.6): out of scope (Liberty Fund prints its own contents, not those of 1792). No change.
- J10, Harris's statements (7.7): read in `ksk_data.py`; the stages of III.3 placed by hand. 290 items, 9 not placed (titles and order of 1774).
- J10 screens: `tools/transcription/kames_screens.py harris|copies|longs` wrote `work/kames_sketches/screens/{harris,copies,longs}.json`.
- Versions 1.1, CHANGELOG entries and PLAN steps written for kames-law-tracts-1792, kames-essays-1779, kames-criticism-1785, kames-sketches-1788. check_edition OK for all four.

## Next: the reader round (ready, not run)

Jobs file: `work/open_problems/readers/kames_jobs.md` (23 agents: 19 Claude Opus, 4 Claude Sonnet; Read and Write only). Prompt: `tools/transcription/KAMES_READ_PROMPT.md`. Batches: `work/open_problems/readers/*.json`; images under `work/open_problems/readers/<batch>/`. Outputs: `work/open_problems/readers/out/<batch>_<sonnet|opus>.json`.

| batches | model | what | applies to |
|---|---|---|---|
| third_1, third_2 | Claude Sonnet, then Claude Opus | 52 places where the OCR of 1761 (Law-Tracts, 14) or 1758 (Essays, 38) reads words that differ from both neighbours | J03 step 4 |
| sample_kec_1/2, sample_klt_1/2, sample_km_1/2, sample_ksk_1/2 | Claude Opus | 50 collation items a book against the first edition's film | J03 step 5 |
| harris_1 to harris_5 | Claude Opus | 29 Harris items the screen did not confirm, on whole pages of 1774 and 1778 | 7.2 |
| longs_1, longs_2 | Claude Sonnet, then Claude Opus | 269 words where long s and f give two words, in both 1788 copies | 7.5 |
| copies | Claude Opus | 46 places where the two 1788 copies may differ | 7.3 |
| misc | Claude Opus | M1 to M5: the five Criticism readings on both 1785 copies (8.4); M6: Law-Tracts p. 318, leaves 334 to 336 (9.7); M7, M8: Sketches vol. II p. 439 and vol. IV p. 446 (7.8); M9: Law-Tracts T14.23 "land rent" in 1761 (9.5) | 8.4, 9.7, 7.8, 9.5 |

To rebuild the batches (images are cached under `work/open_problems/img/`): `python3 -I tools/transcription/kames_screens.py batches`.

## Applying the outputs (code still to write)

- third: where both readers read the 1761 or 1758 words as the OCR has them, the item gets that reading of the middle edition in its content. Write a table THIRD (item id: words) in `kames_collate.py` and use it in `describe()`. Where the OCR misread, nothing changes.
- sample: count ok, wrong, cannot see a book; an item found wrong (a slip of the keyed text) goes into a table in `kames_collate.py` that sets it aside or corrects its words. Report the rates in each PLAN.
- harris: where the pages contradict Harris's type, add the finding to the item's content in `ksk_data.py` (Harris's note stays as he wrote it).
- longs: where both readers read the other letter than the XML, in a word that is a slip of the XML, add it to FIX in `ksk_data.py`.
- copies: where the copies differ, list the places in the Sketches PLAN; the text changes only where the XML follows neither copy.
- misc: M1 to M5 to FIX in `kec_data.py` if a reading changes; M6 to the page of p. 318 in `klt_data.py`; M7, M8 to the pages in `ksk_data.py`; M9 to LINE_END in `klt_data.py` ("land-rent" if 1761 prints the hyphen in mid-line).

## Commands after the changes

```
python3 -I tools/transcription/klt_data.py work/kames_tracts
python3 -I tools/transcription/kec_data.py work/kames_criticism
python3 -I tools/transcription/ksk_data.py work/kames_sketches
python3 -I tools/transcription/kames_collate.py kec klt km ksk
python3 -I tools/transcription/kames_collate.py --jones
python3 tools/convert_kames_tracts.py work/kames_tracts/data.json
python3 tools/convert_kames.py work/kames/data.json work/kames/variants.json
python3 tools/convert_kames_criticism.py work/kames_criticism/data.json
python3 tools/convert_kames_sketches.py work/kames_sketches/data.json work/kames_sketches/vars.json
node tools/check_edition.js kames-law-tracts-1792 work/kames_tracts/data.json http://localhost:8000/
node tools/check_edition.js kames-essays-1779 work/kames/data.json http://localhost:8000/
node tools/check_edition.js kames-criticism-1785 work/kames_criticism/data.json http://localhost:8000/
node tools/check_edition.js kames-sketches-1788 work/kames_sketches/data.json http://localhost:8000/
node tools/check_links.js http://localhost:8000/
```

Then a version step (1.2 if 1.1 is committed), a CHANGELOG entry and the PLAN steps marked done. Leave kames-equity-1778 alone (J11, another agent).
