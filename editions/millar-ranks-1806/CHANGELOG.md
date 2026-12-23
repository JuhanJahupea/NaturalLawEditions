# Changelog: millar-ranks-1806

Versions are MAJOR.MINOR. MAJOR goes up when a unit id is retired or takes a new meaning. MINOR goes up for any other change to the text, its layers or its reuse tables. Unit ids are the stable part of a citation. A retired id gets an entry in `aliases` in `edition.json`, and the viewer resolves it.

## 1.0 (2026-12-22)

First version. Built by `tools/transcription/mro_data.py`, `mro_edition.py`, `mro_reuse.py` and `tools/convert_millar_ranks.py`; the glosses by `sys_gloss.py`, `mro_gloss_prep.py` and `mro_layers_check.py`.

- Base: Edinburgh 1806, the fourth edition, with John Craig's Account of Millar, in Aaron Garrett's text as Liberty Fund prints it (2006), from the Online Library of Liberty XML (title 287). The text of 1806 is that of London 1779, Millar's last revision, in the spelling of the 1806 printer. His introduction, notes, double square brackets, appendices 1 and 3, bibliography and index are left out. Millar's and Craig's notes are kept.
- Page breaks of 1806, with page links to the copy of the Asiatic Society of Mumbai on archive.org. The title page and the contents are those of 1806.
- Appendix: Millar's Preface to the first edition (London 1771), with its page breaks and page links to the London film. Its last paragraph, which Garrett replaces by a note, is transcribed from the film.
- QC: the text against the OCR of two copies of 1806, the 1779 film and its 1781 reissue, and two editions of 1771 for the Preface (`tools/transcription/mro_qc.py`). 228 places where both copies of 1806 agree against the text and 310 places where 1779 differs from 1806 were read. Two readings of the whole text for slips (Claude Sonnet, then Claude Opus): 53 proposals, each checked against the OCR of both copies of 1806 and, where the OCR was unclear, the page image; 7 accepted, where 1806 prints the reading. 33 slips of the XML corrected in all, four of them spellings of the time that Garrett made modern (`provenance/PLAN.md`). 1806's own misprints stay. The 257 periods Garrett adds after Mr, Mrs, Dr and St are taken away, as 1806 prints them. The note marks are those of 1806, which start again on each page (81 of Garrett's 235 marks changed).
- Units: the title page, Craig's dedication, the contents; Craig's Account and the Introduction by paragraph; Chapters I–VI by section and paragraph; the 1771 Preface. A paragraph under 300 characters joins the next. 581 units; 235 notes; 378 page breaks.
- Reuse (`tools/transcription/mro_reuse.py`): 178 candidates read; 15 kept, 19 rows, all with Millar's *Historical View of the English Government* (1803): 12 passages Millar repeats there and 3 quotations of it in Craig's Account.
- Glosses: 64 English translations of the Latin (44), French (17) and Greek (3) in the text and the notes (Claude Sonnet).
- No divergences and no English layer: the text is English.
