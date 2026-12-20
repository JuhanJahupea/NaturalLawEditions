# Changelog: hutcheson-de-socialitate-1756

Versions are MAJOR.MINOR. MAJOR goes up when a unit id is retired or takes a new meaning. MINOR goes up for any other change to the text, its layers or its reuse tables. Unit ids are the stable part of a citation. A retired id gets an entry in `aliases` in `edition.json`, and the viewer resolves it.

## 1.0 (2026-12-20)

First version. Built by `tools/transcription/hutlat_data.py` and `tools/convert_hutcheson_latin.py`.

- Base: the Glasgow reprint of 1756, ECCO film (archive.org bim_eighteenth-century_de-naturali-hominum-soci_hutcheson-francis_1756). Liberty Fund translates the first print (Glasgow 1730); archive.org has no copy of it. The title page is wanting in this copy; the imprint is supplied (`provenance/PLAN.md` of the *Synopsis metaphysicae* edition).
- Transcription: 39 pages read from the images by Claude Sonnet; Claude Opus read all of them again and made 13 corrections (`texts/hutcheson-de-socialitate-1756/README.md`). No marks of doubt remain.
- Reading text: long s as s; line-end hyphens joined; the quotation marks at the line starts of a quotation dropped; no space before a comma, colon, semicolon, question or exclamation mark.
- Units: the oration by paragraph (O.1 … O.36). The print has no numbers. A paragraph is named by its first words.
- English layer: Silverthorne's translation (Liberty Fund 2006), from the Online Library of Liberty XML, aligned by sentence to the 36 paragraphs (274 sentences).
- Reuse: 8 rows, read by hand (`tools/transcription/hutlat_shared.py`, `hutlat_merge.py`). Cicero: 4. The exordium turns the opening of *Pro Archia* to the University (O.3); O.19 puts the question of *De amicitia* 26 and quotes *De amicitia* 50. Pufendorf, *De officio* II.1.9: 1, the natural man "nudum, mutum, inops" (O.12). Hutcheson's *Institutio* (1742; the edition of 1745): 3 passages that repeat the oration (O.10, O.22); the table marks the *Institutio* as the later text. Left out: 7 runs of four or five shared words.
- Divergences: 4, from Pufendorf's *De officio*, whom Hutcheson names (O.13, O.20, O.21). Claude Sonnet screened 56 pairs of a paragraph and the section of *De officio* or of Grotius's Prolegomena and DIBP I.1 closest to it in vocabulary, or a section on sociability, the natural state or the origin of states; 5 were flagged; Claude Opus kept 3. Claude Opus also read the paragraphs that name Pufendorf, and the one before them, against *De officio* I.3.7, and kept 1 (`tools/transcription/soc_div.py`). They concern the picture of man in the natural state (O.12, II.1.9), whether the cultivated life is the natural state (O.15, II.1.4), the ground of sociability (O.21, I.3.7) and whether beneficence waits on a grateful return (O.25, I.8.7).
- Incoming links: none. No text of the collection cites the oration.
- Glosses: English for 3 Greek passages.
