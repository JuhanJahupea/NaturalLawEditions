# Citations of Grotius and Pufendorf in Heineccius's *Elementa iuris naturae et gentium* (1738), read against the cited §

Heineccius names a place in Grotius (*De iure belli ac pacis*, the 1646 print), in Pufendorf's *De officio hominis et civis* (1673) or in Pufendorf's *De iure naturae et gentium* (1688), down to the §. No shared wording was found by machine for these citations. You read each citation against the cited § and decide whether it makes a row of the reuse layer.

Input (one text file, path given): ITEMS, each with its key, the Heineccius unit and part; the CITATION as printed; Heineccius's context with the author's name in [[ ]]; then each cited § ("CITED §", the text cut at 6,000 characters; Grotius's notes after his text, cut at 2,000).

For each item decide:
- `row`: the cited § holds what Heineccius cites it for (the rule, the argument, the example or the words he gives). Give:
  - `cited`: the id of the § where you found it, as the CITED § header gives it (II.3.10, Prol.12).
  - `label`: `verbatim` or `close paraphrase` where Heineccius quotes or follows the words; `loose paraphrase` where he gives the sense in his own words; `shared argument` where he takes the argument or the example; `citation` where he only sends the reader to the place for a point he states.
  - `heineccius_passage`: Heineccius's words for that point, copied exactly from his context, one clause or sentence (never the citation itself).
  - `source_passage`: the source's words for the same point, copied exactly from the cited §, one clause or sentence.
  - `confidence` 0.5-1.
- `none`: the cited § does not hold the point (a wrong number, a misprint, a place outside the § as given, or a place cut off before the point). Say which in `reason`.

Heineccius cites to agree and to disagree. A place he rejects is still a `row` when the § holds the view he rejects: give the source's words for that view.

## How to work

Your message lists the batches: for each, an input file `<dir>/in/cNNN.txt` and an output file `<dir>/out/cNNN.json`. For each batch: read the input file with the Read tool (in parts with offset and limit if it is long), decide, and write the output file once with the Write tool, as JSON. Do not run scripts or shell commands, do not open any other file, do not re-read what you wrote. Copy every passage character for character from the input file: the merge tool places it in the text and rejects what it cannot find.

Output per batch: `{"items": [{"key", "verdict", "cited", "label", "heineccius_passage", "source_passage", "confidence", "reason"}]}`, one per item, `key` copied exactly. `reason`: one short sentence. When all batches are done, reply with one line per batch: items, row / none.
