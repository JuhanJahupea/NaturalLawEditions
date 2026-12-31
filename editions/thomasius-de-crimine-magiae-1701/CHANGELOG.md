# Changelog: thomasius-de-crimine-magiae-1701

Versions are MAJOR.MINOR. MAJOR goes up when a unit id is retired or takes a new meaning. MINOR goes up for any other change to the text, its layers or its reuse tables. Unit ids are the stable part of a citation. A retired id gets an entry in `aliases` in `edition.json`, and the viewer resolves it.

## 1.1 (2026-12-31)

- English of the Summaria (open problem 25.4). Liberty Fund sets each item of the Summaria as the side note of its thesis, so the unit Sum had no English. It now has these 56 side notes as its English, one for each item, aligned item by item (`tools/transcription/en_align_thoess.py MAG01`). The Latin of the Summaria is split into its 56 items by the "§. n." after each summary (the print sets the number after the summary: "INtroitus. §. I."). Item n goes with the side note of thesis n. The heading "SVMMARIA." has no English. The `page` of the unit is the page of the first side note (p. 207).
- How it was found: by script. The 56 items and the 56 side notes pair one to one; each thesis has one side note. The misprinted number "§. IV." for LIV stays in the text; it is the 54th item.
- The side notes stay as the notes of the theses. The text, the alignment of the theses and the other layers are unchanged.
- Check: the 56 pairs were read in a list, and each English note renders its Latin item. Liberty Fund's English of item 12 ("proponitur.", "Added by us.") stands as printed.

## 1.0 (2026-12-22)

First version. Built by `tools/transcription/thoess_data.py` and `tools/convert_thomasius_essays.py`.

- Base: the first print (Halle 1701, respondent Johann Reiche), microfilm of the collection *Witchcraft in Europe and America* (archive.org per_witchcraft-in-europe-and-america_thomasius-christia_1701_965). The German version of 1704 is not transcribed.
- Transcription: 40 pages read from the images by Claude Sonnet; Claude Opus read all of them again and made 226 corrections (`texts/thomasius-de-crimine-magiae-1701/README.md`). 11 marks of doubt remain.
- Reading text: long s as s; line-end hyphens joined; no space before a comma, colon, semicolon, question or exclamation mark; spelling, accents, ligatures and italics as printed. Running heads, signatures and catchwords are left out.
- Units: the title page (Tit); the Summaria (Sum); the 56 theses (S.1 … S.56); the praeses's letter to the respondent (Ep). 59 units.
- English layer: Liberty Fund's translation (Hunter, Ahnert and Grunert, 2007), from the Online Library of Liberty XML, aligned by sentence to the 56 theses (459 sentences). Liberty Fund sets the Summaria as side notes of the theses; they stand as the notes of the English units. The title page, the Summaria and the letter have no English unit. The editors' notes are left out.
- Reuse (`tools/transcription/thoess_shared.py`, every candidate read by hand in `thoess_merge.py`) against Cicero, Seneca, Grotius's *De iure belli ac pacis*, Pufendorf's *Elementa*, *De officio* and *De habitu*, Thomasius's *Institutiones* and the earlier essays: no row kept.
- Divergences: screened against *De habitu*, *De iure belli ac pacis* and the *Institutiones* (`tools/transcription/thoess_div.py`): no pair flagged. No text of the collection treats sorcery.
- Glosses: English for 1 Greek word.
