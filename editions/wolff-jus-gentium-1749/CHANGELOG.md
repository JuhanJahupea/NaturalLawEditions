# Changelog: wolff-jus-gentium-1749

Versions are MAJOR.MINOR. MAJOR goes up when a unit id is retired or takes a new meaning. MINOR goes up for any other change to the text, its layers or its reuse tables. Unit ids are the stable part of a citation. A retired id gets an entry in `aliases` in `edition.json`, and the viewer resolves it.

## 1.5 (2026-12-24)

- Translation flags read a second time (`layers/english.json`): first reading Claude Sonnet, second Claude Opus (`tools/transcription/flags_second.py`, prompt `tools/transcription/FLAGS_SECOND_PROMPT.md`), each flag against its pair and the pairs before and after it. Of 461 flags read, 303 kept, 89 revised (type 14, severity 55, note only 20), 69 dropped (adequate 68, misquote 1). The layer had 461 flags and has 392.
- The layer description no longer says that the layer has no flags.

## 1.4 (2026-12-14)

- The rows of the table against the *Institutiones* (`passes/wolff-institutiones-1750.json`) had ids 0–343, the ids of the first 344 rows of the Grotius table. The viewer keys the rows of an edition by id, so a row of one table hid the row of the other. The *Institutiones* rows now have ids 2000–2343. Nothing else changed.

## 1.3 (2026-12-11)

- The table against the *Institutiones* (1750) carries a `dating` header (`tools/source_dating.py`). The viewer names the source "Wolff, Institutiones (1750), a later text" and says in each row card that Pars IV of the *Institutiones* condenses the *Jus gentium*: the rows show where it repeats the edition, not a source of it. The rows are unchanged.

## 1.2 (2026-12-03)

New layers. No unit id changes.

- Divergences from Grotius: 89 notes in 74 §§ (diverges 63, partly 26; severity 3: 28, 2: 53, 1: 8). Claude Sonnet screened the 349 §§ with a Grotius reuse row against the Grotius sections of their rows and their neighbours' (745 pairs; 112 flagged). Claude Opus read the 103 flagged pairs whole and kept 89. Many notes mark a change of ground: Wolff derives from natural law or the *civitas maxima* what Grotius grounds in the consent of peoples or custom (the voluntary law of nations, prescription, reprisals, the punishment of spies).
- Translation flags: 461 in 325 units (terminology 177, mistranslation 172, shift 70, false friend 30, addition 8, omission 4; severity 3: 3). Claude Sonnet read the Latin of 1749 against the English pair by aligned pair. The English follows the edition of 1764: a flag notes where the difference may come from it.
- Translations: 15 glosses of the German terms Wolff gives "idiomate patrio" (14) and of one Greek phrase.

## 1.1 (2026-12-02)

Reuse tables and skeleton maps. No unit id changes.

- Grotius, *De jure belli ac pacis*, in Barbeyrac's French (1724): 508 rows in 349 §§ (match 396, possible 112). Wolff read the Latin; the readers judged his Latin against the French by sense. Barbeyrac's notes were left out.
  - Candidates per §: the loci Wolff cites (44 references in 37 §§; his Prolegomena numbers run one below Barbeyrac's), Grotius's sections that Vattel reuses where he also reuses the § of Wolff, and the nearest sections by the skeleton map. 395 §§ had no candidate and were not read.
  - Claude Sonnet judged 674 §§; Claude Opus read every row again: 392 kept, 111 weak (now possible), 13 dropped; 5 of the dropped rows pointed to the wrong section and were written anew against the right one.
  - Match rows by chapter: Praefatio 4, Prolegomena 10, I 21, II 9, III 26, IV 73, V 13, VI 62, VII 130, VIII 40, IX 8. Wolff follows Grotius most closely on treaties (II.xv–xvi), reprisals (III.ii), postliminium (III.ix), truces, safe-conducts and ransom (III.xxi) and the breach of peace (III.xx).
  - Open disagreement 47, citation 29, quotation 9. In 88 rows Wolff names Grotius for the passage (the "Attributed" option hides them).
- Pufendorf, *De jure naturae et gentium* (Barbeyrac 1734): a pilot of 48 §§ found 14 rows, all weak and mostly rules Pufendorf takes from Grotius. Wolff never names Pufendorf. No table.
- Wolff's *Institutiones juris naturae et gentium* (1750), Pars IV (§§ 1088–1246), the later textbook that condenses the *Jus gentium*: 344 rows (table `direction: derivative`). 274 found by shared wording (verbatim 173), 70 by a Claude Sonnet reader for the 30 §§ with no long shared wording; every § of Pars IV has a row. 121 of Vattel 1773's rows to the *Institutiones* now reach a § of the *Jus gentium* through this table.
- Skeleton maps against Grotius (6 blocks, 62 §§: Wolff's chapter VII against Grotius III.ix–xxi) and Pufendorf (none).

## 1.0 (2026-12-02)

First version. The transcription of the 1749 print (`texts/wolff-jus-gentium-1749/`) becomes an edition. Built by `tools/transcription/jg_data.py` and `tools/convert_wolff_jus_gentium_1749.py`.

- Units: the Praefatio (Praef.1, from the MDZ copy), Prolegomena §§ 1–26 (Prol.1–26) and capita I–IX, §§ 27–1068 (JG.27–1068). The print has § 392 twice and no § 393: the second § 392 is JG.392bis. 1,069 units.
- Wolff's marginal summaries are the units' summaries (1,067 units).
- Wolff's references to this work, "(§. 905.)", are links: 2,277. References that name another work keep their numbers as text.
- The printed heading "§. n." is dropped; the viewer shows the number.
- Each page carries its scan in the MDZ copy (bsb10008059); the page links open it there.
- English: Drake's translation (1934) as revised by Ahnert (Liberty Fund, 2017), aligned by sentence within each unit (7,718 groups; 7,494 one to one). The English follows the edition of 1764; its § 393 is JG.392bis. The editors' notes and the marginal references are left out.
- Vattel's *Droit des gens*: the 3,153 rows of `reuse/vattel-1773__wolff-jus-gentium-1749.json` now point to the units, and each § lists the Vattel sections that reuse it.
- The edition of 1764 is not collated (`docs/NLEC_PLAN.md`, decisions of 2026-12-02).
