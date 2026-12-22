# Changelog: bellarmine-de-potestate-1610

Versions are MAJOR.MINOR. MAJOR goes up when a unit id is retired or takes a new meaning. MINOR goes up for any other change to the text, its layers or its reuse tables. Unit ids are the stable part of a citation. A retired id gets an entry in `aliases` in `edition.json`, and the viewer resolves it.

## 1.0 (2026-12-22)

First version. Built by `tools/transcription/bel_data.py`, `tools/transcription/bel_edition.py` and `tools/convert_bellarmine.py`.

- Base: the first edition (Rome: Bartholomaeus Zannettus, 1610), printed under Bellarmine's eye. Rome copy, Google scan (archive.org bub_gb_SAPwFvAuMVMC). The Cologne reprints of 1610 and 1617 follow it (`../bellarmine-de-laicis-1620/provenance/PLAN.md`).
- Transcription: 282 pages read from the images by Claude Sonnet; Claude Opus read the 280 pages of text again: 680 corrections. 11 marks of doubt remain (`texts/bellarmine-de-potestate-1610/README.md`). Scans 184–185 repeat pp. 180–181 and are left out.
- Errata: the sixteen corrections of the errata list (scan 284) are applied.
- Reading text: long s as s; line-end hyphens joined; italics, accents, tildes, abbreviations and the ¶ that opens Barclay's words as printed.
- Units: the title page (Tit); the imprimaturs (Imp); the preface (Praef.1); the testimonies of the writers of Italy, France, Spain, Germany, England and Scotland, and of the councils (S1–S6); chapters I–XLII; the epilogue (Epil.1); the index of chapters (Ind). Units are the print's paragraphs (XXI.4 = chapter 21, paragraph 4; a paragraph under 300 characters joined to the next). 472 units.
- English layer: Stefania Tutino's translation (*On Temporal and Spiritual Authority*, Liberty Fund 2012), from the Online Library of Liberty, aligned by sentence within each unit (469 units, 1,568 groups, 907 one to one). The title page, the imprimaturs and the index have none. Tutino translates the Vivès edition (Paris 1870–1874). Her introduction and notes are left out.
- Reuse (`tools/transcription/suarez_shared.py pot`, every candidate read by Claude Sonnet in `suarez_merge.py`; 98 candidates, 74 kept): Bellarmine's *De laicis* 32 rows (13 match, 19 possible; 11 are verses of Scripture both works quote, set to possible by hand); Aquinas, *Summa theologiae* 37 (13 match, 24 possible); Cicero 2; the Digest 2; the Codex 1. The *De laicis* table names the dates: the collection holds the Paris print of 1620, later than the *Tractatus*.
- Divergences (`tools/transcription/suarez_div.py pot`): Claude Sonnet screened 66 units against *De laicis* and the *Summa* (82 pairs): 34 follow, 2 partly, 1 diverges. Claude Opus kept 2, both partly. III.13: Christ's words on the tribute (Matthew 17) exempt Peter and the Apostles too, against *De laicis* III.8, where they concern Christ alone. IX.20: "let both grow until the harvest" may be a prediction, not a command, against II-II q. 10 a. 8.
- Glosses: English for 3 Greek and Hebrew passages (`tools/transcription/bel_glosses.py`).
- Incoming links: Suárez's *Defensio fidei* (10 rows) and *De triplici virtute* (4), Grotius's *De iure belli ac pacis* (7). Each row links to the unit of the *Tractatus* it quotes.
- Not in this edition: *De officio primario summi pontificis*, which Liberty Fund prints from Le Bachelet's *Auctarium Bellarminianum* (Paris 1913). No scan of it was reachable (`docs/OPEN_PROBLEMS.md`).
