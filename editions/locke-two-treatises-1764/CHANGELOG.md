# Changelog: locke-two-treatises-1764

Versions are MAJOR.MINOR. MAJOR goes up when a unit id is retired or takes a new meaning. MINOR goes up for any other change to the text, its layers or its reuse tables. Unit ids are the stable part of a citation. A retired id gets an entry in `aliases` in `edition.json`, and the viewer resolves it.

## 1.0 (2026-12-30)

First version. Built by `tools/transcription/lok_data.py`, `lok_1690.py`, `lok_reuse.py`, `lok_div.py`, `lok_gloss.py`, `lok_edition.py` and `tools/convert_locke.py`.

- Base: London 1764, Thomas Hollis's edition, the first to print Locke's last corrections, in the Liberty Fund XML (OLL title 222). The editor's matter of OLL is left out. Page breaks and page links of 1764 (the John Carter Brown Library copy on archive.org).
- QC: the text against the OCR of three copies of 1764, word by word (`tools/transcription/lok_qc.py`). The places where the copies or a non-word screen disagree with the text are read on the page images: 24 slips of the XML corrected; misprints of 1764 kept. The Greek and Hebrew set as printed (`provenance/PLAN.md`).
- Units: the title page, Hollis's note, the half-title, the preface and the two contents; the First Treatise (I.1–I.169) and the Second Treatise (II.1–II.243) by section. 420 units; 11 notes of Locke.
- Changes layer `editions`: a collation of the keyed text of 1690 (EEBO-TCP A48901) with 1764, dated by the OCR of the editions of 1694, 1698 and 1713. 818 items. Five keying slips of the 1690 text corrected on the EEBO film.
- Reuse: Filmer's *Patriarcha* (1680) 78 rows, Filmer's other tracts (1679) 59, Hooker's *Laws* (Keble, 1888) 16, Grotius's *De iure belli ac pacis* (1646) 2. The table of Mackintosh's *Letter to Pitt* (1792) now points to this edition (II §§ 157–158).
- Divergences: 59 places where Locke's First Treatise answers a question of Filmer otherwise, 34 against *Patriarcha* and 25 against the other tracts (Claude Sonnet screen, Claude Opus verify).
- Glosses: 31, of the Latin, French, Greek and Hebrew.
