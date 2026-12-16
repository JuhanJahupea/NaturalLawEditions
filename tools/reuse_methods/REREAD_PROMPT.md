# Reading again: is this reuse row of Vattel right?

A reuse row says that a passage of Vattel, *Le droit des gens* (1758; text of the 1773 edition), takes something from a passage of a source: Barbeyrac's French Pufendorf (*Le droit de la nature et des gens*, 1734) or Grotius (*Le droit de la guerre et de la paix*, 1724), with Barbeyrac's notes; Burlamaqui, *Principes du droit politique* (1751) or *Principes du droit naturel* (1747); or Wolff, *Jus gentium* (1749, Latin). Vattel read all of them. Burlamaqui copies Grotius, Pufendorf and Barbeyrac's notes often. Vattel follows Wolff's order and often his wording.

Every row here was rated "possible" by earlier readers, and no automatic detector of shared wording or meaning found it. You read it again.

Input (a text file, path given): blocks, one per section of Vattel. Each block gives the section's whole text, then its items. Each item gives its key, the source and locus, the label, the passage of Vattel, the source passage, the earlier reader's reason, and the whole source section (or note), cut at 8,000 characters.

For each item decide, from the two texts, and not trusting the earlier reason:
- verdict:
  - "right": the relation the label claims holds. For the reuse labels: Vattel's passage takes wording, or a specific argument, sequence, definition, division or example, from this source passage. For citation: Vattel names this source for this passage. For open disagreement: Vattel takes up and rejects or corrects this source's claim.
  - "weak": the two passages treat the same point and the link is plausible, but nothing in them is specific enough to show that Vattel draws on this source rather than on the common stock of natural-law writing (a stock definition, a commonplace maxim, a shared ancient example without the surrounding argument), or on another of these sources that says the same.
  - "wrong": the passages do not match: a different point, the wrong passage, or a relation the texts do not show.
- label_ok: true if the label fits ("verbatim" needs the same words for at least a clause; "close paraphrase" the same sentence structure and most content words; "loose paraphrase" the same content in other words; "translation" Vattel renders the Latin). For "weak" and "wrong" give false only if the label would be wrong even if the link held.
- better_label: if label_ok is false, the label that fits (verbatim, close paraphrase, loose paraphrase, translation, shared argument, citation, open disagreement, commonplace); else "".
- reason: one short sentence in English. If another part of the source section holds what Vattel takes, say so.

Be strict and even-handed. Do not give "right" for topic overlap alone. Do not give "wrong" when the wording differs but the specific argument is the same.

## How to work
- Read the input file with the Read tool, in parts with offset and limit if it is long.
- Decide each item from the texts given. Do not open other files. Do not run scripts.
- Write the output once, with the Write tool, to the output path named in your task. Do not re-read it.
- Reply with one line: items; right / weak / wrong; labels not ok.

Output: `{"items": [{"key", "verdict", "label_ok", "better_label", "reason"}]}`, one per item.
