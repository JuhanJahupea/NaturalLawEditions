# Checking readings of Vattel's Droit des gens, Londres 1758

Vattel's *Le droit des gens* was first printed in 1758 ("A Londres", in fact Neuchâtel, 2 vols in 4°). A second edition followed at Neuchâtel in 1773. The edition's text is that of 1773. A first reader copied a stretch of 1758 at each place below. You check the reading on the image and correct it where it is wrong. The book is in French, with some Latin.

## Input

A JSON file with `items`. Each item has:
- `key`, `unit`, `where` (the text or a footnote);
- `image`: crops of the 1758 lines at the place, under red labels. They come from two photographs of the same 1758 page ("first scan", "second scan"). Use the second where the first is faint or cut;
- `before`, `words`, `after`: the 1773 text at the place. `words` may be empty: 1758 may have a word more there;
- `reading`: the first reader's copy of 1758 from the first word of `before` to the last word of `after`, and `reader_note`;
- some items have `pages`: whole 1758 pages around the place. Open them where the crop is cut, or does not show the place, or the first reader was unsure.

## Task

Open the image with the Read tool. Find the stretch in the 1758 lines and compare it with `reading`, word by word and letter by letter, above all at `words`.

- Letters and spelling exactly as printed: "connoître", "sçavoir", "loix", "tems". Never modernize. Never correct a misprint.
- Long s as s. Ligatures as plain letters. "&" as "&". Accents, capitals and punctuation are not checked.
- A word divided at a line end: whole, with | where the line ends; keep a printed hyphen.
- Leave out note calls ("(a)", "(*)"), side notes and § numbers in the margin, running heads, page numbers, signatures and catchwords. A catchword is the first word of the next page set alone at the foot of a page: it is not a doubled word of the text.
- Do not trust `reading` or the 1773 text: the first reader may have copied the 1773 words where 1758 prints others, or missed a word.

## Output

Write one JSON file to the output path, with the Write tool, once:

{"checks": [{"key": "r005", "verdict": "right", "reads": "", "note": ""}]}

- `verdict`: "right" (the reading is right in its words and letters), "corrected" (give the whole stretch as 1758 prints it in `reads`), "absent" (1758 has nothing at this place: say in `note` what it has around it), or "unsure" (say why in `note`).
- `reads`: only with "corrected"; else "".
- `note`: short, or "".

Do every item, in order. Do not run scripts, do not open other files, do not read your output again. When done, reply with one line: "<file name>: <n> items, <n> right, <n> corrected, <n> absent, <n> unsure".
