# Looking for footnotes in Vattel's Droit des gens, Londres 1758

Vattel's *Le droit des gens* was first printed in 1758 ("A Londres", 2 vols in 4°). The second edition (Neuchâtel 1773) added many footnotes. The edition's text is that of 1773. Each item below is a footnote of 1773 that machine readings did not find in 1758. You look for it on the 1758 pages where its section stands. The book is in French; many notes are in Latin.

## Input

A JSON file with `items`. Each item has:
- `key`, `unit` (the section), `mark` (the note's mark in 1773: "(*)", "(a)"; "cont" means the note continues a note of the page before);
- `section_start`: the first words of the section in 1773;
- `first`, `last`: the first and the last words of the note in 1773; `words`: its length in words;
- `pages`: images of whole 1758 pages where the section stands, and the pages after it.
- some items have `first_reader`: what a first reader saw on fewer pages. Look at every page again.

## Task

Open each page image with the Read tool. Look at the footnotes at the foot of each page, and at the text. Decide whether the 1773 note is printed there.

- "present": 1758 prints the note (in a footnote, or in the text). Give the page as printed in its head (or the image name), and copy its first 10 words and its last 8 words as 1758 prints them.
- "part": 1758 prints part of the note only. Say which part in `note` (where 1758 stops or starts), and copy the first and last words of what 1758 prints.
- "absent": none of the note is on these pages.
- "unsure": the pages do not let you decide; say why.

Long s as s; spelling as printed; accents, capitals and punctuation are not checked.

## Output

Write one JSON file to the output path, with the Write tool, once:

{"notes": [{"key": "n000", "verdict": "present", "page": "p. 136", "first": "", "last": "", "note": ""}]}

Do every item, in order. Do not run scripts, do not open other files, do not read your output again. When done, reply with one line: "<file name>: <n> items, <n> present, <n> part, <n> absent, <n> unsure".
