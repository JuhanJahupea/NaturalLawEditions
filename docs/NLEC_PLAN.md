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

0. Witness. The base print, its scans, a second copy where pages are bad.
1. Transcription. Vision transcription per scan (`nle-transcription/1`), a second reader, the QC scripts.
2. Units and gold set. Units by printed §, fixed ids, title pages; the loci the author cites as a gold set.
3. Source texts. The works the author cites and the editor's notes name. Transcribe what the collection lacks.
4. Reuse passes. Candidates (cited loci, rare shared word runs, TF-IDF), a Sonnet judge, an Opus check, the merge, attributions.
5. Divergences from the main sources: screen and verify.
6. Links to later works: rows of other editions that reach this one.
7. Build. `edition.json`, `text.json`, layers, catalogue, checks.

Layers where they apply:
- English: the Liberty Fund text from OLL, aligned by sentence, with translation flags.
- Variants between the base and a second edition.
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
   - Pufendorf, *De jure naturae et gentium*, Latin (1672 or 1688). Every Latin title of the natural law group draws on it. The collection holds Barbeyrac's French only.
   - Grotius, *De jure belli ac pacis*, Latin. It is also an edition (no. 14).
   - Hobbes, *De cive*; Locke, *Two Treatises* and the *Essay* in English; Shaftesbury, *Characteristicks*; Hume, *Treatise* and *Enquiries*.
6. Cost. Count the agent calls and tokens of each step on the first two books, then put figures in this plan.

## Order

Criteria:
- links into the editions the collection has;
- how many other titles of the series draw on the book;
- work already done;
- size, in Liberty Fund volumes.

No. is the number in `docs/nlec-titles.json`.

### A. The natural law treatises around Vattel and Burlamaqui

| Rank | No. | Book | Base | Done in the collection |
|---|---|---|---|---|
| 1 | 39 | Wolff, *Jus gentium* (1749) | Halle 1749 | Transcribed (849 pages); skeleton; 3,153 Vattel rows give its "reused in" lists. Liberty Fund translates the 1764 edition. |
| 2 | 20 | Burlamaqui, *Principes du droit politique* (1751) | Geneva 1751 | MDZ OCR only; 382 Vattel rows and 84 Burlamaqui 1747 rows point to it. Completes Liberty Fund's volume, whose other half is Burlamaqui 1747. |
| 3 | 28 | Vattel, the early pieces Liberty Fund prints with *The Law of Nations* | the first prints | The *Essai* is an edition. The other pieces are not transcribed. |
| 4 | 8 | Pufendorf, *De officio hominis et civis* (1673) | Lund 1673 | Barbeyrac's French transcribed (958 scans). Carmichael, Hutcheson, Burlamaqui and Vattel's *Essai* draw on it. |
| 5 | 14 | Grotius, *De jure belli ac pacis* (1625) | to decide | Barbeyrac's French transcribed (1,099 scans). The largest Latin title: three Liberty Fund volumes. |
| 6 | 29 | Heineccius, *Elementa juris naturae et gentium* (1738) | Halle 1738 | Nothing. Liberty Fund prints Turnbull's English of 1741. |
| 7 | 16 | Cumberland, *De legibus naturae* (1672) | London 1672 | Barbeyrac's French of 1744 as archive.org text. |
| 8 | 3 | Carmichael, *Supplementa et observationes* on Pufendorf (1724) | Edinburgh 1724 | Nothing. After no. 8. |
| 9 | 31 | Pufendorf, *Elementorum jurisprudentiae universalis libri duo* (1660) | to decide (1660 or 1672) | Nothing. |
| 10 | 32 | Thomasius, *Institutiones jurisprudentiae divinae* (1688) | Leipzig 1688 | Nothing. |

### B. Hutcheson and the Scottish moral philosophers

| Rank | No. | Book | Base | Done in the collection |
|---|---|---|---|---|
| 11 | 24 | Hutcheson, *Philosophiae moralis institutio compendiaria* (1742) | Glasgow 1745 (Liberty Fund's Latin) | Nothing. The Latin is on OLL. |
| 12 | 42 | Hutcheson, *A System of Moral Philosophy* (1755) | Glasgow 1755 | Nothing. |
| 13 | 9 | Hutcheson, *Inquiry* (1725) | 1726 (Liberty Fund's copy text) | archive.org OCR of 1726, a Burlamaqui source. |
| 14 | 2 | Hutcheson, *Essay on the Passions* (1728) | 1728 | archive.org OCR of 1730, a Burlamaqui source. |
| 15 | 17 | Hutcheson, *Logic, Metaphysics, Natural Sociability* | the Latin prints Liberty Fund names | Nothing. |
| 16 | 11 | Turnbull, *Principles of Moral and Christian Philosophy* (1740) | 1740 | Nothing. |
| 17 | 6 | Fordyce, *Elements of Moral Philosophy* (1754) | London 1754 | Nothing. |
| 18 | 12 | Kames, *Essays on the Principles of Morality and Natural Religion* (1751) | to decide (1751 or 1779) | Nothing. |

### C. Grotius and Pufendorf's other works; early modern jurisprudence

Ranks 19–30, in this order:
- no. 10, Grotius, *Mare liberum* (1609);
- no. 18, Grotius, *De jure praedae* (manuscript; first printed 1868);
- no. 27, Pufendorf, *De statu imperii Germanici* (1667);
- no. 5, Pufendorf, *Jus feciale divinum* (1695);
- no. 4, Pufendorf, *De habitu religionis christianae ad vitam civilem* (1687);
- no. 35, Pufendorf, *Einleitung zu der Historie* (1682);
- no. 33, Grotius, *De veritate religionis Christianae* (1627);
- no. 23, Thomasius, essays and disputations;
- no. 38, Suárez, selections from *De legibus* and two other works;
- no. 34, Bellarmine, *De laicis* and the treatise against Barclay;
- no. 1, Culverwell, *Discourse of the Light of Nature* (1652);
- no. 15, Bayle, *Commentaire philosophique* (1686).

### D. History, law and criticism of the later Scottish Enlightenment and the 1790s

Ranks 31–42, in this order:
- no. 37, Kames, *Principles of Equity* (1760);
- no. 40, Kames, *Historical Law-Tracts* (1758);
- no. 21, Millar, *Distinction of Ranks* (1771);
- no. 22, Millar, *Historical View of the English Government* (1787);
- no. 25, Kames, *Sketches of the History of Man* (1774);
- no. 13, Kames, *Elements of Criticism* (1762);
- no. 26, De Lolme, *Constitution de l'Angleterre* (1771);
- no. 19, Mackintosh, *Vindiciae Gallicae* (1791);
- no. 7, Turnbull, *Observations upon Liberal Education* (1742);
- no. 36, Turnbull, *Education for Life*;
- no. 41, Hutcheson, *Correspondence and Occasional Writings*;
- no. 30, Marcus Aurelius in Hutcheson and Moor's translation (1742).

Pufendorf's *De jure naturae et gentium* comes in as a shared source before rank 4. It becomes an edition when Liberty Fund's volume appears, or earlier if the network needs it.

## Decisions for the editor

1. Base edition. Proposal: the original-language print Liberty Fund's English was made from, when a period print exists; else the first edition. The other main edition goes into a variants layer. Cases that need a call:
   - no. 39, Wolff: the collection has 1749; Liberty Fund translates 1764.
   - no. 14, Grotius: 1625, or 1646, the last edition Grotius revised. Liberty Fund prints the English of Barbeyrac's French of 1724, with the 1625 Prolegomena passages.
   - no. 31, Pufendorf's *Elementorum*: 1660, or 1672, which the Carnegie translation followed.
   - English originals where Liberty Fund follows a late edition: Kames's *Essays* (1779 against 1751), *Elements of Criticism* (1785 against 1762), Millar's *Ranks* (1806 against 1771).
   - no. 30, Marcus Aurelius: the base would be the 1742 English, with the Greek as glosses.
   - no. 18, *De jure praedae*: the manuscript, or Hamaker's edition of 1868.
2. Scope of collections and selections: nos. 19, 23, 34, 36, 38, 41. Proposal: what Liberty Fund prints, no more.
3. Rights. The three editions already store Liberty Fund's English sentences. OLL texts are free for educational, non-profit use. Five titles are Liberty Fund translations, and four reprint or revise Carnegie translations of 1931–1950. Storing those texts in a public repository at this scale needs a decision. A layer could keep only the alignment and page numbers and fetch the text from OLL at reading time.
4. The order above.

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
