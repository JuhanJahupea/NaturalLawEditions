# Changelog: hutcheson-patronages-1735

Versions are MAJOR.MINOR. MAJOR goes up when a unit id is retired or takes a new meaning. MINOR goes up for any other change to the text, its layers or its reuse tables. Unit ids are the stable part of a citation. A retired id gets an entry in `aliases` in `edition.json`, and the viewer resolves it.

## 1.0 (2026-12-23)

First version. Built by `tools/transcription/hoc_data.py`, `hoc_edition.py` and `tools/convert_hutcheson_occasional.py`. The plan for this edition and three others made from Liberty Fund's *Correspondence and Occasional Writings* (rank 41) is `editions/hutcheson-laughter-1729/provenance/PLAN.md`.

- Base: *Considerations on Patronages. Addressed to the Gentlemen of Scotland* (London: J. Roberts, 1735), the only print in Hutcheson's lifetime.
- Transcription: from the page images of the ECCO film on archive.org (London 1735), read by Claude Sonnet and read again by Claude Opus (77 changes from the second reading). Spelling, capitals, italics and punctuation as printed; long s as s; the space the print sets before ; : ? ! removed. QC: `hoc_qc.py` (markers, catchwords, page numbers) and a word collation with archive.org's OCR of other copies and of the later prints (`hoc_collate.py`). "Scotland" on p. 18 is printed with a gap where the t did not print; the letter is supplied.
- Units: the paragraphs of the text; a paragraph under 300 characters joins the next. 31 units (the title page and 30); no notes; 15 page breaks, linked to the film.
- Reuse (`tools/transcription/hoc_reuse.py`): no row kept.
- Slips: Two readings of the four texts for slips (Claude Sonnet, then Claude Opus) proposed 19 changes; each was checked on the page image. Those on this text are readings of the print and stay: "this Pow-/is" (¶ 12), "at last ninety-nine" (¶ 14), "and, outward Appearance" (¶ 5), "few Duty" for feu duty (¶ 8). The second reading found a clause repeated in ¶ 22: an error of the data step when it supplied "Scotland", corrected before this version.
- Glosses: an English translation of "Beneficia Populi" (Claude Sonnet).
