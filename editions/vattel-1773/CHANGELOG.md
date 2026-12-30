# Changelog: vattel-1773

Versions are MAJOR.MINOR. MAJOR goes up when a unit id is retired or takes a new meaning. MINOR goes up for any other change to the text, its layers or its reuse tables. Unit ids are the stable part of a citation. A retired id gets an entry in `aliases` in `edition.json`, and the viewer resolves it.

## 1.27 (2026-12-30)

- The layer "1773 changes" (`layers/changes-1773.json`) now has the small changes of 1758: 321 new items (ids `~s`), 388 in all. The new items: 140 changed words, 74 dropped words, 54 added words, 31 rewordings, 8 dropped phrases, 6 added phrases, 7 corrections of a misprint of 1758, and 1 added note (I.51, the rest of the note added at I.50). 17 items say the 1773 reading may be a slip of the press. 63 items say their 1758 words come from the OCRs alone. Both sides are given: each item has the 1758 words (`otherPassage`, `otherReadings` where 1773 drops or changes words) and links its 1758 page.
- Witness of 1758: the facsimile of the first edition (Londres [Neuchâtel] 1758) in the Classics of International Law (Washington: Carnegie Institution, 1916), three scans of each volume on archive.org (`ledroitdesgensou01vattuoft`, `ledroitdesgensou0001parm`, `ledroitdesgenso00laprgoog`; `ledroitdesgensou02vattuoft`, `ledroitdesgensou0002parm`, `ledroitdesgenso00fenwgoog`). The two scans the job named are other settings of 1758: `bub_gb_92U8AAAAcAAJ` is t. I of the 12° edition, `ledroitdesgensou00vatt` the Leide edition.
- Method (`tools/transcription/vat_1758.py`): each part of each unit of 1773 collated with the three djvu OCRs, word by word, after rules for spelling (long s, accents, y/i, double consonants and the like). Of 6,664 places where a word differs, the three OCRs read as 1773 at 5,669. The script confirmed 153 changes where two or three OCRs agree on a real word, and sent 533 places to readers. Readers read 576 places on crops of the page images: Claude Sonnet 427, Claude Opus 149 (84 places the stricter vote sent, and two samples of confirmed changes, 40 and 25). Claude Opus checked 149 of the Claude Sonnet readings (a third, and every doubtful one). Readers looked for the 24 notes no OCR found on the 1758 pages of their section: 10 are absent in 1758.
- Error measured: of the 149 Claude Sonnet readings checked, 129 were right, 16 corrected (4 in a word, 12 in hyphens or line breaks) and 4 unsure. Of the 25 confirmed changes read again, 22 were changes and 3 were not. A first sample of 40 under a looser vote had 3 wrong and 4 spelling only; the vote was made stricter.
- 119 readings of 1773 that are clear slips of the press, where 1758 has the right word, are not items: 36 non-words, 14 slips of agreement, 14 doubled words and 54 one-letter, like-sounding or doubled-syllable slips. They are listed with their places in `provenance/changes-1758.json` (`misprints1773`). One more ("außi", III.190) is ß for ss in the transcription. text.json is unchanged.
- The first 67 items link the 1758 page of the facsimile on archive.org: their Zotero links opened nowhere. Their 1758 pages were found through the alignment. The layer's `other` names the facsimile.
- 16 of the first items now mark their notes whole, 79 whole notes in all (58 before). Readers found 5 notes absent in 1758 that the items described but did not mark: I.61 n1, I.151 n3, III.142 n1, III.158 n3 and n4. III.178~0 marked 411 of the 807 characters of its note: it now marks n0 and n1 whole. 11 continuations of an added note that no OCR found are marked whole too (Prelim.6, I.50, I.154, I.242, II.58, II.64, III.150, III.155, IV.101, IV.124, IV.125).
- Not compared: differences of spelling, accents, capitals, punctuation and italics; section titles and side titles; 62 places at the first or last word of a part; 247 places where one OCR alone differs; 15 places the readers left unsettled; 1758 text that 1773 drops whole outside the aligned parts; the Greek of III.155 n6 (present in 1758, p. 127). The Leide edition of 1758 was not compared. The 1773 pages were not read again.
- The record of the new items is `provenance/changes-1758.json`. `tools/transcription/vat_1758.py mark <data.json>` writes it into the working edition's data.json; `tools/convert_vattel_1773.py` checks that the items it reads back match it. The working edition is not in this repository, so the converter was not run: `vat_1758.py layer` wrote the layer, and a stand-in data.json made from the built viewer was marked and checked.

## 1.26 (2026-12-24)

- Translation flags read a second time (`layers/english.json`): first reading a machine reader the edition does not name, second Claude Opus (`tools/transcription/flags_second.py`, prompt `tools/transcription/FLAGS_SECOND_PROMPT.md`), each flag against its pair and the pairs before and after it. Of 278 flags read, 124 kept, 36 revised (type 11, severity 19, note only 6), 118 dropped (adequate 118). The layer had 278 flags and has 160.

## 1.25 (2026-12-24)

- 1,549 of the 2,125 rows on Barbeyrac's French of Pufendorf (PUF34, 1734) now also name the § of Pufendorf's Latin, *De jure naturae et gentium* (Amsterdam 1688; the collection's edition `pufendorf-de-jure-naturae-1688`), that the source passage translates (`repeats`, route `translation`: `tools/transcription/djn_map.py`, set by `tools/link_editions.py --to pufendorf-barbeyrac-1734`). The row card links to the Latin §, and the Latin edition lists the row under it. The French passage, its quotes and the row's locus stay as they were.
- No link: 542 rows on Barbeyrac's notes, 22 on his preface, 2 on chapter titles (6176, 7171) and 10 on passages Barbeyrac took from *De officio* into the text, as his notes say: his § VIII.6.21 (12156, 12159, 12410) and parts of VII.9.2, VIII.6.5, VIII.6.12 and VIII.6.13 (6415, 6418, 6422, 8240, 9268, 9280, 12202).
- 28 linked rows carry `repeats.locus`. The transcription's § markers stop early in VIII.4 and VIII.6, and a side title can stand on the next §, so these rows' loci name a § the passage does not stand in. `repeats.locus` names the French § where it stands (VIII.4 § 32; VIII.6 §§ 20, 22, 23; VIII.7 §§ 5, 6), and the link goes to the Latin § behind it.

## 1.24 (2026-12-16)

- The rest of the book read against Burlamaqui, *Principes du droit politique* (1751): every section outside II.12–17 with a row in the Burlamaqui table (279 sections, 327 rows), with the Burlamaqui units the rows name and the § before and after, the Grotius and Pufendorf that Burlamaqui copies, and Vattel's rows in every table (Claude Opus, `tools/reuse_methods/pdp_chain.py rest`; `audit/burlamaqui-intermediary-rest-2026-12-16.json`). 534 shared passages in 276 sections: Vattel's wording is nearest Burlamaqui's in 88 (43 specific, in 33 sections: Book I 19, Book III 10, Book IV 14), nearest Grotius's or Pufendorf's in 107, could come from either in 117, and reaches him through Wolff in 222.
- The 320 Burlamaqui rows these passages cover carry the reading in `audit`: 28 right, 292 weak. 23 possible rows become match. Six match rows become possible (2152, 2298, 2480, 2505, 2660, 12927).
- 14 rows added (step B, `passes/additions.json`): III.75, III.122, III.123, III.140, III.145, III.155, III.174 (2), I.35, IV.48, IV.54, IV.108, IV.110 (2).
- The edition holds 8,082 rows. Match rows: 4,314. Possible: 3,721. Rejected: 47.

## 1.23 (2026-12-16)

- Book II, ch. 13–17 read against the chapters of Burlamaqui, *Principes du droit politique* (1751), on the same matter (IV.9, IV.12–14, IV.2 §§ XXXVIII–XLVI, III.4 § VII), with the Grotius and Pufendorf that Burlamaqui copies and Vattel's rows in every table (Claude Opus, `tools/reuse_methods/pdp_chain.py II.13-17`; `audit/burlamaqui-intermediary-II13-17-2026-12-16.json`). 82 passages Vattel shares with Burlamaqui in 47 of 125 sections: Vattel's wording is nearest Burlamaqui's in 1 (II.222, "ennemi du genre-humain"), nearest Grotius's or Pufendorf's in 20, could come from either in 10, and reaches him through Wolff in 51.
- The 31 Burlamaqui rows these passages cover carry the reading in `audit`: 1 right (1957, II.222, stays match), 30 weak. Six match rows become possible (1945, 1971, 1973, 1974, 1994, 2054).
- Detector screen of the whole book (`tools/reuse_methods/screen.py`; `audit/detector-screen-2026-12-16.json`): six detectors (shared rare word runs, TF-IDF, BLAST, passim twice, LaBSE) against Barbeyrac's Pufendorf and Grotius, Burlamaqui 1747 and 1751, and the *Jus gentium*. Of 284 pairs that two or more detectors found, 191 were in a table. Claude Opus read the 87 others with every link of the chain: 21 right, 34 weak, 32 wrong. In 11 of the 21 another row or locus is the nearer link. The other 10 are new rows (step D, `passes/additions.json`): Grotius 7, Pufendorf 1, *Droit politique* 2.
- The edition holds 8,068 rows. Match rows: 4,283. Possible: 3,738. Rejected: 47.

## 1.22 (2026-12-16)

- Book II, ch. 12 read against Burlamaqui, *Principes du droit politique* (1751) IV.9, with the Grotius and Pufendorf that Burlamaqui copies and Vattel's Wolff rows (Claude Opus, `tools/reuse_methods/pdp_chain.py`, `PDP_CHAIN_PROMPT.md`; `audit/burlamaqui-intermediary-2026-12-16.json`). 72 passages Vattel shares with Burlamaqui: Vattel's wording is nearest Burlamaqui's in 5 (2 specific), nearest Grotius's or Pufendorf's in 25, could come from either in 15, and reaches him through Wolff in 27.
- The 16 Burlamaqui rows these passages cover carry the reading in `audit` (weak). Two match rows become possible (1891, II.186; 1893, II.187). Two rows added (step B, `passes/additions.json`): II.152 × § I (the chapter's opening) and II.190 × § XVI, règle 1 ("à perpétuité, ou pour un certain nombre d'années").
- The Burlamaqui table holds 384 rows. The edition holds 8,058. Match rows: 4,279.

## 1.21 (2026-12-16)

- Book II, ch. 12–17: the 287 rows at status possible whose pair (section, source locus) no automatic detector found were read again by Claude Opus (`tools/reuse_methods/reread.py`, `REREAD_PROMPT.md`; `reports/reuse-methods-vattel.md`). 83 right (now match), 188 weak (stay possible), 16 wrong (now rejected). 28 labels changed. By table (right / weak / wrong): Pufendorf 38 / 96 / 7, Grotius 11 / 38 / 5, *Jus gentium* 26 / 32 / 3, *Droit politique* 8 / 19 / 1, Burlamaqui 1747 0 / 3 / 0. Every read row carries `audit`; an earlier audit is kept in `audit.earlier` (`audit/possible-reread-2026-12-16.json`).
- Match rows: 4,196 → 4,279. Rejected rows: 31 → 47. Text and layers are unchanged.

## 1.20 (2026-12-14)

- 3 rows of step F removed (`passes/additions.json`): 8884 and 8886 (*Jus gentium* §§ 155, 164) and 8885 (Pufendorf III.3). They stood on the heading of Book II (unit II.0), which the viewer does not show, and matched only the title of chapter II.1. All three had status possible. The *Jus gentium* table holds 3,151 rows, the Pufendorf table 2,124. The edition holds 8,056 reuse rows.

## 1.19 (2026-11-21)

- A full pass with Wolff's *Jus gentium* and Barbeyrac's Pufendorf (step F in `passes/additions.json`, `audit/README.md`). Claude Opus read every section, each beside the §§ of the *Jus gentium* it follows and pages of Pufendorf with Barbeyrac's notes, and listed the reuse no row covered. 3,260 rows on 978 of 1,124 sections: *Jus gentium* 1,773 (1,119 match), Pufendorf 1,485 (482 match; 420 of them in Barbeyrac's notes). The *Jus gentium* table holds 3,153 rows (was 1,370), the Pufendorf table 2,125 (was 626).
- A second reader checked a random sample of the new rows: of 80 match rows, 71 right (89%, 80–94), 9 weak, none wrong; of 40 possible rows, 13 right, 25 weak, 2 wrong. The readers of the pass judged 49 existing rows wrong; the second reader agreed for 11 (now `rejected`) and found 34 weak. Read rows carry `audit`.
- The 403 rows added before (steps A, C, V) were read again: of 230 match rows, 215 right (93%, 90–96), 15 weak (now possible), none wrong; of 173 possible rows, 71 right (now match), 96 weak, 6 wrong (now rejected). 37 labels changed (`audit/additions-second-reading-2026-11-21.json`).
- 25 Wolff rows named a § that their source passage only cites; each now names the § where the passage stands (`locusCheck` keeps the old one). `tools/transcription/wolff_loci2.py` places the rows of the old text layer (et/&, ae, j/i, v/u).
- Match rows: 2,542 → 4,196. The edition holds 8,059 reuse rows.

## 1.18 (2026-11-20)

- Page breaks: the working edition dropped the space between the two words around a break, so the text read "deleur" for "de leur". 446 spaces restored (`tools/migrate_pb_spaces.py`). The offsets of 511 pass rows and 2 attributions moved with the text; passages now read with their spaces. A word hyphenated over a page keeps its hyphen ("quel-que"), as before.
- The passages Vattel added in 1773 (layer `changes-1773`, 64 additions with text) read with Wolff, Grotius, Pufendorf and Burlamaqui (step V, `passes/additions.json`, `audit/README.md`): 62 rows, 10 match and 52 possible. By table: Grotius 26, Pufendorf 13, *Jus gentium* 9, *Institutiones* 8, Burlamaqui 6. Most of the additions are historical examples from sources outside the corpus; `audit/additions-1773-2026-11-20.json` lists them.
- New layer `glosses`: English translations of 120 passages in Latin (118) and Greek (2), with the author and work where the edition names them and notes on misprints. Dotted underline in the text; the list follows each section and has a tab in List.
- Match rows: 2,532 → 2,542.

## 1.17 (2026-11-18)

- 341 reuse rows added (`passes/additions.json`, `audit/README.md`). 191 rows give the passage of Wolff or Grotius that the audits named for weak rows (144 match, 47 possible). 150 rows give reuse found by the recall check that no row covered (76 match, 74 possible). By table: Wolff *Jus gentium* 165, Grotius 90, Pufendorf 45, Wolff *Institutiones* 41.
- A recall check of 24 random sections: the tables hold about a third of the reuse of Wolff, Grotius and Pufendorf that a reader finds and would defend (44 of 121).
- A second precision sample (100 match rows no audit had read): 87 right, 13 weak, 0 wrong. Right match rows in all: 89% (82–93). The 13 weak rows now have status possible; 9 labels changed.
- 191 Wolff rows had as locus a § that the source passage only cites; each now names the § the passage stands in (`locusCheck` keeps the old locus).
- 2 rows the recall readers judged wrong are rejected (4022, Grotius; 1479, Wolff § 700).
- Match rows: 2,325 → 2,532. Text and layers are unchanged.

## 1.16 (2026-11-18)

- Every match row of the tables for Pufendorf (Barbeyrac 1734), Burlamaqui 1747 and Burlamaqui's *Droit politique* 1751 was read again by Claude Opus (494 rows; commonplaces and rows the audit had read left out; `audit/README.md`). 338 weak rows now have status possible: in most, Vattel follows Wolff or Grotius, and Pufendorf or Burlamaqui states the same doctrine. 8 wrong rows have status `rejected`. 78 labels are changed. Match rows: Pufendorf table 364 → 186, Burlamaqui 1747 16 → 3, PDP 1751 174 → 19.
- The 24 match rows the audit had rated weak (other tables included) now have status possible.
- A label check: 108 rows whose word overlap sits far from their label's were read by Claude Opus; 72 labels are changed. A changed row carries `labelCheck` (`{was, reason, date}`).
- `audit.statusWas` keeps a status an audit changed. The panel shows it, and the label check.
- Match rows in all: 2,695 → 2,325. Text and layers are unchanged.

## 1.15 (2026-11-18)

- The precision audit (`audit/README.md`) is applied: 2 rows rejected (Pref.9, Wolff JG; I.240, Burlamaqui PDP 1751), 27 labels changed. Every audited row carries the verdict and reason in `audit` (`labelWas` keeps a changed label). Rejected rows have status `rejected`; the viewer does not show them, and the panel shows an audited row's verdict.
- Rows of the working edition are changed through `corrections.json` (`rowEdits`), rows of later passes in their pass files.
- Text and the other rows are unchanged.

## 1.14 (2026-11-17)

- 6 more reuse rows carry `attributed`: rows in sections that designate the source without naming it in the passage's sentence. Barbeyrac as "l'auteur que nous venons d'entendre" after "ce savant traducteur sur GROTIUS" (Pref.8, 2 rows); Montesquieu by the note "Esprit des loix, Liv. XXVI. Chap. XXIII." (I.62); Grotius as "le savant & judicieux GROTIUS" for the view Vattel then rejects (II.7); Bynkershoek as "un illustre membre de cette même cour" with the notes "M. DE BYNKERSHOEK, traité du juge compétent" and "Ibid." (IV.110, 2 rows). Vattel attributes 92 rows.
- Method: the candidates were the rows (not citation, commonplace or attributed) in sections with a designation such as "le savant", "cet illustre", "ce grand homme", "le traducteur", "l'auteur de …", "cet auteur" (110 rows). Claude Opus read each with the whole section; items it marked attributed at confidence 0.6 or more were added. 14 rows in both editions are introduced only by an anonymous designation ("quelques-uns", "des auteurs célebres, très-savans"); they are not marked.
- A precision audit of the reuse rows is in `audit/` (160 match and 40 possible rows of this edition, read by Claude Opus): 84% of match rows right, 15% weak (the source states a common doctrine), 1% wrong.
- Text, layers and the other rows are unchanged.

## 1.13 (2026-11-16)

- One more footnote moves (`corrections.json`, 81 moves in all): the star note on Grotius (L. III ch. I § V n. 6) at the foot of p. 72 goes from III.113 to III.112, whose call "(a)" after "leur firent justice" is the only call on that page. Two rows of the Grotius pass follow it.
- A reader (Claude Sonnet) checked the remaining doubtful notes against the scans. These notes have no call in the print, and stay where they are: I.197 (Provinces-Unies, p. 181), I.220 (Paykul, p. 195), III.113 (de Witt, p. 72) and IV.101 (Joseph Sofi and Barcouc, pp. 282–283).
- The note at the foot of p. 385 that 1.12 listed as missing is in the edition: it is in II.221, with its call.
- 15 sections have a call "(a)" in the text and a note marked "(*)" (I.54, II.273, II.301, II.307, II.309, II.310, II.314, II.316, II.318, II.339, II.352, II.354, III.60, III.95, III.132). The reader found the same marks in the print, so the edition keeps them.
- Text and the reuse rows' passages are unchanged.

## 1.12 (2026-11-13)

- 80 footnotes move to the section whose call they answer (`corrections.json`). Where two sections share a printed page, the working edition had attached the notes at the foot of that page to the wrong one: I.48, I.62, IV.91, IV.123 and III.156 had calls without notes, and their neighbours had notes without calls. Livre I 10, Livre II 14, Livre III 29, Livre IV 27 notes; 111 sections change.
- Method: every section whose number of calls differs from its number of notes, with its neighbours on shared pages (49 runs, 215 pages), went to a reader (Claude Sonnet) with the MDZ scans. The reader gave, for each note, the page at whose foot it stands and the call it answers. 78 moves the reader marked certain are applied; two unmarked paragraphs that continue a note of the section before (IV.102 → IV.101, IV.111 → IV.110) were moved by hand.
- The converter applies the moves to the working edition's notes (`tools/nle.py`, `apply_note_moves`); `tools/check_edition.js` makes the same moves before comparing. Reuse rows marked inside a moved note go with it (6 rows of the working edition; 35 rows of the Grotius and Pufendorf passes are renumbered), and so does the 1773 change III.145~0 (an added note, now on III.143). 7 attributions follow their rows.
- Left as they are: III.113 (two star notes on p. 72, one with no visible call), I.220 (the Paykul note on p. 195 has no printed call), I.197 and IV.101 (unmarked notes whose call the transcription lacks), Pref.23 (a numbered note). The reader also found a note at the foot of p. 385 (vol. I, "Résolution des Etats-généraux 1726") that the transcription lacks.
- Text and the reuse rows' passages are unchanged.

## 1.11 (2026-11-13)

- Claude Opus read each of the 89 attributed rows again with the whole unit. It confirmed 86 and rejected 3; those lose `attributed`. In two of the three (IV.93, IV.124) the footnote naming Wicquefort belongs to the neighbouring §, which shares the page. In III.155 (Bessus) the sentence calls a note on Quintus Curtius; the Grotius note has no call in the text. It gave a better cue for some rows and changed 2 from quotation to reference. Each attribution now carries the verdict and reason in `review`. Vattel attributes 86 rows: 13 quotations, 73 references.
- Text, layers and the rows of the reuse tables are unchanged.

## 1.10 (2026-11-13)

- New title pages (`titlepage.json`, images in `images/`): a diplomatic transcription of the title page of each volume, line by line, beside its scan (MDZ bsb10725331 and bsb10725332, scan 1). The viewer shows them before the Préface (t. I) and before Livre III (t. II), with a link in the contents. The two volumes differ in five places; `titlepage.json` lists them.
- Viewer: the header has two menus instead of a row of checkboxes. **Authors** chooses the source families; it now filters the divergence notes as well as the reuse rows. **Layers** turns each layer on or off: Reuse (with Possible matches, Attributed and the edition's reuse layers under it), Divergences and the edition's other layers. Reuse can now be off while Divergences is on, so the text can show, for example, only the divergence notes against one author.
- Text, layers and reuse tables are unchanged.

## 1.9 (2026-11-12)

- 89 reuse rows on 58 units now carry `attributed`: Vattel names the source for the passage. 15 give the source's words as a quotation; 74 name it for the content. By source: Grotius 46, Wolff 23 (*Jus gentium* 17, *Institutiones* 5, *Jus naturae* 1), Pufendorf 9, Wicquefort 8, Montesquieu 2, Bynkershoek 1. The items are in `passes/attributions.json`.
- Method: the candidates were the rows (not citation, not commonplace) whose unit names the source's author or work anywhere in its text, notes or margin (306 rows). A language model (Claude Sonnet) read each with the whole unit and decided whether the name belongs to this passage: in its sentence, in the sentence that introduces it, in a note called there, or in the margin beside it. The words that name the source (`cue`) were found in the unit by script. Not checked by hand.
- Viewer: a new "Attributed" checkbox. Attributed rows (these, and the 135 rows labelled citation) have a dotted underline. Unticking the box hides them and leaves the reuse Vattel does not attribute. The panel shows the words that name the source.
- Text, layers and the rows of the reuse tables are unchanged.

## 1.8 (2026-11-11)

- The Pufendorf table now holds 581 rows on 354 units (364 match, 217 possible). It held 612 (322 match, 290 possible). The edition holds 4,396 reuse rows.
- A second model (Claude Opus) read the 9 old match rows that no new row covered, with their pages. 5 rows were added. 132 of the 137 old match rows then had a new row on the same passage; after the review below, 130.
- The same model read 289 of the 290 rows at status possible, each with the Vattel part and the Pufendorf part that hold its passages. It kept 80 (40 now match, 40 stay possible), marked 173 commonplace and dropped 36. By the model's reasons, many of the commonplaces are passages where Vattel's wording follows Wolff's *Jus gentium* or Grotius and Pufendorf only states the same doctrine. Each reviewed row carries the verdict in `review` (`docs/FORMAT.md`). The viewer hides commonplaces unless "Possible matches" is on.
- The 7 old match rows with no new row on the same passage: I.244 (DNG VIII.5.7), II.32 (DNG IV.5, end), II.42 and II.43 (DNG VII.3.9), II.337 (DNG VIII.6.4), III.20 (DNG I.1.13), IV.19 (DNG VIII.7.4). They stay in `provenance/superseded/`. For I.244, II.32, II.337 and IV.19 the new rows sit on the same page but mark other sentences. For III.20 the recheck found only a stock formula (confidence 0.25) and kept no row.
- Text, layers and the other reuse tables are unchanged.

## 1.7 (2026-11-11)

- The divergences layer adds 44 notes against Pufendorf (`passes/divergences-pufendorf-barbeyrac-1734.json`), on 43 units: 27 where Vattel's answer diverges from Pufendorf's, 17 where it differs in part. Severity 3: 12, 2: 24, 1: 8. The layer now holds 302 notes (Wolff 169, Grotius 89, Pufendorf 44).
- Method: for each Vattel § with a Pufendorf match, the Pufendorf §§ it reuses and the nearest other § (394 pairs) went to a screening model. It flagged 46 pairs. A second model read each flagged pair with the whole Pufendorf § and Barbeyrac's notes and kept 44. Each note cites Pufendorf as "Pufendorf, DNG II.3.23" and links to the page of the 1734 edition. The notes take the Pufendorf colour.
- The Pufendorf table adds one row (612 rows, 322 match): Vattel II.170 against DNG VIII.9.5, a page a judge named outside the candidates. The edition holds 4,427 reuse rows.

## 1.6 (2026-11-11)

- The Pufendorf table (`reuse/vattel-1773__pufendorf-barbeyrac-1734.json`) comes from a new pass. Retrieval ran on a vision transcription of Barbeyrac's Pufendorf (Amsterdam 1734, `texts/pufendorf-barbeyrac-1734/`); a language model judged the candidates in two rounds, then rechecked the earlier pass's matches that no new row covered. 611 rows on 373 units (321 match, 290 possible) replace 284 rows on 221 units from the PDF text layer of the same edition. 128 of the 137 old match rows have a new row on the same passage.
- The judges also saw, for each section, the runs of five or more words it shares with a Pufendorf page (`tools/transcription/shared_scan.py`).
- 120 rows quote Barbeyrac's notes (family Bb). Source passages are quoted from the transcription, under the label "source (transcription)".
- The 284 old rows are kept in `provenance/superseded/vattel-1773__pufendorf-barbeyrac-1734.json`. The viewer shows them with `?asbuilt=1`.
- Text, layers and the other reuse tables are unchanged. The edition holds 4,426 reuse rows.

## 1.5 (2026-11-11)

- Three more Grotius divergence notes: III.66 against DGP III.3.12 (diverges), III.142 against DGP III.11.16 and III.180 against DGP III.1.21 (in part). These were the pairs the screeners named outside their candidates; the second model verified them. A fourth (III.31) fell below the confidence threshold. The layer holds 258 notes (Grotius 89).

## 1.4 (2026-10-23)

- The divergences layer adds 86 notes against Grotius (`passes/divergences-grotius-barbeyrac-1724.json`), on 80 units: 45 where Vattel's answer diverges from Grotius's, 41 where it differs in part. Severity 3: 21, 2: 55, 1: 10. The layer now holds 255 notes.
- Method: for each Vattel § with a Grotius match, the Grotius §§ it reuses and the nearest other § (663 pairs) went to a screening model. It flagged 108 pairs. A second model read each flagged pair with the whole Grotius § and Barbeyrac's notes and kept 86. Four pairs the screeners named outside their candidates were verified in 1.5.
- Each note cites Grotius as "Grotius, DGP II.16.25" and links to the page of the 1724 edition. The notes take the Grotius colour.

## 1.3 (2026-10-23)

- The Grotius table (`reuse/vattel-1773__grotius-barbeyrac-1724.json`) comes from a new pass. Retrieval ran on a vision transcription of Barbeyrac's Grotius (Amsterdam 1724, `texts/grotius-barbeyrac-1724/`); a language model judged the candidates in two rounds. 1,136 rows on 504 units (658 match, 478 possible) replace 464 rows on 329 units from the OCR of the same edition. 274 of the 282 old match rows have a new row on the same passage.
- 190 rows quote Barbeyrac's notes (family Bb). Source passages are quoted from the transcription, under the label "source (transcription)".
- The 464 old rows are kept in `provenance/superseded/vattel-1773__grotius-barbeyrac-1724.json`. The viewer shows them with `?asbuilt=1`.
- Text, layers and the other reuse tables are unchanged. The edition holds 4,099 reuse rows.

## 1.2 (2026-10-22)

- 30 of the 382 rows comparing Vattel with Burlamaqui's *Principes du droit politique* (1751) now name the unit of Burlamaqui's 1747 text that the PDP passage repeats (`repeats`). 28 through Burlamaqui's own PDP table (same page, overlapping passage), 2 because the wording stands in the 1747 unit. The Burlamaqui edition lists them as "reused in Vattel … through Burlamaqui 1751".
- The Wolff divergence layer is labelled "Divergences"; each note names its source.

## 1.1 (2026-10-22)

- The 62 rows comparing Vattel with Burlamaqui's *Principes du droit naturel* (1747) now point to the `burlamaqui-1747` edition (`reuse/vattel-1773__burlamaqui-1747.json`). Each row names the Burlamaqui unit that holds the source passage (`toUnit`).
- Aliases: `Preface` → `Pref.1`; the retired Préface paragraph ids `Pref.25`–`Pref.30` → the page that holds that paragraph (table below).
- Text, layers and the other reuse tables are unchanged.

## 1.0 (2026-10-22)

- First version in the collection, converted from the working edition's `edition_data/` (2026-10-22). 1,129 units. Layers: 1773 changes (67), Wolff divergences (169), English 1797 (1,124 units, 278 flags). 3,427 reuse rows in 16 tables.

## Before the collection (working edition, from the method log)

- 2026-10-12: English layer (the 1797 translation, Liberty Fund 2008) and the 67 changes of 1773 placed in the text.
- 2026-10-13: the three paragraphs printed without a § number become units `I.51`, `I.189`, `II.138`. New ids; no existing id changed.
- 2026-10-15: paragraph breaks inside §§ from the scans; Wolff rows from step 3b; the Wolff divergence layer.
- 2026-10-21: paragraph breaks restricted to the 381 verified on the scans. The Préface added as 30 paragraph units, `Pref.1`–`Pref.30`.
- 2026-10-22: the Préface units become the 24 printed pages, `Pref.1`–`Pref.24`. `Pref.1`–`Pref.24` changed meaning (paragraph n became page n); `Pref.25`–`Pref.30` were retired. Breaks after an italic word had been placed late; fixed.

## Préface: paragraph ids of 2026-10-21 and the pages that hold them

A link made on 21–22 October 2026 to `#Pref.n` with n ≤ 24 now opens printed page n, not paragraph n. Use this table to find the paragraph.

| Old id | Page unit | Old id | Page unit | Old id | Page unit |
|---|---|---|---|---|---|
| Pref.1 | Pref.1 | Pref.11 | Pref.9 | Pref.21 | Pref.18 |
| Pref.2 | Pref.1 | Pref.12 | Pref.10 | Pref.22 | Pref.19 |
| Pref.3 | Pref.2 | Pref.13 | Pref.11 | Pref.23 | Pref.19 |
| Pref.4 | Pref.4 | Pref.14 | Pref.12 | Pref.24 | Pref.20 |
| Pref.5 | Pref.4 | Pref.15 | Pref.13 | Pref.25 | Pref.21 |
| Pref.6 | Pref.5 | Pref.16 | Pref.14 | Pref.26 | Pref.22 |
| Pref.7 | Pref.6 | Pref.17 | Pref.14 | Pref.27 | Pref.23 |
| Pref.8 | Pref.7 | Pref.18 | Pref.14 | Pref.28 | Pref.23 |
| Pref.9 | Pref.7 | Pref.19 | Pref.17 | Pref.29 | Pref.24 |
| Pref.10 | Pref.8 | Pref.20 | Pref.18 | Pref.30 | Pref.24 |
