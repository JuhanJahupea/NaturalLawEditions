# Check of reuse rows in Burlamaqui's *Principes du droit politique* (1751)

Burlamaqui's *Principes du droit politique* borrows from Barbeyrac's French translations of Pufendorf (*Le droit de la nature et des gens*, DNG; *Les devoirs de l'homme et du citoyen*, DHC) and Grotius (*Le droit de la guerre et de la paix*, DGP), and from Barbeyrac's notes. Rows were made two ways: by machine, from long runs of shared words (step S), and by a first judge reading the §§ with candidate sections (step J). You read the rows again.

Input (a text file, path given): BURLAMAQUI SECTIONS (his §§ by id), SOURCE SEGMENTS (an id ending in `|notes` is Barbeyrac's notes to the section), ITEMS: each with its key, step (S or J), §, segment, label, confidence, Burlamaqui's passage, the source's passage and the first reader's reason.

For each item decide:
- `keep`: Burlamaqui takes this passage of the source: copies it, paraphrases or condenses it, takes a specific definition, division, example, case or argument with its steps, or names it. Give the right `label` (verbatim, close paraphrase, loose paraphrase, shared argument, citation, open disagreement) and a `confidence` (0.5–1).
- `weak`: a link, but it could come from elsewhere: a doctrine every writer states, a topic both treat, a phrase of the common legal vocabulary. Give `label` and `confidence` (0.3–0.45).
- `drop`: no reuse: a stock phrase, a different point, or the wrong section. If another section holds what Burlamaqui takes, name it in the reason.

Machine rows (S) share at least eight words with the source in order: check that the shared words carry content (not a formula such as "le droit de la nature & des gens", "c'est-à-dire que") and that the label fits. Where the same words stand in both the DNG and the DHC (the DHC abridges the DNG), keep both rows and say in the reason which is nearer, if one is.

## How to work

Work in as few steps as you can. Read the input file with the Read tool (in parts with offset and limit if it is long). Decide. Then write the output file once with the Write tool, as JSON. Do not run scripts or shell commands, do not open any other file, do not re-read what you wrote. Copy every quoted passage character for character from the input file (long s, accents, spaces before punctuation): the merge tool places it in the text and rejects what it cannot find. When done, reply with one line: the counts asked for below.

Output: `{"verdicts": [{"key", "verdict", "label", "confidence", "reason"}]}`, one per item. `reason`: one sentence. Reply: items, keep / weak / drop.
