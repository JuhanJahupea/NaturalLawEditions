# Changelog: burlamaqui-1747

Versions are MAJOR.MINOR. MAJOR goes up when a unit id is retired or takes a new meaning. MINOR goes up for any other change to the text, its layers or its reuse tables. Unit ids are the stable part of a citation. A retired id gets an entry in `aliases` in `edition.json`, and the viewer resolves it.

## 1.18 (2026-12-24)

- Two more rows on Barbeyrac's French of Cumberland (1744) name the § of Cumberland's Latin (1672) that the source passage translates (`repeats`, route `translation`: `tools/transcription/cum44_map.py`, set by `tools/link_editions.py --to cumberland-barbeyrac-1744`): 1113 on II.18, 1149 on V.18. They were placed by the archive.org djvu text of the 1744 print (traitphilosophi00cumbgoog). Row 1120 quotes Barbeyrac's own note on V.21 and has no Latin. 13 of the 19 rows are placed. The rows are otherwise unchanged.

## 1.17 (2026-12-24)

- Translation flags read a second time (`layers/english.json`): first reading Claude Sonnet, second Claude Opus (`tools/transcription/flags_second.py`, prompt `tools/transcription/FLAGS_SECOND_PROMPT.md`), each flag against its pair and the pairs before and after it. Of 133 flags read, 81 kept, 17 revised (type 3, severity 12, note only 2), 35 dropped (adequate 35). The layer had 133 flags and has 98.

## 1.16 (2026-12-24)

- 350 of the 587 rows on Barbeyrac's French of Pufendorf (PUF34, 1734) now also name the § of Pufendorf's Latin, *De jure naturae et gentium* (Amsterdam 1688; the collection's edition `pufendorf-de-jure-naturae-1688`), that the source passage translates (`repeats`, route `translation`: `tools/transcription/djn_map.py`, set by `tools/link_editions.py --to pufendorf-barbeyrac-1734`). The row card links to the Latin §, and the Latin edition lists the row under it. The French passage, its quotes and the row's locus stay as they were.
- No link: 228 rows on Barbeyrac's notes, 7 on his preface, 1 on a chapter title (3081) and 1 that stands on Burlamaqui's chapter heading P2.12.0 (3571; `tools/check_links.js` counts heading units as not shown).

## 1.15 (2026-12-11)

- The tables against Barbeyrac's *Devoirs* (printing of 1756), Pouilly's *Théorie des sentimens agréables* (Dublin 1749), the *Élémens du droit naturel* (1783) and the *Principes du droit politique* (1751) carry a `dating` header (`tools/source_dating.py`). The viewer names each source with its dates and says in each row card which text is later: the *Devoirs* first appeared in 1707; Burlamaqui cites Pouilly's Geneva edition of 1747; the *Élémens* are his lecture course, printed in 1783 after his death; the *Principes du droit politique* is a later text that repeats the edition, not a source of it. The catalogue gives Pouilly's *Théorie* its first date, 1747. The rows are unchanged.
- 11 of the 19 rows on Barbeyrac's French of Cumberland (1744) name the § of Cumberland's Latin (1672) that the source passage translates (`repeats`, placed by hand: `tools/transcription/cum44_map.py`). Added on 2026-12-10 with the Cumberland edition.

## 1.14 (2026-11-20)

- Page breaks: the working edition dropped the space between the two words around a break ("de ses|actions" read "sesactions"). 232 spaces restored (`tools/migrate_pb_spaces.py`). The page-break marker now holds its spaces inside its span, so the text the viewer shows without markers equals `text.json`. The offsets of 378 pass rows, 4 attributions and the English sentence spans moved with the text. A few breaks fall on stray marks of the scan («, signatures); a space stands there too.
- New layer `glosses`: English translations of 27 Latin passages (Cicero, Seneca, Hobbes, the Digest, Horace, Terence), with notes on misprints.
- Reuse tables are unchanged.

## 1.13 (2026-11-18)

- A second precision sample (50 match rows no audit had read; `audit/README.md`): 44 right, 6 weak, 0 wrong. Right match rows in all: 89% (79–95). The 6 weak rows now have status possible; 5 labels changed.
- Match rows: 1,323 → 1,317. Text and layers are unchanged.

## 1.12 (2026-11-18)

- The 8 match rows the precision audit had rated weak now have status possible (`audit.statusWas`), as in Vattel 1.16.
- A label check (`audit/README.md`): 102 rows whose word overlap sits far from their label's were read by Claude Opus; 86 labels are changed. A changed row carries `labelCheck` (`{was, reason, date}`), and the panel shows it.
- Match rows in all: 1,331 → 1,323. Text and layers are unchanged.

## 1.11 (2026-11-18)

- The precision audit (`audit/README.md`) is applied: 3 rows rejected (P1.10.15, Devoirs; P1.6.12, Grotius; P2.12.5, Pouilly), 19 labels changed. Every audited row carries the verdict and reason in `audit` (`labelWas` keeps a changed label). Rejected rows have status `rejected`; the viewer does not show them, and the panel shows an audited row's verdict.
- Rows of the working edition are changed through `corrections.json` (`rowEdits`), rows of later passes in their pass files.
- Text and the other rows are unchanged.

## 1.10 (2026-11-17)

- 6 more reuse rows carry `attributed`: rows in sections that designate the source without naming it in the passage's sentence. Pufendorf as "cet illustre Restaurateur du Droit Naturel" and "selon lui" (P2.4.20, 3 rows); Barbeyrac's note named in a note at the end of the paragraph (P2.5.6); Pufendorf DNG I.5.9 "avec les notes de Mr. Barbeyrac" in the note that closes the account (P2.11.9, 2 rows). Burlamaqui attributes 99 rows.
- Method as in the Vattel edition's changelog, 1.14 (69 candidate rows of this edition).
- A precision audit of the reuse rows is in `audit/` (160 match and 40 possible rows of this edition, read by Claude Opus): 94% of match rows right, 5% weak, 1% wrong.
- Text, layers and the other rows are unchanged.

## 1.9 (2026-11-16)

- New title page (`titlepage.json`, `images/title.jpg`): a diplomatic transcription of the title page, line by line, beside its scan (Google Books copy, PDF p. 7). The viewer shows it before the Avertissement, with a link in the contents.
- 7 footnotes move to the section whose call they answer (`corrections.json`): P1.6.9 → P1.6.11, P1.9.3 → P1.9.4, P1.9.10 → P1.9.11, P1.9.11 → P1.9.12, P2.8.6 → P2.9.0, P2.11.15 → P2.12.0 and P2.12.1. The scan is not online, so each was decided from the note's content against the sentence of the call, and from the page breaks. The converter and the check apply the moves as in the Vattel edition. Two rows of the Pufendorf passes follow their notes.
- P1.2.12 and P1.3.3 keep a note whose call the transcription lacks.
- Text and the reuse rows' passages are unchanged.

## 1.8 (2026-11-13)

- Claude Opus read each of the 97 attributed rows again with the whole unit. It confirmed 90, rejected 4 and left 3 unsure; those lose `attributed`. The rejected rows name Pufendorf or Grotius for a passage taken from Barbeyrac's note, without naming Barbeyrac or the note. The 3 unsure rows were decided by hand and kept: P1.11.11 (2 rows; note (a) at the end of the paragraph cites the places "avec les notes de Monsr. Barbeyrac") and P2.4.20 (the paragraph opens "suivant la judicieuse remarque de Mr. BARBEYRAC"). Several cues now point at the words that name Barbeyrac. Each attribution carries the verdict and reason in `review`. Burlamaqui attributes 93 rows: 29 quotations, 64 references.
- Text, layers and the rows of the reuse tables are unchanged.

## 1.7 (2026-11-13)

- The English layer now flags translation problems: 133 flags on 106 units (shift 32, mistranslation 26, terminology 25, false friend 25, omission 13, addition 12; severity 1: 95, 2: 37, 3: 1). The panel shows them beside the aligned sentences, as in the Vattel edition. The one severity-3 flag: P1.1.1, where Nugent renders "la seule Raison" as "nature alone".
- Method: Claude Sonnet read every aligned pair of French and English sentences, 28 sections per batch, with a list of Burlamaqui's key terms (droit / loi, obligation, sentiment, amour de soi, imputation …). All quoted phrases were checked against the pair by script; one flag whose English was not in its pair was dropped. Machine judgements, not checked by hand.
- Viewer: the header has two menus instead of a row of checkboxes. **Authors** chooses the source families; it now filters the divergence notes as well as the reuse rows. **Layers** turns each layer on or off: Reuse (with Possible matches, Attributed and the edition's reuse layers under it), Divergences and the edition's other layers. Reuse can now be off while Divergences is on, so the text can show, for example, only the divergence notes against one author.
- Text, the other layers and the reuse tables are unchanged.

## 1.6 (2026-11-12)

- The Devoirs table (`reuse/burlamaqui-1747__pufendorf-devoirs-barbeyrac-1756.json`) comes from a new pass. Retrieval ran on a vision transcription of Barbeyrac's *Devoirs* (Amsterdam and Leipzig 1756, `texts/pufendorf-devoirs-barbeyrac-1756/`). 391 rows on 136 units (341 match, 50 possible) replace 350 rows on 140 units (248 match, 102 possible) from archive.org's OCR of the same edition. 222 rows quote Barbeyrac's notes (family Bb), 165 Pufendorf, 4 Leibniz's *Jugement*. The edition holds 1,655 reuse rows.
- Method: a language model (Claude Sonnet) judged the candidates in two rounds, then rechecked the earlier pass's matches that no new row covered. Claude Opus read the 9 units whose old match rows were still uncovered. The same model read 85 of the 86 rows at status possible: it kept 51 (30 now match, 21 stay possible), marked 23 commonplace and dropped 11.
- 245 of the 248 old match rows have a new row on the same passage. The 3 without: P2.11.7 (Barbeyrac's note 1 to Devoirs I.1.24), P2.11.15 (a citation of Barbeyrac's notes to I.1.27; the new rows mark the note's text), P2.14.16 (Pufendorf's preface § 6, "dans une pleine évidence"). They stay in `provenance/superseded/`.
- The divergences layer adds 1 note against the *Devoirs* (`passes/divergences-pufendorf-devoirs-barbeyrac-1756.json`): P2.4.9 against Devoirs I.3.13, on the principle of the duties to oneself (diverges, severity 2). The layer now holds 45 notes (Pufendorf DNG 38, Grotius 6, Devoirs 1).
- Method: for each Burlamaqui § with a Devoirs match, the Devoirs §§ it reuses and the nearest other § (233 pairs on 110 §§) went to a screening model (Claude Sonnet), with the notes the layer already holds against DNG for that §. The screen left out differences those notes record. It flagged 3 pairs at confidence 0.5 or more. Two were against Barbeyrac's *Réflexions* and were left out: the layer compares Burlamaqui with Pufendorf. Claude Opus kept the third.
- New layer `layers/english.json`: Thomas Nugent's translation, *The Principles of Natural Law* (2nd ed., London: J. Nourse 1763; Liberty Fund ed. by Petter Korkman, 2006), for 304 units. The editor's notes are left out; Burlamaqui's own notes are kept. The English is aligned with the French by sentence, chapter by chapter, by machine (Gale–Church lengths, with Nugent's § numbers as anchors where he prints them). 1,963 of 2,153 groups are one sentence to one; 10 French sentences have no English and 2 English sentences no French. The "English" button of a section, or a selection in the text, opens the aligned English.
- 97 reuse rows on 37 units now carry `attributed`: Burlamaqui names the source for the passage. 29 give the source's words as a quotation; 68 name it for the content. By source: Pufendorf DNG 37, Devoirs 26, Grotius 23, Cicero 8, Seneca 1, Pouilly 1, Spectateur 1. The items are in `passes/attributions.json`. Method as in the Vattel edition's changelog, 1.9 (245 candidate rows).
- Viewer: a new "Attributed" checkbox. Attributed rows (these, and the 105 rows labelled citation) have a dotted underline. Unticking the box hides them and leaves the reuse Burlamaqui does not attribute.
- Text and the other reuse tables are unchanged.

## 1.5 (2026-11-11)

- The divergences layer adds 6 notes against Grotius (`passes/divergences-grotius-barbeyrac-1724.json`), on 6 units: 5 where Burlamaqui's answer diverges from Grotius's, 1 where it differs in part. Severity 3: 4, 2: 2. The layer now holds 44 notes (Pufendorf 38, Grotius 6).
- Method: for each Burlamaqui § with a Grotius match, the Grotius §§ it reuses and the nearest other § (61 pairs on 29 §§) went to a screening model (Claude Sonnet). It flagged 7 pairs at confidence 0.5 or more. A second model (Claude Opus) read each with the whole Grotius § and Barbeyrac's notes and kept 6. Each note cites Grotius as "Grotius, DGP I.1.14" and links to the page of the 1724 edition. The notes take the Grotius colour.
- P1.10.5 and P1.10.6 now carry a note against Grotius (DGP I.1.9) beside the one against Pufendorf (DNG I.6.15). Both authors deny that permission is an effect of law.

## 1.4 (2026-11-11)

- New divergences layer (`layers/divergences.json`, from `passes/divergences-pufendorf-barbeyrac-1734.json`): 38 notes on 33 units where Burlamaqui answers a question of Pufendorf's differently. 30 diverge, 8 differ in part. Severity 3: 15, 2: 19, 1: 4. Each note cites Pufendorf as "Pufendorf, DNG I.6.15" and links to the page of the 1734 edition. The notes take the Pufendorf colour. The "Divergences" checkbox hides the layer.
- Method: for each Burlamaqui § with a Pufendorf match, the Pufendorf §§ it reuses and the nearest other § (350 pairs on 145 §§) went to a screening model (Claude Sonnet). It flagged 42 pairs and named one more outside its candidates (P1.9.9 against DNG I.6.12). A second model (Claude Opus) read the 43 pairs with the whole Pufendorf § and Barbeyrac's notes and kept 38. The comments say where Burlamaqui follows Barbeyrac's note against Pufendorf.
- The Pufendorf table now holds 587 rows on 182 units (531 match, 56 possible). It held 580 (447 match, 133 possible). The edition holds 1,614 reuse rows.
- Claude Opus read the old match rows that no new row covered (25 rows on 22 units; two units are chapter headings and were not read). 27 rows were added. 348 of the 359 old match rows then had a new row on the same passage; after the review below, 342.
- The same model read 129 of the 133 rows at status possible, each with the Burlamaqui part and the Pufendorf part that hold its passages. It kept 74 (59 now match, 15 stay possible), marked 35 commonplace and dropped 20. By the model's reasons, several drops are passages Burlamaqui took from Pufendorf's *Devoirs* and Barbeyrac's notes to it, which the Devoirs table already holds. Each reviewed row carries the verdict in `review`.
- The 17 old match rows with no new row on the same passage: P1.2.9 (DNG I.4.2), P1.3.2 (DNG I.5.3), P1.6.6 (DNG I.2.4), P1.6.9 (DNG I.6.5), P1.9.6 (DNG I.6.12), P2.4.12 (DNG II.3.15, Barbeyrac's Latin of Seneca), P2.6.8 (DNG II.3.23, citation), P2.7.0 (DNG I.2.6, chapter heading), P2.7.15 (DNG II.3.19), P2.9.8 (Barbeyrac's preface § 3), P2.9.9 (DNG I.3.5), P2.10.0 (DNG I.9, chapter heading), P2.10.9 (DNG I.9.3), P2.11.10 (DNG I.5.14, two rows), P2.11.13 (DNG I.5.14), P2.11.14 (DNG III.1.4). They stay in `provenance/superseded/`.
- Text and the other reuse tables are unchanged.

## 1.3 (2026-11-11)

- The Pufendorf table adds the rows for P1.2.12 against DNG I.4.9 on p. 226 of vol. 1, a page a judge named outside the candidates (580 rows, 447 match). The edition holds 1,607 reuse rows.

## 1.2 (2026-11-11)

- The Pufendorf table (`reuse/burlamaqui-1747__pufendorf-barbeyrac-1734.json`) comes from a new pass. Retrieval ran on a vision transcription of Barbeyrac's Pufendorf (Amsterdam 1734, `texts/pufendorf-barbeyrac-1734/`); a language model judged the candidates in two rounds, then rechecked the earlier pass's matches that no new row covered. 579 rows on 183 units (446 match, 133 possible) replace 639 rows on 235 units from the PDF text layer of the same edition. 334 of the 359 old match rows have a new row on the same passage.
- The judges also saw, for each section, the runs of five or more words it shares with a Pufendorf page (`tools/transcription/shared_scan.py`).
- 220 rows quote Barbeyrac's notes (family Bb). Source passages are quoted from the transcription, under the label "source (transcription)".
- The 639 old rows are kept in `provenance/superseded/burlamaqui-1747__pufendorf-barbeyrac-1734.json`. The viewer shows them with `?asbuilt=1`.
- Text, layers and the other reuse tables are unchanged. The edition holds 1,606 reuse rows.

## 1.1 (2026-10-23)

- The Grotius table (`reuse/burlamaqui-1747__grotius-barbeyrac-1724.json`) comes from a new pass. Retrieval ran on a vision transcription of Barbeyrac's Grotius (Amsterdam 1724, `texts/grotius-barbeyrac-1724/`); a language model judged the candidates in two rounds. 142 rows on 59 units (95 match, 47 possible) replace 87 rows on 50 units from the OCR of the same edition. 46 of the 50 old match rows have a new row on the same passage.
- 77 rows quote Barbeyrac's notes (family Bb). Source passages are quoted from the transcription, under the label "source (transcription)".
- The 87 old rows are kept in `provenance/superseded/burlamaqui-1747__grotius-barbeyrac-1724.json`. The viewer shows them with `?asbuilt=1`.
- Text, layers and the other reuse tables are unchanged. The edition holds 1,666 reuse rows.

## 1.0 (2026-10-22)

- First version in the collection, converted from `burlamaqui-reuse/edition/data.json` (working edition of 2026-10-07). 331 units with the working edition's ids (`P2.6.9`).
- 1,611 reuse rows in 20 tables. Two are layers: Élémens 1783 (323 rows, with the same/expands relation from step 10) and PDP 1751 (84 rows, the later text). The 1757 Latin translation is left out.
- 62 rows of the Vattel edition link to 29 units of this edition ("reused in Vattel").

## Before the collection (working edition, from the method log)

- 2026-10-06: transcription of the 1747 print (354 scans); gold set of citations; Barbeyrac's Pufendorf, the *Devoirs* and Barbeyrac's Grotius compared.
- 2026-10-07: Locke, Malebranche, Pouilly, Cumberland and others; earliest witness in the Latin; PDP 1751; ancient authors; the *Élémens* of 1783; the 1757 Latin identified as a translation of the 1747 text. Working edition built from steps 3, 4, 6, 8, 9 and 10.
