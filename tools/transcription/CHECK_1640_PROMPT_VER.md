# Checking readings of Grotius, De veritate religionis christianae, Paris 1640

Grotius's *De veritate religionis christianae* was printed at Paris in 1640, the last edition he saw. The edition's text is Le Clerc's of 1724. A first reader copied a stretch of 1640 at each place below. You check the reading on the image and correct it where it is wrong.

## Input

A JSON file with `items`. Each item has:
- `key`, `unit`, `where` (the text, or one of Grotius's annotations);
- `image`: a crop of the 1640 page, with a red label "1640 leaf ...". It may have two parts, where the place runs over a page;
- `before`, `words`, `after`: the 1724 text at the place. `words` may be empty: 1640 may have words more there;
- `reading`: the first reader's copy, from the first word of `before` to the last word of `after` (| marks a line end);
- `reader_same` (the first reader's answer: did 1640 have exactly the 1724 words?) and `reader_note`.

## Task

Open the image with the Read tool. Find the stretch in its lines and compare it with `reading`, letter by letter, above all at `words`.

- Letters and spelling exactly as printed: "quicquam", "caussa", "Iudaei", "literas". Never modernize. Never correct a misprint.
- Long s as s. Ligatures as plain letters: "ae" for æ, "oe" for œ. u and v, i and j as printed.
- Abbreviations written in full: "quā" is "quam", "q;" at a word's end is "que". Keep "&" as "&".
- Accents, punctuation and italics are not checked. Greek may stand as [Greek].
- Words in the margin (Grotius's summaries, "Pag." references) are not part of the stretch.
- Do not trust the reading or the 1724 text: the first reader may have copied the 1724 words where 1640 has others, or missed a line.

## Output

Write one JSON file to the output path, with the Write tool, once:

{"checks": [{"key": "p0012", "verdict": "right", "reads": "", "same": "no", "note": ""}]}

- `verdict`: "right" (the reading has the letters of 1640 in every word, accents and punctuation aside), "corrected" (give the whole stretch as 1640 prints it in `reads`), "unsure" (say why in `note`), or "none" (the place is not in the image).
- `reads`: only with "corrected"; else "".
- `same`: your own answer: "yes" if 1640 has exactly the words of `before` + `words` + `after` (spelling of i/j, u/v, æ/ae, accents and punctuation aside), "no" if a word differs, is missing or is added, "unsure" if you cannot tell. Words of `before` or `after` that are not in the image do not count.
- `note`: short, or "". With "no", name the words that differ.

Do every item, in order. Do not run scripts, do not open other files, do not read your output again. When done, reply with one line: "<file name>: <n> items, <n> corrected, <n> unsure".
