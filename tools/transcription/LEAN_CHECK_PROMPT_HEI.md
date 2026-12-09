# Check of reuse rows in Heineccius's *Elementa iuris naturae et gentium* (1738) against Grotius, Pufendorf, Cicero and Seneca

Heineccius quotes and paraphrases Grotius (*De iure belli ac pacis*, 1646), Pufendorf (*De officio hominis et civis*, 1673), Cicero and Seneca, in his text and in his notes (marked *). Rows were found by machine, Latin against Latin. Step S: a run of words shared with a section of the source (Grotius and Pufendorf: the collection's transcriptions of the 1646 and 1673 prints; Cicero and Seneca: modern editions, Perseus and The Latin Library). Step F: near a place where Heineccius names an author or work, the section of that work that shares the most words, matched by word stems. The spellings differ (æ, j, v, "quum"); quotations often change a word, drop a clause or change the word order. You read the rows again.

Input (one text file, path given): ITEMS, each with its key, step, the Heineccius unit and part, label, the number of matched words; Heineccius's passage in [[ ]] with its context; the source segment (cut at 3,000 characters); the source passage the machine matched.

For each item decide:
- `keep`: Heineccius quotes or closely paraphrases this passage of the source. Give `label` (verbatim for a quotation, even with small changes; close paraphrase; loose paraphrase) and `confidence` (0.5-1).
- `weak`: the words are shared, but the link is uncertain: a phrase several Latin authors use, a proverb, or a line of a third author (a poet, a Roman law, a Father, Scripture) that both Heineccius and Grotius or Pufendorf quote, so that Heineccius may have it from either. Give `label` (commonplace for those, else the nearest) and `confidence` (0.3-0.45).
- `drop`: no reuse: stock words ("quantum fieri potest", "populi Romani", "ius naturae et gentium"), the same legal or book citation ("D. de rei vind.", "Lib. I. Cap. I."), a title, a different point, or a passage that only shares a few words.
A step F row where Heineccius names the work and the source says the same thing in other words is keep (loose paraphrase) if the sense matches.

## How to work

Your message lists the batches: for each, an input file `<dir>/kNNN.txt` and an output file `<dir>/out/kNNN.json`. For each batch: read the input file with the Read tool (in parts with offset and limit if it is long), decide, and write the output file once with the Write tool, as JSON. Do not run scripts or shell commands, do not open any other file, do not re-read what you wrote.

Output per batch: `{"verdicts": [{"key", "verdict", "label", "confidence", "reason"}]}`, one per item, `key` copied exactly. `reason`: one short sentence. When all batches are done, reply with one line per batch: items, keep / weak / drop.
