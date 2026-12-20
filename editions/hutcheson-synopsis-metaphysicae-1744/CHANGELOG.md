# Changelog: hutcheson-synopsis-metaphysicae-1744

Versions are MAJOR.MINOR. MAJOR goes up when a unit id is retired or takes a new meaning. MINOR goes up for any other change to the text, its layers or its reuse tables. Unit ids are the stable part of a citation. A retired id gets an entry in `aliases` in `edition.json`, and the viewer resolves it.

## 1.0 (2026-12-20)

First version. Built by `tools/transcription/hutlat_data.py` and `tools/convert_hutcheson_latin.py`.

- Base: the second edition, *editio altera auctior* (Glasgow 1744), Liberty Fund's copy text. British Library copy, ECCO film (archive.org bim_eighteenth-century_synopsis-metaphysicae-o_hutcheson-francis_1744). The imprint, which the title page lacks, is from Gaskell's bibliography of the Foulis press (`provenance/PLAN.md`).
- Transcription: 132 pages read from the images by Claude Sonnet; Claude Opus read all of them again and made 151 corrections (`texts/hutcheson-synopsis-metaphysicae-1744/README.md`). 15 marks of doubt remain, where the film's strip of the facing page hides the edge.
- Reading text: long s as s; line-end hyphens joined; the quotation marks at the line starts of a quotation dropped; no space before a comma, colon, semicolon, question or exclamation mark. Pp. 119–120, misbound in this copy, stand in printed order.
- Units: the title page (Tit), the *Capitum argumenta* (Arg), the errata (Err), and the text of Parts I–III by chapter and by the groups its side notes head (I.1.1; the text before a chapter's first side note is I.1.0; Part III's opening is III.0.0). 213 units. The side notes stand as the units' margin text and titles. The errata are not applied.
- English layer: Silverthorne's translation (Liberty Fund 2006), from the Online Library of Liberty XML, aligned by sentence to 212 units (1,118 sentences); the errata have none. Liberty Fund's square brackets, which mark the additions of 1744, are kept.
- Reuse: 22 rows, read by hand (`tools/transcription/hutlat_shared.py`, `hutlat_merge.py`). Cicero: 16. Part III ch. 1 follows the argument from design of *De natura deorum* II: 13 rows (2.87–2.150), and *De finibus* 5.48 (III.1.13). The others: *De natura deorum* 1.27 (I.3.13) and *De finibus* 2.99 (II.2.14). Hutcheson's *Institutio* (1745): 6 phrasings the two textbooks share. Left out: 16 runs of four or five shared words.
- Divergences: none. No text of the collection treats metaphysics.
- Incoming links: none. No text of the collection cites the *Synopsis*.
- Glosses: English for 8 Greek passages.
