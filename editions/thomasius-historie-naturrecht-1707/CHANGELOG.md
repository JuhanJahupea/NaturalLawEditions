# Changelog: thomasius-historie-naturrecht-1707

Versions are MAJOR.MINOR. MAJOR goes up when a unit id is retired or takes a new meaning. MINOR goes up for any other change to the text, its layers or its reuse tables. Unit ids are the stable part of a citation. A retired id gets an entry in `aliases` in `edition.json`, and the viewer resolves it.

## 1.0 (2026-12-22)

First version. Built by `tools/transcription/thoess_data.py` and `tools/convert_thomasius_essays.py`.

- Base: the first and only print, Thomasius's preface to the German Grotius (Leipzig 1707), BSB copy of the Augsburg library (archive.org 11224313bsb, scans 13–57). The copy's underlining and marginalia are left out.
- Transcription: 45 pages read from the images by Claude Sonnet; Claude Opus read all of them again and made 152 corrections (`texts/thomasius-historie-naturrecht-1707/README.md`). No marks of doubt remain.
- Reading text: long s as s; line-end hyphens joined; no space before a comma, colon, semicolon, question or exclamation mark or a virgule; spelling, umlauts, accents and abbreviations as printed. Running heads, signatures and catchwords are left out.
- Units: the Kurtzer Begriff (Beg) and the 31 paragraphs of the Vorrede (S.1 … S.31). 32 units. 31 side notes stand as margins.
- English layer: Liberty Fund's translation (Hunter, Ahnert and Grunert, 2007), from the Online Library of Liberty XML, aligned by sentence to 31 units (534 sentences). The OLL text has no English for the Kurtzer Begriff. The editors' notes are left out.
- Reuse (`tools/transcription/thoess_shared.py`, every candidate read by hand in `thoess_merge.py`) against Cicero, Seneca, Grotius's *De iure belli ac pacis*, Pufendorf's *Elementa*, *De officio* and *De habitu*, Thomasius's *Institutiones* and the earlier essays: no row kept.
- Divergences: screened against *De habitu*, *De iure belli ac pacis* and the *Institutiones* (`tools/transcription/thoess_div.py`), flagged pairs verified by Claude Opus: none kept. One pair was rejected (S.13 against *Institutiones* Diss. 51).
- Glosses: none. The preface has no Greek.
