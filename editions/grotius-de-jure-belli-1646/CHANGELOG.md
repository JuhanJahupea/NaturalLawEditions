# Changelog: grotius-de-jure-belli-1646

Versions are MAJOR.MINOR. MAJOR goes up when a unit id is retired or takes a new meaning. MINOR goes up for any other change to the text, its layers or its reuse tables. Unit ids are the stable part of a citation. A retired id gets an entry in `aliases` in `edition.json`, and the viewer resolves it.

## 1.0 (2026-12-08)

First version. Built by `tools/transcription/jbp46_data.py` and `tools/convert_grotius_de_jure_belli_1646.py`.

- Base: Amsterdam: Blaeu 1646, the last text Grotius revised, with his annotations; the Naples copy (Biblioteca Nazionale, Google scan, archive.org bub_gb_9GTcjhD3wRgC). Paris 1625 and Amsterdam 1631 were the other candidates (`provenance/PLAN.md`).
- Transcription: 673 scans read from the images by Claude Sonnet; Claude Opus read 385 pages again against the images and made 5,164 corrections (`texts/grotius-de-jure-belli-1646/README.md`).
- Units: the dedication (Ded); the Prolegomena in the 62 §§ of the English of 1738 (Prol.1–62; the print numbers none); Libri I–III by chapter and § (II.20.6 = Liber II, caput 20, § 6): 997 §§, 56 chapter headings, 3 book headings and the Prolegomena heading. The § number of the id is the number the chapter summary gives. II.13 § IV has no numeral in the text; III.23 §§ VI–XI are printed VII–XII.
- Each summary item stands as the margin of its §. Notes of a §: Grotius's annotations (1,590, mark *), each on the § it names, then the marginal citations (2,331, mark marg.).
- Each page carries its scan; the page links open it on archive.org.
- English: *The Rights of War and Peace* (London 1738, from Barbeyrac's French of 1724), edited by Richard Tuck (Liberty Fund, 2005), aligned by sentence within each § (998 units, 5,818 groups, 3,462 one to one). Latin I.2 § IX is English §§ IX and X. Barbeyrac's notes and Tuck's apparatus are left out.
- Not yet: reuse tables, divergences, translation flags, glosses, links from the editions that cite Barbeyrac's French.
