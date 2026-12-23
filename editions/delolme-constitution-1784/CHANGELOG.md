# Changelog: delolme-constitution-1784

Versions are MAJOR.MINOR. MAJOR goes up when a unit id is retired or takes a new meaning. MINOR goes up for any other change to the text, its layers or its reuse tables. Unit ids are the stable part of a citation. A retired id gets an entry in `aliases` in `edition.json`, and the viewer resolves it.

## 1.0 (2026-12-22)

First version. Built by `tools/transcription/dlc_data.py`, `dlc_edition.py` and `tools/convert_delolme.py`.

- Base: London 1784, the fourth edition, De Lolme's last revision of his English version, in David Lieberman's text as Liberty Fund prints it (2007), from the Online Library of Liberty XML (title 2089). His introduction, notes, double square brackets, guide to further reading and index are left out. De Lolme's notes are kept.
- The French original (Amsterdam 1771) is not in the collection (`provenance/PLAN.md`, step 0).
- Pages: the 1784 page breaks of the XML; each page linked to its leaf of the New York Public Library copy on archive.org (`constitutioneng06lolmgoog`).
- QC: the text against the OCR of three copies of 1784, word by word (`tools/transcription/dlc_qc.py`). 131 places where two or three copies agree against the text were read. Two readings of the whole text for slips of the XML (Claude Sonnet, then Claude Opus), each proposal checked against the three copies. 15 slips corrected from the print (`provenance/PLAN.md`). The misprints of 1784 are kept ("resolulution", "beomes").
- Units: the title page, the dedication, the contents; the advertisement, its postscript and the introduction; Book I, chapters I–XIV; Book II, chapters I–XXI. A paragraph under 300 characters joins the next. 761 units; 263 notes.
- Reuse (`tools/transcription/dlc_reuse.py`): 68 candidates read; 10 rows kept, all Cicero, whom De Lolme names in his notes.
- Glosses: 119 English translations of the Latin and the Greek in the text and the notes (Claude Sonnet). The French is not glossed.
- No divergences and no English layer: the text is English.
