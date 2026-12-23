# Plan: the Natural Law and Enlightenment Classics

Liberty Fund's series, general editor Knud Haakonssen, 2001–2025. Each book is to get the treatment Vattel 1773, Burlamaqui 1747 and the Défense 1741 got. One book at a time, the most useful first.

## The series

- 42 titles in 48 volumes. OLL's collection page says 74 members: it counts each volume and some essays separately. `docs/nlec-titles.json` lists the titles, with the text each volume prints and the pages that confirm it.
- Languages of the originals: Latin 18, English 16, French 4, German 1, Greek 1, two collections in two languages.
- Most volumes reprint a period English translation. Five are new translations made for Liberty Fund (Carmichael, Hutcheson's *Logic*, Thomasius twice, Bellarmine). Four reprint or revise Carnegie translations of 1931–1950 (Grotius's *Prize and Booty*, Pufendorf's *Two Books*, Suárez, Wolff).
- OLL has the full text of 40 titles. It lacks Grotius's *Truth of the Christian Religion* and Hutcheson's *Correspondence*.
- One title is announced: Pufendorf, *The Law of Nature and Nations*, Kennett's translation of 1749 with Barbeyrac's notes.
- Liberty Fund's site says its book sales end in 2027.

## The treatment

Each book goes through the steps of the Défense edition:

0. Witness. The edition debate (see Decisions), the scans, a second copy where pages are bad. A printing the collection holds comes first.
1. Transcription. Vision transcription per scan (`nle-transcription/1`), a second reader, the QC scripts. Nothing already transcribed is transcribed again.
2. Units and gold set. Units by printed §, fixed ids, title pages; the loci the author cites as a gold set.
3. Source texts. The works the author cites and the editor's notes name. Transcribe what the collection lacks.
4. Reuse passes. Candidates (cited loci, rare shared word runs, TF-IDF), a Sonnet judge, an Opus check, the merge, attributions.
5. Divergences from the main sources: screen and verify.
6. Links to later works: rows of other editions that reach this one.
7. Build. `edition.json`, `text.json`, layers, catalogue, checks.

Layers where they apply:
- English: the Liberty Fund text from OLL, aligned by sentence, with translation flags.
- Variants between the base and a second printing, where the collection holds one or the edition debate requires one.
- Glosses: passages in other languages.
- Skeleton maps against the main sources.

Three kinds of book need three variants of the steps:
- Original in Latin, French or German. Base: the original print. English layer from OLL.
- Original in English. No English layer. When the base is the edition Liberty Fund follows, the OLL text serves as a second witness of the transcription. It can replace the first reader, with the scans as the check.
- Hutcheson's *Institutio* (no. 24). Liberty Fund prints the Latin beside the English. OLL holds both.

## Before the first book

1. A generic builder: `tools/build_edition.py` from a transcription, its units and its layers. The three editions now come from per-edition converters of older working files. The Défense's step 7 is the place to write it.
2. Languages. The pipeline reads French against Latin through a working French. New pairs: Latin against Latin, Latin against English, English against English, German against Latin. The skeleton's word folding and stop words are French only.
3. An OLL tool. OLL turns away plain automated requests. Liberty Fund's PDFs of the volumes worked. The tool fetches a volume, drops the editor's matter, splits the sentences by unit and keeps the printed page numbers. Fetch all 40 texts early.
4. The collection at 45 editions. The landing page and the edition menu grouped by author. A heritage graph for the whole collection, from the catalogue.
5. Shared source texts, transcribed once:
   - Pufendorf, *De jure naturae et gentium*, Latin (1672 or 1688). Every Latin title of the natural law group draws on it. The collection holds Barbeyrac's French only. The passes compare through that French and a working French, as for Wolff, until a gap shows the Latin is needed.
   - Grotius, *De jure belli ac pacis*, Latin. It is also an edition (no. 14).
   - Hobbes, *De cive*; Locke, *Two Treatises* and the *Essay* in English; Shaftesbury, *Characteristicks*; Hume, *Treatise* and *Enquiries*.
6. Cost. See Costs below; recount on the first two books.

## Order

Criteria:
- links into the editions the collection has;
- how many other titles of the series draw on the book;
- work already done;
- size, in Liberty Fund volumes.

No. is the number in `docs/nlec-titles.json`.

### A. Natural law (confirmed 2026-12-02)

| Rank | No. | Book | Base (to debate at step 0) | Done in the collection |
|---|---|---|---|---|
| 1 | 39 | Wolff, *Jus gentium* (1749) | Halle 1749 | Done 2026-12-03: edition `wolff-jus-gentium-1749` (version 1.2), with the English, Grotius reuse and divergences, the *Institutiones* table. Liberty Fund translates the 1764 edition, not collated. |
| 2 | 20 | Burlamaqui, *Principes du droit politique* (1751) | Amsterdam 1751 | Done 2026-12-03: edition `burlamaqui-droit-politique-1751` (version 1.0), with the English, reuse of Barbeyrac's Pufendorf, *Devoirs* and Grotius with his notes, divergences. The base is the Amsterdam printing the collection already cited; the Geneva printing is not collated. |
| 3 | 28 | Vattel, the early pieces Liberty Fund prints with *The Law of Nations* | 1747; 1765 (= 1760) | Done 2026-12-02: the *Dissertation* and the *Dialogue* joined the *Essai* edition (version 1.3). |
| 4 | 8 | Pufendorf, *De officio hominis et civis* (1673) | Lund 1673 | Done: edition `pufendorf-de-officio-1673` (version 1.1, 2026-12-08), Latin transcribed (270 pages, Rome copy; p. 160 from Bamberg), with the 1716 English and its flags, reuse tables (842 rows), 13 divergences and Greek glosses. Barbeyrac's French transcribed (958 scans). |
| 5 | 14 | Grotius, *De jure belli ac pacis* (1625) | Amsterdam 1646 | Done: edition `grotius-de-jure-belli-1646` (version 1.1, 2026-12-08), Latin transcribed (673 scans, Naples copy; 385 pages read twice), with Grotius's annotations and marginal citations, the 1738 English and its flags, reuse tables against Cicero and Seneca (424 rows), Greek glosses, links from the tables that cite Barbeyrac's French. No divergences. Barbeyrac's French transcribed (1,099 scans). |
| 6 | 29 | Heineccius, *Elementa juris naturae et gentium* (1738) | Halle 1738 | Done: edition `heineccius-elementa-1738` (version 1.1, 2026-12-09), Latin transcribed (608 scans, Getty copy; pp. 190–191 from the Naples copy; 338 pages read twice), with Heineccius's notes, the 1741 English and its flags, reuse tables against Grotius 1646, *De officio*, Cicero and Seneca (132 rows), divergences from Grotius and Pufendorf (47), Greek glosses. |
| 7 | 16 | Cumberland, *De legibus naturae* (1672) | London 1672 | Done: edition `cumberland-de-legibus-1672` (version 1.1, 2026-12-10), Latin transcribed (448 scans, Berkeley copy; the Prolegomena from the Michigan copy, 37 scans; 153 pages read twice), the 1727 English (Maxwell, 381 scans) and its flags, reuse tables against Grotius 1646, Cicero and Seneca (8 rows), divergences from Grotius (2), Greek glosses, 11 Burlamaqui rows on Barbeyrac's French linked to the Latin. |
| 8 | 3 | Carmichael, *Supplementa et observationes* on Pufendorf (1724) | Edinburgh 1724 | Done: edition `carmichael-supplementa-1724` (version 1.3, 2026-12-15), Latin transcribed (572 scans, British Museum copy on microfilm; 161 pages read twice; letters lost on the film supplied from the Basel reprint of 1739 on 49 pages), Pufendorf's text with Carmichael's 517 observations, Supplementa I–IV and Appendix, reuse tables of Carmichael's own words against *De officio* 1673, Grotius 1646, Cumberland 1672, Cicero and Seneca (52 rows), divergences from Pufendorf (69), a collation of Pufendorf's text with 1673, Greek glosses. English layer (1.3): Silverthorne's translation (2002) of Carmichael's text and of 200 observations, the 1716 English of Pufendorf's text; 169 translation flags. |
| 9 | 24 | Hutcheson, *Philosophiae moralis institutio compendiaria* (1742) | Glasgow 1745 | Working edition 1.0, 2026-12-15: Turco's text of 1745 from the OLL PDF, 216 units; Greek restored and 54 corrections from the Dublin reprint of 1787; the 1742 readings as a layer (883 items); the 1747 English with 114 translation flags; reuse against Cicero (47 rows), Carmichael (17) and *De officio* (4); 32 divergences from *De officio* and Carmichael; glosses. $8 (`editions/hutcheson-institutio-1745/`). |
| 10 | 31 | Pufendorf, *Elementorum jurisprudentiae universalis libri duo* (1660) | Cambridge 1672 | Working edition 1.2, 2026-12-15: base Cambridge 1672, Berkeley copy; read twice, 353 units; reuse against Grotius (98 rows) and *De officio* (95, later); 15 divergences from Grotius; glosses; English layer (Oldfather, revised by Behme) with 110 translation flags. $46 (`editions/pufendorf-elementorum-1672/`). |
| 11 | 32 | Thomasius, *Institutiones jurisprudentiae divinae* (1688) | Frankfurt and Leipzig 1688 | Working edition 1.0, 2026-12-15: the first edition transcribed from the BSB copy (977 pages, read twice), 2,923 units; Ahnert's English with 281 translation flags; reuse against *De officio* (265 rows), Grotius (77), *Elementorum* (40), Cicero (9) and Seneca (2); 47 divergences from Grotius and *De officio*; glosses. $160 (`editions/thomasius-institutiones-1688/`). |
| 12 | 42 | Hutcheson, *A System of Moral Philosophy* (1755) | Glasgow 1755 | Working edition 1.1, 2026-12-16: Haakonssen and Maurer's text of 1755 from the Liberty Fund PDF, 384 units; the manuscript readings the editors report as a layer (235 items); reuse against the *Inquiry* (16 rows), the *Essay on the Passions* (25), Cicero (4), Carmichael (2) and *De officio* (1); 1,123 parallels with the *Institutio*; 54 divergences from *De officio*, Carmichael and the *Institutio*; glosses. $25 (`editions/hutcheson-system-1755/`). |
| 13 | 18, 10 | Grotius, *De jure praedae*, with *Mare liberum* (1609) | the manuscript or Hamaker 1868; 1609 | Working editions 1.1, 2026-12-16. *De jure praedae*: Hamaker 1868 transcribed (359 pages), 322 units; English of 2006; reuse against Cicero (47 rows), Seneca (48), the Digest (30) and Codex (3); 77 translation flags; 256 glosses (`editions/grotius-de-jure-praedae-1605/`). *Mare liberum*: Leiden 1609 transcribed (80 pages), 115 units; Hakluyt's English; reuse against *De jure praedae* (136), Cicero (8), Seneca (7), the Digest (14); no divergences from *De jure praedae*; 45 flags; 31 glosses (`editions/grotius-mare-liberum-1609/`). *De iure belli ac pacis* 1.2: tables against both (281 rows) and 37 divergences from *De jure praedae*. $52 |
| 14 | 38 | Suárez, selections from *De legibus* (1612) and two other works | the first prints | Working editions 1.2 (*De legibus*) and 1.3 (*Defensio fidei*, *De triplici virtute*), 2026-12-23, of the three first prints (Coimbra 1612, Coimbra 1613; Lyon 1621 for *De triplici virtute*), the parts Liberty Fund prints. *De legibus*: 304 pages transcribed, 812 units; reuse against Aquinas (75 rows), the Digest (34), Cicero (13), the Codex (9), the Institutes (2); 24 divergences from Aquinas (`editions/suarez-de-legibus-1612/`). *Defensio fidei*: 40 pages, 70 units; 9 rows; 1 divergence (`editions/suarez-defensio-fidei-1613/`). *De triplici virtute*: 41 pages, 166 units; 21 rows, 10 of them on *De legibus* and *Defensio fidei*; 8 divergences (`editions/suarez-de-triplici-virtute-1621/`). Carmichael's two citations of *De legibus* linked. English layer: the Carnegie translation (1944) from the OLL XML of Liberty Fund's *Selections from Three Works*, aligned by sentence; 306 translation flags from one reading. $132. |
| 15 | 1 | Culverwell, *Discourse of the Light of Nature* (1652) | London 1652 | Working edition 1.0, 2026-12-19, of the first edition (`editions/culverwell-light-of-nature-1652/`). Text: the EEBO-TCP keyed text; its 651 gaps (Greek, Hebrew, illegible) read from the scans, 353 of them twice; the 28 errata applied. 329 units. Reuse: the Latin he quotes against Suárez's *De legibus* (22 rows), Grotius (7), Aquinas (3), Cicero (14), Seneca (4), Roman law (3); his English against *De legibus* (96 parallel rows). 7 divergences (Suárez 5, Grotius 1, Aquinas 1). Glosses: 1,076 Latin, Greek and Hebrew passages. No incoming links. $28. |

### B. The rest of the series

Order proposed 2026-12-19, when group A was done, by the criteria above. Pufendorf's two Latin works on religion and the state come first: they draw on *De officio*, the *Elementorum*, Grotius and Hobbes, and Thomasius answers them. Hutcheson's two English treatises follow: the *System* already reads them (41 rows from the archive.org OCR). The church-and-state group then runs on through Thomasius, Grotius's *De veritate*, Bellarmine and Bayle. The Scottish moral philosophers, Pufendorf's political and historical works, and the history, law and criticism group follow. Marcus Aurelius and Hutcheson's *Correspondence* come last.

| Rank | No. | Book | Base (to debate at step 0) | Done in the collection |
|---|---|---|---|---|
| 16 | 4 | Pufendorf, *De habitu religionis christianae ad vitam civilem* (1687) | Bremen 1687 | Working edition 1.0, 2026-12-19, of the first edition with the appendix against Houtuyn (`editions/pufendorf-de-habitu-1687/`). 239 pages transcribed and read twice, 67 units. Crull's English (1698) from the EEBO-TCP text, its 271 gaps read from the 1698 scans; 64 translation flags. No reuse: Pufendorf names neither Grotius nor his own books, and no wording is shared. 1 divergence from Grotius. 17 Greek glosses. No incoming links. $35. |
| 17 | 5 | Pufendorf, *Jus feciale divinum* (1695) | Lübeck 1695 | Working edition 1.1, 2026-12-23, of the first edition (`editions/pufendorf-jus-feciale-1695/`). 388 pages transcribed and read twice, 121 units (§§ 1–94 and the 24 §§ of the union formula quoted in § 13). Dorrington's English (*The Divine Feudal Law*, 1703) from the OLL XML, checked against an OCR of the 1703 film: 8 slips set right, the 1703 page breaks; 279 translation flags from one reading. Reuse: 7 rows (*De habitu* 5, Grotius 1, Cicero 1). 1 divergence from Grotius. 69 Greek glosses. No incoming links. $74. |
| 18 | 9 | Hutcheson, *Inquiry into the Original of Our Ideas of Beauty and Virtue* (1725) | London 1725, 1726 or 1738 | Working edition 1.0, 2026-12-20: Leidhold's text of 1726 from the OLL XML (`editions/hutcheson-inquiry-1726/`), 183 units. His 1,216 textual notes as a variants layer (1725, *Alterations and Additions* 1726, 1729, 1738). Reuse: Cicero 2 (the motto). 13 divergences from *De officio* (5) and Cumberland (8). 21 glosses. The *System*'s 16 rows now link to its units. $3. |
| 19 | 2 | Hutcheson, *Essay on the Nature and Conduct of the Passions and Affections* (1728) | London 1728 or 1742 | Working edition 1.0, 2026-12-20: Garrett's text of 1728 from the OLL XML (`editions/hutcheson-passions-1728/`), 212 units. His textual notes as a variants layer (1742, 437 items). Sources: *Inquiry* 20, Grotius 2, Barbeyrac 2, Cicero 5. 8 divergences from Cumberland (6) and *De officio* (2). 39 glosses. The *System*'s 25 rows now link to its units. $2. |
| 20 | 17 | Hutcheson, *Logicae compendium*, *Synopsis metaphysicae*, *De naturali hominum socialitate* | Glasgow 1756, 1744, 1730 | Working editions 1.0, 2026-12-20, from vision transcriptions of ECCO films: the *Logic* in the reprint of 1778 (`editions/hutcheson-logicae-compendium-1778/`, 37 units), the *Synopsis* of 1744 (`editions/hutcheson-synopsis-metaphysicae-1744/`, 213 units), the oration in the reprint of 1756 (`editions/hutcheson-de-socialitate-1756/`, 36 units); no copy of 1756 or 1730 is open. Silverthorne's English as layers. Reuse: Cicero 21 (the *Synopsis* III.1 follows *De natura deorum* II), the *Institutio* 9, *De officio* 1. 4 divergences of the oration from *De officio*. 29 glosses. $28. |
| 21 | 23 | Thomasius, essays and disputations on church and state | the first prints | Working editions 1.0, 2026-12-22, one for each of the six essays Liberty Fund prints, from vision transcriptions read twice (342 pages, 273 units): the Vorrede to the German Grotius, Leipzig 1707 (`editions/thomasius-historie-naturrecht-1707/`, 32 units); the *Mittel-Dingen*, German of Halle 1705, no copy of the Latin of 1695 being open (`editions/thomasius-mitteldingen-1705/`, 60); the III. Handel on church attendance, Halle 1725 (`editions/thomasius-kirchengehen-1725/`, 8); the I. Handel on a prince in religious matters, Halle 1724 (`editions/thomasius-religionssachen-1724/`, 99); *An haeresis sit crimen?*, Halle 1697 (`editions/thomasius-an-haeresis-1697/`, 15); *De crimine magiae*, Halle 1701 (`editions/thomasius-de-crimine-magiae-1701/`, 59). Liberty Fund's English as layers. Reuse: *De habitu* 41 (40 of them the 1724 notes that cite it), Grotius 2, the *Mittel-Dingen* 2. 2 divergences from *De habitu*. 20 glosses. $55. |
| 22 | 33 | Grotius, *De veritate religionis christianae* (1627) | Le Clerc's edition, The Hague 1724 | Working edition 1.0, 2026-12-22 (`editions/grotius-de-veritate-1724/`): vision transcription of the Naples copy, read twice (398 pages); pp. 242 and 260, wanting in the copy, from the London reprint of 1755. 145 units, 920 notes (Grotius's and Le Clerc's). English layer from the 1829 printing of Clarke's translation (CCEL). Reuse: *De iure belli ac pacis* 18, *De jure praedae* 4, Cicero 17, Seneca 10. No divergences from *De iure belli ac pacis*. 472 glosses. $97. |
| 23 | 34 | Bellarmine, *De laicis*; *De potestate summi pontificis* | *De laicis*: Paris 1620; the *Tractatus*: Rome 1610 | Working editions 1.0, 2026-12-22 (`editions/bellarmine-de-laicis-1620/`, `editions/bellarmine-de-potestate-1610/`): vision transcription, read twice (26 pages of two columns; 282 pages). 253 and 472 units. English layers from Tutino's translation (OLL XML); four handwritten additions of 1608 flagged. Reuse: Aquinas 38 and 37, *De laicis* in the *Tractatus* 32, Cicero, Roman law. Incoming: Suárez 20 rows, Grotius 1646 22. Divergences 2 and 2. 13 glosses. *De officio primario* not done (no scan). $75. |
| 24 | 15 | Bayle, *Commentaire philosophique* (1686–88) | Amsterdam 1686–88 | Working edition 1.0, 2026-12-22 (`editions/bayle-commentaire-1686/`): vision transcription of the Toronto copies of the four first editions, read twice (1,418 pages); pp. 28–29 of tome I from the EEBO copy. 1,059 units, 92 notes. English layer from the translation of 1708 as Liberty Fund prints it (OLL XML). Reuse: Barbeyrac quotes the *Suplément* in his Pufendorf preface (2) and Grotius notes (1); Jerome shared with *De iure belli ac pacis* (1, possible). No sources in the collection, no divergences, no glosses. $85. |
| 25 | 11 | Turnbull, *Principles of Moral and Christian Philosophy* (1740) | London 1740 | Working edition 1.0, 2026-12-22 (`editions/turnbull-principles-1740/`): Broadie's text (OLL XML), checked against the OCR of two copies of each volume; 37 slips of the XML restored from the print. 1,045 units, 417 notes, 293 margins. Reuse: Cicero 117, Seneca 10, Hutcheson's *Essay* 27 and *Inquiry* 5. No divergences. 803 glosses. $1. |
| 26 | 6 | Fordyce, *Elements of Moral Philosophy* (1754) | London 1754 | Working edition 1.0, 2026-12-22 (`editions/fordyce-elements-1754/`): Kennedy's text (OLL XML) with the 1754 page breaks placed by OCR alignment, checked against the OCR of two copies; 3 places restored from the print, the Greek epigraph read from it. With the *Account* and *Advices* from the manuscript. 296 units, 28 notes, 267 side-notes. Reuse: none (28 candidates, all set phrases or Scripture). Glosses 39. |
| 27 | 12 | Kames, *Essays on the Principles of Morality and Natural Religion* (1779) | Edinburgh 1779 | Working edition 1.0, 2026-12-22 (`editions/kames-essays-1779/`): Moran's text of the third edition (OLL XML), checked against 1751 (ECCO-TCP) and 1758 (OCR); 90 slips of the XML corrected. No 1779 scan, so no page breaks. 394 units, 77 notes. Variants of 1751 and 1758 from Moran's appendix (23). Reuse: Cicero 3, Hutcheson's *Inquiry* 2. Glosses 17. |
| 28 | 7 | Turnbull, *Observations upon Liberal Education* (1742) | London 1742 | Working edition 1.0, 2026-12-23 (`editions/turnbull-observations-1742/`): Moore's text of 1742 (OLL XML), checked against the ECCO film (OCR and images); 52 places restored from the print, 23 of them slips found by two readings. 1742 page breaks placed from the OCR of the film (461); the contents carry the 1742 page numbers. 402 units, 75 notes. Reuse: Cicero 8, Seneca 1, Turnbull's *Christian Philosophy* 6, his *Ancient Painting* 15. Glosses 75. |
| 29 | 36 | Turnbull, *Education for Life* (correspondence and writings) | London 1731–1746; MSS 1718–1741 | Working editions 1.0, 2026-12-22: eight editions from Stewart and Wood's text (OLL XML, title 2830), the plan in `editions/turnbull-correspondence-1718/`. The letters 1718–1741; "The Religion of the State" (MS, c. 1723); the *Philosophical Enquiry* on miracles (1739, first 1731); *Christianity neither False nor Useless* (1732); the *Impartial Enquiry* (1740); Turnbull's parts of the *Three Dissertations* (1740), the Justin (1746, first 1742) and the *Treatise on Ancient Painting* (1740). The six prints have page breaks linked to archive.org scans, placed by OCR, and were checked against the OCR; 18 slips of the XML corrected on the page images. The graduation theses left out. 516 units, 155 notes. Reuse 63: Cicero 57, the *Miracles* 3, the *Ancient Painting* 1, the *Principles* 1, Hutcheson's *Passions* 1. Glosses 96. |
| 30 | 27 | Pufendorf, *De statu imperii Germanici* (1667) | "Veronae" 1667 (false imprint) | Working edition 1.0, 2026-12-23, of a 1667 printing with the false imprint "Veronae, apud Franciscum Giulium" (Berlin copy; the first printing, "Genevae", was not reachable) (`editions/pufendorf-de-statu-imperii-1667/`). 258 pages transcribed and read twice, 109 units; 15 marks of doubt settled on the images. Bohun's English (1696) from the OLL XML, checked against EEBO-TCP, without Seidler's notes and additions; 345 translation flags. No reuse: no wording is shared with the collection, and the texts Pufendorf names are not in it. No divergences. No glosses (no Greek). No incoming links. $[cost]. |
| 31 | 35 | Pufendorf, *Einleitung zu der Historie* (1682) | Frankfurt 1682 | Working edition 1.0, 2026-12-22 (`editions/pufendorf-einleitung-1682/`): the Deutsches Textarchiv's double-keyed text of the SLUB Dresden copy (CC BY-SA 4.0), read again against the images: 226 corrections, the side notes of 137 pages, 1 correction by hand. Pages link to the DTA images. 253 units (248 §§ in 12 chapters), 600 side notes. English: Crull's translation (London 1695) in Seidler's text (OLL), 250 units, with Crull's notes and the 1695 pages; his chapter XIII (Sweden) left out. Reuse: none. Glosses 93. |
| 32 | 37 | Kames, *Principles of Equity* (1778) | Edinburgh 1778 | Working edition 1.0, 2026-12-23 (`editions/kames-equity-1778/`): Lobban's text of the third edition (OLL XML), checked against two OCRs of the 1778 films, 1767 (ECCO-TCP) and 1825 (OCR); 129 slips of the XML corrected, 46 spellings of the print restored. The Preliminary Discourse and Notandum Bene of 1767 first. 1778 and 1767 pages linked to the films. 751 units, 506 notes. Variants of 1760 and 1767 from Lobban's notes and appendix (90, 78 placed). Reuse: Digest 37, Code 1, Institutes 3; Kames's Sketches 188, Essays 14, Elements of Criticism 12, Law-Tracts 5. Glosses 410. |
| 33 | 40 | Kames, *Historical Law-Tracts* (1792) | Edinburgh 1792 | Working edition 1.0, 2026-12-22 (`editions/kames-law-tracts-1792/`): Harris's text of the fourth edition (OLL XML, title 2793), checked against the 1792 film (OCR and page images), 1761 (OCR) and 1758 (ECCO-TCP); 126 slips of the XML corrected. 500 pages linked to the 1792 film. 486 units, 362 notes. Variants of 1758, 1761 and 1776 from Harris's notes (55). Reuse: Justinian 10 (Digest 7, Code 3), Tacitus 3, Caesar 1, Cicero 1. Glosses 212. |
| 34 | 21 | Millar, *Origin of the Distinction of Ranks* (1806) | Edinburgh 1806 | Working edition 1.0, 2026-12-22 (`editions/millar-ranks-1806/`): Garrett's text of the fourth edition, with Craig's Account of Millar (OLL XML), checked against two copies of 1806 and the 1779 film (OCR); the 1771 Preface in an appendix, checked against the London and Dublin films, its last paragraph transcribed. 33 slips of the XML corrected. Page breaks and note marks of 1806, page links. 581 units, 235 notes. Reuse: Millar's *Historical View* 19 rows. Glosses 64 (Latin, French, Greek). |
| 35 | 22 | Millar, *Historical View of the English Government* (1803) | London 1803 | Working edition 1.0, 2026-12-22 (`editions/millar-historical-view-1803/`): Phillips and Smith's text of the posthumous edition in four volumes (OLL XML). Base 1803, not 1787: 1787 holds Books I and II only. Checked against the OCR of two copies of 1803, and Books I and II against 1787 and 1790; 44 slips and changes of the XML corrected, 24 stray "=" dropped. Page breaks of 1803 from the XML, linked to the BSB scans. 1,764 units, 388 notes. Reuse: Millar's *Ranks* 17, Cicero 2. Glosses 110. |
| 36 | 26 | De Lolme, *The Constitution of England* (1784) | London 1784 | Working edition 1.0, 2026-12-22 (`editions/delolme-constitution-1784/`): Lieberman's text of the fourth edition, De Lolme's own English (OLL XML), checked against the OCR of three copies of 1784; 15 slips of the XML corrected. 1784 page breaks, each linked to the New York copy on archive.org. 761 units, 263 notes. Reuse: Cicero 10. Glosses 119. The French original (Amsterdam 1771) is not in the collection. |
| 37 | 13 | Kames, *Elements of Criticism* (1785) | Edinburgh 1785 | Working edition 1.0, 2026-12-23 (`editions/kames-criticism-1785/`): Jones's text of the sixth edition (OLL XML, titles 1430 and 1431), checked against two 1785 copies (OCR and page images) and 1762 (ECCO-TCP); 109 slips of the XML corrected. 1100 pages linked to the 1785 films. 1123 units, 351 notes. Reuse: Cicero 11. Glosses 325 (Latin 237, French 68, Italian 20). |
| 38 | 25 | Kames, *Sketches of the History of Man* (1788) | Edinburgh 1788 | Working edition 1.0, 2026-12-23 (`editions/kames-sketches-1788/`): Harris's text of the third edition (OLL XML, titles 2032 to 2034), checked against two 1788 copies (OCR and page images) and 1774 (ECCO-TCP, the Dublin reprint); 66 slips of the XML corrected. 1744 page breaks linked to the John Carter Brown copy. 1421 units, 735 notes. Variants of 1774 and 1778 from Harris's notes (289). Reuse: Cicero 6, Justinian 5 (Digest 3, Code 2), Tacitus 8, Caesar 3; Kames's Essays 29, Elements of Criticism 14, Law-Tracts 11. Incoming: the Principles of Equity 188 rows. Glosses 159 (Latin 138, French 20, Italian 1). |
| 39 | 19 | Mackintosh, *Vindiciae Gallicae* (1791) and other writings | London 1791, 1792, 1799; *Edinburgh Review* 1815 | Working editions 1.0, 2026-12-23: four editions of the writings Liberty Fund prints (Winch, 2006, OLL title 1665), the plan in `editions/mackintosh-vindiciae-1791/`. *Vindiciae Gallicae* (third edition, August 1791): Winch's text checked against two copies (OCR and page images); the print's page references to Burke restored (30), 14 slips of the XML corrected; 344 page breaks linked to the ECCO film; 218 units, 117 notes. *A Letter to William Pitt* (1792): checked against the one copy found (ECCO film), 8 slips corrected; 69 units, 5 notes. *A Discourse on the Study of the Law of Nature and Nations* (second edition, 1799, not Winch's text of 1846): the keyed reprint of 1828 corrected on two copies of 1799, with the extracts from the lectures from the *Memoirs* (1836); 114 corrections; 60 units, 33 notes; the additions of 1800 as a layer (15, from Winch's notes). *On the State of France in 1815* (*Edinburgh Review*, February 1815, pp. 518–537): Winch's text of the Works corrected to the Review at 174 places, the passage and four clauses the Works cut put back; 38 units, 2 notes. Reuse 59: Burke's *Reflections* 36, Locke's Second Treatise 5, Price 2, Cicero 9, the Digest 2, Montesquieu 3, the Vindiciae and the Letter 1 each. Glosses 85 (Latin 52, French 31, Greek 2). |
| 40 | 30 | Marcus Aurelius, Hutcheson and Moor's translation (1742) | Glasgow 1742 | Working edition 1.0, 2026-12-22 (`editions/aurelius-meditations-1742/`): Moore and Silverthorne's text of the first edition (OLL XML), checked against the films of 1742, 1749 and 1752 (OCR; 1742 page images); 32 corrections (12 slips of the XML, 20 spellings of 1742 restored). 1742 page breaks linked to the film. 552 units, 337 notes. Reuse: Cicero 1. Glosses 15. |
| 41 | 41 | Hutcheson, *Correspondence and Occasional Writings* | to debate | Nothing. |

The groups as first listed:
- Church and state: Pufendorf's *De habitu religionis* (no. 4) and *Jus feciale divinum* (no. 5); Thomasius's essays (no. 23); Bellarmine (no. 34); Grotius's *De veritate* (no. 33); Bayle (no. 15).
- Pufendorf's political and historical works: *De statu imperii Germanici* (no. 27), *Einleitung zu der Historie* (no. 35).
- The Scottish moral philosophers: Hutcheson (nos. 2, 9, 17, 41), Turnbull (nos. 7, 11, 36), Fordyce (no. 6), Kames's *Essays* (no. 12).
- History, law and criticism: Kames (nos. 13, 25, 37, 40), Millar (nos. 21, 22), De Lolme (no. 26), Mackintosh (no. 19).
- Marcus Aurelius in Hutcheson and Moor's translation (no. 30).

## Decisions (2026-12-02)

1. Base edition. Debated for each book at step 0. The most authoritative and complete text is preferred. The secondary literature and Liberty Fund's choice weigh in. Cases already known:
   - no. 39, Wolff: the collection has 1749; Liberty Fund translates 1764.
   - no. 14, Grotius: 1625, or 1646, the last edition Grotius revised. Liberty Fund prints the English of Barbeyrac's French of 1724, with the 1625 Prolegomena passages.
   - no. 31, Pufendorf's *Elementorum*: 1660, or 1672, which the Carnegie translation followed.
   - no. 18, *De jure praedae*: the manuscript, or Hamaker's edition of 1868.
2. The natural law books come first (group A).
3. Rights. The project stays within academic and fair use. Liberty Fund's English is stored as in the three editions. Liberty Fund's terms:
   - OLL's fair use statement: "this material may be used freely for educational and academic purposes. It may not be used in any way for profit."
   - Liberty Fund's reprint page: up to 150 words of copyrighted material without permission, with a citation; "many Liberty Fund editions do include new, copyrighted introductions and notes". The editors' introductions and notes stay out of the layers.
4. Work already done is not done again. Transcriptions, working French, reuse rows, skeleton maps and layers are used as they stand.
5. No new printings where it can be avoided. An edition uses the printings the collection holds. A second printing comes in only when a gap or the edition debate requires it.

6. The order of group A.

Open: scope of collections and selections (nos. 19, 23, 34, 36, 38, 41). Proposal: what Liberty Fund prints, no more.

## Costs (estimates of 2026-12-02)

Rates measured in this project's session log: the tokens each agent reported, by step.

| Step | Measured on | Rate |
|---|---|---|
| Transcription (Sonnet, about 24 pages an agent) | Défense, 652 pages: 4.0M; *Psychologia rationalis*, 193 pages: 1.4M | about 6,500 tokens a page |
| Second reading (Opus, worst and sample pages) | Défense 1.2M; *Psychologia rationalis* 0.8M | about 1M a book |
| Gold set of cited loci | Défense, 409 §§: 0.7M | about 1,700 a § |
| Reuse, candidates judged (Sonnet, then Opus check) | Défense, 409 §§ × 5 sources: 4.6M | about 2,300 a § and source |
| Reuse, full reading | Vattel, 1,100 §§ × 2 sources: 20M | about 9,000 a § and source |
| Divergences (screen and verify) | Défense, 409 §§: 1.5M | about 3,700 a § screened |
| Glosses | three editions, 1,500 units: 1.2M | about 800 a unit |
| Latin labels into French (skeleton) | *Jus gentium* 0.4M, *Institutiones* 0.5M | about 400 a § |
| Skeleton sample check | five pairs | about 0.1M a pair |

Not measured in this log: the working French of a Latin text and the translation flags. Estimates: about 3,000 tokens a page and 1,500 a §.

The main loop (the session that runs the agents, writes the scripts and builds) is counted apart. On the Défense's four days: 3.8M tokens written to the cache, 0.4M output, 238M read from the cache.

Page and § counts of books 2–15 are estimates, to be measured at step 0.

Measured on rank 3 (the Dissertation and the Dialogue, 53 pages, 49 units, 2026-12-02): 4.9M agent tokens in 21 agents, against an estimate of 2M. Transcription and second reading 0.9M; English flags 0.3M; glosses 0.1M; reuse reading by Claude Opus 1.5M; second reading of every new row 0.9M; divergence screen and verification 1.2M. The main loop: 0.8M written to the cache, 0.2M output, 110M read from the cache. The Essai's pipeline (Opus readers, a second reader for every row, a divergence screen) costs about 2.5 times the rates above per unit: estimates for books that use it should be raised by that much.

Measured on rank 1, phases 1–2 (Wolff, *Jus gentium*, 2026-12-02): the edition, its links and the English layer took no agents. The reuse pass took 5.7M agent tokens in 42 agents: a pilot of 48 §§ against Grotius and Pufendorf 0.5M; Claude Sonnet judges on 626 §§ against Grotius 3.5M (about 5,600 a §); Claude Opus second reading of 516 rows 1.5M (about 2,800 a row); the *Institutiones* reader and the re-placing of 6 rows 0.2M. The pilot showed Pufendorf rows weak, and the Pufendorf pass was not run. Phase 3 (2026-12-03): translation flags 1.8M (Claude Sonnet, about 1,700 a unit); divergence screen 2.0M (Claude Sonnet, about 5,700 a § screened) and verification 0.7M (Claude Opus, about 7,000 a pair); glosses in the main loop. Agents cut off by the usage limit are not counted. The book's total: 10.2M, within the estimate.

Measured on rank 2 (Burlamaqui, *Principes du droit politique*, 2026-12-03): 13.8M agent tokens in 79 agents, against an estimate of 13M. Transcription of 525 pages by Claude Sonnet 3.8M (about 7,200 a page); second reading of 157 pages by Claude Opus 0.9M; translation flags 1.1M (about 1,200 a §); reuse: Claude Sonnet judges on 267 §§ 2.0M (about 7,300 a §), Claude Opus second reading of 453 rows 1.5M (about 3,300 a row), re-placing of 46 rows 0.3M; divergence screen 3.2M (Claude Sonnet, 785 §§, about 4,100 a §) and verification 0.9M (Claude Opus, 99 pairs, about 9,600 a pair); glosses 0.1M. The rows from shared wording, the English layer and the build took no agents. Burlamaqui copies Barbeyrac's texts closely: shared wording found 1,330 rows before any reader. In API prices this was about $104: Opus second reading $20, Opus reuse check $27, Opus divergence verification $10.5, Sonnet transcription $16, divergence screen $17, judges $10, translation flags $4.

Pilot of 2026-12-07 (`tools/transcription/pilot_score.py`, inputs in `work/pilot`). PDP batches were run again in a lean format: one plain-text input file (`lean_render.py`), one Write, no scripts (`LEAN_*_PROMPT.md`). Each ran once with Sonnet and once with Haiku, scored against the Opus results.

| Step | Batches | Sonnet | Haiku | Cost a batch: original / Sonnet lean / Haiku lean |
|---|---|---|---|---|
| Divergence screen: Opus-kept pairs found | d009, d024, d037, d045 | 6 of 9 | 4 of 9 | $0.19 / $0.28–0.37 / $0.02–0.04 |
| Reuse judge: Opus-kept J rows found again | j010, j022 | 15 of 19 | 7 of 19 (21 new rows) | $0.33 / $0.36–0.41 / $0.03–0.04 |
| Reuse check: same verdict as Opus | k003 (25 rows) | 22 of 25 | 19 of 25 | $1.18 Opus / $0.34 / $0.03 |
| Divergence verify: same verdict as Opus | v009 (8 pairs) | 7 of 8 (relation 5 of 8) | 6 of 8 (severity 3 of 8) | $1.25 Opus / $0.34 / $0.03 |
| Transcription: word errors, 5 pages | PDP51T1 292, T2 96, 100, 147, 205 | 7 (first pass) | 12 | $0.025 / — / $0.005 a page |

- Every agent paid a fixed prompt of 69,000 tokens (system prompt and tool definitions) as a cache write. It is 60–80% of a lean Sonnet batch. The 17 pilot agents started together and none read it from the cache. In earlier waves 244 agents started after another of the same model and read about 53,000 tokens of it from the cache.
- `.claude/agents/lean-reader.md` defines an agent with Read and Write only. It loads at session start. Measured 2026-12-08: its fixed prompt is 3,853 tokens; the Haiku screen of d037 cost $0.016 with it and $0.028 without.
- Two Sonnet screens of the same batch agree on 6 of 9 kept divergences. The new flags of the pilot (2 Sonnet, 7 Haiku) were not verified.
- Haiku's transcription errors are mostly the space before a comma (the print has both). Without those: 12 word errors against Sonnet's 7 in 972 words.
- The main loop reads its whole context at every agent notification. Foreground agents sent in one message notify once.

| Rank | Book | Size (est.) | Agent tokens (est.) |
|---|---|---|---|
| — | Before the first book: builder, OLL tool, language pairs | — | main loop only |
| 1 | Wolff, *Jus gentium* | 849 pages, 1,068 §§ (measured) | done 2026-12-03: 10.2M |
| 2 | Burlamaqui, *Droit politique* | 525 pages, 935 §§ (measured) | done 2026-12-03: 13.8M |
| 3 | Vattel, early pieces | 53 pages, 49 units (measured) | done 2026-12-02: 4.9M |
| 4 | Pufendorf, *De officio* | 270 pages, 440 §§ in 35 chapters (measured) | ~10M; handoff: `docs/HANDOFF_RANK4.md`; measured 27.8M agent tokens with cache reads, $34.92 (transcription 5.5M, second reading 2.4M, reuse 15.4M, divergences 3.5M, flags 1.1M) |
| 5 | Grotius, *De jure belli ac pacis* | 673 pages, 1,058 units (measured) | ~20M; measured 88.3M agent tokens with cache reads, $215.92 (transcription 35.1M, second reading 44.3M, units 0.4M, reuse check 0.5M, flags 4.9M, glosses 3.2M) |
| 6 | Heineccius, *Elementa* | 610 pages, 650 units (measured) | ~13M; measured 40.3M agent tokens with cache reads, $86.09 (transcription 13.5M, second reading 23.7M, reuse check 0.5M, divergences 1.1M, flags 1.1M, glosses 0.4M) |
| 7 | Cumberland, *De legibus naturae* | 485 Latin and 381 English pages, 229 units (measured) | ~9M; measured 33.8M agent tokens with cache reads, $59.19 (transcription 18.3M, second reading 10.7M, reuse check 0.1M, divergences 1.4M, flags 3.2M, glosses 0.1M) |
| 8 | Carmichael | 572 pages, 603 units (measured) | ~11M; measured 37.0M agent tokens with cache reads, $64.60 (transcription 13.2M, second reading 15.5M, supply pass 6.2M, reuse check 0.5M, divergences 1.6M, glosses 0.04M); English layer flags (1.3) 0.3M, $0.53 |
| 9 | Hutcheson, *Institutio* (Latin from OLL) | 160 Latin and 174 English PDF pages, 216 units (measured) | ~6M; measured 3.3M agent tokens with cache reads, $8.09 (no transcription; Greek check 0.5M, reuse check 0.3M, divergences 1.1M, flags 1.3M, glosses 0.05M) |
| 10 | Pufendorf, *Elementorum* | ~400 pages, ~300 units | ~8M |
| 11 | Thomasius, *Institutiones* | 977 pages, 2,917 §§ (measured) | ~20M; measured 113.4M agent tokens with cache reads, $160.35 (transcription 18.6M, second reading 89.4M, reuse check 1.2M, divergences 1.7M, flags 2.6M, glosses 0.05M) |
| 12 | Hutcheson, *System* (English from the Liberty Fund PDF) | 613 PDF pages, 384 units (measured) | ~10M; measured 9.8M agent tokens with cache reads, $24.51 (no transcription; reuse check 0.2M, Institutio parallels 7.3M, divergences 2.2M, glosses 0.06M) |
| 13 | Grotius, *De jure praedae* with *Mare liberum* | 359 + 80 pages, 322 + 115 units (measured) | ~7M; measured 27.8M agent tokens with cache reads, $51.82 (transcription 9.8M, second reading 10.1M, reuse check 2.4M, divergences 2.8M, flags 2.4M, glosses 0.3M) |
| 14 | Suárez, selections | 385 folio pages, 812 + 70 + 166 units (measured) | ~11M; measured 81.9M agent tokens with cache reads, $100.34 (transcription 65.7M, second reading 13.2M, reuse check 0.75M, divergences 2.2M); English layer 1.2/1.3: $31.56, 34 agents (builder agent $23.31 Opus, translation flags $8.26 Sonnet, 33 agents) |
| 15 | Culverwell (English from OLL) | ~220 pages, ~300 units | ~5M; measured 17.0M agent tokens with cache reads, $28.12 (gaps 5.4M, second reading 8.1M, errata 0.8M, glosses 1.0M, parallels 1.3M, checks and divergences 0.4M) |
| | Group A | | ~160M |
| 17 | Pufendorf, *Jus feciale divinum* | 388 pages, 121 units (measured) | measured $74.29, 60 agents (transcription $11.43, second reading $38.63, divergences $0.78, glosses $0.10; English layer 1.1: builder agent $20.22 Opus, translation flags $3.13 Sonnet, 15 agents) |
| 18 | Hutcheson, *Inquiry* (English from the OLL XML) | 183 units (measured) | measured $2.96, 5 agents (no transcription; divergences $2.90, glosses $0.06) |
| 19 | Hutcheson, *Essay on the Passions* (English from the OLL XML) | 212 units (measured) | measured $2.10, 6 agents (no transcription; divergences $2.02, glosses $0.08) |
| 20 | Hutcheson, *Logic*, *Metaphysics*, oration (Latin from ECCO films) | 282 pages, 286 units (measured) | measured $27.55, 34 agents (transcription $7.96, second reading $18.71, divergences $0.82, glosses $0.06) |
| 21 | Thomasius, six essays (Latin and German first prints) | 342 pages, 273 units (measured) | measured $55.11, 56 agents (transcription $11.56, second reading $41.34, divergences $2.14, glosses $0.07) |
| 22 | Grotius, *De veritate* (Le Clerc 1724) | 398 pages, 145 units (measured) | measured $96.61, 93 agents (transcription $22.72, second reading $70.96, reuse check $0.46, divergences $0.71, glosses $1.76) |
| 23 | Bellarmine, *De laicis* (1620), *Tractatus* (1610) | 308 pages, 725 units (measured) | measured $75.34, 69 agents (transcription $17.34, second reading $55.33, reuse check $0.94, divergences $1.73; glosses by the main session) |
| 24 | Bayle, *Commentaire philosophique* (1686–88) | 1,418 pages, 1,059 units (measured) | measured $85.18, 140 agents (transcription $28.17, second reading $57.01; reuse read by the main session) |
| 25 | Turnbull, *Principles* (English from the OLL XML) | 1,045 units (measured) | measured $1.26, 5 agents (no transcription; glosses $1.26; QC and reuse read by the main session) |
| 26 | Fordyce, *Elements* (English from the OLL XML) | 296 units (measured) | measured $0.08, 1 agent (no transcription; glosses $0.08; QC, epigraph and reuse read by the main session) |
| 27 | Kames, *Essays* (English from the OLL XML) | 394 units (measured) | measured $19.10, 25 agents (no transcription; slips 1st reading $1.78 Sonnet, 2nd reading $17.27 Opus; glosses $0.06; QC and reuse read by the main session) |
| 40 | Marcus Aurelius, *Meditations* (English from the OLL XML) | 552 units (measured) | measured $28.02, 20 agents (no transcription; builder agent $24.01 Opus; slips 1st reading $0.70 Sonnet, 2nd reading $3.27 Opus; glosses $0.04) |
| 36 | De Lolme, *The Constitution of England* (English from the OLL XML) | 761 units (measured) | measured $30.29, 39 agents (no transcription; builder agent $24.36 Opus; slips 1st reading $1.20 Sonnet, 2nd reading $4.54 Opus; glosses $0.19) |
| 31 | Pufendorf, *Einleitung* (DTA text checked against the images; English from the OLL XML) | 932 pages, 253 units (measured) | measured $87.13, 136 agents (no transcription; builder agent $25.08 Opus; pilot $1.35; check $26.88 Sonnet, 45 agents; verify $33.64 Opus, 86 agents, those cut off by a usage limit run again; glosses $0.19) |
| 34 | Millar, *Origin of the Distinction of Ranks* (English from the OLL XML) | 581 units (measured) | measured $36.52, 32 agents (no transcription; builder agent $31.16 Opus; slips 1st reading $1.02 Sonnet, 2nd reading $4.17 Opus; glosses $0.17) |
| 35 | Millar, *Historical View* (English from the OLL XML) | 1,764 units (measured) | measured $37.80, 101 agents (no transcription; builder agent $24.53 Opus; slips 1st reading $3.07 Sonnet, 2nd reading $9.99 Opus, 49 batches each; glosses $0.21) |
| 29 | Turnbull, *Education for Life*, eight editions (English from the OLL XML) | 516 units (measured) | measured $37.66, 42 agents (no transcription; builder agent $31.65 Opus; slips 1st reading $1.25 Sonnet, 2nd reading $4.44 Opus; glosses $0.31) |
| 28 | Turnbull, *Observations upon Liberal Education* (English from the OLL XML) | 402 units (measured) | measured $49.22, 54 agents (no transcription; builder agent $39.11 Opus; slips 1st reading $1.66 Sonnet, 2nd reading $8.29 Opus; glosses $0.16) |
| 30 | Pufendorf, *De statu imperii Germanici* (transcription; English from the OLL XML) | 258 pages, 109 units (measured) | measured $60.10, 35 agents (builder agent $34.61 Opus; transcription $5.04 Sonnet, 14 agents; second reading $17.65 Opus, 13 agents; translation flags $2.80 Sonnet, 7 agents) |
| 33 | Kames, *Historical Law-Tracts* (English from the OLL XML) | 486 units (measured) | measured $47.52, 40 agents (no transcription; builder agent $39.43 Opus; slips 1st reading $1.21 Sonnet, 2nd reading $6.44 Opus; glosses $0.43) |
| 37 | Kames, *Elements of Criticism* (English from the OLL XML) | 1,123 units (measured) | measured $55.22, 100 agents (no transcription; builder agent $36.32 Opus; slips 1st reading $2.71 Sonnet, 37 agents; 2nd reading $15.35 Opus, 57 agents, 20 of them reruns after a usage limit; glosses $0.85 Sonnet, 5 agents) |
| 38 | Kames, *Sketches of the History of Man* (English from the OLL XML) | 1,421 units (measured) | measured $57.29, 114 agents (no transcription; builder agent $38.24 Opus; slips 1st reading $3.64 Sonnet, 55 agents; 2nd reading $15.02 Opus, 55 agents; glosses $0.40 Sonnet, 3 agents) |
| 32 | Kames, *Principles of Equity* (English from the OLL XML) | 751 units (measured) | measured $55.50, 58 agents (no transcription; builder agent $44.08 Opus; slips 1st reading $1.72 Sonnet, 26 agents; 2nd reading $9.10 Opus, 26 agents; glosses $0.59 Sonnet, 5 agents) |
| 39 | Mackintosh, *Vindiciae Gallicae* and three other writings (four editions; English from the OLL XML and the 1828 reprint) | 385 units (measured) | measured $66.09, 38 agents (no transcription; builder agent $59.93 Opus; slips 1st reading $1.12 Sonnet, 17 agents; 2nd reading $4.81 Opus, 17 agents; glosses $0.23 Sonnet, 3 agents) |

## Per book

Copy into `editions/<id>/provenance/PLAN.md` at step 0 and tick as it goes:

- [ ] 0. Witness: base print, scans, second copy, page count, Liberty Fund's copy text.
- [ ] 1. Transcription and second reader; QC report.
- [ ] 2. Units, ids, title pages; gold set of cited loci.
- [ ] 3. Sources: list from the author's citations and the Liberty Fund notes; what the collection has; what to transcribe.
- [ ] 4. Reuse passes per source; attributions; audit sample.
- [ ] 5. Divergences from the main sources.
- [ ] 6. Incoming links from other editions.
- [ ] 7. Build; English layer; variants; glosses; skeleton maps; catalogue; checks; changelog.
- [ ] Cost: agent calls and tokens per step.
