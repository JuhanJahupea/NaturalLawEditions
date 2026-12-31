# Changelog: thomasius-mitteldingen-1705

Versions are MAJOR.MINOR. MAJOR goes up when a unit id is retired or takes a new meaning. MINOR goes up for any other change to the text, its layers or its reuse tables. Unit ids are the stable part of a citation. A retired id gets an entry in `aliases` in `edition.json`, and the viewer resolves it.

## 1.2 (2026-12-31)

- Correction to the transcription (open problem 25.7): the heading of chapter I (scan 80), transcribed "Inhalt.", is set in Fraktur and now reads "Jnhalt.". It is recorded in `tools/transcription/thoess_fix.py`; the page file is rebuilt.
- Headings: `tools/transcription/thoess_data.py` now takes "Jnhalt." as the heading of a chapter's Inhalt, as it took "Inhalt.". The heading of chapter II (scan 141), printed "Jnhalt.", had stood at the head of the text of H.2.0. It now stands as the heading only, like that of chapter I. H.2.0 is 8 characters shorter at its start; no unit id changes. No row of a pass or table and no gloss stands on H.2.0. The English layer was built again: only the spans (fr) and the alignment of H.2.0 change, where "Jnhalt." had been a sentence of its own.
- How found: `tools/transcription/thoess_ij.py` lists every word in "I" in the four Fraktur essays: 70 places on 60 scans. Claude Opus read each on a crop of the page image (`tools/transcription/IJ_PROMPT_THOESS.md`) and named its face: Fraktur, roman, italic or a decorated initial. "I" becomes "J" only where the image shows the Fraktur capital, by the transcription rule ("J" for the one I/J capital of Fraktur). Roman and italic capitals and misprints stay as printed.
- Error measured: 1 of the 33 words in "I" in this essay was the Fraktur capital; 32 are roman and stay. The crop of scan 211 ("Iuriſtiſcher", Z.7) began a line below the word; a crop cut again a line higher was read in the same job and shows roman type. Across the four Fraktur essays, 11 of 70. 10 of Claude Opus's readings, in four essays, were read again on the crops; all 10 agree.
- Unsure: "Item" on scan 116 (H.1.9) prints like "Irem" in roman type; the second letter may be a broken t. It stays "Item".
- Not compared: words in "J" (a "J" where the print has a roman I) were not listed or read. Nothing else in the text changed beyond the heading of H.2.0.

## 1.1 (2026-12-30)

- Citation rows (`passes/additions.json`, step CG; `tools/transcription/cg_rows.py`): 2 rows labelled citation, in 2 units. Each is a place the edition names in another text of the collection, read against the cited unit and found to hold the point.
- By table: Pufendorf, *De statu imperii Germanici* (1667) 1 (a new table); Pufendorf, *De jure naturae et gentium* (1688) 1 (a new table).
- Method: the citations were found and resolved by script (`tools/transcription/cg_extract.py`, `cg_targets.py`, `cg_sources.py`). Claude Sonnet read each against the citing passage and the cited unit; Claude Opus read a third of them again, and the cases Claude Sonnet called unsure (`CG_CHECK_PROMPT.md`, `CG_CHECK_PROMPT_R2.md`, `CG_CHECK_PROMPT_FULL.md`). A row stands only where the last reading found that the unit holds the point. `passage` is the reader's citing passage, found in the unit (in the note of the citation, or in the text it is called from); `source` is the reader's words from the cited unit. `toUnit`, for a table against an edition, is the cited unit.
- Left out: a citation whose place a row of the table already holds, and a second citation of the same place in the same part of a unit.

## 1.0 (2026-12-22)

First version. Built by `tools/transcription/thoess_data.py` and `tools/convert_thomasius_essays.py`.

- Base: the German version of 1705, no. II of *Auserlesene und in Deutsch noch nie gedruckte Schriften* (Halle 1705), archive.org bitonal scans 78–211. No copy of the Latin disputation of 1695 is open to this collection.
- Transcription: 134 pages read from the images by Claude Sonnet; Claude Opus read all of them again and made 340 corrections (`texts/thomasius-mitteldingen-1705/README.md`). 14 marks of doubt remain.
- Reading text: long s as s; line-end hyphens joined; no space before a comma, colon, semicolon, question or exclamation mark or a virgule; spelling, umlauts, accents and abbreviations as printed. Running heads, signatures and catchwords are left out.
- Units: the section title (Tit); the quotations of church ordinances and the Augsburg Confession (Zeug); Hauptstück I, its Inhalt and §§ 1–17 (H.1.0 … H.1.17); Hauptstück II, its Inhalt and §§ 1–12 (H.2.0 … H.2.12); the Erinnerung to the respondent, its opening and 19 numbered paragraphs (E.0 … E.19); the Zugabe (Z.1 … Z.7). 60 units. The print numbers the sixth article of the Zugabe "9."; the unit is Z.6.
- English layer: Liberty Fund's translation (Hunter, Ahnert and Grunert, 2007), from the Online Library of Liberty XML, aligned by sentence to 59 units (792 sentences). The title has none. The editors' notes, which give the differences of the Latin, are left out.
- Reuse (`tools/transcription/thoess_shared.py`, every candidate read by hand in `thoess_merge.py`) against Cicero, Seneca, Grotius's *De iure belli ac pacis*, Pufendorf's *Elementa*, *De officio* and *De habitu*, Thomasius's *Institutiones* and the earlier essays: no row kept. The *De imperio circa sacra* of Grotius, which Thomasius cites, is not in the collection.
- Divergences: screened against *De habitu*, *De iure belli ac pacis* and the *Institutiones* (`tools/transcription/thoess_div.py`), flagged pairs verified by Claude Opus: none kept. One pair was rejected (H.1.1 against *Institutiones* I.5.20).
- Incoming links: the III. Handel of 1725 (`thomasius-kirchengehen-1725`) has 2 rows from this text.
- Glosses: English for 2 Greek words.
