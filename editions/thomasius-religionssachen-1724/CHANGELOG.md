# Changelog: thomasius-religionssachen-1724

Versions are MAJOR.MINOR. MAJOR goes up when a unit id is retired or takes a new meaning. MINOR goes up for any other change to the text, its layers or its reuse tables. Unit ids are the stable part of a citation. A retired id gets an entry in `aliases` in `edition.json`, and the viewer resolves it.

## 1.0 (2026-12-22)

First version. Built by `tools/transcription/thoess_data.py` and `tools/convert_thomasius_essays.py`.

- Base: the first print, *Gemischte Händel*, Zweyter Theil (Halle 1724), I. Handel, pp. 1–43, BSB copy of the Augsburg library (archive.org 11246028bsb, scans 21–63).
- Transcription: 43 pages read from the images by Claude Sonnet; Claude Opus read all of them again and made 93 corrections (`texts/thomasius-religionssachen-1724/README.md`). 4 marks of doubt remain.
- Reading text: long s as s; line-end hyphens joined; no space before a comma, colon, semicolon, question or exclamation mark or a virgule; spelling, umlauts, accents and abbreviations as printed. Running heads, signatures and catchwords are left out.
- Units: the Vorrede (S.0) and the 98 theses (S.1 … S.98). 99 units, 71 footnotes, 24 side notes.
- English layer: Liberty Fund's translation (Hunter, Ahnert and Grunert, 2007), from the Online Library of Liberty XML, aligned by sentence to the 99 units (153 sentences). The editors' notes are left out.
- Reuse (`tools/transcription/thoess_shared.py`, every candidate read by hand in `thoess_merge.py`) against Cicero, Seneca, Grotius's *De iure belli ac pacis*, Pufendorf's *Elementa*, *De officio* and *De habitu*, Thomasius's *Institutiones* and the earlier essays: 41 rows against *De habitu*. The note of S.49 quotes a phrase of § 40 ("Nec ad civitatem religione Christiana"). 40 rows are the footnotes that cite *De habitu* by section.
- Divergences: screened against *De habitu*, *De iure belli ac pacis* and the *Institutiones* (`tools/transcription/thoess_div.py`), flagged pairs verified by Claude Opus: 1 kept. S.49 diverges from *De habitu* § 40 (severity 2): Pufendorf holds that the commonwealth does not need the Christian religion; Thomasius holds that it brings the commonwealth much benefit and must alter it. Rejected: 3 pairs.
- Glosses: English for 2 Greek words.
