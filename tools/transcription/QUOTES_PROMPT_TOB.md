# Quotation marks in Turnbull's *Observations upon Liberal Education* (London 1742)

The edition's text is Moore's (Liberty Fund 2003). Moore says he supplied the quotation marks that Turnbull left open. At each place below the edition has a quotation mark. You read on the 1742 page whether the print has that mark.

## Input

A JSON file with `items`. Each item has `key`, `unit`, `where` ("text" or "note"), `image`, `mark`, `band`, `word`, `before` and `after`.

- `image`: a crop of the 1742 page, five to seven lines. Where `band` is "yes", one word has a light yellow band on it. The band runs on past the word on the side where the mark would stand: before the word for an opening mark, after it for a closing mark. Where `band` is "no", the OCR missed the word: find it by `before` and `after`.
- `mark`: "opening" (“, before `word`) or "closing" (”, after `word`). "opening single" (‘) and "closing single" (’) are single marks: one inverted comma, one raised comma.
- `image2`: some items have it. Then the OCR did not find the place, and `image` and `image2` are the top and the bottom half of the page. Open both and find the place by `before` and `after`.
- `word`: the word the mark stands at. `before` and `after`: the edition's text just before and just after the mark (Moore's text, with long s as s).
- The band is placed by an OCR and can be a word off, or a line off. Find the place by `before` and `after`. A note is set in small type at the foot of the page.

## Task

Open the image with the Read tool. Find the place. Say whether the print has a quotation mark there.

- 1742 prints an opening mark as two raised inverted commas (“) and a closing mark as two raised commas (”). Either may be faint, or look like a smudge, an apostrophe or a comma. Look closely, at the top of the line, between the word and its neighbour.
- A closing mark may stand after a stop: "chain.”". An opening mark may stand before a dash or a bracket.
- A mark repeated at the start of each line of a long quotation is typography. At an opening mark: if the print has no mark at the place itself, give "absent", even when the next lines start with marks, and say "running marks on the next lines" in `note`.
- The other kind of mark at the place counts as present (an opening shape where a closing mark belongs, or the reverse); say so in `note`.
- At a single mark: a double mark at the place counts as present; say "double" in `note`. Where a single and a double mark stand together in the edition ("’”"), say whether the print has a separate single mark beside the double one.
- "present": you see the mark. "absent": the place is clear and has no mark. "unclear": the place is not in the image, or is too faint, stained or cut to tell.

## Output

Write one JSON file to the output path, with the Write tool, once:

{"readings": [{"key": "q005", "mark": "present", "note": ""}]}

- `mark`: "present", "absent" or "unclear".
- `note`: short, or "". Give one where the place is a line or more from the band, where the mark is of the other kind, or where you are unsure.

Do every item, in order. Do not run scripts, do not open other files, do not read your output again. When done, reply with one line: "<file name>: <n> items, <n> present, <n> absent, <n> unclear".
