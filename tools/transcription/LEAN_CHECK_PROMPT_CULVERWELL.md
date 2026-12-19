# Check of reuse rows in Culverwell's *Discourse of the Light of Nature* (1652)

Nathanael Culverwell's lectures at Emmanuel College, Cambridge (1645–46), printed in London in 1652: an English treatise on reason and the law of nature, the text Proverbs 20.27. He writes English and quotes Latin, Greek and Hebrew. His chapters on law (IV–VII) follow Suárez's *De legibus* (1612) closely and quote it; he also quotes Aquinas, Grotius's *De iure belli ac pacis*, Cicero, Seneca and the Roman lawyers, often in the Latin that Suárez or Grotius had already quoted.

Rows were found by machine, the Latin Culverwell quotes against Latin sources. Step S: a run of words shared with a passage of the source: Suárez's *De legibus*, *Defensio fidei* and *De triplici virtute* (this collection's transcriptions of the 1612, 1613 and 1621 prints), Grotius's *De iure belli ac pacis* (this collection's transcription of the Amsterdam 1646 print), Aquinas's *Summa theologiae* (Leonine text, Corpus Thomisticum), Cicero and Seneca (modern editions), the Digest, Institutes and Codex of Justinian (The Latin Library). Spellings differ (æ, ę, j, v, tildes for m or n, accents, abbreviations); quotations often change a word, drop a clause or change the word order. You read the rows again.

Input (one text file, path given): ITEMS, each with its key, step, the unit of Culverwell's text, label, the number of matched words; Culverwell's passage in [[ ]] with its context; the source segment (cut at 3,000 characters); the source passage the machine matched.

For each item decide:
- `keep`: Culverwell quotes or closely paraphrases this passage of the source. Where he quotes an ancient author (Cicero, Seneca, Ulpian, Aquinas) and the source is Suárez or Grotius quoting the same words, keep it when the context shows he took the words from that modern author: he names him, the quotation stands in the same argument, or he cuts or changes it as the modern author did; otherwise `weak`. Give `label` (verbatim for a quotation, even with small changes; close paraphrase; loose paraphrase) and `confidence` (0.5–1).
- `weak`: the words are shared, but the link is uncertain: a phrase several authors use, a scholastic formula, a legal maxim, or a line of a third author (Scripture, Augustine, Aristotle, a canon) that both texts quote, so that Culverwell may have it from either. Give `label` (commonplace for those, else the nearest) and `confidence` (0.3–0.45).
- `drop`: no reuse: stock words, a different point, or a passage that only shares a few words.

## How to work

Your message lists the batches: for each, an input file `<dir>/kNNN.txt` and an output file `<dir>/out/kNNN.json`. For each batch: read the input file with the Read tool (in parts with offset and limit if it is long), decide, and write the output file once with the Write tool, as JSON. Do not run scripts or shell commands, do not open any other file, do not re-read what you wrote.

Output per batch: `{"verdicts": [{"key", "verdict", "label", "confidence", "reason"}]}`, one per item, `key` copied exactly. `reason`: one short sentence. When all batches are done, reply with one line per batch: items, keep / weak / drop.
