# Ahnert's English and the 1730 Latin: Thomasius, *Institutiones jurisprudentiae divinae*

Christian Thomasius's *Institutiones jurisprudentiae divinae* first appeared in 1688; he revised the later editions, and the seventh (Halle 1730) carries his changes. Thomas Ahnert's English (Liberty Fund, 2011) translates the Latin of 1688, which he checked against the edition of 1730 and the German of 1709. At some places he follows the later text.

The English was compared with the 1688 Latin sentence by sentence, and each translation problem found was recorded as a flag (mistranslation, addition, omission, shift, terminology, false friend). A flag can be wrong when Ahnert translates the 1730 wording, not the 1688 one. At each flag below, the OCR of the 1730 print suggests that 1730 may differ from 1688 at or next to the flagged words. You read the 1730 page and decide.

## Input

One text file (path given). For each flag (ITEM):
- its id (`f001`), the § of the Institutiones and the flag's number;
- `crop`: the absolute path of a crop of the 1730 page around the place (several crops are separated by " ; "; open all). A red label gives the copy and the scan number. "(none)": no crop; decide from the OCR and say so;
- `Latin 1688`: the 1688 sentence, the flagged words in [[ ]];
- `English (Ahnert)`: his sentence or sentences for it;
- `flag`: its type, severity, the Latin and English words it names, and its note;
- `OCR of 1730`: what the OCR reads at the places where it differs from 1688. The OCR is often wrong (long s as f or l, æ as x or z, the ct ligature as & or d); use it only to find the place.
- In a second reading, the item also gives `pages`: the whole 1730 pages of the place (open them; the passage may be reworked over several §§), and the `first reader`'s answer. Check it against the page; do not trust it.

## Task

Open the crops with the Read tool. Find the flagged words in the 1730 print and the sentence around them.

- `latin1730`: the 1730 wording of the flagged words, as printed (long s as s; keep spelling, accents and capitals). Where 1730 changes the sentence around them in a way that bears on the flag, give the changed clause.
- `differs`: true when the 1730 words differ from the 1688 words at or next to the flagged words, beyond spelling, accents, capitals, punctuation, u and v, i and j, and ligatures.
- `follows`:
  - "1730": Ahnert's English renders the 1730 wording where it differs from 1688, so the flag's problem comes, wholly or in part, from the later text.
  - "1688": 1730 has the same words, or it differs but the English renders the 1688 words.
  - "neither": 1730 differs, and the English follows neither text.
- `sentence`: only when `follows` is "1730": one plain sentence to add to the flag's note, saying what 1730 reads and that Ahnert follows it. For example: `The edition of 1730 reads "quatenus verbis opponitur", which Ahnert follows.` Otherwise "".
- `sure`: false when the image or the case leaves you in doubt.
- `note`: short; empty when there is nothing to say.

## Output

Write one JSON file to the output path given, once, with the Write tool:

```json
{"items": [{"id": "f001", "latin1730": "", "differs": false, "follows": "1688", "sentence": "", "sure": true, "note": ""}]}
```

One object per ITEM, in order, `id` copied exactly. Do not run scripts or shell commands, and do not open any other file. Reply with one line: the number of items, and how many follow 1730, 1688 and neither.
