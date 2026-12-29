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
