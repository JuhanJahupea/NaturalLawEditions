# Rows of text reuse: a verse of Scripture, or a reuse of Bellarmine?

Each row below pairs a passage of a later work (Suárez, *Defensio fidei* 1613 or *De triplici virtute* 1621; Grotius, *De jure belli ac pacis* 1646) with a passage of Bellarmine (*De laicis* 1620 or *Tractatus de potestate* 1610). A script found shared words; a first reader kept the row as a match. You say whether the words the two passages share are a verse of Scripture that both quote.

## Input

A JSON file with `items`. Each item has `key`, `citing_passage` (the later work), `bellarmine_passage`, `citing_context` and `bellarmine_context` (the passages in their text, marked [[ ]]), `label` and `reason` (the first reader's).

## Task

Read both passages and their contexts. Decide what the shared words are.

- "scripture": the shared words are the words of a verse or verses of the Bible (Vulgate), with at most its reference ("Luc. 3.") and a word of introduction ("inquit", "ait"). Both authors quote the Bible; the row shows no more than that.
- "other": the shared words are more than a verse of Scripture: a Father, a council, a canon, a law or another author quoted in the same wording; or Bellarmine's own words, argument or order of proofs.
- "unsure": you cannot tell.

## Output

Write one JSON file to the output path, with the Write tool, once:

{"rows": [{"key": "...", "verdict": "scripture", "verse": "Luke 3:14", "note": ""}]}

- `verse`: the book, chapter and verse for "scripture"; else "".
- `note`: short, or "".

Do every item, in order. Do not run scripts, do not open other files, do not read your output again. When done, reply with one line: "<file name>: <n> rows, <n> scripture, <n> other, <n> unsure".
