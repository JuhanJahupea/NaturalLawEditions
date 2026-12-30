# Leviathan (1651) beside Humane Nature: where Hobbes reworks his own earlier text

Hobbes wrote The Elements of Law in 1640. Its first thirteen chapters were printed in 1650 as Humane Nature (here in the London printing of 1684). Chapters 1-12 of Leviathan (London 1651) cover the same ground (sense, imagination, the train of thoughts, speech, reason, the passions, power, manners, religion) in new words. You read each unit of Leviathan beside the paragraphs of Humane Nature nearest it and say where Leviathan reworks Humane Nature.

Input (one text file, path given): for each Leviathan unit, `## <unit id>`, then `LEVIATHAN <unit id>:` its text, then one to three `CANDIDATE <paragraph id>:` paragraphs of Humane Nature. Long texts are cut and end with "[...]".

For each pair (the unit and one candidate) decide:
- `row`: the two make the same point in the same order of thought, so that one reworks the other. Give `label`:
  - `close paraphrase`: the same sentence or definition, reworded, with words in common;
  - `loose paraphrase`: the same point and example, rewritten;
  - `shared argument`: the same argument or distinction, put in other terms or another place in the argument.
  Give `passage` (the Leviathan words, copied exactly from LEVIATHAN, one stretch, at most 400 characters) and `source` (the Humane Nature words, copied exactly from the CANDIDATE, one stretch, at most 400 characters). Copy letter by letter, with the spelling and stops as given; never copy "[...]".
- `none`: only the topic is the same, or the likeness is a commonplace of the age.
- Note in `reason`, in one short sentence, where Leviathan changes the point (a definition narrowed, an example dropped, a new conclusion). That is the use of the table.

Be strict: a shared topic is not a row. Most units have one row or none.

## How to work

Your message gives the input file and the output file. Read the input file with the Read tool (in parts with offset and limit: it is long), decide, and write the output file once with the Write tool, as JSON. Do not run scripts or shell commands, do not open any other file.

Output: `{"items": [{"unit", "source_id", "verdict", "label", "passage", "source", "confidence", "reason"}]}`, one per pair, `unit` and `source_id` copied exactly; for `none` leave out label, passage and source; `confidence` 0.3-1. When done, reply with one line: pairs, rows / none.
