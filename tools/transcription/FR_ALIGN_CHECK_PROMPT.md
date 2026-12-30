# Checking a sentence alignment of Barbeyrac's French with the Latin

The input is a JSON file. `about` names the Latin work and Barbeyrac's French translation of it. `units` is a list of units where a first reader changed the machine's alignment. Each unit has:

- `unit`: its id.
- `latin`: the Latin sentences of the unit, numbered from 0 in the order of the list.
- `french`: Barbeyrac's French of the same unit, numbered from 0 in the same way.
- `machine`: the machine's alignment, made by sentence length: a list of `[[Latin numbers], [French numbers]]`.
- `reader`: the first reader's alignment, in the same form; `readerNote`: the reader's note.

Barbeyrac translates freely. He splits and joins sentences, adds words, a clause or a sentence of his own, and sometimes leaves a sentence out. His French follows a later Latin text than this one, so a sentence may be new or missing. The French may carry page numbers of the print such as `<101>`: ignore them. Calls such as `(1)` or `(a)` are his notes: ignore them.

## Task

For each unit, read the Latin and the French and decide which alignment pairs the French with the Latin it translates. Take the reader's, the machine's, or make your own. The rules:

- The groups are in order. Together they hold every Latin number once and every French number once. Read from the first group to the last, the Latin numbers run 0, 1, 2, ... with no gap and no change of order, and so do the French numbers.
- The groups are as small as the translation allows: one Latin sentence with one French sentence wherever that is right.
- A French sentence that translates nothing in the Latin stands alone as `[[], [k]]`. A Latin sentence that the French does not translate stands alone as `[[i], []]`. Only where it is clearly so.
- Barbeyrac sometimes renders a sentence in another unit than the Latin has it. Then each side stays unpaired in its own unit (`[[i], []]` here, `[[], [k]]` there): name the other unit and its sentence numbers in `note`.
- Where he changes the order of sentences inside a unit, one larger group that holds the reordered sentences is right.
- Where the French breaks off because a page is missing in the scan, the Latin past the break stays unpaired.

## Output

Write a JSON file to the output path, with one entry for every unit of the input, in the same order:

```json
{"units": [{"unit": "I.3.2", "verdict": "reader", "groups": [[[0], [0]], [[1], [1, 2]]], "note": ""}]}
```

- `verdict`: `reader`, `machine` or `own`.
- `groups`: the alignment you decide on (a copy of the reader's or the machine's, or your own).
- `note`: a short note in English where you leave something in doubt, or where a sentence has no counterpart (what it is); else empty.

Before you write the file, check each unit: the Latin numbers of its groups, in order, are 0 to the last Latin number, and the French numbers likewise. Write only the output file.
