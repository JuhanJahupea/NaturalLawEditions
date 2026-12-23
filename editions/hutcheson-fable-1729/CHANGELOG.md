# Changelog: hutcheson-fable-1729

Versions are MAJOR.MINOR. MAJOR goes up when a unit id is retired or takes a new meaning. MINOR goes up for any other change to the text, its layers or its reuse tables. Unit ids are the stable part of a citation. A retired id gets an entry in `aliases` in `edition.json`, and the viewer resolves it.

## 1.0 (2026-12-23)

First version. Built by `tools/transcription/hoc_data.py`, `hoc_variants.py`, `hoc_edition.py` and `tools/convert_hutcheson_occasional.py`. The plan for this edition and three others made from Liberty Fund's *Correspondence and Occasional Writings* (rank 41) is `editions/hutcheson-laughter-1729/provenance/PLAN.md`.

- Base: Hutcheson's three letters on Mandeville's *Fable of the Bees*, Nos 45 to 47 of Arbuckle's *Collection of Letters and Essays*, vol. I (London 1729), pp. 370 to 407, with the volume's title page. First printed in the *Dublin Weekly Journal*, 4, 12 and 19 February 1725/6.
- Transcription: from the page images of the ECCO film on archive.org (vol. I of the Collection), read by Claude Sonnet and read again by Claude Opus (84 changes from the second reading in the 70 pages of the volume used here and in hutcheson-laughter-1729). Spelling, capitals, italics and punctuation as printed; long s as s; the space the print sets before ; : ? ! removed. QC: `hoc_qc.py` (markers, catchwords, page numbers) and a word collation with archive.org's OCR of other copies and of the later prints (`hoc_collate.py`).
- Units: the paragraphs of each paper; a paragraph under 300 characters joins the next. 49 units (the title page and 48 in the three papers); 27 notes, Hutcheson's references to the pages of the *Fable*; 32 page breaks, linked to the film.
- Variants layer `journal` (`tools/transcription/hoc_variants.py`): the readings of the *Dublin Weekly Journal* (Nos XLV to XLVII, 1726), transcribed from the Oxford copy (Google scan on archive.org) and aligned word by word with the 1729 text. 239 items: 114 of spelling, 49 of other words, 33 passages added in 1729, 16 passages of the journal not in 1729, 27 notes added in 1729 (the journal prints no page references). 55 places where the journal's words are lost in the scan are counted, not listed as readings. Off by default.
- Reuse (`tools/transcription/hoc_reuse.py`): 15 rows against Mandeville's *Fable of the Bees* (4th ed., London 1725, archive.org OCR), at the pages Hutcheson's notes cite and in the Preface the text names.
- Slips: Two readings of the four texts for slips (Claude Sonnet, then Claude Opus) proposed 19 changes; each was checked on the page image. The one on this text stays: the print sets no stop after "absence" (No 45 ¶ 5), where the journal has "Absence."; the 1734 reissue and the Oxford copy of 1729 have none either.
- Glosses: English translations of the 14 Latin passages: the mottoes from Juvenal and Horace, and the Latin phrases of No 47 (Claude Sonnet; `tools/transcription/hoc_gloss.py`).
