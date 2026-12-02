# Skeletons and skeleton maps

A skeleton is the ordered list of what a text treats, one node per section, with its chapters. A skeleton map aligns the skeletons of a later and an earlier text. It shows borrowed structure, the order of topics, whether or not the two texts share wording. It is built without the reuse tables; the reports then join the two.

## Method

1. Labels (`tools/skeleton/skeleton.py`):
   - the summary printed beside each section, cleaned of long s, line-end hyphens and line breaks;
   - where the print has none, the section's first sentence (`labelSource` `lead`);
   - every section also keeps its first sentence.

   Wolff's Latin labels and first sentences were rendered into French by Claude Sonnet in one pass (`SKELETON_FR_PROMPT.md`). Vattel's summaries often translate Wolff's, so the comparison runs in French.
2. Similarity (`tools/skeleton/align.py`, standard library only):
   - TF-IDF cosine over folded words, cut to seven letters, and over word pairs, on label plus first sentence;
   - each section of the later text keeps its ten nearest sections of the earlier text as anchors.
3. Alignment:
   - local, order-preserving chains of anchors, with gap costs (Smith–Waterman on the sparse anchor set);
   - a chain is cut into blocks wherever it jumps more than ten sections;
   - after each chain, its sections are removed and the search repeats.
4. Significance: the earlier text's order is shuffled 1,000 times. A chain is kept when it beats the best chain of 99% of the shuffles.
5. Reports (`tools/reports/skeleton_report.py`):
   - the blocks;
   - a table that joins the map with the reuse table of the pair;
   - a dot plot;
   - for Vattel × *Jus gentium*, two further checks: against the reuse rows (calibration), and against a hand-made paragraph table of the Préliminaires.

The parameters were set on Vattel × *Jus gentium*. Four settings were tried, each checked against the null pair Burlamaqui × *Jus gentium*, which gives no chain above the minimum score under any of them. The calibration figures come from the rows that guided that choice, so they are somewhat optimistic.

## Maps

| Pair | Blocks | Later text's sections in blocks | Sections with a reuse row aligned within 10 sections of it |
|---|---|---|---|
| Vattel 1773 × Wolff, *Jus gentium* | 30 | 600 of 1,124 | 374 of 751 (50%) |
| Vattel 1773 × Wolff, *Institutiones* | 17 | 340 of 1,124 | 45 of 170 (26%) |
| Vattel 1773 × Grotius, *DGP* (Barbeyrac) | 1 | 44 of 1,124 | 28 of 338 (8%) |
| Burlamaqui 1747 × Pufendorf, *Devoirs* | 2 | 66 of 304 | 24 of 99 (24%) |
| Burlamaqui 1747 × Pufendorf, *DNG* (Barbeyrac) | 2 | 26 of 304 | 23 of 157 (15%) |
| Burlamaqui 1747 × Wolff, *Jus gentium* (null pair) | 0 | 0 of 304 | none |
| Wolff, *Jus gentium* × Grotius, *DGP* (Barbeyrac) | 6 | 62 of 1,067 | 28 of 267 (10%) |
| Wolff, *Jus gentium* × Pufendorf, *DNG* (Barbeyrac) | 0 | 0 of 1,067 | no table |

- Vattel follows the *Jus gentium* chapter by chapter. In 47 of 48 of his chapters, the main Wolff chapter by the map is the main chapter by the reuse rows.
- Against the *Institutiones*, all the blocks fall in Pars IV, the law of nations (§§ 1097–1245). It condenses the *Jus gentium*.
- Against Grotius, Vattel follows order in one place: his chapters on truces and safe-conducts (III.239–282) and Grotius's Liv. III ch. XXI.
- Burlamaqui follows the *Devoirs* (Liv. I ch. II–IV) and the *DNG* (Liv. I ch. VI–VIII) over short runs only.
- Wolff's *Jus gentium* follows Grotius's order in one place: his chapter VII (§§ 777–956) against Grotius III.ix–xxi. Against Pufendorf it gives no block.

## Accuracy

Claude Opus read the aligned pairs of the blocks: a random sample of 100 where there were more, all of them otherwise.

| Pair | Same topic | A part of it | Neighbouring | Different |
|---|---|---|---|---|
| Vattel × *Jus gentium* (100) | 41 | 20 | 34 | 5 |
| Vattel × *Institutiones* (100) | 15 | 49 | 31 | 5 |
| Vattel × Grotius (22) | 9 | 3 | 10 | 0 |
| Burlamaqui × *Devoirs* (24) | 7 | 6 | 10 | 1 |
| Burlamaqui × *DNG* (13) | 8 | 2 | 3 | 0 |

- Against the *Institutiones*, most pairs set several sections of Vattel against one broad § of Wolff (narrower).
- The French renderings of Wolff's labels misrendered the Latin in none of the 200 pairs read.
- The verdicts are in `audit/skeleton-*-2026-11-29.json`.

## In the viewer

`tools/skeleton/view_extract.py` writes `<a>__<b>.view.json` beside each map. The viewer of the later text reads it.
- The contents rail shows a stripe per source beside each chapter. Its length is the share of the chapter's sections in a block. The dark part has a reuse row of that source within 3 sections of the aligned place; the light part has none.
- Under a section in a block with no such row, a note: "in order with …". These are the places where the map adds to the reuse tables.
- A click on a stripe opens a dot plot of the chapter against that source. Grey: the nearest section by label, outside any block. Blue: aligned, no reuse row. Green: aligned and confirmed by a reuse row. Orange: a reuse row away from the aligned place. A click on a dot opens the section.

## Limits

- The matching is lexical, on short strings. Two labels of one topic in other words can be missed. Generic labels can match by chance; the shuffle test controls for that only at the level of whole chains.
- Within a block, sections between anchors are placed by interpolation. The map does not see a reordering inside a block: the Préliminaires' changed paragraphs (§§ 13, 15–16, 21–22) are such cases.
- Grotius prints no summaries in Barbeyrac's translation. Its labels are first sentences, which carry more of the argument's wording and less of its topic. The *DNG* and the *Devoirs* print summaries beside about two thirds of their §§.
