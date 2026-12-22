# Check of reuse rows in Grotius's *De veritate religionis christianae*, Le Clerc's edition (The Hague 1724)

Grotius's defence of the Christian religion (six books, 1627), with his own annotations (1640), Le Clerc's notes (signed "Clericus"), Le Clerc's two added books (*De eligenda inter dissentientes Christianos sententia*; *Contra indifferentiam religionum*) and testimonies on Grotius. The annotations quote the ancient authors at length: poets, historians, philosophers, the Fathers, the Bible.

Rows were found by machine, Latin against Latin. Step S: a run of words shared with a passage of the source: Grotius's *De iure belli ac pacis* (1646) and *De jure praedae* (written 1604–1605), Cicero and Seneca (modern editions: Perseus and The Latin Library). Step F: near a place where the text names Cicero or Seneca, the section of that author that shares the most words, matched by word stems. Spellings differ (æ, ę, j, v, long s, accents); quotations often change a word, drop a clause or change the word order. You read the rows again.

Input (one text file, path given): ITEMS, each with its key, step, the unit of the base work, label, the number of matched words; the base passage in [[ ]] with its context; the source segment (cut at 3,000 characters); the source passage the machine matched.

For each item decide:
- `keep`: the passage quotes or closely paraphrases this passage of the source, or (for *De iure belli ac pacis* or *De jure praedae* as source) repeats Grotius's own wording there. Give `label` (verbatim for a quotation or a repeated passage, even with small changes; close paraphrase; loose paraphrase) and `confidence` (0.5–1).
- `weak`: the words are shared, but the link is uncertain: a phrase several Latin authors use, a legal term or maxim of Roman law, or a line of a third author (Livy, Augustine, a poet, a Bible verse) that both Grotius texts quote, so that each has it from that author and not from the other. Give `label` (commonplace for those, else the nearest) and `confidence` (0.3–0.45).
- `drop`: no reuse: stock words, a definition formula every jurist gives, the same book citation ("l. 1. ff. de just."), a different point, or a passage that only shares a few words.

## How to work

Your message lists the batches: for each, an input file `<dir>/kNNN.txt` and an output file `<dir>/out/kNNN.json`. For each batch: read the input file with the Read tool (in parts with offset and limit if it is long), decide, and write the output file once with the Write tool, as JSON. Do not run scripts or shell commands, do not open any other file, do not re-read what you wrote.

Output per batch: `{"verdicts": [{"key", "verdict", "label", "confidence", "reason"}]}`, one per item, `key` copied exactly. `reason`: one short sentence. When all batches are done, reply with one line per batch: items, keep / weak / drop.
