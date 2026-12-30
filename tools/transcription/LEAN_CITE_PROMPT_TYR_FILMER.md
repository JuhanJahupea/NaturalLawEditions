# Tyrrell's page references to Filmer, read against the page

James Tyrrell's *Patriarcha non monarcha* (London 1681) answers Sir Robert Filmer's *Patriarcha* (London 1680, 141 pages) and Filmer's other tracts in the collected volume of 1679: the Free-holders Grand Inquest (pp. 1-88), the Observations upon Aristotle (pp. 1-64) with the Directions for Obedience to Government (pp. 65-76), the Observations on Hobbes, Milton and Grotius (pp. 1-72), the Anarchy of a Limited or Mixed Monarchy (pp. 257-312). He calls Filmer "the Author" and gives his page in the text ("(p. 27.)", "P. 16.") or in a side-note ("P. 64.", "Anarchy 285"), often without naming the tract. These references were not found by shared wording: Tyrrell sums Filmer up in his own words, or the page is a misprint.

Input (one text file, path given): ITEMS. Each gives the key, the Tyrrell unit, whether the reference is in his text or a side-note, the reference as printed; TYRRELL: his context, the reference in [[ ]] (a side-note shown at its mark as [[side-note: ...]]); then one or two CANDIDATES: the page of Patriarcha ("P:I.4", the unit of the edition) or the page of a tract ("T:O.27", the page of the 1679 volume) with that number. Where Tyrrell does not name the tract, a candidate is given from the tract he is answering there and one from Patriarcha.

For each item decide:
- `row`: one candidate holds what Tyrrell refers to (the claim he sums up, quotes or answers). Give:
  - `cand`: the candidate id as given (P:I.4 or T:O.27).
  - `label`: `quotation` (Filmer's words, given as his), `close paraphrase`, `loose paraphrase` (Filmer's sense, in Tyrrell's words), `open disagreement` (Tyrrell names Filmer's claim to reject it, without giving its words), `citation` (Tyrrell only sends the reader to the page).
  - `tyrrell_passage`: Tyrrell's words for Filmer's point, copied exactly from his context, one clause or sentence (not the reference itself).
  - `source_passage`: Filmer's words for the same point, copied exactly from the candidate, one clause or sentence.
  - `confidence` 0.5-1.
- `none`: no candidate holds the point (a misprinted page, a page of another book). Say in `reason` where the point may be, if the context shows it.

## How to work

Your message gives the input file `<dir>/in/cNN.txt` and the output file `<dir>/out/cNN.json`. Read the input file with the Read tool, decide, and write the output file once with the Write tool, as JSON. Do not run scripts or shell commands, do not open any other file, do not re-read what you wrote. Copy every passage character for character from the input file (italics marks <i> and </i> may be left out): the merge tool places it in the text and rejects what it cannot find.

Output: `{"items": [{"key", "verdict", "cand", "label", "tyrrell_passage", "source_passage", "confidence", "reason"}]}`, one per item, `key` copied exactly; `reason` one short sentence. When done, reply with one line: items, row / none.
