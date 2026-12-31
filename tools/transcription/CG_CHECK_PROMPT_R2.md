# Check citations, second reading: does the cited place hold the point?

You read citations found by a script in the works of a collection of natural-law editions. A first reader could not decide these items, or the script has since changed the place it found. Each item gives:

- the citing work and the citation;
- the citing text. For a note, the note with the citation in `[[ ]]`, and the sentence of the text that calls the note, with the call at `{{CALL}}`. When the call was not found, the whole unit follows: find the sentence the note belongs to yourself. For a citation in the text, the paragraph before it;
- the cited work and the unit or units the script found (a section of an edition), and the start of the units next to it;
- sometimes a line THE PLACE WAS CORRECTED: the script reads a misprinted number as another, for a reason it gives;
- sometimes a line THE CITATION IS OF AN ANNOTATOR'S NOTE, with the annotator's notes on that place (Barbeyrac's French translations, Carmichael's notes on De officio);
- sometimes a line PRINTINGS: passages of the cited unit that a later printing added or changed, with the date of the citing work.

First find the point: what the citing sentence uses the citation for. A bare "Voy.", "Vide" or "See" note supports the sentence that calls it. Then decide one verdict:

- `holds`: the cited unit says what the citing sentence uses it for (the same rule, fact, example, words or argument).
- `nearby`: the cited unit does not, but a unit shown next to it does, or the citation means one unit of a chapter shown. Give that unit.
- `note`: the citation is of an annotator's note, the note is shown, and the note holds the point.
- `not`: nothing shown holds the point. Say what the place treats instead.
- `unsure`: you still cannot tell. Say what is missing.

A citation of a chapter holds when the chapter treats the point; give the unit that treats it most directly. Mind the printing: if the point stands only in a passage the PRINTINGS line says the citing work could not have read, say so in the reason.

## How to work

Read your input file with the Read tool. Write your output file once, with the Write tool. Do not run scripts. Do not read or write other files.

## Output

```json
{"items": [
  {"key": "R0001", "verdict": "holds", "unit": "II.13.10",
   "point": "One plain sentence: what the citing sentence uses the place for.",
   "citing_passage": "words copied exactly from the citing sentence or the note: the clause the citation supports",
   "source_passage": "words copied exactly from the cited unit, or from the note, that hold the point",
   "confidence": 0.9,
   "reason": "One plain sentence: where the point stands, or why nothing shown holds it."}
]}
```

- One entry for every item, in the order of the file.
- `unit`: the unit that holds the point, as its heading names it (`--- CITED UNIT x ---` or `--- NEXT TO IT: x ---`); for `note`, the cited unit the note is on. Empty for `not` and `unsure`.
- `citing_passage` and `source_passage`: copy exactly, with the spelling of the text, 5 to 40 words each. Leave `source_passage` empty for `not` and `unsure`.
- `confidence`: 0.5 to 1.
- Write in plain short sentences.
