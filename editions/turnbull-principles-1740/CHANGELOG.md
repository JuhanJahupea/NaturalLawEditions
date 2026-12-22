# Changelog: turnbull-principles-1740

Versions are MAJOR.MINOR. MAJOR goes up when a unit id is retired or takes a new meaning. MINOR goes up for any other change to the text, its layers or its reuse tables. Unit ids are the stable part of a citation. A retired id gets an entry in `aliases` in `edition.json`, and the viewer resolves it.

## 1.0 (2026-12-22)

First version. Built by `tools/transcription/tur_data.py`, `tools/transcription/tur_edition.py` and `tools/convert_turnbull.py`.

- Base: London 1740, two volumes, in Alexander Broadie's text as Liberty Fund prints it (2005), from the Online Library of Liberty XML (titles 1342, 1822). Broadie takes in the errata of vol. 1, corrects manifest misprints and keeps the spelling. His introduction, notes, bracketed additions, bibliography and index are left out.
- QC: the text against the OCR of two copies of each volume (ECCO films; the Boston Public Library copy of vol. 1): 0.948 of the words match. 114 places where both copies agree against the text were read on the images. 37 slips of the XML, changes of wording or spelling with no erratum behind them, are restored from the print (`provenance/PLAN.md`).
- Units: the title pages (TitA, TitB, TitC); the dedication (Ded), epistle dedicatory (Ep.1–5) and prefaces (Pref.1–21, PrefC.1–5); vol. 1 Part I (M1), Part II (M2) and the Conclusion with its corolaries (MC), by chapter and paragraph; the advertisement (Adv); vol. 2's Introduction (C0) and Sections I–IV (C1–C4), by proposition, corolary or query (numbered in sequence) and paragraph; the contents of each volume (CnA, CnB). A paragraph under 300 characters joins the next. 1,045 units; 417 notes; 293 margins. Page links go to the ECCO films on archive.org.
- Reuse (`tools/transcription/tur_reuse.py`): shared wording against every edition of the collection and the Latin of Cicero and Seneca; 192 candidates read. Cicero 117 rows, Seneca 10, Hutcheson's *Essay on the Passions* 27, his *Inquiry* 5. Quotations both texts take from a common source are left out.
- Glosses: 803 English translations of the Latin and Greek in the text and notes (Claude Sonnet).
- No divergences and no English layer: the text is English.
