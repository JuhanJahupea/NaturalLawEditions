# Check of reuse rows in Bellarmine's *De laicis* (1620) and *Tractatus de potestate summi pontificis* (1610), and of later works against them

Two Latin works of Robert Bellarmine SJ. *De laicis sive saecularibus* (*Controversiae*, first printed 1588; here the Paris print of 1620): civil power, its origin in the people, war, the magistrate's care of religion, the punishment of heretics. *Tractatus de potestate summi pontificis in rebus temporalibus adversus Gulielmum Barclaium* (Rome 1610): the Pope's indirect power over kings, against William Barclay's *De potestate papae* (1609). Bellarmine quotes Aquinas's *Summa theologiae*, Scripture, the Fathers, councils, canon and Roman law and the scholastics; the *Tractatus* sets Barclay's words between a ¶ and a ], then answers them, and gives long lists of testimonies by nation.

Items of three kinds, each named in its ITEM line:
- base De laicis or De potestate: a passage of Bellarmine against Aquinas's *Summa theologiae* (Leonine text, Corpus Thomisticum), Cicero and Seneca (modern editions), the Digest, Institutes and Codex of Justinian (The Latin Library), and for the *Tractatus* also Bellarmine's own *De laicis* (this collection's transcription of the 1620 print).
- base Defensio fidei (Suárez, Coimbra 1613), De triplici virtute (Suárez, Lyon 1621) or De iure belli ac pacis (Grotius, Amsterdam 1646): a passage of that later work against Bellarmine's two texts. Suárez's *Defensio fidei* III answers James I and cites Bellarmine's *Tractatus* against Barclay; Grotius cites Bellarmine on war and on the Pope's power.

Rows were found by machine, Latin against Latin: a run of words shared with a passage of the source (step S); near a place where the author names Cicero or Seneca, the section of that author that shares the most words (step F). Spellings differ (æ, ę, j, v, tildes for m or n, accents, abbreviations such as "q." for "que" and "D. Thom."); quotations often change a word, drop a clause or change the word order. You read the rows again.

Input (one text file, path given): ITEMS, each with its key, step, the unit of the base work, label, the number of matched words; the base passage in [[ ]] with its context; the source segment (cut at 3,000 characters); the source passage the machine matched.

For each item decide:
- `keep`: the passage quotes or closely paraphrases this passage of the source, or (for Bellarmine's own *De laicis* as source of the *Tractatus*, or Bellarmine as source of a later work) repeats or quotes that wording or argument. Give `label` (verbatim for a quotation or a repeated passage, even with small changes; close paraphrase; loose paraphrase) and `confidence` (0.5–1).
- `weak`: the words are shared, but the link is uncertain: a phrase several Latin authors use, a scholastic formula, a legal maxim, or a line of a third author (Scripture, Augustine, Gregory, Bernard, a canon, a council) that both texts quote, so that the base may have it from either. Give `label` (commonplace for those, else the nearest) and `confidence` (0.3–0.45).
- `drop`: no reuse: stock words and formulae of disputation ("Respondeo", "Probatur primo"), the same book citation, a different point, or a passage that only shares a few words.

## How to work

Your message lists the batches: for each, an input file `<dir>/kNNN.txt` and an output file `<dir>/out/kNNN.json`. For each batch: read the input file with the Read tool (in parts with offset and limit if it is long), decide, and write the output file once with the Write tool, as JSON. Do not run scripts or shell commands, do not open any other file, do not re-read what you wrote.

Output per batch: `{"verdicts": [{"key", "verdict", "label", "confidence", "reason"}]}`, one per item, `key` copied exactly. `reason`: one short sentence. When all batches are done, reply with one line per batch: items, keep / weak / drop.
