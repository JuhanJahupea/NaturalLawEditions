# Citations of Pufendorf's *De iure naturae et gentium* in Carmichael's *Supplementa et observationes* (1724), read against the cited place

Carmichael printed Pufendorf's *De officio hominis et civis* with his own observations, four Supplementa, a preface and an Appendix. He cites the larger work, *De iure naturae et gentium*, as "J. N. & G." or "majoris Operis", with a book and chapter, often a §. "h. t." (hoc titulo; the transcription often reads "b. t.") is the chapter of the larger work that the *De officio* chapter under comment abridges; "d. Cap." and "l. c." send back to the place cited before. A script has turned each citation into the place in the collection's transcription of the Amsterdam 1688 print. You read each citation against that place and decide whether it makes a row of the reuse layer.

Input (one text file, path given): ITEMS, each with its key, the Carmichael unit and part; the CITATION as printed; Carmichael's context with the name of the work in [[ ]]; then the cited place. A "CITED §" gives the side title and the text of the §, cut at 6,000 characters. A "CITED CHAPTER" (a place given to the chapter only) gives the chapter heading with its id, then each § with its id, side title and the first 900 characters.

For each item decide:
- `row`: the cited place holds what Carmichael cites it for (the rule, the argument, the example or the words he gives). Give:
  - `cited`: the id of the § where you found it, as the input gives it (II.4.3). For a chapter, the § that holds the point, or the heading id (II.4.0) where Carmichael cites the whole chapter for its subject.
  - `label`: `verbatim` or `close paraphrase` where Carmichael quotes or follows the words; `loose paraphrase` where he gives the sense in his own words; `shared argument` where he takes the argument or the example; `citation` where he only sends the reader to the place for a point he states.
  - `carmichael_passage`: Carmichael's words for that point, copied exactly from his context, one clause or sentence (never the citation itself).
  - `source_passage`: the source's words for the same point, copied exactly from the cited place (the text, or the side title, or the chapter heading), one clause or sentence.
  - `confidence` 0.5-1.
- `none`: the cited place does not hold the point (a wrong number, a misprint, a place outside the § as given, or a place cut off before the point). Say which in `reason`.

Carmichael cites to agree and to disagree ("quæ contrà adferuntur ab Auctore nostro … sunt nimis frivolæ"). A place he rejects is still a `row` when it holds the view he rejects: give the source's words for that view. Where a citation gives two §§, give the one that holds the point.

## How to work

Your message lists the batches: for each, an input file `<dir>/in/cNNN.txt` and an output file `<dir>/out/cNNN.json`. For each batch: read the input file with the Read tool (in parts with offset and limit if it is long), decide, and write the output file once with the Write tool, as JSON. Do not run scripts or shell commands, do not open any other file, do not re-read what you wrote. Copy every passage character for character from the input file: the merge tool places it in the text and rejects what it cannot find.

Output per batch: `{"items": [{"key", "verdict", "cited", "label", "carmichael_passage", "source_passage", "confidence", "reason"}]}`, one per item, `key` copied exactly. `reason`: one short sentence. When all batches are done, reply with one line per batch: items, row / none.
