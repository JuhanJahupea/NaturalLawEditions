# Changelog: thomasius-kirchengehen-1725

Versions are MAJOR.MINOR. MAJOR goes up when a unit id is retired or takes a new meaning. MINOR goes up for any other change to the text, its layers or its reuse tables. Unit ids are the stable part of a citation. A retired id gets an entry in `aliases` in `edition.json`, and the viewer resolves it.

## 1.0 (2026-12-22)

First version. Built by `tools/transcription/thoess_data.py` and `tools/convert_thomasius_essays.py`.

- Base: the first print, *Gemischte Händel*, Dritter Theil (Halle 1725), III. Handel, pp. 177–208, BSB copy of the Augsburg library (archive.org 11246029bsb, scans 189–220).
- Transcription: 32 pages read from the images by Claude Sonnet; Claude Opus read all of them again and made 272 corrections (`texts/thomasius-kirchengehen-1725/README.md`). 2 marks of doubt remain.
- Reading text: long s as s; line-end hyphens joined; no space before a comma, colon, semicolon, question or exclamation mark or a virgule; spelling, umlauts, accents and abbreviations as printed. Running heads, signatures and catchwords are left out.
- Units: the 8 §§ (S.1 … S.8). 8 side notes stand as margins.
- English layer: Liberty Fund's translation (Hunter, Ahnert and Grunert, 2007), from the Online Library of Liberty XML, aligned by sentence to the 8 units (181 sentences). The editors' notes are left out.
- Reuse (`tools/transcription/thoess_shared.py`, every candidate read by hand in `thoess_merge.py`) against Cicero, Seneca, Grotius's *De iure belli ac pacis*, Pufendorf's *Elementa*, *De officio* and *De habitu*, Thomasius's *Institutiones* and the earlier essays: 2 rows against the *Mittel-Dingen* of 1705: S.1, a close paraphrase of H.1.15; S.5, a citation of the treatise by title.
- Divergences: screened against *De habitu*, *De iure belli ac pacis* and the *Institutiones* (`tools/transcription/thoess_div.py`), flagged pairs verified by Claude Opus: none kept. One pair was rejected (S.2 against *De habitu* § 48).
- Glosses: English for 1 Greek word.
