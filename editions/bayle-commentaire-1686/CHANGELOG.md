# Changelog: bayle-commentaire-1686

Versions are MAJOR.MINOR. MAJOR goes up when a unit id is retired or takes a new meaning. MINOR goes up for any other change to the text, its layers or its reuse tables. Unit ids are the stable part of a citation. A retired id gets an entry in `aliases` in `edition.json`, and the viewer resolves it.

## 1.1 (2026-12-30)

- Citation rows (`passes/additions.json`, step CG; `tools/transcription/cg_rows.py`): 1 rows labelled citation, in 1 units. Each is a place the edition names in another text of the collection, read against the cited unit and found to hold the point.
- By table: Seneca 1 (a new table).
- Method: the citations were found and resolved by script (`tools/transcription/cg_extract.py`, `cg_targets.py`, `cg_sources.py`). Claude Sonnet read each against the citing passage and the cited unit; Claude Opus read a third of them again, and the cases Claude Sonnet called unsure (`CG_CHECK_PROMPT.md`, `CG_CHECK_PROMPT_R2.md`, `CG_CHECK_PROMPT_FULL.md`). A row stands only where the last reading found that the unit holds the point. `passage` is the reader's citing passage, found in the unit (in the note of the citation, or in the text it is called from); `source` is the reader's words from the cited unit. `toUnit`, for a table against an edition, is the cited unit.
- Left out: a citation whose place a row of the table already holds, and a second citation of the same place in the same part of a unit.
- New source families in `edition.json`: Seneca (S).

## 1.0 (2026-12-22)

First version. Built by `tools/transcription/bay_data.py`, `tools/transcription/bay_edition.py` and `tools/convert_bayle.py`.

- Base: the first editions. Tomes I–II ("Cantorbery: Thomas Litwel" [Amsterdam], 1686), the third part (1687) and the *Suplément* ("Hambourg: Thomas Litwel", 1688). Toronto copies (archive.org commentairephilo01bayl, commentairephilo02bayl, commentairephilo03bayl, suplementducomme00bayl). Pp. 28–29 of tome I, which the Toronto copy lacks, come from the copy in Early English Books (`provenance/PLAN.md`).
- Transcription: 1,418 pages read from the images by Claude Sonnet; Claude Opus read them again: 521 corrections. An accent change of the second reader is kept only where archive.org's OCR does not side with the first reading (85 turned down). Letters lost in the gutter (Suplément pp. 74 and 366) or under a stain (tome II p. 255) come from the edition of Rotterdam 1713. 36 marks of doubt remain (`texts/bayle-commentaire-1686/README.md`).
- Errata: tome I's note on the title of Part II chapter X (the rest of the title begins the chapter, in roman); Part III's one reading; the Suplément's seventeen readings and its heading on p. 205. The errata lists are left out.
- Reading text: long s as s; line-end hyphens joined, kept in words the print hyphenates within a line ("plus-grand", "Jesus-Chrit"); spacing before punctuation made regular; spelling, accents, capitals and italics as printed.
- Units: the title pages (TitA–TitD); Le Libraire au lecteur (Lib); the Discours préliminaire (Disc.1–35); the tables (one unit per page: TabA, TabC, TabD); Parts I, II and the Supplement by chapter and paragraph (I.3.2; a paragraph under 300 characters joined to the next), chapter 0 their headings; the letter (Let) and preface (PrC) of Part III; Part III by Augustine's extract (III.12.1, his words) and Bayle's answer (III.12.2 …), III.0 the heading and introduction; the preface of the Supplement (PrD.1–68). 1,059 units; 92 notes.
- English layer: the translation of London 1708 as Liberty Fund prints it (ed. John Kilcullen and Chandran Kukathas, 2005), from the Online Library of Liberty, aligned by sentence within each unit (980 units, 3,675 groups, 3,094 one to one). The translation lacks Le Libraire au lecteur and the letter and preface of Part III; the title pages and tables have none. The editors' introduction, notes and appendixes are left out.
- Reuse (`tools/transcription/bay_reuse.py`): shared wording against every edition of the collection and Barbeyrac's French of Grotius (1724), Pufendorf (1734) and the *Devoirs* (1756); 16 candidates read by Claude Opus. Barbeyrac's preface to Pufendorf quotes the Suplément twice (IV.29.9, IV.29.10) and his note to Grotius II.20.50 once (IV.30.2): later texts, so the tables are `derivative`, with a `dating` header. Bayle shares Jerome on Daniel 6 with Grotius, *De iure belli ac pacis* II.20.51 (possible). Quotations both texts take from a common source are left out.
- No divergences and no glosses: the collection holds none of Bayle's sources, and the English layer translates his Latin and Greek.
