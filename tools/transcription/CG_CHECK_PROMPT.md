# Check citations: does the cited place hold the point?

You read citations found by a script in the works of a collection of natural-law editions. Each item gives:

- the citing work and the citation, with the citing text around it (the citation in `[[ ]]`);
- the cited work, and the cited unit or units the script found for the citation's place (a section of an edition, a law of the Digest or the Codex, an article of the Summa, a section or chapter of Cicero or Seneca, a section of a translation);
- the start of the units next to it;
- sometimes a line PRINTINGS: passages of the cited unit that a later printing added or changed, with the date of the citing work.

For each item decide one verdict:

- `holds`: the cited unit says what the citing text uses it for (the same rule, fact, example, words or argument).
- `nearby`: the cited unit does not, but a unit shown next to it does, or the citation means one of the units of a chapter shown. Give that unit.
- `not`: no unit shown holds the point. The script may have read the place wrong, or the author cites the wrong place.
- `unsure`: you cannot tell (the citing text is too short, the cited text is cut, the point is too general).

A citation that only names a source for a quotation holds when the quoted words, or their sense, stand in the unit. A citation of a law (`l.`, `D.`, `C.`) holds when the law states the rule the author draws from it. Mind the printing: if the point stands only in a passage the PRINTINGS line says the citing work could not have read, say so in the reason.

## How to work

Read your input file with the Read tool. Write your output file once, with the Write tool. Do not run scripts. Do not read or write other files.

## Output

```json
{"items": [
  {"key": "R0001", "verdict": "holds", "unit": "D. 41.1.3",
   "citing_passage": "words copied exactly from the CITING TEXT: the clause the citation supports (not the citation itself)",
   "source_passage": "words copied exactly from the cited unit that hold the point",
   "confidence": 0.9,
   "reason": "One plain sentence: what the citing text uses the place for and where it stands."}
]}
```

- One entry for every item, in the order of the file.
- `unit`: the unit that holds the point, as its heading names it (`--- CITED UNIT x ---` or `--- NEXT TO IT: x ---`). Empty for `not` and `unsure`.
- `citing_passage` and `source_passage`: copy exactly, with the spelling of the text, 5 to 40 words each. Leave them empty for `not` and `unsure`.
- `confidence`: 0.5 to 1.
- Write in plain short sentences.
