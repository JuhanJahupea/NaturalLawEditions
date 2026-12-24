# Changelog: grotius-de-jure-belli-1646

Versions are MAJOR.MINOR. MAJOR goes up when a unit id is retired or takes a new meaning. MINOR goes up for any other change to the text, its layers or its reuse tables. Unit ids are the stable part of a citation. A retired id gets an entry in `aliases` in `edition.json`, and the viewer resolves it.

## 1.4 (2026-12-24)

- Translation flags read a second time (`layers/english.json`): first reading Claude Sonnet, second Claude Opus (`tools/transcription/flags_second.py`, prompt `tools/transcription/FLAGS_SECOND_PROMPT.md`), each flag against its pair and the pairs before and after it. Of 211 flags read, 116 kept, 41 revised (type 16, severity 17, note only 8), 54 dropped (adequate 53, misquote 1). The layer had 211 flags and has 157.

## 1.3 (2026-12-22)

- Reuse tables against Bellarmine (`tools/transcription/suarez_shared.py jbpb`, every candidate read by Claude Sonnet in `suarez_merge.py`; 26 candidates, 22 kept): *De laicis* (Paris 1620) 15 rows (5 match, 10 possible); the *Tractatus de potestate summi pontificis* (1610) 7 (2 match, 5 possible). Most of the possible rows are verses of Scripture both authors quote. Each row links to the unit of the Bellarmine edition it comes from.

## 1.2 (2026-12-16)

- Reuse tables against Grotius's *De jure praedae* (1604–1605; 268 rows, 242 match, 26 possible) and *Mare liberum* (1609; 13 rows, 12 match, 1 possible), the collection's editions. Shared word runs gave 321 rows; Claude Sonnet read every row: 254 kept, 27 weak, 40 dropped (`tools/transcription/praedae_shared.py`, `praedae_merge.py`). Each row links to the unit it comes from.
- Divergences from *De jure praedae*: 37 (diverges 16, partly 21; severity 3: 9, 2: 18, 1: 10). Claude Sonnet screened 164 sections (128 with reuse rows, 36 more among the 100 most like a section of the earlier works; 232 pairs) and flagged 45; Claude Opus kept 37 (`tools/transcription/praedae_div.py`, `LEAN_DIV_SCREEN_PROMPT_PRAEDAE.md`, `LEAN_DIV_VERIFY_PROMPT_PRAEDAE.md`). Examples: I.3.5, where a magistrate's war needs a mandate and Manlius was rightly accused, against *De jure praedae* VI.5; II.3.10, where a people may hold an enclosed part of the sea, against XII.24; II.26.4, on the subject who doubts whether a war is just, against VII.8.

## 1.1 (2026-12-08)

- Reuse tables against Cicero and Seneca, the Latin of the Perseus Digital Library and The Latin Library: 424 rows (Cicero 196, Seneca 228; 420 match, 4 possible). Shared word runs gave 403 rows; stems near the citations no run covers gave 21 more. Claude Sonnet read every short row and a sample of 40 longer ones, and dropped 25. The rows cover 145 of the 205 citations of Cicero or Seneca that name a work (`provenance/PLAN.md`, step 4).
- Divergences: none. The rows are quotations of authorities Grotius cites in support. The collection holds none of the works he argues against.
- Translation flags: 211 in 178 units (terminology 61, shift 51, mistranslation 39, addition 34, false friend 24, omission 2), read by Claude Sonnet (`tools/transcription/TRANSLATE_CHECK_PROMPT_JBP.md`). The English of 1738 translates Barbeyrac's French of 1724: where it follows Barbeyrac, the note says so.
- Glosses: English for 2,021 Greek passages in the text, the annotations and the marginal citations (`tools/transcription/jbp_gloss.py`). 1,344 name their source where Grotius names it. 365 carry a note; 149 of these say the Greek is corrupt or cut off, in the print or in the transcription, and give the sense from Grotius's Latin.
- Incoming links: 1,941 of the 2,585 rows of the tables that point to Barbeyrac's French of Grotius (GRO24) now also name the Latin § it translates (`tools/transcription/jbp_map.py`). Rows on Barbeyrac's notes and preface get none.

## 1.0 (2026-12-08)

First version. Built by `tools/transcription/jbp46_data.py` and `tools/convert_grotius_de_jure_belli_1646.py`.

- Base: Amsterdam: Blaeu 1646, the last text Grotius revised, with his annotations; the Naples copy (Biblioteca Nazionale, Google scan, archive.org bub_gb_9GTcjhD3wRgC). Paris 1625 and Amsterdam 1631 were the other candidates (`provenance/PLAN.md`).
- Transcription: 673 scans read from the images by Claude Sonnet; Claude Opus read 385 pages again against the images and made 5,164 corrections (`texts/grotius-de-jure-belli-1646/README.md`).
- Units: the dedication (Ded); the Prolegomena in the 62 §§ of the English of 1738 (Prol.1–62; the print numbers none); Libri I–III by chapter and § (II.20.6 = Liber II, caput 20, § 6): 997 §§, 56 chapter headings, 3 book headings and the Prolegomena heading. The § number of the id is the number the chapter summary gives. II.13 § IV has no numeral in the text; III.23 §§ VI–XI are printed VII–XII.
- Each summary item stands as the margin of its §. Notes of a §: Grotius's annotations (1,590, mark *), each on the § it names, then the marginal citations (2,331, mark marg.).
- Each page carries its scan; the page links open it on archive.org.
- English: *The Rights of War and Peace* (London 1738, from Barbeyrac's French of 1724), edited by Richard Tuck (Liberty Fund, 2005), aligned by sentence within each § (998 units, 5,818 groups, 3,462 one to one). Latin I.2 § IX is English §§ IX and X. Barbeyrac's notes and Tuck's apparatus are left out.
- Not yet: reuse tables, divergences, translation flags, glosses, links from the editions that cite Barbeyrac's French.
