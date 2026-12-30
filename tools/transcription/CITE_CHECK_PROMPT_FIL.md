# Check: Filmer's *Patriarcha* (1680) against Bellarmine, *De laicis*, and Suárez, *De legibus*

Sir Robert Filmer quotes Bellarmine and Suárez in his own English, naming no book or chapter, and answers them. A first reader has read each Filmer unit against the places of the Latin nearest to it, quoted the passages, labelled how Filmer's English renders the Latin, and said whether Filmer follows or rejects the source. You check some of those readings, and read one pair the first reader did not have.

## Input (a text file, path given)

PAIRs: "PAIR n: <Filmer unit> with <Latin unit>", the ENGLISH of Filmer (" / " is a paragraph break), the LATIN, a modern English translation of the Latin for the sense only, and the FIRST READING as JSON (or "none").

## For each pair

Read the Latin and Filmer's English yourself, then the first reading.
- `rows`: keep each row whose two passages say the same thing, correct a row whose passages are cut wrongly or do not match, drop a row that is not a rendering or report of the Latin, and add a row the first reader missed (at most five rows). Copy `filmer` exactly from the ENGLISH and `latin` exactly from the LATIN, character for character; never across a " / "; no "...".
- `label`: `translation`, `close paraphrase`, `loose paraphrase` or `shared argument`, as in the first reading's sense.
- `rendering` (for `translation` and `close paraphrase`): `faithful`, `free` or `alters`. `alters` only where Filmer's English changes what the Latin claims: drops or adds a condition, a modal ("could", "may"), a qualification, or turns a statement into another. With `alters`, `rendering_note`: one sentence, what the Latin says and what Filmer's English says.
- `relation`: `follows`, `partly` or `diverges`, with `question`, `filmer_answer`, `source_answer` (one sentence each) and `confidence`, as in the first reading. Change them where the first reader is wrong. For `partly` and `diverges` also give `severity`: 1 (a difference of emphasis or scope), 2 (Filmer turns the passage to another end, or answers part of it), 3 (he rejects its thesis or argues the contrary).
- `verdict`: `confirmed` (the first reading stands as it was), `revised` (you changed something; say what in `reason`), or `new` (a pair with no first reading).

## How to work

Your message gives the input file and the output file. Read the input file with the Read tool (in parts with offset and limit if it is long), decide, and write the output file once with the Write tool, as JSON. Do not run scripts or shell commands, do not open any other file, do not re-read what you wrote.

Output: `{"items":[{"unit","pairs":[{"key","parallel","rows":[{"filmer","latin","label","rendering","rendering_note","confidence"}],"relation","severity","question","filmer_answer","source_answer","confidence","verdict","reason"}]}]}`: one item per pair (two pairs of the same Filmer unit may share one item); `unit` and `key` copied exactly from the PAIR line. Reply with one line: pairs, confirmed / revised / new, rows, alters.
