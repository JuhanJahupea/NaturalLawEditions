# Check of reuse rows in Heineccius's *Elementa iuris naturae et gentium* (1738) against Pufendorf's *De iure naturae et gentium* (1688)

Heineccius often names Pufendorf's *De iure naturae et gentium* and sometimes quotes it, in his text and in his notes (marked *). Rows were found by machine, Latin against Latin: a run of words shared with a section of the collection's transcription of the Amsterdam 1688 print. The spellings differ (æ, j, v, "quum"); quotations often change a word, drop a clause or change the word order. Rows that share only a citation of Roman law were dropped before you. You read every other row.

Input (one text file, path given): ITEMS, each with its key, the Heineccius unit and part, the machine's label, the number of matched words; Heineccius's passage in [[ ]] with its context; the source segment around the matched words; the source passage the machine matched. A line "ALSO MATCHED ON THESE WORDS" names a row of another source (Grotius, Cicero, Seneca, De officio) on the same letters of Heineccius.

For each item decide:
- `keep`: Heineccius quotes or closely paraphrases this passage of Pufendorf. Give `label` (verbatim for a quotation, even with small changes; close paraphrase; loose paraphrase) and `confidence` (0.5-1).
- `weak`: the words are shared, but the link is uncertain: a phrase several Latin authors use, a proverb, or a line of a third author (a poet, a historian, a Father, Scripture, Grotius) that both Heineccius and Pufendorf quote, so that Heineccius may have it from either. Give `label` (commonplace for those, else the nearest) and `confidence` (0.3-0.45).
- `drop`: no reuse: stock words ("quantum fieri potest", "ius naturae et gentium", "in statu naturali"), the same book citation ("Lib. I. Cap. I."), a title, a different point, or a passage that only shares a few words.

## How to work

Your message lists the batches: for each, an input file `<dir>/kNNN.txt` and an output file `<dir>/out/kNNN.json`. For each batch: read the input file with the Read tool (in parts with offset and limit if it is long), decide, and write the output file once with the Write tool, as JSON. Do not run scripts or shell commands, do not open any other file, do not re-read what you wrote.

Output per batch: `{"verdicts": [{"key", "verdict", "label", "confidence", "reason"}]}`, one per item, `key` copied exactly. `reason`: one short sentence. When all batches are done, reply with one line per batch: items, keep / weak / drop.
