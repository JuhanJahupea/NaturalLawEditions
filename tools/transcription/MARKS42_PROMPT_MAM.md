# Note marks and the advertisement in the Meditations of Marcus Aurelius, Glasgow 1742

Hutcheson and Moor's translation of the *Meditations* was printed in Glasgow in 1742. Its footnotes are marked with signs: *, †, ‡, §, ||, ¶, sometimes doubled (**, ††), and in the Maxims with letters. The modern edition replaced them with marks of its own. You read the marks 1742 prints on some pages, and copy the printer's advertisement on the last leaf.

## Input

A JSON file with:
- `pages`: items with `key`, `page` (the 1742 page), `image` (the whole page) and `notes`: the footnotes whose call is on that page, in the order of the calls in the text, each with `article` (book and article, as "VII.73") and `first` (its first words, in the modern edition's spelling).
- `advertisement`: `key` and `image` (the last leaf of the book).

## Task for the pages

Open each image with the Read tool.

- `calls`: the marks of the note calls in the text of the page, in the order they stand in the text.
- `marks`: for each entry of `notes`, the mark printed before that footnote at the foot of the page, in the order of `notes`.
- Give each mark as printed: *, †, ‡, §, ||, ¶, **, ††, a letter, or a figure. A dagger (†) and a double dagger (‡) differ by the second cross bar: look closely.
- If a note is not on the page, give "" for it and say so in `note`. Leave out notes at the foot that continue from the page before.

## Task for the advertisement

Copy the whole text of the leaf exactly as printed: letters, spelling, capitals, punctuation. Long s as s. Mark italics with <i> and </i>. Put " / " where a line ends, and | where a word is divided at a line end. Leave out a library stamp, a catchword or a signature, and say in `note` if there is a catchword or signature.

## Output

Write one JSON file to the output path, with the Write tool, once:

{"pages": [{"key": "p100", "calls": ["*", "†"], "marks": ["*", "†"], "note": ""}], "advertisement": {"reads": "the text", "note": ""}}

Do every item, in order. Do not run scripts, do not open other files, do not read your output again. When done, reply with one line: "<file name>: <n> pages, advertisement done".
