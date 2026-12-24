# Plan: hutcheson-fable-1729

This edition is one of four made from Liberty Fund's *Correspondence and Occasional Writings* (Francis Hutcheson, ed. M. A. Stewart and James Moore, 2022; rank 41 of `docs/NLEC_PLAN.md`). It holds Hutcheson's three letters on the *Fable of the Bees* (Nos 45–47 of Arbuckle's *Collection of Letters and Essays*, vol. I, London 1729, pp. 370–407; first printed in the *Dublin Weekly Journal*, 4, 12 and 19 February 1725/6). The plan for all four, with the choice of the shape, the bases, the witnesses, what is left out, the images and the batches for the readers, is `editions/hutcheson-laughter-1729/provenance/PLAN.md`.

Scripts: `tools/transcription/hoc_ocr.py`, `hoc_crop.py`, `hoc_batches.py`, `hoc_qc.py`, `hoc_apply_check.py`, `hoc_srcpages.py` (Step 8). Prompts: `tools/transcription/TRANSCRIBE_PROMPT_HOC.md`, `CHECK_PROMPT_HOC.md`, `TRANSCRIBE_PROMPT_HOC_SRC.md`, `CHECK_PROMPT_HOC_SRC.md` (Step 8). Work folder: `work/hutcheson_occasional/`.

Data, variants, build, reuse and the batches for the readers: `tools/transcription/hoc_data.py`, `hoc_variants.py`, `hoc_edition.py`, `hoc_sources.py`, `hoc_reuse.py`, `hoc_slips.py`, `hoc_gloss.py`, `tools/convert_hutcheson_occasional.py`. Steps 1 to 7 and the checklist are in `editions/hutcheson-laughter-1729/provenance/PLAN.md`; Step 8 is below.

## Step 8: the pages of the *Fable* read on the images (2026-12-24)

Open problem: the Mandeville rows rested on archive.org's uncorrected OCR of the 1725 *Fable* and were not read against the scan.

- `tools/transcription/hoc_srcpages.py crop` downloads 31 leaves of the ECCO film (bim_eighteenth-century_the-fable-of-the-bees-o_mandeville-bernard_1725). They are the 29 pages Hutcheson's footnotes cite (pp. 34 to 472) and the first two leaves of the Preface. The script cuts them as `hoc_crop.py` cuts book films: `work/hutcheson_occasional/img/MAN25/p<leaf + 1>.jpg`.
- `hoc_srcpages.py wide` adds `w0164.jpg` for the second reader, because the film's right edge is tight on p. 146.
- Prompts: `tools/transcription/TRANSCRIBE_PROMPT_HOC_SRC.md` and `CHECK_PROMPT_HOC_SRC.md`. Claude Sonnet transcribed the pages (`tr/MAN25`), in two agents. Claude Opus read them again (`tr/MAN25_check`), in two agents, and made 2 changes: "Pa[?][?]sh" (p. 132) and "unle[?][?]" (p. 140), letters the first reader had supplied from the sense. `hoc_apply_check.py --write MAN25` applied them.
- `hoc_srcpages.py qc`: every printed page number agrees with archive.org's numbering.
- Two places stay as the first reader wrote them. On p. 146 the second reader saw a point after "sight", perhaps a printed stray point; the first reader left it out as a speck. No row uses that line. On p. 163 a damaged r is read as "Words".
- `hoc_sources.py` puts the reading of the 31 leaves (body and footnotes) into `sources/MAN25.json` in place of the OCR, marked `read`. The reading text keeps line-end hyphens before a capital, and the space before ; : ? ! is removed, as in `hoc_data.py`.
- `hoc_reuse.py --write` gives the same 15 rows at the same places. Four are longer, because the OCR had broken the runs: p. 89 (11 to 20 words), p. 234 (4 to 6), p. 77 (4 to 5), p. 149 (15 to 24). Two sources are corrected: p. 145, p. 467. No run on the read pages needed a new judgement.
- The rule also screens the page after each cited page. Those pages remain OCR. No row stands on one.
- The pass is dated 2026-12-24 and its text layer describes the new source. The catalogue entry of `mandeville-fable-1725` takes the same description. `update_catalogue` keeps an existing text's fields, so the description was set in `catalogue.json` from the pass.
- `tools/convert_hutcheson_occasional.py fab`; version 1.1.
- Checks: `check_edition.js` OK; `check_links.js` OK.
