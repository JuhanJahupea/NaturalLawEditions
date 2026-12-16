# Changelog: pufendorf-de-officio-1673

Versions are MAJOR.MINOR. MAJOR goes up when a unit id is retired or takes a new meaning. MINOR goes up for any other change to the text, its layers or its reuse tables. Unit ids are the stable part of a citation. A retired id gets an entry in `aliases` in `edition.json`, and the viewer resolves it.

## 1.2 (2026-12-11)

- The tables against Barbeyrac's Pufendorf (1734) and Grotius (1724) carry a `dating` header (`tools/source_dating.py`). The viewer names their sources "Pufendorf, De iure naturae et gentium (Lund 1672), in Barbeyrac's French" and "Grotius, De iure belli ac pacis (Paris 1625), in Barbeyrac's French". Each row card says that both translations are later than *De officio*, that the French of Pufendorf translates the revised Latin of 1688, and that the wording was matched between Barbeyrac's two translations: the rows mark where *De officio* runs parallel to the earlier works, not Pufendorf's Latin wording. The heritage graph draws these rows from the originals of 1672 and 1625, not from the translations. The table descriptions say the same (`tools/transcription/off_merge.py`). The rows are unchanged.

## 1.1 (2026-12-08)

- Text: thirteen marks of doubt the readers left ("[?]") read again in the page images and settled; ten -us signs written ꝰ, as the rules require (`texts/pufendorf-de-officio-1673/README.md`). p. 42 prints "fores" for "fore" (I.4.5).
- English: the 1716 text follows the order of Barbeyrac's French of 1707, which moves §§ in I.12, I.15, I.16, II.1 and II.3. Each English § now stands with the Latin § it translates (`tools/transcription/off_map.py`; the order is in `provenance/PLAN.md`).
- Translation flags: 127 in 97 units (terminology 47, shift 26, addition 23, mistranslation 15, false friend 9, omission 7), read by Claude Sonnet (`tools/transcription/TRANSLATE_CHECK_PROMPT_OFF.md`). Where the English has more or less than the Latin of 1673, the note says it may come from the later text.
- Reuse tables against the *De jure naturae et gentium* (Barbeyrac's French, 1734, of the text of 1688) and Grotius (Barbeyrac's French, 1724): 842 rows (775 and 67; 792 match, 50 possible). Shared wording between Barbeyrac's French of *De officio* (1756) and his French of the source gave 615 rows; Claude Sonnet judges found 286 more; a second Sonnet reader read every row and dropped 59. The kept rows cover 256 of the 328 references to the *De jure naturae et gentium* in the 1716 margins.
- Divergences: 13 places where the *De jure naturae et gentium* (7) or Grotius (6) answers the question of a § and the *De officio* of 1673 answers it differently (2 diverge, 11 in part). Claude Sonnet screened 589 pairs; Claude Opus read the 25 it flagged and kept 13.
- Glosses: English for the 13 Greek words in the Latin.
- Incoming links: the rows of the Burlamaqui 1747, Vattel *Essai* and Burlamaqui 1751 tables that point to Barbeyrac's French of *De officio* (386) now also name the Latin § it translates.
- The witness note counted nine misnumbered §§; the print has eight.

## 1.0 (2026-12-08)

First version. Built by `tools/transcription/off73_data.py` and `tools/convert_pufendorf_de_officio_1673.py`.

- Base: the first edition, Lund 1673 (Adam Junghans), the Rome copy (Biblioteca Nazionale Centrale, Google scan, archive.org bub_gb_ogpvvNQzwfwC). p. 160, which that scan lacks, from the Bamberg copy (MDZ bsb11706778). Later Latin printings and Barbeyrac's French (1756, already in the collection as DEV56) were the other candidates (`provenance/PLAN.md`).
- Transcription: 270 pages read from the images by Claude Sonnet (`texts/pufendorf-de-officio-1673/`). Claude Opus read 55 pages (about 10,000 words) again against the images: 148 changes, 37 of them words.
- Units: the dedication (Ded), the preface (Praef), Liber I–II by chapter and § (I.5.3 = Liber I, caput 5, § 3): 440 §§, 35 chapter headings and 2 book headings. The § number of the id counts the §§ in order; eight §§ are misprinted and keep the printed number in the text.
- Each page carries its scan; the page links open it on archive.org (the Bamberg page at MDZ).
- English: Tooke's translation (1691) in its 1716 text, edited by Hunter and Saunders (Liberty Fund, 2003), aligned by sentence within each § (441 units, 1,504 groups, 1,034 one to one). The 1716 text inserts in I.5 seven §§ from the *De jure naturae et gentium* (75 sentences, shown as English with no Latin after § 2) and moves § 10. Latin I.15 §§ 15–16 and II.3 § 10 are split out of one English § each. The 130 notes of 1716 are kept; Hunter and Saunders's introduction, notes and comments are left out.
- Not yet: reuse tables, divergences, translation flags, glosses, links from the editions that cite DEV56.
