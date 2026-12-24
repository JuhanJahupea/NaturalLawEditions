# Changelog: pufendorf-de-habitu-1687

Versions are MAJOR.MINOR. MAJOR goes up when a unit id is retired or takes a new meaning. MINOR goes up for any other change to the text, its layers or its reuse tables. Unit ids are the stable part of a citation. A retired id gets an entry in `aliases` in `edition.json`, and the viewer resolves it.

## 1.1 (2026-12-24)

- Translation flags read a second time (`layers/english.json`): first reading Claude Sonnet, second Claude Opus (`tools/transcription/flags_second.py`, prompt `tools/transcription/FLAGS_SECOND_PROMPT.md`), each flag against its pair and the pairs before and after it. Of 64 flags read, 34 kept, 19 revised (type 6, severity 7, note only 6), 11 dropped (adequate 11). The layer had 64 flags and has 53.

## 1.0 (2026-12-19)

First version. Built by `tools/transcription/hab87_data.py` and `tools/convert_pufendorf_de_habitu_1687.py`.

- Base: the first edition (Bremen: Schwerdfeger, 1687), with the *Animadversiones* on Adriaan Houtuyn's *Politica contracta generalis* as an appendix; Biblioteca Nazionale Centrale, Rome, Google scan (archive.org bub_gb_K5UKOICcYckC). No later printing shows a revision by Pufendorf (`provenance/PLAN.md`).
- Transcription: 239 pages read from the images by Claude Sonnet; Claude Opus read all of them again and made 903 corrections (`texts/pufendorf-de-habitu-1687/README.md`). 30 marks of doubt remain, almost all under blots.
- Reading text: long s as s; a J before a consonant as I; quotation marks at line ends dropped; "q́;", "qv" and tildes as printed.
- Units: the title page (Tit), the dedication to the Elector of Brandenburg (Ded), the Epitome (Epit), the opening before § 1 (S.0), §§ 1–54 (S.1 … S.54) and the appendix by paragraph (App.0 … App.9). The print has no "§. 36.": the Epitome lists § 36, but the text runs from § 35 to § 37 without a number, and Crull's English follows it. No unit S.36. 67 units. The side notes (§ summaries and Bible references) are kept with their units.
- English layer: Jodocus Crull's translation, *Of the Nature and Qualification of Religion, in Reference to Civil Society* (London 1698), the text Liberty Fund reprints (2002), from the EEBO-TCP keyed text (A56257, CC0). The keyers' 271 gaps are read from the Google scan of the 1698 print and the EEBO film by Claude Sonnet: 268 read, 61 of them not sure, 2 empty in the print, 1 unread (`texts/pufendorf-de-habitu-1687/crull_gaps.json`). Aligned by sentence length (`tools/transcription/en_align_habitu.py`): 65 units, 1,020 English sentences, 219 of Crull's side notes. Crull's 11 appendix paragraphs go with the 10 Latin units; his 7th holds App.5 and App.6. Without English: Tit and Ded (Crull translates neither). Left out: Crull's own dedication to Lord Craven.
- Reuse: none. Latin against Latin (`tools/transcription/hab_shared.py`), against Grotius's *De iure belli ac pacis* (1646), Pufendorf's *Elementorum* (1672) and *De officio* (1673), Cicero, Seneca and Thomasius's *Institutiones* (1688, a later text): 17 runs of four shared words, all stock phrases or the dedication's formula. Pufendorf names neither Grotius nor his own books. He names Hobbes, Tertullian and Tacitus once each; the collection holds none of them.
- Divergences: 1, from Grotius (S.49 against DIBP II.20.50: the punishment of those who err in religion). Claude Sonnet screened 58 pairs of a unit and the Grotius or *De officio* section closest to it in vocabulary, or a section of Grotius on religion and the state (II.20.44–51); 2 were flagged; Claude Opus kept 1 (`tools/transcription/hab_div.py`).
- Incoming links: none. No table of the collection has this edition as its source.
- Glosses: English for 17 Greek passages; 4 name their source where Pufendorf names it.
- Translation flags: 64 in 36 units (shift 19, mistranslation 18, terminology 13, addition 8, omission 5, false friend 1; severity 2: 24, severity 3: 2), read by Claude Sonnet (`TRANSLATE_CHECK_PROMPT_HAB.md`).
