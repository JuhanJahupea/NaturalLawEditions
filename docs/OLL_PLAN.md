# Editions from the Online Library of Liberty

The user widened the scope on 2026-12-29: "The OLL collection!" New editions may now come from any title in the Online Library of Liberty (OLL). Before this, the limit was the Natural Law and Enlightenment Classics series.

## Where the texts come from

- The OLL S3 bucket (`oll-resources.s3.us-east-2.amazonaws.com`) is public and can be listed. It holds 2,634 XML files under `titles/` and `oll3/store/titles/`, in `lfpub-xml.dtd`. The OLL website stays off limits.
- `work/oll_probe/oll_heads.json` (git-ignored) holds the head of each file: title, contributors and front-matter lines. `$S/oll/oll_list.py` made it.
- An OLL XML is a finished transcription, so an edition from one needs no transcription pass. Step 1 checks the XML against a scan of the base where archive.org has one, as the Hutcheson *System* did.
- Editors' introductions and notes in Liberty Fund volumes stay out of layers, as before.

## Choosing texts

- The text is an early modern work on natural law, government, morals or religion, and it is in conversation with editions already in the collection.
- The OLL text is a historical edition, or a modern edition of one. Each title's PLAN.md names the edition it reprints.
- Pairs with dense reuse come first: works that quote each other, or answer each other line by line.

## Waves

On 2026-12-29 the user held the plan at wave 1: "don't go for all OLL books yet". Wave 1 runs to the end. Waves 2–4 wait for the user.

Numbers are OLL title ids. Sizes are of the XML file.

### Wave 1: patriarchalism and its critics, and Hobbes

Locke, Sidney and Tyrrell quote Filmer at length and answer him passage by passage. Cumberland and Pufendorf answer Hobbes, and both are already editions.

| OLL | Work | Base the OLL text reprints | Size |
|---|---|---|---|
| 221 | Filmer, *Patriarcha* | 1680 | 197 KB |
| 222 | Locke, *Two Treatises of Government* | 1764 (Hollis), from Locke's corrected text | 738 KB |
| 223 | Sidney, *Discourses Concerning Government* | 1698 (Liberty Fund edition) | 2.2 MB |
| 2168 | Tyrrell, *Patriarcha non monarcha* | 1681 | 564 KB |
| 869 | Hobbes, *Leviathan* | 1651 | 1.5 MB |

#### Wave 1 editions

| Edition | Status |
|---|---|
| `filmer-patriarcha-1680` | Working edition 1.0, 2026-12-30, of the first edition. Text: the EEBO-TCP keyed text A41308 (Davis); 70 keying slips corrected on the page images; the Greek read (7 places); the erratum applied. 53 units. Layer "1685 edition": Bohun's edition against this text, 204 items (read by Claude Sonnet, checked by Claude Opus). Reuse: Filmer's other tracts (`filmer-tracts-1679`, 43 rows, derivative), Bellarmine *De laicis* (14), Suárez *De legibus* (13), each with how Filmer's English renders the Latin (2 rows alter it). 12 divergences. Glosses: 30. |
| `locke-two-treatises-1764` | Working edition 1.0, 2026-12-30. The OLL text (London 1764, Hollis) checked against three copies of 1764 (OCR and page images): 24 slips of the XML corrected; the Greek and Hebrew set as printed; 420 units, 11 notes, 385 page breaks. Changes layer: the keyed text of 1690 (EEBO-TCP A48901, 5 keying slips corrected on the film) against 1764, dated by the OCR of 1694, 1698 and 1713; 818 items. Reuse 155: Filmer's *Patriarcha* 78, his other tracts 59, Hooker's *Laws* 16 (new source text `hooker-laws-1888`), Grotius 2. Divergences 59 (34 *Patriarcha*, 25 other tracts). Glosses 31 (Latin 19, French 1, Greek 3, Hebrew 8). Mackintosh's *Letter to Pitt* points its 5 Locke rows here. |
| `sidney-discourses-1698` | Working edition 1.0, 2026-12-30, of the first edition. Text: the EEBO-TCP keyed text (A60214, CC0), not West's modernized text (OLL title 223). It was checked word by word against West's text and the OCR of the 1698 film; the 438 places where the keyed text disagrees with both were read on the page images by Claude Sonnet and Claude Opus. 235 keying slips corrected, the 20 illegible stretches read or supplied, the 10 errata applied (corrections layer 263); 59 doubtful places kept as keyed and listed. Toland's preface kept; West's trial passage left out. 759 units, 358 notes. No changes layer: 1704 and 1763 are not Sidney's revisions. Reuse 141: Filmer's *Patriarcha* 122, Filmer's other tracts 1, Hooker 6, Grotius 8, Seneca 3, Cicero 1. 75 divergences (*Patriarcha* 59, Filmer's tracts 9, Grotius 3, Bellarmine 3, Suárez 1). Glosses 304 (Latin 293, French 8, Spanish 2, Italian 1). |
| `tyrrell-patriarcha-1681` | Working edition 1.0, 2026-12-30. Base: the only edition (Wing T3591) in the EEBO-TCP keyed text A64092; the OLL text and the archive.org film are check witnesses. 218 units, 103 side-notes, 253 page breaks. Corrections 405 (189 gaps from the OLL text, 97 read on the page images by Claude Sonnet and Claude Opus, 24 Greek, 59 keying slips, 17 misprints restored, 19 left as the film shows them). Errata layer 184 (180 errata, 4 addenda; 6 not placed). Glosses 95 (Latin 66, French 5, Greek 24). Reuse 265: Filmer's *Patriarcha* 82, his tracts of 1679 166, Grotius 11, Pufendorf 6 (four unacknowledged translations of *De iure naturae et gentium* VII.4.11 and VII.4.14, from the Lund 1672 text). Divergences against Filmer 114. No changes layer: one edition. |
| `hobbes-leviathan-1651` | Working edition 1.0, 2026-12-30, of the first edition, the Head issue, which the OLL text (Oxford 1909) reprints. Text: the EEBO-TCP keyed text (A43998, CC0), not the 1909 text, which modernizes. It was checked word by word against the 1909 text and the OCR of two copies; gaps, stops and hyphens from the 1909 text where it fits the letters keyed (421), æ and œ (168); the 199 places neither settles read on the page images by Claude Sonnet and Claude Opus (126 corrected); the Greek read (59); the folded table, the contents and the engraved title read whole (34); the 35 errata applied (corrections layer 845). 7 press variants between the two copies listed; the keyed copy stands. 1289 units, 734 with margin notes. No changes layer: the Bear and Ornaments issues are later reprints, the Latin of 1668 another text. Reuse 164: Humane Nature (the Elements of Law, part 1) 157 parallels in chapters 1-12, read by Claude Sonnet, each saying where Leviathan changes the point; Cicero 6 and the Institutes 1, where Hobbes names them. No divergences: Leviathan answers no collection text passage by passage. Glosses 126 (Latin 67, Greek 59). Incoming: 30 editions name Hobbes, Cumberland (359) and Pufendorf's De iure naturae (223) most. |

### Wave 2: the Revolution controversy, 1789–1791

Each work answers Burke's *Reflections*, which is a source text already (`burke-reflections-1790`). Mackintosh's *Vindiciae* is an edition.

| OLL | Work | Base | Size |
|---|---|---|---|
| 368 | Price, *Discourse on the Love of Our Country* | 1789 | 133 KB |
| 991 | Wollstonecraft, *Vindication of the Rights of Men* | 1790, 2nd ed. | 167 KB |
| 798 | Paine, *Rights of Man*, Part 1 | 1791 | 279 KB |
| 1790 | Priestley, *Letters to Burke* | 1791 | 249 KB |

### Wave 3: Shaftesbury, Mandeville and their readers

Hutcheson, Turnbull, Fordyce and Kames answer these works.

| OLL | Work | Base | Size |
|---|---|---|---|
| 811–813 | Shaftesbury, *Characteristicks* | 1732/1737 | 3.0 MB |
| 846 | Mandeville, *Fable of the Bees* | 1732 (Kaye) | 1.4 MB |
| 342, 341 | Hume, *Treatise*; *Enquiries* | 1739–40; 1777 | 2.8 MB |
| 2620 | Smith, *Theory of Moral Sentiments* | 1790 text (1853 reprint) | 1.2 MB |
| 1428 | Ferguson, *Essay on the History of Civil Society* | 1782, 5th ed. | 707 KB |

### Wave 4: commonwealthmen

| OLL | Work | Base | Size |
|---|---|---|---|
| 916 | Harrington, *Oceana* and other works | 1771 (Toland) | 3.0 MB |
| 271 | Milton, *Tenure of Kings and Magistrates* | 1649 (1911 edition) | 670 KB |
| 2422 | Molesworth, *Account of Denmark* | 1694 (Liberty Fund edition) | 1.2 MB |
| 1237–1240 | Trenchard and Gordon, *Cato's Letters* | 1755 (Liberty Fund edition) | 2.2 MB |

## Collections

New editions join `collections.json`. The tradition "Seventeenth-century England" becomes "England and Ireland", for English and Irish works of the seventeenth and eighteenth centuries. New themes: "Patriarchalism and its critics" (wave 1), "The Revolution controversy" (wave 2, with Mackintosh). Wave 3 joins "Moral sense, passions and taste". Wave 4 joins "Constitutions and revolution".
