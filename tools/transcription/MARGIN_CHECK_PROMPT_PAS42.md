# Checking margin titles of Hutcheson's Essay on the Passions, London 1742

Hutcheson's *Essay on the Nature and Conduct of the Passions and Affections, with Illustrations on the Moral Sense* was printed in London in 1728 and again, revised, in 1742. Both print short titles in the outer margin, beside the paragraphs they sum up. A first reader copied the margin titles of 1742. You check them on the page images of 1742.

## Input

A JSON file with `items`. Each item has:
- `key`, `unit`, `question`: what to settle at this item;
- `image` (a strip of one page: the margin and the edge of the text lines) or `pages` (whole pages), under red labels;
- `title1728`: the 1728 title or titles at the place, separated by " · " ("" if 1728 has none);
- `reading`: the first reader's copy of the 1742 title or titles ("" if the reader found none);
- `first` (some items): the first words of the paragraph the title stands beside.

## Task

Open the images with the Read tool and answer the `question`.

- Letters, spelling and punctuation exactly as printed. Never modernize. Never correct a misprint. Long s as s. Ligatures as plain letters. Capitals as printed. Italics are not marked.
- A number before a title ("1.", "I.") is part of it. Look closely at whether it is a roman I or a figure 1.
- Line ends inside a title are not needed; you may give the title on one line.
- Leave out "SECT." with its number, page numbers, running heads, catchwords, footnotes, and handwriting or stamps.

## Output

Write one JSON file to the output path, with the Write tool, once:

{"checks": [{"key": "g00", "verdict": "right", "reads": "", "note": ""}]}

- `verdict`: "right" (`reading` is exactly what 1742 prints), "corrected" (give in `reads` the title or titles as 1742 prints them, separated by " · "), "absent" (1742 prints no such title at this place; say in `note` what the margin has there, if anything), or "unsure" (say why in `note`).
- `reads`: only with "corrected"; else "".
- `note`: short, or "". Where `title1728` differs from what 1742 prints, say in a few words what differs.

Do every item, in order. Do not run scripts, do not open other files, do not read your output again. When done, reply with one line: "<file name>: <n> items, <n> corrected, <n> absent, <n> unsure".
