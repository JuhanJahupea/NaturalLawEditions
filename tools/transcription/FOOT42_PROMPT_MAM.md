# The marks of the footnotes in the Meditations of Marcus Aurelius, Glasgow 1742

Hutcheson and Moor's translation of the *Meditations* was printed in Glasgow in 1742. Its footnotes are marked with signs: *, †, ‡, §, ||, ¶, sometimes doubled (**, ††), and in the Maxims with letters. The modern edition replaced them with marks of its own. You read the marks 1742 prints.

## Input

A JSON file with `items`. Each item has:
- `key` and `page` (the 1742 page);
- `image`: a crop of the foot of that 1742 page, with its footnotes, under a red label. Some crops show a few lines of text above the notes; some images are the whole page.
- `notes`: the first words of each footnote whose call is on that page, in the order of the calls in the text (the modern edition's spelling and punctuation).

## Task

Open the image with the Read tool. For each entry of `notes`, find the footnote that begins with those words, and give the mark printed before it. Two or three short notes may share one line.

- Give the mark as printed: *, †, ‡, §, ||, ¶, **, ††, a letter, or a figure. A dagger (†) and a double dagger (‡) differ by the second cross bar: look closely. The OCR of these films often reads † as + and § as $.
- If a note is not in the image (it may be printed on the next page), give "" for it and say so in `note`.
- Notes in the image that are not in `notes` (the end of a note from the page before): leave them out.

## Output

Write one JSON file to the output path, with the Write tool, once:

{"marks": [{"key": "f100", "marks": ["*", "†"], "note": ""}]}

- `marks`: one mark for each entry of `notes`, in the same order.
- `note`: short, or "".

Do every item, in order. Do not run scripts, do not open other files, do not read your output again. When done, reply with one line: "<file name>: <n> items, <n> notes not found".
