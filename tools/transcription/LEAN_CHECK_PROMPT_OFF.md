# Check of reuse rows in Pufendorf's *De officio* (1673)

Pufendorf's *De officio hominis et civis* (Lund 1673) condenses his *De jure naturae et gentium* (DNG, 1672) and takes some matter from Grotius's *De jure belli ac pacis*. The collection holds the DNG and Grotius only in Barbeyrac's French (DNG 1734, Grotius 1724). Rows were made two ways. Step S, by machine: Barbeyrac's French of *De officio* (the *Devoirs*) shares a long run of words with his French of the source; the Latin passage is the Latin sentences aligned with those French words by length, and may be too long, too short or off by a sentence. Step J: a first judge read the Latin against candidate sections. You read the rows again.

Input (one text file, path given): PUFENDORF, DE OFFICIO: the Latin units of the batch, each with Barbeyrac's French of it for orientation; SOURCE SEGMENTS (`PUF34:<locus>` the DNG, `GRO24:<locus>` Grotius); ITEMS: each with its key, step, unit, segment, label, confidence, the Latin passage, the source passage, for S rows the shared French words, and the first reason.

For each item decide, judging the Latin against the source by sense:
- `keep`: Pufendorf takes this passage of the source: repeats or condenses it, takes a specific definition, division, example, case or argument with its steps, or names it. Give the right `label` (close paraphrase, loose paraphrase, shared argument, citation, open disagreement) and a `confidence` (0.5–1).
- `weak`: a link, but it could come from elsewhere: a doctrine every writer states, a topic both treat, a phrase of the common vocabulary. Give `label` and `confidence` (0.3–0.45).
- `drop`: no reuse: a stock phrase, a different point, the wrong section, or a Latin passage that does not say what the source passage says (for an S row, look whether the shared French words translate the Latin passage given).

## How to work

Your message lists the batches: for each, an input file `<dir>/kNNN.txt` and an output file `<dir>/out/kNNN.json`. For each batch: read the input file with the Read tool (in parts with offset and limit if it is long), decide, and write the output file once with the Write tool, as JSON. Do not run scripts or shell commands, do not open any other file, do not re-read what you wrote.

Output per batch: `{"verdicts": [{"key", "verdict", "label", "confidence", "reason"}]}`, one per item, `key` copied exactly. `reason`: one sentence. When all batches are done, reply with one line per batch: items, keep / weak / drop.
