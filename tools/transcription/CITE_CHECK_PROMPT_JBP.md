# Check: Grotius's citations of Cicero and Seneca, rows a first reader called possible

Grotius, *De iure belli ac pacis* (1646), names Cicero or Seneca in many places. For the mentions no reuse row covers, a first reader chose one of four candidate passages, or none. You check the rows the first reader gave at confidence 0.4 ("possible").

## Input

Your batch file holds items. Each item has:
- ITEM: id, the unit and part (the text, or a note: * an annotation), the names found, the work named (as the script read it; it may be wrong).
- GROTIUS: Grotius's words around the mention.
- CANDIDATE 1–4: passages of the named work (or of all the author's works) that share words with Grotius's text, with work and locus. The modern text may differ in spelling and wording from Grotius's.
- FIRST READING: the first reader's row as JSON: cand, passage (Grotius's words), source (the candidate's words), label, confidence, reason.

## Task

Read Grotius's words and the candidates yourself, then the first reading. Decide whether the chosen candidate is the passage Grotius quotes, paraphrases or points to. Where Grotius names a book, letter or chapter, the candidate's locus must agree with it (Grotius's numbering may differ from the modern one by a little; say so in reason).

- verdict: "confirmed" (the row stands), "revised" (the row is right but its passage, source, label or confidence needs a change; give the whole row), "other" (another candidate is the passage; give the whole row), or "none" (no candidate is the passage).
- With a row: cand, passage (copied exactly from GROTIUS, under 300 characters), source (copied exactly from the candidate, under 300 characters), label ("verbatim", "close paraphrase", "loose paraphrase" or "citation"), confidence (0.9 sure, 0.7 likely, 0.4 possible).
- With "none": why ("general", "not found" or "other").

## Output

Write one JSON file to the output path with the Write tool, once, at the end:

{"items": [{"id": "m013", "verdict": "confirmed", "cand": 1, "passage": "...", "source": "...", "label": "citation", "confidence": 0.7, "reason": "<one sentence>"},
           {"id": "m017", "verdict": "none", "why": "not found", "reason": "<one sentence>"}]}

Do every item in order. Do not run scripts, do not open other files, do not read your output again. When done, reply with one line: "<batch>: <n> items, <n> confirmed, <n> revised, <n> other, <n> none".
