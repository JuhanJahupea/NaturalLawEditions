# Changelog: grotius-mare-liberum-1609

Versions are MAJOR.MINOR. MAJOR goes up when a unit id is retired or takes a new meaning. MINOR goes up for any other change to the text, its layers or its reuse tables. Unit ids are the stable part of a citation. A retired id gets an entry in `aliases` in `edition.json`, and the viewer resolves it.

## 1.0 (2026-12-16)

First version. Built by `tools/transcription/mlb09_data.py` and `tools/convert_grotius_mare_liberum_1609.py`.

- Base: the first edition (Leiden: Elzevir, 1609), anonymous; Koninklijke Bibliotheek, The Hague, 893 G 6 (archive.org ned-kbn-all-00009105-001). Grotius revised chapter XII of *De jure praedae* into this book (`provenance/PLAN.md`).
- Transcription: 80 pages read from the images by Claude Sonnet; Claude Opus read all of them again and made 262 corrections (`texts/grotius-mare-liberum-1609/README.md`). The sixteen errata of the print (scan 23) are applied. Nine places where the compositor set two words without a space are spaced.
- Reading text: long s as s; a swash J before a consonant as I ("Jndos", "Jtaque"); spaces after commas, colons and semicolons as a modern reader expects; tildes, ligatures, e caudata and "q;" as printed.
- Units: the title page (Tit), the list of chapters (Cap), the dedication (Ded.1–12), the chapters (I.1 ... XIII.5) and the appendix (App.1, the notice; App.2 and App.3, the two letters of the king of Spain). The print sets the dedication and each chapter as one paragraph; they are cut where Hakluyt's English begins a paragraph, if both parts keep 300 characters (96 cuts). 115 units, median 699 characters, longest 2,147.
- Page 66 is printed "42"; the edition calls it p. 66. Page links open the same page of the archive.org copy.
- English layer: Richard Hakluyt's translation (*The Free Sea*, ed. David Armitage, Liberty Fund, 2004), from the Online Library of Liberty PDF (`tools/transcription/en_extract_freesea.py`); page numbers are the PDF's. Each section is aligned with the Latin by sentence length, the English divided among the units, and each unit aligned again (`en_align_mare.py`): 113 units, 435 groups, 341 of them one sentence to one. The PDF lacks many Greek letters; the Greek passages are taken from the Latin of 1609 (26 passages). Hakluyt translates the text before its errata ("the interpreters affirmed" for "intrepide affirmarunt", III.2). Without English: Tit and Cap. Left out: Armitage's introduction, notes and the texts of Welwod and Grotius's reply.
