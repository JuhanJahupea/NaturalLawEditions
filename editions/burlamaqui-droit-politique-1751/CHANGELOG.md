# Changelog: burlamaqui-droit-politique-1751

Versions are MAJOR.MINOR. MAJOR goes up when a unit id is retired or takes a new meaning. MINOR goes up for any other change to the text, its layers or its reuse tables. Unit ids are the stable part of a citation. A retired id gets an entry in `aliases` in `edition.json`, and the viewer resolves it.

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
- Divergences: DIVERGENCES.
- Incoming rows: Vattel 1773's 382 rows to this text now point to its §§. Burlamaqui 1747's 84 rows (table `direction: derivative`) show under each § as "Taken from an earlier edition".
