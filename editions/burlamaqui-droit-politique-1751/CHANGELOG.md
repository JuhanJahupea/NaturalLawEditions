# Changelog: burlamaqui-droit-politique-1751

Versions are MAJOR.MINOR. MAJOR goes up when a unit id is retired or takes a new meaning. MINOR goes up for any other change to the text, its layers or its reuse tables. Unit ids are the stable part of a citation. A retired id gets an entry in `aliases` in `edition.json`, and the viewer resolves it.

## 1.4 (2026-12-30)

- Citation rows (`passes/additions.json`, step CG; `tools/transcription/cg_rows.py`): 8 rows labelled citation, in 7 units. Each is a place the edition names in another text of the collection, read against the cited unit and found to hold the point.
- By table: Grotius, *De iure belli ac pacis* (1646) 5 (a new table); Pufendorf, *De jure naturae et gentium* (1688) 2 (a new table); Cicero 1 (a new table).
- Method: the citations were found and resolved by script (`tools/transcription/cg_extract.py`, `cg_targets.py`, `cg_sources.py`). Claude Sonnet read each against the citing passage and the cited unit; Claude Opus read a third of them again, and the cases Claude Sonnet called unsure (`CG_CHECK_PROMPT.md`, `CG_CHECK_PROMPT_R2.md`, `CG_CHECK_PROMPT_FULL.md`). A row stands only where the last reading found that the unit holds the point. `passage` is the reader's citing passage, found in the unit (in the note of the citation, or in the text it is called from); `source` is the reader's words from the cited unit. `toUnit`, for a table against an edition, is the cited unit.
- Left out: a citation whose place a row of the table already holds, and a second citation of the same place in the same part of a unit.
- New source families in `edition.json`: Cicero (C).

## 1.3 (2026-12-24)

- Translation flags read a second time (`layers/english.json`): first reading Claude Sonnet, second Claude Opus (`tools/transcription/flags_second.py`, prompt `tools/transcription/FLAGS_SECOND_PROMPT.md`), each flag against its pair and the pairs before and after it. Of 243 flags read, 143 kept, 39 revised (type 13, severity 23, note only 3), 61 dropped (adequate 58, misquote 1; phrase not in its pair 2). The layer had 243 flags and has 182.

## 1.2 (2026-12-24)

- 664 of the 886 rows on Barbeyrac's French of Pufendorf (PUF34, 1734) now also name the § of Pufendorf's Latin, *De jure naturae et gentium* (Amsterdam 1688; the collection's edition `pufendorf-de-jure-naturae-1688`), that the source passage translates (`repeats`, route `translation`: `tools/transcription/djn_map.py`, set by `tools/link_editions.py --to pufendorf-barbeyrac-1734`). The row card links to the Latin §, and the Latin edition lists the row under it. The French passage, its quotes and the row's locus stay as they were.
- No link: 215 rows on Barbeyrac's notes, 1 on his preface, 2 on a chapter title (1804, 1807) and 4 on passages Barbeyrac took from *De officio* into the text, as his notes say (VII.9.2: 1330; VIII.6.12: 1688, 1689; VIII.6.13: 1691).
- Row 1743 carries `repeats.locus`: its locus says VIII.6 § 19, where the transcription's § markers stop; the passage stands in § 20 (Latin § 23).

## 1.1 (2026-12-11)

- The table against Barbeyrac's *Devoirs de l'homme et du citoyen* carries a `dating` header (`tools/source_dating.py`). The viewer names the source "Pufendorf, Les devoirs de l'homme et du citoyen, trad. Barbeyrac (1707; the printing of 1756)" and says in each row card that the translation first appeared in 1707, that Barbeyrac revised it until his death in 1744, and that the collection holds the printing of 1756. The rows are unchanged.

## 1.0 (2026-12-03)

First version. Built by `tools/transcription/pdp_data.py` and `tools/convert_burlamaqui_droit_politique_1751.py`.

- Base: the Amsterdam printing (Zacharie Chatelain, 1751, 2 vols), the Munich copy (MDZ bsb10040032, bsb10040033), the copy the collection already cited. The Geneva printing of the same year (Barrillot), which Korkman names as the original, is not collated (`docs/NLEC_PLAN.md`, decisions of 2026-12-02).
- Transcription: 525 pages read from the images by Claude Sonnet (`texts/burlamaqui-droit-politique-1751/`). Claude Opus read 157 pages (about 28,000 words) again against the images: 292 changes, 16 of them words. Nine more readings of ſont as font, or the reverse, were corrected from the images.
- Units: Parties I–IV by chapter and § (P2.3.4 = Partie II, chapitre III, § 4): 935 §§ and 40 headings. The print has no chapter VII in Partie II and keeps the printed numbers. Partie IV, chapitre VIII, numbers its section on neutrality from § I again: P4.8bis. Burlamaqui's 64 footnotes stay with their §.
- Each page carries its scan in the MDZ copy; the page links open it there.
- English: Nugent's translation (London 1752; text of the London 1763 edition), edited by Petter Korkman (Liberty Fund, 2006), aligned by sentence within each § (2,088 groups; 1,485 one to one; 28 English only). Nugent has no § XI in Partie I ch. VIII and one § more in Partie II ch. VIII: both are given to the French §. Korkman's notes and the 1763 page marks are left out.
- Translation flags: 243 in 213 §§ (shift 87, terminology 62, mistranslation 31, omission 27, addition 24, false friend 12; severity 3: 4, 2: 64, 1: 175). Claude Sonnet read the French against the English by aligned pair.
- Translations: 15 glosses of Latin passages.
- Reuse of Barbeyrac's French translations, with his notes (family Bb):
  - Pufendorf, *Le droit de la nature et des gens* (1734): 886 rows in 474 §§ (match 853); 215 from Barbeyrac's notes.
  - Pufendorf, *Les devoirs de l'homme et du citoyen* (1756 printing): 217 rows in 143 §§ (match 213); 15 from the notes.
  - Grotius, *Le droit de la guerre et de la paix* (1724): 567 rows in 275 §§ (match 549); 189 from the notes. 469 of the match rows fall in Partie IV.
  - 677 of the 935 §§ have a row. Burlamaqui copies these texts, mostly without naming them: 22 rows carry his own reference (20) or quotation (2).
  - Step S: rare word 5-grams, then word alignment; 1,330 rows of eight or more matched words.
  - Gold set: the 346 references to Pufendorf and Grotius in Korkman's notes (271 §§). Shared wording covered 152.
  - Step J: Claude Sonnet read the 267 §§ whose Korkman locus no row covered, or whose nearest source section by vocabulary was close, with up to seven candidate sections each: 353 rows.
  - Step K: Claude Opus read every J row and 100 S rows again. J: 258 kept, 81 weak (now possible), 14 dropped. S: 93 kept, 2 weak, 5 dropped.
  - Step K2: where the second reader named another section as the source (often a note of Barbeyrac, or Pufendorf summarizing Grotius), Claude Opus wrote the row anew against it: 43 rows. The 37 weak rows they replace are left out.
  - Korkman's references now covered by a row: 256 of 346. Many of the rest name a whole chapter or the wrong section.
- Divergences: 90 notes in 85 §§ (diverges 46, partly 44; severity 3: 34, 2: 44, 1: 12). Pufendorf, *Droit de la nature* 45, Grotius 42, the *Devoirs* 3; two have Barbeyrac's notes as the source. Claude Sonnet screened 557 §§ against the source sections of their own reuse rows (at most four, most rows first), and then 228 §§ against the notes of Barbeyrac they reuse. The readers could add a section they found themselves, most often the text a copied note annotates (1,186 pairs in all). Claude Opus read the 99 flagged pairs whole and kept 90.
  - Pufendorf: mixed government and the division of sovereignty (Burlamaqui accepts both: I.7.50, II.1), resistance to a tyrant (II.6.21, II.6.35), the ground of the right to punish and the duty to undergo punishment (III.4.5–17), obedience to an unjust order as a mere instrument (III.1.26–28).
  - Grotius: the law of war in Partie IV (single combat, reprisals, booty in civil war, truces, hostages, embassies of dispossessed kings), and the alienation of a part of the state (III.5.45). In several of these Burlamaqui takes Barbeyrac's note against the text it annotates.
  - The tome I note marked "(5)" and called "(2)" in the print (p. 107) is attached to II.1.31.
- Incoming rows: Vattel 1773's 382 rows to this text now point to its §§. Burlamaqui 1747's 84 rows (table `direction: derivative`) show under each § as "Taken from an earlier edition".
