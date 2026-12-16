# Check of reuse rows in Grotius's *De jure praedae* (1604–1605), *Mare liberum* (1609) and *De iure belli ac pacis* (1646)

Three Latin works of Hugo Grotius. *De jure praedae commentarius* (written 1604–1605, printed by Hamaker in 1868) defends the Dutch seizure of the Portuguese carrack Santa Catarina; it argues from rules and laws of nature, Scripture, the theologians and Roman law, with dense quotation of Cicero, Seneca and the Digest. *Mare liberum* (Leiden 1609) is its chapter XII, revised and printed alone. *De iure belli ac pacis* (Amsterdam 1646 edition) is Grotius's later treatise; it reuses arguments and quotations of *De jure praedae*.

Rows were found by machine, Latin against Latin. Step S: a run of words shared with a passage of the source: *De jure praedae* (Hamaker's text), *Mare liberum* (1609), Cicero and Seneca (modern editions: Perseus and The Latin Library), the Digest, Institutes and Codex of Justinian (The Latin Library). Step F: near a place where Grotius names Cicero or Seneca, the section of that author that shares the most words, matched by word stems. Spellings differ (æ, ę, j, v, tildes for m or n, accents); quotations often change a word, drop a clause or change the word order. You read the rows again.

Input (one text file, path given): ITEMS, each with its key, step, the unit of the base work, label, the number of matched words; the base passage in [[ ]] with its context; the source segment (cut at 3,000 characters); the source passage the machine matched.

For each item decide:
- `keep`: the passage quotes or closely paraphrases this passage of the source, or (for *De jure praedae* as source) repeats Grotius's own earlier wording. Give `label` (verbatim for a quotation or a repeated passage, even with small changes; close paraphrase; loose paraphrase) and `confidence` (0.5–1).
- `weak`: the words are shared, but the link is uncertain: a phrase several Latin authors use, a legal term or maxim of Roman law, or a line of a third author (Livy, Augustine, a poet) that both texts quote, so that the base may have it from either. Give `label` (commonplace for those, else the nearest) and `confidence` (0.3–0.45).
- `drop`: no reuse: stock words, a definition formula every jurist gives, the same book citation ("l. 1. ff. de just."), a different point, or a passage that only shares a few words.

## How to work

Your message lists the batches: for each, an input file `<dir>/kNNN.txt` and an output file `<dir>/out/kNNN.json`. For each batch: read the input file with the Read tool (in parts with offset and limit if it is long), decide, and write the output file once with the Write tool, as JSON. Do not run scripts or shell commands, do not open any other file, do not re-read what you wrote.

Output per batch: `{"verdicts": [{"key", "verdict", "label", "confidence", "reason"}]}`, one per item, `key` copied exactly. `reason`: one short sentence. When all batches are done, reply with one line per batch: items, keep / weak / drop.
