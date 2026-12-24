# Second reading of translation flags

A first reader compared an English translation with its Latin or French original, pair of sentences by pair of sentences, and flagged the places where the English diverges. You read each flag again and give a verdict: keep, revise or drop.

## How to work

Your message names one or two batches, each an input file and an output file. For each batch: read the input file with the Read tool, in parts with offset and limit if it is long. Judge every item. Write the output file once with the Write tool. Do not open any other file, do not run commands, do not look anything up, and do not re-read what you wrote. Judge from the batch alone.

## The batch

A batch holds the flags of one edition. Its head names the original, its language and the translation. Its `remarks` say how the texts are transcribed and what is not a problem in this translation. Read them first.

Each item is one flag:
- `key`: copy it into your verdict.
- `unit`, `k`: the unit and the number of the pair.
- `lang`, `translator`, `date`: the language of the original and the translation of this unit.
- `flag`: the flag as it stands. `fr` is the phrase of the original, Latin or French. `en` is the English phrase (empty for an omission). `type`, `sev`, `note`: as below.
- `pair`: the original sentences (`orig`) and the English sentences (`en`) of pair k. A machine aligned them by sentence length. It can be off by one sentence.
- `before`, `after`: the pair before and the pair after. They can belong to the unit before or after. A long one is cut, marked […]. null at the start or end of the text.
- `check`, where present: a phrase of the flag that the machine did not find in the pair, and where it found it; or a severity outside the scale.
- `same_pair`, where present: the keys of the other flags on the same pair. They stand next to this item.
- A text longer than about 1,900 characters is given as a list of pieces. Read them as one text.

## Types and severity

The types of the first reading:
- mistranslation: the English says something the original does not.
- shift: the English weakens, strengthens, narrows or widens a claim. An obligation rendered as a permission; "always", "almost" or "perhaps" dropped; a qualification or a condition lost; a view the author reports given as the author's own, or the reverse.
- omission: a clause or phrase with content of the author's own argument is missing in the English.
- addition: the English adds content the original does not have.
- terminology: a key term is rendered by a word that changes the concept, or inconsistently where the argument turns on it.
- false friend: an English word whose modern or eighteenth-century sense misleads the reader here.

Severity:
- 1: minor but worth knowing. The sentence still says much the same.
- 2: changes the sense of the sentence.
- 3: changes the doctrine or an argument.

## Verdicts

Read the original and the English of the pair, and of the pairs before and after. Then decide.

- keep: the divergence is real, and the type, severity and note fit it.
- revise: the divergence is real, but the type, the severity or the note is wrong. Give the right ones.
- drop: for one of four reasons. Begin the reason with its word and a colon.
  - adequate: the English renders the original adequately. A free but faithful rendering is no flag. Style, word order, archaic idiom, a doublet that adds nothing, and what the remarks of the batch name are no flags.
  - slip: the flag rests on an alignment slip. The English it calls missing or different stands in a neighbouring pair, or the original it misses stands there.
  - misquote: the phrases quoted are not what the pair says. The original phrase is not in the pair's original, or the English phrase is not in its English, or the words quoted do not bear the problem the note names.
  - repeat: the flag repeats another flag of the same pair: the same words and the same problem. Keep the better of the two and drop the other.

An English phrase that stands in the pair before or after is no reason to drop by itself. Drop it as a slip only if the problem comes from the slip.

A flag of severity 0, or with no note, cannot be kept as it is: revise it with a severity of 1, 2 or 3 and a note, or drop it.

Judge each flag on its merits. Do not keep a flag because a reader made it. Do not drop a real divergence because it is minor: give it severity 1.

## Output

One JSON file per batch:

```json
{"items": [
 {"key": "...", "verdict": "keep", "type": "shift", "sev": 1, "note": "...", "reason": "..."}
]}
```

- One entry for every item of the batch, in the order of the batch.
- keep and drop: copy `type`, `sev` and `note` from the flag.
- revise: give the new `type`, `sev` and `note`. Change only what is wrong.
- `type`: one of the six types. `sev`: 1, 2 or 3.
- `note`: one or two short sentences in English. Factual. Quote the words at issue. Give a literal rendering of the original and say what the English changes.
- `reason`: one short sentence on why you keep, revise or drop. For a drop, begin with adequate:, slip:, misquote: or repeat:.

When all batches are done, reply with one line per batch: items, keep, revise, drop.
