# Changelog: pufendorf-jus-feciale-1695

Versions are MAJOR.MINOR. MAJOR goes up when a unit id is retired or takes a new meaning. MINOR goes up for any other change to the text, its layers or its reuse tables. Unit ids are the stable part of a citation. A retired id gets an entry in `aliases` in `edition.json`, and the viewer resolves it.

## 1.3 (2026-12-30)

- Citation rows (`passes/additions.json`, step CG; `tools/transcription/cg_rows.py`): 1 rows labelled citation, in 1 units. Each is a place the edition names in another text of the collection, read against the cited unit and found to hold the point.
- By table: Grotius, *De iure belli ac pacis* (1646) 1.
- Method: the citations were found and resolved by script (`tools/transcription/cg_extract.py`, `cg_targets.py`, `cg_sources.py`). Claude Sonnet read each against the citing passage and the cited unit; Claude Opus read a third of them again, and the cases Claude Sonnet called unsure (`CG_CHECK_PROMPT.md`, `CG_CHECK_PROMPT_R2.md`, `CG_CHECK_PROMPT_FULL.md`). A row stands only where the last reading found that the unit holds the point. `passage` is the reader's citing passage, found in the unit (in the note of the citation, or in the text it is called from); `source` is the reader's words from the cited unit. `toUnit`, for a table against an edition, is the cited unit.
- Left out: a citation whose place a row of the table already holds, and a second citation of the same place in the same part of a unit.

## 1.2 (2026-12-24)

- Translation flags read a second time (`layers/english.json`): first reading Claude Sonnet, second Claude Opus (`tools/transcription/flags_second.py`, prompt `tools/transcription/FLAGS_SECOND_PROMPT.md`), each flag against its pair and the pairs before and after it. Of 279 flags read, 163 kept, 71 revised (type 12, severity 58, note only 1), 45 dropped (adequate 45). The layer had 279 flags and has 234.

## 1.1 (2026-12-23)

- English layer: Dorrington's translation, *The Divine Feudal Law* (London 1703), from the Online Library of Liberty XML of Liberty Fund's edition (ed. Simone Zurbuchen, 2002), written to `provenance/english_dorrington.json` by `tools/transcription/jfd_english.py`. It holds Dorrington's text and his 94 side notes. Zurbuchen's 78 notes and Liberty Fund's page numbers are left out. The Epitomy (Epit) is aligned entry by entry. Tit and Lect have no English. Dorrington's own Advertisement to the reader is not a translation of Lect and is left out.
- Slips of the XML: the ECCO film of the 1703 print (archive.org bim_eighteenth-century_the-divine-feudal-law-o_pufendorf-samuel-freih_1703) was read with Tesseract and compared with the XML (`tools/transcription/jfd_ocr.py`, `jfd_qc.py`). 8 slips were confirmed on the images and set right: S.11 "Wisdome" (Wisdom), "the force" (the same); S.20 "or themselves" (of themselves); S.46 "this Master" (this Matter), "bear the Fruits" (but the Fruits); S.49 "insisted" (invited); F.24 "the One or Two" (tho’ One or Two); S.91 "least of all" (lest of all). Liberty Fund's silent changes of the print's form (Bible references, § labels, capitals) stay.
- 1703 pages: the English carries the page breaks of the 1703 print (365 pages), placed from the OCR of the first lines of each page. 82 breaks were read on the images: 76 are exact, 6 are one word off. The pages are counted in order. The print misnumbers p. 255 (as 245), p. 308 (as 208) and the inner forme of the sheet pp. 337–352 (one too low).
- Alignment by machine (`tools/transcription/jfd_en_align.py`): 2,531 Latin and 2,154 English sentences in 1,910 groups, 1,427 of them one to one.
- Translation flags: 279 in 100 units (severity 1: 134, 2: 118, 3: 27; mistranslation 107, shift 77, omission 38, terminology 31, false friend 21, addition 5). They come from one reading by Claude Sonnet (`tools/transcription/TRANSLATE_CHECK_PROMPT_JFD.md`) and were not read again. The 38 omission flags and the 27 flags of severity 3 were checked against the alignment; none came from a pair off by one sentence, and none was dropped. 3 flags were moved to the pair that holds their Latin, and 3 English phrases were set to the layer's text (`tools/transcription/jfd_flags.py`).
- The Latin text, the units and the reuse tables are unchanged.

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
