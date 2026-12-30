# Passages of Filmer's *Patriarcha* (1680) that his other tracts repeat (the collection of 1679)

Sir Robert Filmer wrote *Patriarcha* before 1642; it was printed in 1680. The tracts he printed in 1648-1653 (*The Free-holders Grand Inquest*, the *Observations upon Aristotles Politiques*, the *Observations concerning the Originall of Government*, *The Anarchy of a Limited or Mixed Monarchy*) were collected in 1679. They repeat passages of *Patriarcha*: his evidence on parliaments, his answers to Bellarmine and Suárez, his Scripture. A script found runs of eight words or more that the two share. You decide which runs are reuse.

## Input (plain text, path given)

RUN blocks: its id, the Patriarcha unit, the tract and its 1679 pages, the number of shared words; PATRIARCHA: the context with the run in [[ ]]; TRACT: the context in the tract with its run in [[ ]].

## Each run

- `label`:
  - `verbatim`: the tract repeats the Patriarcha passage word for word (spelling, capitals and stops aside).
  - `close paraphrase`: the tract repeats it with some words changed, added or left out.
  - `phrase`: the run is a set phrase, a verse of Scripture, the title of a statute or a formula of the records that both quote independently, with nothing else shared around it; or a short run that does not show reuse.
- `confidence` 0.5-1 for `verbatim` and `close paraphrase`.
- `reason`: one short sentence: what the shared passage is (e.g. "The precedent of 1 Hen. 6 on the Commons' petitions, with the same citation.").

## How to work

Your message lists the batches: for each, an input file `<dir>/in/rNNN.txt` and an output file `<dir>/out/rNNN.json`. For each batch: read the input file with the Read tool (in parts with offset and limit if it is long), decide, and write the output file once with the Write tool, as JSON. Do not run scripts or shell commands, do not open any other file, do not re-read what you wrote.

Output per batch: `{"runs": [{"id", "label", "confidence", "reason"}]}`, one per run, `id` copied exactly. When all batches are done, reply with one line per batch: runs, verbatim / close paraphrase / phrase.
