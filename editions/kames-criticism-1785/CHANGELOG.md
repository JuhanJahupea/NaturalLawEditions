# Changelog: kames-criticism-1785

Versions are MAJOR.MINOR. MAJOR goes up when a unit id is retired or takes a new meaning. MINOR goes up for any other change to the text, its layers or its reuse tables. Unit ids are the stable part of a citation. A retired id gets an entry in `aliases` in `edition.json`, and the viewer resolves it.

## 1.0 (2026-12-23)

First version. Built by `tools/transcription/kec_data.py`, `kec_edition.py` and `tools/convert_kames_criticism.py`; glosses by `kec_gloss.py`, `sys_gloss.py` and `kec_gloss_shift.py`.

- Base: Edinburgh 1785, the sixth edition, the last Kames prepared, in Peter Jones's text as Liberty Fund prints it (2005), from the Online Library of Liberty XML (titles 1430 and 1431). His introduction, editor's note, numbered notes, square brackets, bibliography and index are left out. Kames's notes and his index are kept.
- Page breaks: the 1785 page numbers Jones marks. Each page links to its image in the ECCO film of the volume on archive.org.
- QC: each unit against the OCR of two 1785 copies (the ECCO film, the Bayerische Staatsbibliothek copy) and the 1762 keyed text of ECCO-TCP, word by word (`tools/transcription/kec_qc.py`). 593 places where two witnesses agree against the text were read; the rest on the page image. 76 slips and changes of the XML corrected, 46 of them in a second reading for words joined or split. Two readings of the whole text for slips (Claude Sonnet, 119 proposals; then Claude Opus, 55), each proposal checked against the two 1785 copies and the page image: 33 more corrected, among them the long s of the print read as f ("sire", "sail", "sacer", "sour grapes"). 109 slips corrected in all (`provenance/PLAN.md`). Kames's misquotations and the slips of the 1785 print are kept. Jones's corrections of plain misprints of 1785 are kept.
- Units: the two title pages, the dedication, the preface to the second edition, the contents, the introduction, chapters I–XXV with the appendix to chapter IX, the appendix of terms defined, the index. Chapter II by part and section, chapters XVIII and XX by section. A paragraph of the print with its quotations is a unit; one under 300 characters joins the next. 1123 units; 351 notes.
- Reuse: table `cicero-latin`, 11 rows, the Latin of Cicero that Kames quotes (`tools/transcription/kec_reuse.py`). Kames's own later books are not tables of this edition.
- Glosses: 325 English translations of the Latin (237), French (68) and Italian (20) in the text and the notes (Claude Sonnet), most of them the quotations set off in lines. Not checked by hand.
- Glosses merged again with the source test of `sys_gloss.py` that also looks for any capitalized word of the source, cut to four letters, in the context ("Aeneid.", "Horat."): 206 of the 233 sources the translator named are kept, not 110.
- No divergences, no variants layer and no English layer: the text is English, and Jones's few notes on 1762 are left out.
