# Changelog: turnbull-miracles-1739

Versions are MAJOR.MINOR. MAJOR goes up when a unit id is retired or takes a new meaning. MINOR goes up for any other change to the text, its layers or its reuse tables. Unit ids are the stable part of a citation. A retired id gets an entry in `aliases` in `edition.json`, and the viewer resolves it.

## 1.0 (2026-12-22)

First version. Built by `tools/transcription/tel_data.py`, `tel_qc.py`, `tel_edition.py`, `tel_reuse.py`, `tel_slips.py`, `tel_gloss.py` and `tools/convert_turnbull_life.py`. One of eight editions made from *Education for Life* (`editions/turnbull-correspondence-1718/provenance/PLAN.md`).

- Base: *A Philosophical Enquiry concerning the Connexion between the Miracles and Doctrines of Jesus Christ*, London: R. Willock, 1739, the third edition (first 1731), in M. A. Stewart and Paul Wood's text as Liberty Fund prints it in *Education for Life* (2014), from the Online Library of Liberty XML (title 2830). The editors' introduction, notes and bracketed additions are left out. Turnbull's notes are kept.
- Page links go to the ECCO film on archive.org (bim_eighteenth-century_a-philosophical-enquiry-_turnbull-george_1739). 101 pages placed.
- QC: the text against the OCR of the 1739 film, with the editions of 1732 and 1731 as second copies (`tools/transcription/tel_qc.py`): 0.892 of the words match. 54 places where two copies agree against the text, 6 like-shaped words and 7 spellings were read: OCR noise and the editors' silent corrections of misprints. No change. Two readings of the whole text for slips of the XML (Claude Sonnet, then Claude Opus), each proposal read on the page image: 10 proposals, 4 corrected ("ratione illas" in the Latin of Polybius, P1.0.4; "task", P1.2.2; "Mark xiii. 11", P2.5.2; "GOD would", Q.3.1). The print itself reads "sufficent", "obsure", "forciby", "Disperates" and "Werinfelsius": kept.
- Units: the title page, the advertisement, the preface, the advertisement to this edition; Part I (introduction and Sections I–IV), Part II (Sections I–X), Part III (Sections I–IX), the eight Queries and the Appendix, by paragraph. A paragraph under 300 characters joins the next. 160 units; 58 notes.
- Reuse: 96 candidates read. Cicero 1 row (*De senectute* 85). The *Principles* (1740) repeats long passages of Parts II and III; those rows belong to that edition.
- Glosses: 10 English translations of the Latin (7) and the Greek (3) (Claude Sonnet). A reader's source is kept where Turnbull names the author, also in short ("Cic.", "HOR.").
- No divergences and no English layer: the text is English.
