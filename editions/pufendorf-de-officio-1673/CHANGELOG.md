# Changelog: pufendorf-de-officio-1673

Versions are MAJOR.MINOR. MAJOR goes up when a unit id is retired or takes a new meaning. MINOR goes up for any other change to the text, its layers or its reuse tables. Unit ids are the stable part of a citation. A retired id gets an entry in `aliases` in `edition.json`, and the viewer resolves it.

## 1.6 (2026-12-30)

- New translation layer `layers/french.json`: Barbeyrac's *Les devoirs de l'homme et du citoyen* (first 1707) in the printing of 1756 (texts/pufendorf-devoirs-barbeyrac-1756, DEV56), aligned with the Latin unit by unit and sentence by sentence (`tools/transcription/fr_off.py`). 478 units have French: the 440 §§, the 37 headings and the preface (Praef, his *Préface de l'auteur*). The dedication is not in his French.
- 1,846 French sentences in 1,601 groups, 1,085 of them one Latin to one French sentence. 30 groups are Latin with no French; 105 are French with no Latin, 71 of them the §§ 3-9 of I.5 that Barbeyrac adds from the *De jure naturae et gentium* (in I.5.2, after Latin § 2). The alignment is by sentence length, as the English layer's; the Latin sentences are those of the English layer.
- Readers re-aligned 127 units (`provenance/fr_align_readings.json`, `tools/transcription/fr_readers.py`): Claude Sonnet read the 198 units the machine doubted, and Claude Opus checked every unit where the reading changed the machine's groups. 124 units follow the reader as checked, 3 follow the checker. Each such unit names its reader in `alignBy`.
- Barbeyrac's § order follows a later Latin text (`tools/transcription/off_map.py`): each French § stands with the Latin § it translates. His I.13 § 4, which holds Latin §§ 4-10, is cut at its sub-numbers.
- 576 notes as printed, with his marks (469 numbered footnotes, 107 lettered marginal notes); his marginal summaries in 430 units. Not aligned.
- Each unit lists its French pages, each a link to its scan on archive.org (644 pages of the two volumes). The page numbers of the print stand in the French as page breaks.
- The text is the page transcription, not corrected. The scan of vol. I lacks pp. 78-79: I.2.5 lacks its end and I.2.6 its beginning. Left out, with no unit in the Latin: Barbeyrac's Avertissement, Avis postérieur and Préface du traducteur, Leibniz's *Jugement* with his *Réflexions*, his two *Discours*, the end-of-volume line of vol. I and the title pages of vol. II.
- The viewer's switch offers Latin, English and French (`?focus=fr`). Edition manifest: the English layer now says `lang: "en"`; the French layer gives `lang`, `label`, `pageLink` and `volumes`.

## 1.5 (2026-12-28)

- The rows against Barbeyrac's French of the *De iure naturae et gentium* (PUF34) now say whether Lund 1672, the edition *De officio* abridges, already has the passage (`earliest`; `tools/transcription/off_earliest.py`). Barbeyrac translates the Latin of 1688, which reprints Frankfurt 1684. The *De officio* passage is placed in the Latin § the row names by its words, and the place is held against the 1684 changes layer of `pufendorf-de-jure-naturae-1688` (a collation with the OCR of Lund 1672, untuned error 12%).
- Pufendorf 1672: 684 rows. 232 stand on §§ where the collation found no addition of 1684; 452 are placed outside the additions of their §. The card shows the Latin of 1688 at the place.
- Not found: 2 rows stand on a 1684 addition, later than *De officio*. Row 1446 (*De officio* II.1.4) on the new opening of II.2.2; row 1096 (I.4.4) on II.4.3, in a chapter that is in effect new in 1684. Here 1684 seems to draw on *De officio*.
- No witness: 78 rows. 72 could not be placed in a § that has additions, and 6 stand across an addition's edge or on too few shared words. 11 rows have no Latin § (Barbeyrac's insertions from *De officio*).
- The rows themselves are unchanged. The viewer labels the second kind "none: an addition of 1684, later than De officio" (`edition.json`, `reuse.earliest`).

## 1.4 (2026-12-24)

- Translation flags read a second time (`layers/english.json`): first reading Claude Sonnet, second Claude Opus (`tools/transcription/flags_second.py`, prompt `tools/transcription/FLAGS_SECOND_PROMPT.md`), each flag against its pair and the pairs before and after it. Of 127 flags read, 83 kept, 19 revised (type 6, severity 6, note only 7), 25 dropped (adequate 24, slip 1). The layer had 127 flags and has 102.

## 1.3 (2026-12-24)

- 764 of the 775 rows against Barbeyrac's French of *De iure naturae et gentium* (PUF34, 1734) now also name the § of the Latin of 1688 (the collection's edition `pufendorf-de-jure-naturae-1688`) that the source passage translates (`repeats`, route `translation`: `tools/transcription/djn_map.py`, set by `tools/link_editions.py --to pufendorf-barbeyrac-1734`). The row card links to the Latin §, and the Latin edition lists the row under it. The French passage, its quotes and the row's locus stay as they were.
- No link: 11 rows stand on passages Barbeyrac took from *De officio* itself into his French, as his notes say: his § VIII.6.21, which is *De officio* II.16.14 (1754), and parts of II.5.1, III.3.16, V.1.10, VII.6.3, VII.9.2, VIII.2.4, VIII.6.5, VIII.6.12, VIII.6.13 and VIII.9.6 (1109, 1196, 1357, 1591, 1627, 1662, 1736, 1747, 1748, 1765).
- Rows 1209-1212 carry `repeats.locus`: their locus says III.5 § 4, where the transcription's § markers stop; the passages stand in §§ 6 and 7.
- The `dating` note of that table now says that the Latin of 1688 reprints the second edition (Frankfurt 1684), so the passages later than *De officio* are the additions of 1684, not of 1688.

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
