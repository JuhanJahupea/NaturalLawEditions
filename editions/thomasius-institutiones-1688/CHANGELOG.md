# Changelog: thomasius-institutiones-1688

Versions are MAJOR.MINOR. MAJOR goes up when a unit id is retired or takes a new meaning. MINOR goes up for any other change to the text, its layers or its reuse tables. Unit ids are the stable part of a citation. A retired id gets an entry in `aliases` in `edition.json`, and the viewer resolves it.

## 1.0 (2026-12-15)

First version. Built by `tools/transcription/tho88_data.py` and `tools/convert_thomasius_institutiones_1688.py`.

- Base: Frankfurt and Leipzig: Weidmann, 1688, the first edition, the text Ahnert translates; the Bayerische Staatsbibliothek copy Ph.u. 503#Beibd.2 (MDZ bsb10047156). The seventh edition (Halle 1730) was the other candidate (`provenance/PLAN.md`). The three-volume copy BSB 999/Jur.202 is the check copy.
- Transcription: 977 pages read from the images by Claude Sonnet; Claude Opus read every page again against both copies and made 2,500 corrections (`texts/thomasius-institutiones-1688/README.md`).
- Units: the general title (Tit) and the dedication to von Rhez (Ded); the Dissertatio prooemialis by § (Diss.1–55); Libri I–III by chapter and § (I.1.1 = Liber I, Caput I, § 1): Liber I 5 chapters, 536 §§; Liber II 11 chapters, 1,184 §§; Liber III 11 chapters, 1,142 §§. The title pages of Libri II and III with their mottoes (Tit2, Tit3) and their dedications (Ded2 to Bachoff von Echt, Ded3 to Heiland) are units of their own. 2,923 units.
- The § number of the id follows the sequence. Two §§ are misprinted: II.1.151 is printed "§. 51.", III.2.230 "§. 203."; the text keeps the print.
- Page links open the same page of the MDZ copy.
- English layer: Thomas Ahnert's translation (*Institutes of Divine Jurisprudence*, Liberty Fund, 2011), which follows this edition, from the text of Liberty Fund's PDF. Units by `tools/transcription/en_extract_tho.py`, aligned with the Latin by sentence length (`en_align_tho.py`): 2,919 units, 4,688 groups, 3,275 of them one sentence to one. Without English: the general title (Tit), the dedications to von Rhez and Bachoff (Ded, Ded2) and the misprint list (Diss.55), which Ahnert leaves out. Left out: Ahnert's introduction, note on the text and notes, and the selections from the *Fundamenta* (1705).
