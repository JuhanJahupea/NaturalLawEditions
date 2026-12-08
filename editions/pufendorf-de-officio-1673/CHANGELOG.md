# Changelog: pufendorf-de-officio-1673

Versions are MAJOR.MINOR. MAJOR goes up when a unit id is retired or takes a new meaning. MINOR goes up for any other change to the text, its layers or its reuse tables. Unit ids are the stable part of a citation. A retired id gets an entry in `aliases` in `edition.json`, and the viewer resolves it.

## 1.0 (2026-12-08)

First version. Built by `tools/transcription/off73_data.py` and `tools/convert_pufendorf_de_officio_1673.py`.

- Base: the first edition, Lund 1673 (Adam Junghans), the Rome copy (Biblioteca Nazionale Centrale, Google scan, archive.org bub_gb_ogpvvNQzwfwC). p. 160, which that scan lacks, from the Bamberg copy (MDZ bsb11706778). Later Latin printings and Barbeyrac's French (1756, already in the collection as DEV56) were the other candidates (`provenance/PLAN.md`).
- Transcription: 270 pages read from the images by Claude Sonnet (`texts/pufendorf-de-officio-1673/`). Claude Opus read 55 pages (about 10,000 words) again against the images: 148 changes, 37 of them words.
- Units: the dedication (Ded), the preface (Praef), Liber I–II by chapter and § (I.5.3 = Liber I, caput 5, § 3): 440 §§, 35 chapter headings and 2 book headings. The § number of the id counts the §§ in order; eight §§ are misprinted and keep the printed number in the text.
- Each page carries its scan; the page links open it on archive.org (the Bamberg page at MDZ).
- English: Tooke's translation (1691) in its 1716 text, edited by Hunter and Saunders (Liberty Fund, 2003), aligned by sentence within each § (441 units, 1,504 groups, 1,034 one to one). The 1716 text inserts in I.5 seven §§ from the *De jure naturae et gentium* (75 sentences, shown as English with no Latin after § 2) and moves § 10. Latin I.15 §§ 15–16 and II.3 § 10 are split out of one English § each. The 130 notes of 1716 are kept; Hunter and Saunders's introduction, notes and comments are left out.
- Not yet: reuse tables, divergences, translation flags, glosses, links from the editions that cite DEV56.
