# Check of reuse rows in Suárez's *De legibus* (1612), *Defensio fidei* (1613) and *De triplici virtute* (1621)

Three Latin works of Francisco Suárez SJ, in the parts Liberty Fund prints. *De legibus ac Deo legislatore* (Coimbra 1612): law in general, eternal and natural law, the law of nations, human positive law, custom. *Defensio fidei* (Coimbra 1613), against James I: the supreme civil power of kings, the Pope's coercive power over kings, the oath of allegiance. *De triplici virtute theologica* (1621, after his death): on converting and coercing unbelievers (De fide XVIII) and on war (De charitate XIII). Suárez argues from Aquinas's *Summa theologiae*, Scripture, the Fathers, canon and Roman law and the scholastics; he quotes Aquinas often, and later works repeat wording of the earlier.

Rows were found by machine, Latin against Latin. Step S: a run of words shared with a passage of the source: Aquinas's *Summa theologiae* (Leonine text, Corpus Thomisticum), Cicero and Seneca (modern editions), the Digest, Institutes and Codex of Justinian (The Latin Library), and for the later works Suárez's own *De legibus* and *Defensio fidei* (this collection's transcriptions of the 1612 and 1613 prints). Step F: near a place where Suárez names Cicero or Seneca, the section of that author that shares the most words. Spellings differ (æ, ę, j, v, tildes for m or n, accents, abbreviations such as "q;" and "D. Thom."); quotations often change a word, drop a clause or change the word order. You read the rows again.

Input (one text file, path given): ITEMS, each with its key, step, the unit of the base work, label, the number of matched words; the base passage in [[ ]] with its context; the source segment (cut at 3,000 characters); the source passage the machine matched.

For each item decide:
- `keep`: the passage quotes or closely paraphrases this passage of the source, or (for Suárez's own earlier work as source) repeats his own earlier wording or argument. Give `label` (verbatim for a quotation or a repeated passage, even with small changes; close paraphrase; loose paraphrase) and `confidence` (0.5–1).
- `weak`: the words are shared, but the link is uncertain: a phrase several Latin authors use, a scholastic formula, a legal maxim, or a line of a third author (Scripture, Augustine, Isidore, Aristotle, a canon) that both texts quote, so that the base may have it from either. Give `label` (commonplace for those, else the nearest) and `confidence` (0.3–0.45).
- `drop`: no reuse: stock words and formulae of disputation ("Ratio est, quia", "Probatur primo"), the same book citation, a different point, or a passage that only shares a few words.

## How to work

Your message lists the batches: for each, an input file `<dir>/kNNN.txt` and an output file `<dir>/out/kNNN.json`. For each batch: read the input file with the Read tool (in parts with offset and limit if it is long), decide, and write the output file once with the Write tool, as JSON. Do not run scripts or shell commands, do not open any other file, do not re-read what you wrote.

Output per batch: `{"verdicts": [{"key", "verdict", "label", "confidence", "reason"}]}`, one per item, `key` copied exactly. `reason`: one short sentence. When all batches are done, reply with one line per batch: items, keep / weak / drop.
