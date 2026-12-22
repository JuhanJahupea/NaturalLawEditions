# Changelog: thomasius-an-haeresis-1697

Versions are MAJOR.MINOR. MAJOR goes up when a unit id is retired or takes a new meaning. MINOR goes up for any other change to the text, its layers or its reuse tables. Unit ids are the stable part of a citation. A retired id gets an entry in `aliases` in `edition.json`, and the viewer resolves it.

## 1.0 (2026-12-22)

First version. Built by `tools/transcription/thoess_data.py` and `tools/convert_thomasius_essays.py`.

- Base: the first print (Halle 1697, respondent Johann Christoph Rube), Naples copy, Google scan (archive.org bub_gb_tc8iWKzG2BEC). The German version of 1705 is not transcribed.
- Transcription: 48 pages read from the images by Claude Sonnet; Claude Opus read all of them again and made 255 corrections (`texts/thomasius-an-haeresis-1697/README.md`). 13 marks of doubt remain.
- Reading text: long s as s; line-end hyphens joined; no space before a comma, colon, semicolon, question or exclamation mark; spelling, accents, ligatures and italics as printed. Running heads, signatures and catchwords are left out.
- Units: the title page (Tit); the dialogue in 12 sections (S.1 … S.12); the Summaria (Sum); the praeses's letter to the respondent (Ep). 15 units, 56 footnotes. The print heads section VI "IV."; the unit is S.6. Note (a) on p. 39 has no call; it stands with S.12.
- English layer: Liberty Fund's translation (Hunter, Ahnert and Grunert, 2007), from the Online Library of Liberty XML, aligned by sentence to 13 units (837 sentences). The title page and the letter have none; Liberty Fund does not print the letter. Thomasius's lettered notes are kept; the editors' notes are left out.
- Reuse (`tools/transcription/thoess_shared.py`, every candidate read by hand in `thoess_merge.py`) against Cicero, Seneca, Grotius's *De iure belli ac pacis*, Pufendorf's *Elementa*, *De officio* and *De habitu*, Thomasius's *Institutiones* and the earlier essays: 2 rows against *De iure belli ac pacis* II.20.50: Augustine (S.3) and Salvian (S.7), quoted word for word as Grotius quotes them.
- Divergences: screened against *De habitu*, *De iure belli ac pacis* and the *Institutiones* (`tools/transcription/thoess_div.py`), flagged pairs verified by Claude Opus: 1 kept. S.10 partly diverges from *De habitu* § 27 on Matthew 18:17 (severity 2). Rejected: 1 pair.
- Glosses: English for 14 Greek passages.
