# Filmer's *Patriarcha*: the edition of 1685 against the text of 1680

The edition's text is the first edition of *Patriarcha* (London: Walter Davis, 1680). In 1685 Edmund Bohun published a second edition, "corrected according to the Original Manuscript". He says the 1680 edition was printed from an imperfect copy, with passages left out and others put in, and he leaves out its marginal quotations. You read the 1685 pages against the 1680 text and list where 1685 differs in substance.

## Input (plain text, path given)

The 1680 text of the units the batch covers, each unit marked [[id]] (" / " is a paragraph break; its side title and marginal notes are given); then LEAF lines: the paths of the 1685 page images, in the order of the text. The 1685 leaves may begin or end in the middle of a unit, and the units given may run a little before and after them.

## What to list

Read each 1685 page with the Read tool and follow it in the 1680 text. List each difference of substance:
- `changed`: 1685 has other words for a 1680 word or passage (a different word, a different name or number, a phrase recast, a sentence reordered).
- `dropped`: a 1680 word, phrase, sentence or marginal note that 1685 does not have.
- `added`: words, sentences or whole paragraphs in 1685 that 1680 does not have. Transcribe the added words in full, however long.
- `note added`: a note or a reference in the 1685 margin or foot that 1680 does not have.

Do not list: spelling (Iudge/Judge, -our/-or, doubled letters, u/v, i/j), capitals, italics, stops (commas, colons), hyphens, abbreviations (&/and, Mr/Master), numerals written in words or figures with the same number, line and page breaks, the running heads, catchwords and page numbers, and the section numbers in brackets. Do not list the 1680 marginal quotations that 1685 leaves out as one difference each: list once, on the first page where you see it, that 1685 prints no side titles or marginal quotations, if so.

## Each item

- `unit`: the [[id]] of the 1680 unit where the difference falls.
- `type`: `changed`, `dropped`, `added` or `note added`.
- `passage_1680` (with `changed` and `dropped`): the 1680 words that 1685 changes or drops, copied exactly, character for character, from the 1680 text of the input, long enough to occur once in the unit (at least four words; add words around it if needed). Never span a " / ".
- `before_1680` (with `added` and `note added`): the 1680 words right before the place where 1685 adds, copied exactly, at least six words, occurring once in the unit; never spanning a " / ".
- `reading_1685`: the 1685 words, as printed (long s as s), for `changed`, `added` and `note added`. For `changed`, the 1685 words for the whole of `passage_1680`.
- `page1685`: the 1685 page number printed on the page, if legible.
- `note`: one short sentence where it helps (what the change does, or a doubtful reading).

Where 1685 recasts a long stretch, give one `changed` item for the stretch rather than many small ones. Where you cannot read a stretch of the image, say so in a `note` on the nearest item, or as an item with `type` `unreadable` and `before_1680`.

## How to work

Your message lists the batches: for each, an input file `<dir>/in/eNNN.txt` and an output file. For each batch: read the input file with the Read tool (in parts with offset and limit if it is long), open each LEAF image with the Read tool, compare, and write the output file once with the Write tool, as JSON. Do not run scripts or shell commands, do not open any other file, do not re-read what you wrote. Copy every 1680 passage character for character from the input file: the merge script places it in the text and rejects what it cannot find.

Output per batch: `{"leaves": [{"leaf", "page1685", "changes": [{"unit", "type", "passage_1680", "before_1680", "reading_1685", "page1685", "note"}]}]}`, one entry per LEAF, `leaf` the number given in the LEAF line, `changes` empty where the page has none. When all batches are done, reply with one line per batch: leaves, changes by type.
