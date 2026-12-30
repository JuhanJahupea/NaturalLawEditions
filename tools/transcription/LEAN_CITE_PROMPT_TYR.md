# Citations of Grotius and Pufendorf in Tyrrell's *Patriarcha non monarcha* (1681), read against the cited place

James Tyrrell's *Patriarcha non monarcha* (London 1681) answers Sir Robert Filmer's *Patriarcha* and his other tracts, among them Filmer's *Observations* on Grotius's *De iure belli ac pacis*. Tyrrell writes English. He cites Grotius's *De iure belli ac pacis* and Pufendorf's *De iure naturae et gentium* by book, chapter and § in his text and in side-notes in the margin ("De J.B. l. 2. c. 5. § 2."; "Ib. Cap. 8." = the same work, chapter 8; "Lib. 11." is the print's misreading of "Lib. II."). He paraphrases or translates them in English; at C4.77 he translates a § of Pufendorf "as near as I can". The cited places are given in the Latin of the collection's editions (Grotius: Amsterdam 1646; Pufendorf: Amsterdam 1688, which reprints the enlarged second edition of 1684; Tyrrell read the first, Lund 1672). You read each citation against the place and decide whether it makes a row of the reuse layer.

Input (one text file, path given): ITEMS, each with its key, the Tyrrell unit, whether the citation is in the text or a side-note, and the work; the CITATION as printed; Tyrrell's context (a side-note shown at its mark as [[side-note: …]], a citation in the text in [[ ]]); then the cited place. A "CITED §" gives the side title and the text of the §, cut at 6,000 characters. A "CITED CHAPTER" (a place given to the chapter only) gives the chapter heading with its id, then each § with its id, side title and the first 900 characters. Where the print's number seems wrong, the script gives the candidate places (C1.60: "Li. cap. 7", on succession, read as II.7; C4.27: "Lib. IV. Cap. 7" of Pufendorf, given as IV.7 and as VII.7).

For each item decide:
- `row`: the cited place holds what Tyrrell cites it for (the rule, the argument, the example, the definition or the words he gives). Give:
  - `cited`: the id of the § where you found it, as the input gives it (II.5.2). For a chapter, the § that holds the point, or the heading id (III.7.0) where Tyrrell cites the whole chapter for its subject. Where he cites several §§ (VII.7.9–13), give the one that holds the point best.
  - `label`: `translation` where Tyrrell translates the passage into English; `close paraphrase` or `loose paraphrase` where he gives its sense; `shared argument` where he takes the argument or the example; `open disagreement` where he cites it to reject it ("neither am I here of Grotius's mind"); `citation` where he only sends the reader to the place for a point he states.
  - `tyrrell_passage`: Tyrrell's words for that point, copied exactly from his context (never the citation itself, nor the [[side-note]]), one clause or sentence.
  - `source_passage`: the source's words for the same point, copied exactly from the cited place (the text, or the side title, or the chapter heading), one clause or sentence.
  - `confidence` 0.5-1.
- `none`: the cited place does not hold the point. Say why in `reason` (a wrong number, a place outside the § as given).

## How to work

Your message gives the input file `<dir>/in/c000.txt` and the output file `<dir>/out/c000.json`. Read the input file with the Read tool (in parts with offset and limit, it is long), decide, and write the output file once with the Write tool, as JSON. Do not run scripts or shell commands, do not open any other file, do not re-read what you wrote. Copy every passage character for character from the input file: the merge tool places it in the text and rejects what it cannot find.

Output: `{"items": [{"key", "verdict", "cited", "label", "tyrrell_passage", "source_passage", "confidence", "reason"}]}`, one per item, `key` copied exactly. `reason`: one short sentence. When done, reply with one line: items, row / none.
