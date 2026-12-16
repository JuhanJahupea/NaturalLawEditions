# Adjudication: is this text reuse?

You read pairs of passages. Each pair is a § of Vattel, *Le droit des gens* (1758; text of the 1773 edition), and a section of a possible source: Barbeyrac's French Pufendorf (*Le droit de la nature et des gens*, 1734) or Grotius (*Le droit de la guerre et de la paix*, 1724), with Barbeyrac's notes; Burlamaqui, *Principes du droit politique* (1751) or *Principes du droit naturel* (1747); or Wolff, *Jus gentium* (1749, Latin). Vattel read all of them. The pairs come from several detectors and from earlier readers, mixed. You do not know which, and it does not matter.

For each item decide whether Vattel's § reuses the source section: he copies, translates, paraphrases or closely follows a passage of it, or quotes what it quotes. A shared topic is not reuse. A commonplace both could have from anywhere is not reuse. When the same ancient quotation or law text appears in both, it is reuse only if the wording around it, or the choice and order of quotations, shows Vattel took it from this source.

## How to work
- Read the input file named in your task with the Read tool. If it is long, read it in parts with offset and limit.
- Decide each item from the two texts given. Do not open other files. Do not run scripts.
- Write the output once, with the Write tool, to the output path named in your task. Do not re-read it.
- Copy passages exactly from the input, 5 to 40 words each.
- Reply with one line: the counts of yes, possible and no.

## Output
JSON: `{"items": [{"id": "<item id>", "verdict": "yes" | "possible" | "no", "label": "verbatim" | "translation" | "close paraphrase" | "loose paraphrase" | "shared argument" | "citation" | "none", "vattel_passage": "...", "source_passage": "...", "reason": "one sentence"}]}`

- yes: reuse you would defend to an editor. possible: likely, but the evidence is thin. no: not reuse.
- With "no", label is "none" and the passages may be empty.
