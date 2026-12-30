# Changelog: sidney-discourses-1698

Versions are MAJOR.MINOR. MAJOR goes up when a unit id is retired or takes a new meaning. MINOR goes up for any other change to the text, its layers or its reuse tables. Unit ids are the stable part of a citation. A retired id gets an entry in `aliases` in `edition.json`, and the viewer resolves it.

## 1.0 (2026-12-30)

First version. Built by `tools/transcription/sid_data.py`, `sid_edition.py` and `tools/convert_sidney.py`.

- Base: London 1698, the first edition, in the EEBO-TCP keyed text (A60214, CC0), with its page breaks placed on the leaves of the EEBO film (archive.org `bim_early-english-books-1641-1700_discourses-concerning-go_sidney-algernon_1698`). Not West's text (Liberty Fund, 1990/1996), which modernizes the spelling (`provenance/PLAN.md`). West's passage from the trial record at the end of chapter II is not in 1698 and is left out. The editor's preface is kept.
- Units: the title page, the preface, chapters I–III by section and paragraph. A paragraph under 300 characters joins the next. 759 units, 358 notes. Section I.15 has no heading in the print; it begins after the notice of two pages wanting.
- Corrections layer (263): the 10 errata of 1698, applied; 235 keying slips of the TCP, corrected on the page images (2 not sure); the TCP's 20 illegible stretches, 14 read on the scans (11 not sure), 4 supplied from West's text where the readers' crops did not show them, 2 settled with the keying slips around them. 59 places stay as keyed with a doubt (`provenance/open.json`).
- No changes layer: the editions of 1704 and 1763 were compared and are not Sidney's revisions (`provenance/PLAN.md`).
- Reuse: 141 rows. Filmer's *Patriarcha* 122, Filmer's other tracts 1, Hooker 6, Grotius 8 (6 of them citation rows), Seneca 3, Cicero 1.
- Divergences: 75 items. *Patriarcha* 59, Filmer's tracts 9, Grotius 3, Bellarmine 3, Suárez 1. The 4 items kept at confidence 0.5 are listed in `provenance/open.json`.
- Glosses: 304 (Latin 293, French 8, Spanish 2, Italian 1).
