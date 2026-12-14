# Changelog: pufendorf-elementorum-1672

Versions are MAJOR.MINOR. MAJOR goes up when a unit id is retired or takes a new meaning. MINOR goes up for any other change to the text, its layers or its reuse tables. Unit ids are the stable part of a citation. A retired id gets an entry in `aliases` in `edition.json`, and the viewer resolves it.

## 1.0 (2026-12-14)

First version. Built by `tools/transcription/ele72_data.py` and `tools/convert_pufendorf_elementorum_1672.py`.

- Base: Cambridge: Hayes for Creed, 1672, "Editio novissima & emendatissima", with the appendix on the moral sphere; the Berkeley copy (Robbins Collection, Internet Archive scan, archive.org samuelispufendor00pufe). The Hague 1660 and Jena 1669 were the other candidates (`provenance/PLAN.md`). The British Library copy of Cambridge 1672 on microfilm is the check copy.
- Transcription: 365 pages read from the images by Claude Sonnet; Claude Opus read every page again and made 575 corrections; 13 letters the print does not show are supplied in braces (`texts/pufendorf-elementorum-1672/README.md`).
- Units: the dedication (Ded); the preface by page (Praef.1–6, the pages unnumbered in the print); Liber I by definition and § (Def.12.5 = Definitio XII, § 5), Definitions I–XXI; the appendix on the moral sphere (App.0), after Definition XVIII; Liber II by axiom and observation and § (Ax.1.3, Obs.4.14), Axioms I–II, Observations I–V. Unit .0 of each definition, axiom and observation holds its statement and the summary of its §§; its title is the statement. Def.0.0 and Ax.0.0 are the headings of the two books. 353 units.
- The § number of the id follows the sequence. Two §§ of Observation IV are misprinted: Obs.4.14 is printed "§. 4.", Obs.4.35 "§. 39."; the text keeps the print.
- Page links open the same page of the archive.org item.
- No reuse tables or layers yet.
