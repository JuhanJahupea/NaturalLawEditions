# Changelog: turnbull-ancient-painting-1740

Versions are MAJOR.MINOR. MAJOR goes up when a unit id is retired or takes a new meaning. MINOR goes up for any other change to the text, its layers or its reuse tables. Unit ids are the stable part of a citation. A retired id gets an entry in `aliases` in `edition.json`, and the viewer resolves it.

## 1.0 (2026-12-22)

First version. Built by `tools/transcription/tel_data.py`, `tel_qc.py`, `tel_edition.py`, `tel_reuse.py`, `tel_slips.py`, `tel_gloss.py` and `tools/convert_turnbull_life.py`. One of eight editions made from *Education for Life* (`editions/turnbull-correspondence-1718/provenance/PLAN.md`).

- Base: the dedication to Lord Lonsdale, the Epistle, the Preface and chapter VII of *A Treatise on Ancient Painting*, London: A. Millar, 1740, the only edition, in M. A. Stewart and Paul Wood's text as Liberty Fund prints it in *Education for Life* (2014), from the Online Library of Liberty XML (title 2830). The editors' introduction, notes and bracketed additions are left out. Turnbull's notes are kept. Turnbull's side-notes to chapter VII are kept as the margins of their paragraphs (55 on 51 units).
- Page links go to the Getty Research Institute copy on archive.org (gri_33125008696383). 46 pages placed.
- QC: the text against the OCR of the Getty copy: 0.935 of the words match. 17 like-shaped words and 29 spellings were read: OCR noise and the editors' ae and oe for æ and œ. The date of the title page is restored from the print: "M.DCC.XL." Two readings of the whole text for slips of the XML (Claude Sonnet, then Claude Opus), each proposal read on the page image: 6 proposals, 4 corrected ("founded", Ep.6; "the manner in which", C7.14; "notwithstanding" and "that Men", C7.47). The print reads "En fin" and repeats a syllable across a line of a side-note ("consi-|sidered", C7.76): kept. Restored from the print in the notes: the Latin "progressus" (C7.23) and "Aestuat" (C7.36), the Greek "ἀϕέλεια" (C7.38).
- Units: the title page, the dedication, the Epistle, the Preface and chapter VII, by paragraph. A paragraph under 300 characters joins the next. 139 units; 38 notes.
- Reuse: 187 candidates read. Cicero 49 rows (the quotations of chapter VII's notes); Hutcheson's *Essay on the Passions* (1728) 1 row (Ep.15). Quotations both this chapter and the *Principles* (1740) take from Cicero are rows to Cicero only.
- Glosses: 60 English translations of the Latin (55) and the Greek (5) (Claude Sonnet). A reader's source is kept where Turnbull names the author, also in short ("Cic.", "HOR.").
- No divergences and no English layer: the text is English.
