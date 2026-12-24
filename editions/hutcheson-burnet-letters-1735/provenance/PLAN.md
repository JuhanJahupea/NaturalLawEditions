# Plan: hutcheson-burnet-letters-1735

This edition is one of four made from Liberty Fund's *Correspondence and Occasional Writings* (Francis Hutcheson, ed. M. A. Stewart and James Moore, 2022; rank 41 of `docs/NLEC_PLAN.md`). It holds *Letters between the Late Mr. Gilbert Burnet, and Mr. Hutchinson, concerning the True Foundation of Virtue or Moral Goodness* (London 1735; first printed in the *London Journal*, 1725), with Burnet's preface and postscript. The plan for all four, with the choice of the shape, the bases, the witnesses, what is left out, the images and the batches for the readers, is `editions/hutcheson-laughter-1729/provenance/PLAN.md`.

Scripts: `tools/transcription/hoc_ocr.py`, `hoc_crop.py`, `hoc_batches.py`, `hoc_qc.py`, `hoc_apply_check.py`, `hoc_srcpages.py` (Step 8). Prompts: `tools/transcription/TRANSCRIBE_PROMPT_HOC.md`, `CHECK_PROMPT_HOC.md`, `TRANSCRIBE_PROMPT_HOC_SRC.md`, `CHECK_PROMPT_HOC_SRC.md` (Step 8). Work folder: `work/hutcheson_occasional/`.

Data, build, reuse and the batches for the readers: `tools/transcription/hoc_data.py`, `hoc_edition.py`, `hoc_sources.py`, `hoc_reuse.py`, `hoc_slips.py`, `hoc_gloss.py`, `tools/convert_hutcheson_occasional.py`. Steps 1 to 7 and the checklist are in `editions/hutcheson-laughter-1729/provenance/PLAN.md`; Step 8 is below.

## Step 8: the first edition of the *Inquiry* (2026-12-24)

Open problem: the 19 rows against the *Inquiry* link to the second edition (1726), but the letters of 1725 quote the first edition. Wording revised in 1726 could not be told apart in the rows.

- The ECCO film of the first edition is bim_eighteenth-century_an-inquiry-into-the-orig_hutcheson-francis_1725. Its OCR is in `work/hutcheson_occasional/ia/` and its `leaves.json` comes from `hoc_ocr.py`. In the body, page = leaf - 13.
- `tools/transcription/hoc_srcpages.py crop` finds the 19 source passages in the OCR (`inq25/places.json`). It cuts a band of the lines that hold each passage, with two lines more on each side, as `img/INQ25/p<leaf × 10 + k>.jpg`. A band of 40 % of the page or more is the whole page. That gives 19 images: 8 whole pages and 11 bands.
- `hoc_srcpages.py wide` writes `w<NNNN>.jpg` for the second reader. The first cut lost the page numbers and the side notes ("Sect. 2.", "Sect. 5.") in the outer margin.
- Claude Sonnet transcribed the images (`tr/INQ25`). Claude Opus read them again (`tr/INQ25_check`) and made 9 changes:
  - 7 page numbers and side notes;
  - "Descriptious" (p. 101), a turned n in the print;
  - "Hatred of" for "Hatred or" (p. 131).
  `hoc_apply_check.py --write INQ25` applied them. It now applies a check log's side notes too.
- `hoc_srcpages.py align` (`inq25/readings.json`) does three things:
  - takes the 1725 words of each source passage;
  - sets them against the 1726 source and the letter's words, by word (capitals, stops and italics set aside);
  - names each difference a spelling or a word difference, and says whose words the letter has there.
- The results:
  - Six rows quote words that 1726 revised: Pref.6, Pref.7, II.2.2, II.2.3, II.2.11, II.1.8. The letter has the 1725 words at each place, except "shall" in II.1.8 ("when they shall occur" in 1725; Burnet's letter 5 reads "when they occur", as 1726 does).
  - One row differs only in spelling (II.2.1).
  - Twelve rows have the same words in 1725 and 1726.
  - Every word difference agrees with Leidhold's textual notes (layer "Other editions" of `hutcheson-inquiry-1726`).
- `hoc_reuse.py --write` gives each row an `earliest` field and a link to the page of the 1725 film. The `earliest` field holds:
  - the witness "Hutcheson, Inquiry 1725";
  - the 1725 page;
  - the 1725 words;
  - a sentence on the differences.
  The other fields of the rows are unchanged, and the pass is dated 2026-12-24.
- `tools/convert_hutcheson_occasional.py bur` adds `reuse.earliest` to `edition.json`. Its witness label is "the first edition of the Inquiry (London 1725)", and its reason is shown. The viewer shows the block under "Earliest witness", and the heritage graph draws a lane "Hutcheson, Inquiry" in 1725. Version 1.1.
- Not done: a `dating` entry for this pair in `tools/source_dating.py`, a shared file. The rows' work already reads "(1725; 2nd ed. 1726)".
- Checks: `check_edition.js` OK; `check_links.js` OK. A screenshot of L.1.2 shows the earliest-witness block; no page errors.
