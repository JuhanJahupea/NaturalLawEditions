# Changelog: millar-historical-view-1803

Versions are MAJOR.MINOR. MAJOR goes up when a unit id is retired or takes a new meaning. MINOR goes up for any other change to the text, its layers or its reuse tables. Unit ids are the stable part of a citation. A retired id gets an entry in `aliases` in `edition.json`, and the viewer resolves it.

## 1.0 (2026-12-22)

First version. Built by `tools/transcription/mhv_data.py`, `mhv_edition.py` and `tools/convert_millar_view.py`.

- Base: London 1803, the posthumous edition in four volumes, in Mark Salber Phillips and Dale R. Smith's text as Liberty Fund prints it (2006), from the Online Library of Liberty XML (title 1886). Their introduction, numbered notes, double square brackets, appendices and index are left out. Millar's notes are kept.
- Page breaks of 1803 from the XML. Page links to the Bayerische Staatsbibliothek copy on archive.org; vol. I, pp. 96 and 97, wanting there, to the copy of the Digital Library of India.
- QC: the text against the OCR of two copies of 1803, and Books I and II against 1787 and 1790, word by word (`tools/transcription/mhv_qc.py`). The places where both copies of 1803 agree against the text were read, and the doubtful ones looked at on the scans. Two readings for slips, by Claude Sonnet and Claude Opus (104 proposals), each checked on the scans of 1803 (`tools/transcription/mhv_slipcheck.py`). 44 corrections: wording and period spellings the XML changed, the editors' "[from]", and slips of the XML where the 1803 print reads otherwise (`provenance/PLAN.md`). 24 "=" signs of the XML dropped. Liberty Fund's corrections of plain misprints are kept. Misprints of 1803 that Liberty Fund prints are kept. A note the XML gives twice is given once.
- Units: title pages and contents of the four volumes; the advertisement of 1803, the dedication, the introductions of vols. I and III; vol. I, Book I; vol. II, Book II; vol. III, Book I; vol. IV, Book II; by chapter, section and paragraph. A paragraph under 300 characters joins the next. 1,764 units; 388 notes.
- Reuse (`tools/transcription/mhv_reuse.py`): 198 candidates read; 19 rows kept. Millar's *Origin of the Distinction of Ranks* 17 (Millar repeats his own sentences); Cicero, *De officiis* 1.150 and 1.151, 2.
- Glosses: 110 English translations of the Latin (109) and Greek (1) in the text and the notes, by Claude Sonnet, not checked by hand (`layers/glosses.json`).
