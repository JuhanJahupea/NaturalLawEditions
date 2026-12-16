# Natural Law Editions

**[Open the collection](https://juhanjahupea.github.io/NaturalLawEditions/)**

Text-compared editions of early modern natural law texts compiled by AI for scholarly use.

Each edition is a base text cut into units with fixed ids, plus layers on that text: variants between printings, comments, translations. Reuse between texts sits in tables of its own, so one source text can serve several editions.

## Layout

```
catalogue.json          editions, source texts and reuse tables in the collection
index.html              landing page
viewer/                 one viewer for every edition: viewer/?ed=<edition id>#<unit id>; the list of reuse rows: viewer/?ed=<edition id>&view=list[&ch=<chapter>]
editions/<id>/          one folder per edition: manifest, text, layers, changelog, provenance
reuse/                  reuse tables between texts
skeleton/               skeletons of texts and skeleton maps between them (borrowed order of topics, with or without shared wording); skeleton/README.md
texts/<id>/             transcriptions of source texts made for the collection
audit/                  audits of the editions' data, with every verdict
reports/                data reports and essays: reports/index.json lists them, reports/?r=<id> shows one; tools/reports/ builds the data reports
issues/                 genealogies of issues: issues/index.json lists them, issues/?i=<id> shows one; tools/issues/ builds them
docs/FORMAT.md          the file formats
tools/                  conversion and checks; tools/transcription/: the transcription and later-pass pipeline; tools/american/: the search for Vattel in American documents, 1762–1776
```

## Editions

| Id | Text | Units | Layers |
|---|---|---|---|
| `vattel-1773` | Vattel, *Le droit des gens*, Neuchâtel 1773 | 1,129: Préface by printed page (24), Préliminaires and Livres I–IV by § (1,100), book headings (5) | 1773 changes (67), divergences (302: Wolff 169, Grotius 89, Pufendorf 44), English 1797 (1,124 units, 278 flags), title pages (2 volumes), translations of 120 Latin and Greek passages, reuse (8,082 rows in 16 tables; Grotius and Pufendorf from transcription passes; 3,260 rows from a full reading with the *Jus gentium* and Pufendorf; 403 rows added after the audits and for the 1773 additions; 92 rows attributed) |
| `burlamaqui-1747` | Burlamaqui, *Principes du droit naturel*, Genève 1747 | 331: Avertissement, Partie I ch. I–XI and Partie II ch. I–XIV by § (303), part and chapter headings (27) | Élémens 1783 (323 rows, with the same/expands relation), PDP 1751 (84 rows, later text), divergences (45: Pufendorf 38, Grotius 6, Devoirs 1), English 1763 (304 units, 133 flags), translations of 27 Latin passages, reuse (1,655 rows in 20 tables, the two layers included; Grotius, Pufendorf and the *Devoirs* from transcription passes; 99 rows attributed) |
| `vattel-essai-1747` | Vattel's three early essays: *Essai sur le fondement du droit naturel* and *Dissertation sur … la loi naturelle … sans le secours des loix politiques*, in *Le loisir philosophique*, Dresde 1747, pp. 3–94; *Dialogue entre le Prince de \*\*\*\*\*\*\* & son Confident*, in *Amusemens de littérature, de morale et de politique*, La Haye 1765 (= *Mélanges*, 1760), pp. 20–48 | 91: Essai §§ 1–41 as printed (no 28, no 32); Dissertation §§ 1–20; Dialogue by printed page (29); titles (3) | divergences (60), English 2008 (88 units, 326 flags), translations of 19 Latin passages, title pages (2), reuse (591 rows in 8 tables: Wolff, *Philosophia practica universalis* I 127, Barbeyrac's Pufendorf 127, Barbeyrac's *Devoirs* with Leibniz's *Jugement* and his *Réflexions* 114, Burlamaqui 1747 88, Wolff, *Theologia naturalis* I 49, Barbeyrac's Grotius 49, Wolff, *Discursus praeliminaris* 25, Vattel's *Droit des gens* 12; 67 rows attributed) |
| `wolff-jus-gentium-1749` | Wolff, *Jus gentium methodo scientifica pertractatum*, Halle 1749 | 1,069: Praefatio (1), Prolegomena §§ 1–26, capita I–IX §§ 27–1068 (§ 392 printed twice: 392bis) | Wolff's marginal summaries (1,067), his references as links (2,277), divergences from Grotius (89), English 2017 (1,069 units, 461 flags), translations of 15 German and Greek terms, reuse of Barbeyrac's Grotius (508 rows; 88 attributed), *Institutiones* 1750 Pars IV (344 rows, later text), Vattel 1773's 3,153 rows shown as "reused in" |
| `burlamaqui-droit-politique-1751` | Burlamaqui, *Principes du droit politique*, Amsterdam 1751, 2 vols | 975: Parties I–IV by chapter and § (935; Partie IV ch. VIII's section on neutrality is P4.8bis), part and chapter headings (40) | divergences (90: Pufendorf 45, Grotius 42, *Devoirs* 3), English 1763 (935 units, 243 flags), translations of 15 Latin passages, reuse of Barbeyrac's Pufendorf (886 rows), *Devoirs* (217) and Grotius (567), with his notes; 22 attributed; Burlamaqui 1747's 84 rows shown as "taken from an earlier edition", Vattel 1773's 382 rows shown as "reused in" |
| `pufendorf-de-officio-1673` | Pufendorf, *De officio hominis et civis juxta legem naturalem libri duo*, Lund 1673 | 479: dedication, preface, Liber I–II by chapter and § (440), book and chapter headings (37) | English 1716 (441 units, with the 1716 notes; 127 translation flags); reuse of the *De jure naturae et gentium* and Grotius (842 rows, through Barbeyrac's French); 13 divergences; Greek glosses |

An attributed row is one where the author names the source for the passage (`passes/attributions.json`, judged by a language model), or one labelled citation. The "Attributed" option in the viewer's Layers menu hides them, to show only the reuse the author does not attribute.

In the contents list, each chapter and each listed unit has a bar for the share of its text under the rows shown. In the panel, a click on a source card's header folds it. In the list view, a click on a row shows the item in the panel.

Each edition was converted from its working edition's `data.json` by `tools/convert_<edition>.py`, which use `tools/nle.py`. `tools/link_editions.py` then links the rows whose source is itself an edition (Vattel → Burlamaqui 1747) to that edition's units. `tools/check_edition.js` loads the viewer in Chromium and compares every unit and reuse row it builds with the original `data.json`.

## Accuracy

A random sample of 400 reuse rows was read by Claude Opus (`audit/README.md`). Of the rows at status match, 84% (Vattel) and 94% (Burlamaqui) were right; most of the rest were weak (the source states a doctrine other writers state too); about 1% were wrong. Rows at status possible, shown with "Possible matches", were right in 35–40% of cases. Weak match rows are now possible. Vattel's tables for Pufendorf and Burlamaqui, where most weak rows were, were read again row by row: of 494 match rows, 148 are right, 338 weak (now possible) and 8 wrong (rejected). A label check read 210 rows whose word overlap sits far from their label's and changed 158 labels. A second sample of match rows no audit had read puts right match rows at 89% in both editions, with none wrong. A recall check of 24 random sections of Vattel found that the tables hold about a third of the reuse of Wolff, Grotius and Pufendorf a reader would defend; 341 rows were added from it and from the passages the audits named. Every match row of Vattel's *Essai* was read by a second reader: 170 of 198 are right, 28 weak (now possible), none wrong. In Book II, ch. 12–17 of Vattel, the 287 possible rows that no automatic detector finds were read again: 83 right (now match), 188 weak, 16 wrong (rejected). Burlamaqui's *Droit politique* was read against II.12–17 with the Grotius and Pufendorf it copies: Vattel's wording is nearest Burlamaqui's in 6 of 154 shared passages; elsewhere it is nearer Grotius, Pufendorf or Wolff. The same reading of the 279 other sections with Burlamaqui rows found Vattel nearest Burlamaqui, and specific, in 43 of 534 shared passages, most of them in Book I (sovereignty, citizens, religion) and Book IV (peace treaties, ambassadors); 28 rows were confirmed, 292 marked weak, and 14 added. Six detectors screened the whole book: 87 pairs that two or more found and no table named were read, and 10 rows were added.

Skeleton maps align the printed section summaries of two texts, without the reuse tables, to show borrowed order (`skeleton/README.md`). Claude Opus read a sample of the aligned pairs. Against the *Jus gentium*, 61 of 100 treat the same topic as Vattel's section or a part of it, 34 a neighbouring topic, and 5 another. The null pair, Burlamaqui against the *Jus gentium*, gives no block.

## Source texts

Transcriptions made for the collection. Each folder in `texts/` has a README on method, checks and limits.

| Id | Text | Pages |
|---|---|---|
| `grotius-barbeyrac-1724` | Grotius, *Le droit de la guerre et de la paix*, trad. Barbeyrac, Amsterdam 1724 | 1,099 scans in 2 vols |
| `pufendorf-barbeyrac-1734` | Pufendorf, *Le droit de la nature et des gens*, trad. Barbeyrac, Amsterdam 1734 | 1,598 scans in 2 vols |
| `pufendorf-devoirs-barbeyrac-1756` | Pufendorf, *Les devoirs de l'homme et du citoyen*, trad. Barbeyrac, Amsterdam and Leipzig 1756 | 958 scans in 2 vols |
| `burlamaqui-droit-politique-1751` | Burlamaqui, *Principes du droit politique*, Amsterdam 1751, 2 vols (the edition `burlamaqui-droit-politique-1751` is built from it) | 525 pages |
| `wolff-jus-gentium-1749` | Wolff, *Jus gentium methodo scientifica pertractatum*, Halle 1749 (the edition `wolff-jus-gentium-1749` is built from it) | 849 pages; Praefatio and Prolegomena from a second copy (27 units) |
| `pufendorf-de-officio-1673` | Pufendorf, *De officio hominis et civis*, Lund 1673 (the edition `pufendorf-de-officio-1673` is built from it) | 270 pages; p. 160 from a second copy |
| `wolff-institutiones-1750` | Wolff, *Institutiones juris naturae et gentium*, Halle 1750 | 782 pages |
| `wolff-philosophia-practica-1738` | Wolff, *Philosophia practica universalis*, pars prior, Frankfurt and Leipzig 1738 (MDZ copy of the Halle 1744 issue) | 317 pages, §§ 1–415 |
| `wolff-theologia-naturalis-1739` | Wolff, *Theologia naturalis*, pars prior, Frankfurt and Leipzig 1739 | 54 pages, §§ 948–1006 |
| `wolff-discursus-praeliminaris-1740` | Wolff, *Discursus praeliminaris de philosophia in genere*, in the *Logica*, Frankfurt and Leipzig 1740 | 104 pages, §§ 1–171 |
| `vattel-loisir-1747` | Vattel, *Le loisir philosophique*, Dresde 1747: the *Essai sur le fondement du droit naturel* and the *Dissertation* | 92 pages; the Essai checked against a second copy, the Dissertation by a second reader |
| `vattel-amusemens-1765` | Vattel, *Amusemens de littérature, de morale et de politique*, La Haye 1765: the *Dialogue entre le Prince et son Confident* | 29 pages, read again by a second reader |

## Public address

GitHub Pages serves the repository root from branch `main`: https://juhanjahupea.github.io/NaturalLawEditions/. A unit has the address `viewer/?ed=<edition id>#<unit id>`.

## Checks

```
tools/check_all.sh <vattel-reuse/edition_data/data.json> <burlamaqui-reuse/edition/data.json>
```

It serves the repository, then:

- `tools/check_edition.js` loads each edition in Chromium and compares every unit (HTML, notes, pages, cross-references, layers) and every reuse row the viewer builds with the working edition's `data.json`.
- `tools/check_links.js` checks every link: rows linked to another edition, the "reused in" lists, cross-references, aliases, catalogue paths, row spans. It opens every link target in the viewer and follows one link each way by clicking.

## Running the viewer locally

The viewer reads JSON files, so it needs an HTTP server:

```
python -m http.server
```

Then open `http://localhost:8000/viewer/?ed=vattel-1773`.
