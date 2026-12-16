# Changelog: grotius-de-jure-praedae-1605

Versions are MAJOR.MINOR. MAJOR goes up when a unit id is retired or takes a new meaning. MINOR goes up for any other change to the text, its layers or its reuse tables. Unit ids are the stable part of a citation. A retired id gets an entry in `aliases` in `edition.json`, and the viewer resolves it.

## 1.0 (2026-12-16)

First version. Built by `tools/transcription/ham68_data.py` and `tools/convert_grotius_de_jure_praedae_1605.py`.

- Base: H. G. Hamaker's edition of the manuscript (The Hague: Nijhoff, 1868), the only printing of the whole Latin text; the Internet Archive copy HugonisGrotiiDeJurePraedaeCommentariusByH.G.Hamaker. The manuscript (Leiden University Library, BPL 917) is not transcribed (`provenance/PLAN.md`).
- Transcription: 359 pages read from the images by Claude Sonnet; Claude Opus read 101 of them again (the pages with most Greek, most unknown words, marks of doubt) and made 96 corrections (`texts/grotius-de-jure-praedae-1605/README.md`). Hamaker's errata (p. XII) are applied in 15 places. His own notes, set in square brackets, are left out with their calls (44); his brackets inside Grotius's notes are removed.
- Units: Capita I–XV by Hamaker's paragraphs, split again where one of Grotius's divisional side notes (Regula, Lex, Articulus, Pars, Conclusio, Corollarium, Problema and the like) stands beside a new sentence, and, in 77 places, where a paragraph of more than 6,000 characters meets a paragraph start of the English of 2006. Ids are chapter and number: II.10 = Caput II, ¶ 10. The numbers are the edition's, not Hamaker's (he prints none). Grotius's list of the documents to be appended (p. 345) is the unit Doc; Hamaker's Documenta are left out. 322 units.
- Seven of Grotius's notes have no call in the print (scans 52, 53, 71 (2), 257, 296); they stand with the unit that holds the last line of their page. On scan 257 the note printed "2" answers the call 3.
- Page links open the same page of the Internet Archive copy.
- English layer: Gwladys L. Williams's translation, revised by Martine Julia van Ittersum (*Commentary on the Law of Prize and Booty*, Liberty Fund, 2006), from the text of Liberty Fund's PDF (`tools/transcription/en_extract_praedae.py`). Each chapter is aligned with the Latin by sentence length, the English divided among the units, and each unit aligned again (`en_align_praedae.py`): 320 units, 3,103 groups, 1,947 of them one sentence to one. Without English: II.4 and II.9, short units whose Latin is translated inside one English sentence with the unit before or after. The editors' folio marks, side labels, notes and introduction are left out.
