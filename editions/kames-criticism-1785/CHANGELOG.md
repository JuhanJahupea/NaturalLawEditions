# Changelog: kames-criticism-1785

Versions are MAJOR.MINOR. MAJOR goes up when a unit id is retired or takes a new meaning. MINOR goes up for any other change to the text, its layers or its reuse tables. Unit ids are the stable part of a citation. A retired id gets an entry in `aliases` in `edition.json`, and the viewer resolves it.

## 1.1 (2026-12-24)

- New variants layer, "1762 edition": a collation of the keyed text of 1762 (ECCO-TCP K035616.001-.003) with 1785, unit by unit (`tools/transcription/kames_collate.py kec`). 6880 items, c62.0001 to c62.6880: 4803 changed, 1244 dropped, 720 added, 77 notes added, 25 notes dropped, 11 headings worded otherwise. 43 are not placed. The editions between were not read, so each change is dated after 1762. The items name the page of 1762 and link its leaf on the ECCO film. Not listed: differences of spelling or word division only (545). Jones's notes on 1762 are editor's notes and are not taken in; each of the 19 places they name has items of the collation.
- Text: four compounds that 1785 divides at a line end take the form that 1762 prints in mid-line: "Whitsun-week" (C1.6), "over-rate" (C18.s2.20), "fairy-land" (C24.29), "sign-post" (C25.1). "semi-pause" (C18.s4.12) stays (`provenance/PLAN.md`, step 7).
- Index: its 1890 page references link to the unit in which that page of 1785 begins. 588 units list the index entries that cite them.
- No unit id is retired.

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
