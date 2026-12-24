# Grotius's citations of Cicero and Seneca: find the passage

Grotius, *De iure belli ac pacis* (1646), names Cicero or Seneca in many places. The reuse tables of the edition cover most of them. Your items are the mentions no row covers. For each, decide whether one of the candidate passages is the passage Grotius quotes, paraphrases or points to.

## Input

Your batch file holds items. Each item has:
- ITEM: id, the unit and part (the text, or a note: * an annotation, marg. a marginal citation), the names found, the work named (as the script read it; it may be wrong).
- GROTIUS: Grotius's words around the mention.
- CANDIDATE 1–4: passages of the named work (or of all the author's works) that share words with Grotius's text, with work and locus. The modern text may differ in spelling and wording from Grotius's.

## Task

- A row: one candidate is the passage. Give the candidate's number; passage: Grotius's words that draw on it, copied exactly from GROTIUS (the quotation or paraphrase; for a bare citation, the clause that states what the source says, with the citation); source: the words of the candidate he quotes, paraphrases or points to, copied exactly from the candidate. Keep both short (under 300 characters).
- label: "verbatim" (Grotius quotes the words), "close paraphrase", "loose paraphrase", or "citation" (he names the place or reports its content without its words).
- confidence: 0.9 sure, 0.7 likely, 0.4 possible.
- None: no row. why: "general" (Grotius names the author or the work without a passage, or names Cicero as a person in history), "elder" (Seneca the Elder: Controversiae, Suasoriae), "not found" (the passage is not among the candidates), "other" (for example a lost work known through another author).

## Output

Write one JSON file to the output path with the Write tool, once, at the end:

{"items": [{"id": "m001", "verdict": "row", "cand": 1, "passage": "...", "source": "...", "label": "citation", "confidence": 0.9, "reason": "<one sentence>"},
           {"id": "m002", "verdict": "none", "why": "general", "reason": "<one sentence>"}]}

Do every item in order. Do not run scripts, do not open other files, do not read your output again. When done, reply with one line: "<batch>: <n> items, <n> rows, <n> none".
