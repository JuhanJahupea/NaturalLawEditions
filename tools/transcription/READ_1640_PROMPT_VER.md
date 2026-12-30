# Reading places in Grotius, De veritate religionis christianae, Paris 1640

Grotius's *De veritate religionis christianae* was printed at Paris in 1640, the last edition he saw. The edition's text is Le Clerc's of 1724. At each place below, the OCR of 1640 reads something other than 1724. The OCR is often wrong. You read what 1640 prints.

## Input

A JSON file with `items`. Each item has:
- `key`, `unit`, `where` (the text, or one of Grotius's annotations);
- `image`: a crop of the 1640 page, with a red label "1640 leaf ...". It may have two parts, where the place runs over a page;
- `before`, `words`, `after`: the 1724 text at the place. `words` may be empty: 1640 may have words more there.

## Task

Open the image with the Read tool. Find `before` and `after` in its lines. Copy the stretch from the first word of `before` to the last word of `after`, exactly as 1640 has it.

- Letters and spelling exactly as printed: "quicquam", "caussa", "Iudaei", "sæculum". Never modernize. Never correct a misprint.
- Long s as s. Ligatures as plain letters: "ae" for æ, "oe" for œ, "ct", "st" as two letters. u and v, i and j as printed.
- Accents (à, verò, quàm) may be left out: they are not checked.
- Abbreviations: write the word in full. A stroke over a vowel for m or n: "quā" is "quam", "nullū" is "nullum". "q;" at a word's end is "que", "b;" is "bus". Keep "&" as "&".
- A word divided at a line end: write it whole and put | where the line ends ("pa-|rum"). Keep the hyphen if one is printed.
- Punctuation as printed, but it is not checked. Italics are not marked. Greek: write [Greek] for it.
- Words in the margin (Grotius's summaries, "Pag." references) are not part of the stretch: leave them out.
- 1640 may differ by many words: copy what it prints, however long, as far as the last word of `after`. If `after` is not there, stop where the words agree with the 1724 text again, and say so in `note`.
- If the place is not in the image, or a word cannot be read, say so in `note`, and give what you can read with [?] for an unreadable letter.

## Output

Write one JSON file to the output path, with the Write tool, once:

{"readings": [{"key": "p0012", "reads": "the stretch as 1640 prints it", "same": "no", "note": ""}]}

- `reads`: the stretch as 1640 has it; "" if the place is not in the image.
- `same`: "yes" if 1640 has exactly the words of `before` + `words` + `after` (spelling of i/j, u/v, æ/ae, accents and punctuation aside), "no" if a word differs, is missing or is added, "unsure" if you cannot tell.
- `note`: short, or "".

Do every item, in order. Do not run scripts, do not open other files, do not read your output again. When done, reply with one line: "<file name>: <n> items, <n> differ, <n> unsure".
