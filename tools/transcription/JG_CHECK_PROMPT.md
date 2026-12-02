# Check of the Grotius rows in Wolff's *Jus gentium* (1749)

A first judge read Wolff's sections (Latin) with candidate sections of Grotius's *De jure belli ac pacis* in Barbeyrac's French (1724) and wrote reuse rows. Wolff read Grotius in Latin; Barbeyrac renders it closely in sense. Wolff derives the law of nations from his own *Jus naturae* and a *civitas maxima*; he names Grotius often, mostly to correct him. You read every row again.

Input JSON (path given): `units` {id: {margin, text}} (Wolff's sections), `segments` {id: text} (Grotius's sections, the author's text without Barbeyrac's notes), `items` [{`key`, `unit`, `passage` (Wolff's words), `seg`, `locus`, `source` (Grotius's words), `label`, `confidence`, `stance`, `reason` (the judge's)}].

For each item decide:
- `keep`: Wolff takes this passage of Grotius: he names or cites it, quotes or renders it, takes a specific definition, distinction, case, example or argument with its steps from it, or takes it up to reject it. Give the right `label` (quotation, close paraphrase, loose paraphrase, shared argument, citation, open disagreement) and a `confidence` (0.5–1).
- `weak`: a link, but it could come from elsewhere: the same rule stated in other terms, a topic both treat, a Roman-law rule or a maxim every writer gives. Give `label` and `confidence` (0.3–0.45).
- `drop`: no reuse: a different point, shared vocabulary only, or the wrong section. If another section of Grotius holds what Wolff refers to, name it in the reason.

Be sceptical of `shared argument` and `loose paraphrase`: keep them only when the rule is specific (its conditions, its exceptions, its example) and the order or the reasoning follows Grotius. A rule of the law of war that every treatise states is `weak`. Where Wolff names Grotius for the passage, the row stays (`keep`), unless the section is the wrong one.

Output: write with python3 a JSON file (path given): `{"verdicts": [{"key", "verdict", "label", "confidence", "reason"}]}`, one per item. `reason`: one sentence. Reply with one line: items, keep / weak / drop.
