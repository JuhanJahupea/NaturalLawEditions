# Changelog: thomasius-kirchengehen-1725

Versions are MAJOR.MINOR. MAJOR goes up when a unit id is retired or takes a new meaning. MINOR goes up for any other change to the text, its layers or its reuse tables. Unit ids are the stable part of a citation. A retired id gets an entry in `aliases` in `edition.json`, and the viewer resolves it.

## 1.1 (2026-12-31)

- Corrections to the transcription (open problem 25.7): 8 words that the transcription gave in "I" are the Fraktur capital and now take "J": Jch 4, Jn 1, Jnhalt 1 (printed "Jn-|halt"), Jhr 1, Jnſiegel 1, in S.2, S.3, S.4, S.6 and S.7 (scans 196–218). They are recorded in `tools/transcription/thoess_fix.py`; the page file and text.json are rebuilt. Each correction keeps the length of its unit, so no span of a layer, pass or table moves. No row's passage or source holds a corrected word (`thoess_fix.py --check`).
- How found: `tools/transcription/thoess_ij.py` lists every word in "I" in the four Fraktur essays: 70 places on 60 scans. Claude Opus read each on a crop of the page image (`tools/transcription/IJ_PROMPT_THOESS.md`) and named its face: Fraktur, roman, italic or a decorated initial. "I" becomes "J" only where the image shows the Fraktur capital, by the transcription rule ("J" for the one I/J capital of Fraktur). Roman and italic capitals and misprints stay as printed.
- Error measured: 8 of the 15 words in "I" in this essay were the Fraktur capital; 7 are roman and stay. Across the four Fraktur essays, 11 of 70. 10 of Claude Opus's readings, in four essays, were read again on the crops; all 10 agree.
- Not compared: words in "J" (a "J" where the print has a roman I) were not listed or read. Nothing else in the text changed.
- Incoming links (open problem 25.10): 1 row added to the table against the *Mittel-Dingen* (`passes/additions.json`, step IL; the table now has 3 rows). S.2 cites "Thomasius de Jure Princ. circa adiap. §. 1." for the point that staying away from public worship neither offends a fellow Christian nor breaks the bond of society; the row points to H.1.1, which holds that natural religion requires no external worship. Label citation, confidence 0.7.
- How found: `tools/transcription/thoess_links.py` screened the later texts of the collection, and the six essays among themselves for citations, by Thomasius's name, the titles, respondents and topics of the essays, and their shared wording (50 citing editions). 3 candidates went to Claude Sonnet (`tools/transcription/LINKS_PROMPT_THOESS.md`), which kept this one. The row's passage, citation and source were found in both texts by script. Not compared: the reader saw H.1.1 cut short, so the match rests on the part shown; the row was not read again by Claude Opus.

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
