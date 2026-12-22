# Changelog: kames-essays-1779

Versions are MAJOR.MINOR. MAJOR goes up when a unit id is retired or takes a new meaning. MINOR goes up for any other change to the text, its layers or its reuse tables. Unit ids are the stable part of a citation. A retired id gets an entry in `aliases` in `edition.json`, and the viewer resolves it.

## 1.0 (2026-12-22)

First version. Built by `tools/transcription/km_data.py`, `km_variants.py`, `km_edition.py` and `tools/convert_kames.py`.

- Base: Edinburgh 1779, the third edition, Kames's last revision, in Mary Catherine Moran's text as Liberty Fund prints it (2005), from the Online Library of Liberty XML (title 1352). Her introduction, notes, square brackets, bibliography and index are left out. Kames's notes are kept.
- No scan of 1779 was found. The XML has no page numbers, so the edition has no page breaks and no page links.
- QC: the text against 1751 (ECCO-TCP keyed text) and 1758 (OCR of the ECCO film), word by word (`tools/transcription/km_qc.py`). 306 places where both agree against the text were read: Kames's revisions. Two readings of the whole text for slips of the XML (Claude Sonnet, then Claude Opus), each proposal checked against 1751 and 1758. 90 slips corrected (`provenance/PLAN.md`). The title page reads "Corrected and Improved", as the edition's title does; the XML has "Approved".
- Units: the title page, the two prefaces and the contents; Part I, Essays I–IV and the Appendix; Part II, Essays I–VIII. Part I Essay II by chapter, Part II Essays II and VIII by section. A paragraph under 300 characters joins the next. 394 units; 77 notes.
- Variants layer `editions`: Moran's appendix of significant readings of 1751 and 1758, 23 notes on their place in the text, her sigla given as years, her quotations of the earlier text kept.
- Reuse (`tools/transcription/km_reuse.py`): 30 candidates read; 5 kept. Cicero 3 (*De fato* 13 and 28, *De natura deorum* 1.84); Hutcheson's *Inquiry* 2 (the definitions of moral goodness and of obligation Kames quotes).
- Glosses: 17 English translations of the Latin (Claude Sonnet).
- No divergences and no English layer: the text is English.
