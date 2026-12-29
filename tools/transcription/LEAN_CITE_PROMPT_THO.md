# Citations of Pufendorf's *De jure naturae et gentium* in Thomasius's *Institutiones jurisprudentiae divinae* (1688), read against the cited place

Thomasius names a place in Pufendorf's *De jure naturae et gentium* (the Amsterdam print of 1688) by book and chapter. No shared wording was found by machine for these places. Where the citation names the §§ of the *Institutiones* it speaks of, each of those §§ is an item too. You read each item against the cited chapter and decide whether it makes a row of the reuse layer. Thomasius writes "qv" for "qu".

Input (one text file, path given): the CITED CHAPTER (every § of it, with its id: I.5.1, I.5.2 ...); THE CITATION (the citing § of the *Institutiones*, the work's name in [[ ]], with its context); then ITEMS, each with its key and the *Institutiones* unit. The first item is the citing § itself; the others give the whole § of the *Institutiones* that the citation speaks of.

For each item decide:
- `row`: a § of the cited chapter holds what Thomasius takes from it (the rule, the argument, the example or the words he gives). Give:
  - `cited`: the id of the § where you found it, as the § header gives it (I.5.9).
  - `label`: `verbatim` or `close paraphrase` where Thomasius quotes or follows the words; `loose paraphrase` where he gives the sense in his own words; `shared argument` where he takes the argument or the example; `citation` where he only sends the reader to the place (the citing § itself is most often this).
  - `thomasius_passage`: Thomasius's words for that point, copied exactly from the item (for the citing § itself, from the citation's context), one clause or sentence (never the citation "de J. N. & G. lib. 1. cap. 5." alone).
  - `source_passage`: Pufendorf's words for the same point, copied exactly from that §, one clause or sentence.
  - `confidence` 0.5-1.
- `none`: no § of the chapter holds the point (Thomasius's own addition, or a point from another work). Say which in `reason`.

Thomasius cites to agree and to disagree. A place he rejects is still a `row` when the § holds the view he rejects: give Pufendorf's words for that view. Where one point of Thomasius stands in two §§, give the § with the nearest words.

## How to work

Your message lists the batches: for each, an input file `<dir>/in/cNNN.txt` and an output file `<dir>/out/cNNN.json`. For each batch: read the input file with the Read tool (in parts with offset and limit if it is long), decide, and write the output file once with the Write tool, as JSON. Do not run scripts or shell commands, do not open any other file, do not re-read what you wrote. Copy every passage character for character from the input file: the merge tool places it in the text and rejects what it cannot find.

Output per batch: `{"items": [{"key", "verdict", "cited", "label", "thomasius_passage", "source_passage", "confidence", "reason"}]}`, one per item, `key` copied exactly. `reason`: one short sentence. When all batches are done, reply with one line per batch: items, row / none.
