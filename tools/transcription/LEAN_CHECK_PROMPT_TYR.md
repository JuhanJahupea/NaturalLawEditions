# Shared wording of Tyrrell's *Patriarcha non monarcha* (1681) and Filmer: keep or drop

James Tyrrell's *Patriarcha non monarcha* (London 1681) answers Sir Robert Filmer's *Patriarcha* (London 1680) and Filmer's other tracts (the Free-holders Grand Inquest, the Observations upon Aristotle, the Directions for Obedience to Government, the Observations on Hobbes, Milton and Grotius, the Anarchy of a Limited or Mixed Monarchy; the collected volume of 1679). He calls Filmer "the Author" or "Sir R. F.", gives his page ("P. 13.", "(p. 11.)"), and quotes him, often in italics, or sums him up. A screen found the places where Tyrrell's words and Filmer's share runs of four content words or more. Long runs are kept without reading. You read the short ones and the places where the same words match both Patriarcha and a tract.

Input (one text file, path given): ITEMS. Each gives the key, the Tyrrell unit, whether the words are in his text or a side-note, the number of matched words; TYRRELL: his context with the matched words in [[ ]]; FILMER: the text and page with the matched words in [[ ]]. "The same words also match the other Filmer text" means a neighbouring item gives the same Tyrrell words against the other Filmer text (Filmer repeats himself from tract to tract).

For each item decide:
- `keep`: Tyrrell takes these words from this Filmer passage: he quotes it, sums it up in Filmer's words, or uses Filmer's phrase to name Filmer's position. Give `label`: `quotation` (Filmer's words, given as his), `close paraphrase` (Filmer's sense, mostly in his words), `loose paraphrase` (Filmer's sense, partly in his words).
- `drop`: the words are a phrase both use for their own purposes (a title of a book, a common phrase such as "the power of life and death", a Bible verse both quote), or Tyrrell takes them from the other Filmer text. Where both texts hold the words, keep the one whose page Tyrrell cites, or else the one that holds more of his words; drop the other.

## How to work

Your message gives the input file `<dir>/in/kNN.txt` and the output file `<dir>/out/kNN.json`. Read the input file with the Read tool (in parts with offset and limit if it is long), decide, and write the output file once with the Write tool, as JSON. Do not run scripts or shell commands, do not open any other file, do not re-read what you wrote.

Output: `{"items": [{"key", "verdict", "label", "confidence", "reason"}]}`, one per item, `key` copied exactly; `verdict` keep or drop; `confidence` 0.5-1; `reason` one short sentence. When done, reply with one line: items, keep / drop.
