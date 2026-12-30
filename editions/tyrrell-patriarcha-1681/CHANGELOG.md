# Changelog: tyrrell-patriarcha-1681

Versions are MAJOR.MINOR. MAJOR goes up when a unit id is retired or takes a new meaning. MINOR goes up for any other change to the text, its layers or its reuse tables. Unit ids are the stable part of a citation. A retired id gets an entry in `aliases` in `edition.json`, and the viewer resolves it.

## 1.0 (2026-12-30)

First version. Built by `tools/transcription/tyr_data.py`, `tools/transcription/tyr_edition.py` and `tools/convert_tyrrell.py` (`provenance/PLAN.md`).

- Base: London: printed for Richard Janeway, 1681 (Wing T3591), the only edition, in the EEBO-TCP keyed text (A64092, CC0). The Online Library of Liberty text (title 2168) and the OCR of the archive.org film are the check witnesses.
- Text: spelling, capitals, italics and punctuation of 1681. Long s as s. The swash V of the print stays ("Vsurper"). Misprints stay.
- Units: the frontispiece (Fr), the title page (Tit), the preface (Pref.1–8), chapters I–IV by paragraph (C1.1–63, C2.1–42, C3.1–10, C4.1–90), the errata (Err.1–2), the addenda (Add.1). 218 units, 103 side-notes, 253 page breaks.
- Corrections layer (`layers/corrections.json`): 405 items. 189 letters or words the TCP keyers could not read, filled from the OLL text where it agrees with the OCR; 97 read on the page images by two readers (Claude Sonnet and Claude Opus) and, where they differed, a check by Claude Opus; 24 places of Greek read on the page images; 59 keying slips corrected; 17 misprints of the print that the keyers had corrected, restored; 19 places the film does not show clearly (the gutter, or the readers disagree), left as the TCP text has them, with the readings in the note.
- Errata layer (`layers/errata.json`): the errata and addenda printed at the end of the book, placed in the text and not applied. 180 errata placed, 6 not placed (listed in the layer's description); the 4 addenda placed at the place each names.
- Translations layer (`layers/glosses.json`): 95 English translations of the Latin (66), French (5) and Greek (24), by Claude Sonnet.
- Divergences layer (`layers/divergences.json`): 114 places where Tyrrell answers a passage of Filmer and the two answer the question differently (*Patriarcha* 33, the tracts 81), screened by Claude Sonnet and kept by Claude Opus.
- Reuse tables (`passes/`): Filmer's *Patriarcha* (82 rows) and his other tracts of 1679 (166 rows); Grotius, *De iure belli ac pacis* (11 rows, from Tyrrell's citations); Pufendorf, *De iure naturae et gentium* (6 rows: two citations, and four passages of VII.4.11 and VII.4.14 that Tyrrell translates without naming the place).
- Page links open the 1681 film on archive.org at the same page.
- No changes layer: there is one edition.
