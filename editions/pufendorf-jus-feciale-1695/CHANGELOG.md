# Changelog: pufendorf-jus-feciale-1695

Versions are MAJOR.MINOR. MAJOR goes up when a unit id is retired or takes a new meaning. MINOR goes up for any other change to the text, its layers or its reuse tables. Unit ids are the stable part of a citation. A retired id gets an entry in `aliases` in `edition.json`, and the viewer resolves it.

## 1.0 (2026-12-20)

First version. Built by `tools/transcription/jfd95_data.py` and `tools/convert_pufendorf_jus_feciale_1695.py`.

- Base: the first edition (Lübeck 1695), printed after Pufendorf's death from his manuscript; Getty Research Institute (archive.org samuelislibbarde00pufe). The 1716 reprint adds an index and nothing points to a revised text (`provenance/PLAN.md`).
- Transcription: 388 pages read from the images by Claude Sonnet; Claude Opus read all of them again and made 1,844 corrections (`texts/pufendorf-jus-feciale-1695/README.md`). 13 marks of doubt remain, under blots or damaged type.
- Reading text: long s as s; line-end hyphens joined; no space before a comma, colon, semicolon, question or exclamation mark; "q;", tildes and accents as printed.
- Units: the title page with the motto (Tit), the heirs' address to the reader (Lect), the Epitome (Epit), §§ 1–94 (S.1 … S.94) and the §§ I–XXIV of the union formula of 1683 that § 13 quotes and annotates (F.1 … F.24, between S.13 and S.14; F.24 runs on to Pufendorf's comment on the whole formula and Hildebrand's opinion). 121 units. § 1 has no number in the print. The print numbers § 37 "137". The titles of the §§ are their Epitome entries. The side notes (§ summaries) are kept with their units.
- English layer: not yet. Dorrington's translation, *The Divine Feudal Law* (London 1703), which Liberty Fund prints (2002), waits for the Online Library of Liberty text.
- Reuse: 7 rows, every candidate read by hand (`tools/transcription/jfd_shared.py`, `jfd_merge.py`). Pufendorf's own *De habitu religionis* (1687): 5 (a citation of its § 51 in § 5; four repeated phrasings, in §§ 3, 27, 31, 83). Grotius: 1 (§ 37 quotes DIBP III.9.10 by name). Cicero: 1 (§ 39 quotes *De oratore* 2.102). Left out: 46 runs of shared words, Bible verses both works quote or stock phrases.
- Divergences: 1, from Grotius (S.5 against DIBP II.20.44: war on a state for its religion). Claude Sonnet screened 58 pairs of a unit and the Grotius or Thomasius (*Institutiones jurisprudentiae divinae*, 1688) section closest to it in vocabulary, or a section of Grotius on religion and the state (II.20.44–51); 2 were flagged; Claude Opus kept 1 (`tools/transcription/jfd_div.py`).
- Incoming links: none. No text of the collection cites *Jus feciale divinum*.
- Glosses: English for 69 Greek passages, most of them New Testament words Pufendorf discusses.
