# Check of reuse rows in Pufendorf's *Elementorum jurisprudentiae universalis* (1672)

Pufendorf's *Elementorum jurisprudentiae universalis libri II* (first printed 1660) sets out definitions, axioms and observations, each with numbered §§. He seldom names his sources. He draws on Grotius (*De iure belli ac pacis*), Roman law, Cicero and Seneca. Rows were found by machine, Latin against Latin. Step S: a run of words shared with a section of the source (Grotius: the collection's transcription of Amsterdam 1646, text and notes; Cicero and Seneca: modern editions, Perseus and The Latin Library; Pufendorf's *De officio hominis et civis*, Lund 1673, a later work of his). Letters in braces were supplied; ignore the braces. Step F: near a place where Pufendorf names an author, the section of that author that shares the most words, matched by word stems. The spellings differ (æ, j, v, "quum"); quotations often change a word, drop a clause or change the word order. You read the rows again.

A *De officio* row is the reverse case: *De officio* (1673) is later, so the row shows where Pufendorf repeats the *Elementorum* in it. Judge it the same way: keep where *De officio* takes over the wording or the argument of this passage.

Input (one text file, path given): ITEMS, each with its key, step, the *Elementorum* unit, label, the number of matched words; Pufendorf's passage in [[ ]] with its context; the source segment (cut at 3,000 characters); the source passage the machine matched.

For each item decide:
- `keep`: the passage quotes or closely paraphrases this passage of the source (or, for *De officio*, is repeated in it). Give `label` (verbatim for a quotation, even with small changes; close paraphrase; loose paraphrase) and `confidence` (0.5-1).
- `weak`: the words are shared, but the link is uncertain: a phrase several Latin authors use, a legal maxim, or a line of a third author (a poet, a Roman law, a Father, Scripture) that both Pufendorf and Grotius quote, so that Pufendorf may have it from either. Give `label` (commonplace for those, else the nearest) and `confidence` (0.3-0.45).
- `drop`: no reuse: stock words ("quantum fieri potest", "ex ipsa rerum natura", "jus naturae et gentium"), a definition formula every textbook gives, the same legal or book citation, a different point, or a passage that only shares a few words.

## How to work

Your message lists the batches: for each, an input file `<dir>/kNNN.txt` and an output file `<dir>/out/kNNN.json`. For each batch: read the input file with the Read tool (in parts with offset and limit if it is long), decide, and write the output file once with the Write tool, as JSON. Do not run scripts or shell commands, do not open any other file, do not re-read what you wrote.

Output per batch: `{"verdicts": [{"key", "verdict", "label", "confidence", "reason"}]}`, one per item, `key` copied exactly. `reason`: one short sentence. When all batches are done, reply with one line per batch: items, keep / weak / drop.
