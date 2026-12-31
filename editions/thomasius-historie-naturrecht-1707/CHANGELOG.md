# Changelog: thomasius-historie-naturrecht-1707

Versions are MAJOR.MINOR. MAJOR goes up when a unit id is retired or takes a new meaning. MINOR goes up for any other change to the text, its layers or its reuse tables. Unit ids are the stable part of a citation. A retired id gets an entry in `aliases` in `edition.json`, and the viewer resolves it.

## 1.1 (2026-12-31)

- Corrections to the transcription (open problem 25.7): 2 words that the transcription gave in "I" are the Fraktur capital and now take "J": Jtalien twice, in S.19 (scans 37 and 38). They are recorded in `tools/transcription/thoess_fix.py`; the page file and text.json are rebuilt. Each correction keeps the length of its unit, so no span of a layer, pass or table moves. No row's passage or source holds a corrected word (`thoess_fix.py --check`).
- How found: `tools/transcription/thoess_ij.py` lists every word in "I" in the four Fraktur essays: 70 places on 60 scans. Claude Opus read each on a crop of the page image (`tools/transcription/IJ_PROMPT_THOESS.md`) and named its face: Fraktur, roman, italic or a decorated initial. "I" becomes "J" only where the image shows the Fraktur capital, by the transcription rule ("J" for the one I/J capital of Fraktur). Roman and italic capitals and misprints stay as printed.
- The crop of scan 37 began a line below the word, and Claude Opus could not read it. A crop cut again a line higher was read in the same job; that reading is not Claude Opus's.
- Error measured: 2 of the 11 words in "I" in this essay were the Fraktur capital; 9 are roman and stay. Across the four Fraktur essays, 11 of 70. 10 of Claude Opus's readings, in four essays, were read again on the crops; all 10 agree.
- Not compared: words in "J" (a "J" where the print has a roman I) were not listed or read. Nothing else in the text changed.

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
