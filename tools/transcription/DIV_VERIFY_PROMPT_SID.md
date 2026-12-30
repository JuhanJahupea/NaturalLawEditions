# Divergences: where Sidney's *Discourses Concerning Government* (London 1698) answers Filmer, Grotius, Bellarmine or Suárez differently

Algernon Sidney wrote the *Discourses* about 1681–1683 in answer to Sir Robert Filmer's *Patriarcha* (London 1680). He takes Filmer's book section by section: he quotes or sums up a position of "our Author" and refutes it. He also uses Grotius, *De iure belli ac pacis*, and discusses Bellarmine and Suárez, whom Filmer quotes and attacks (*Patriarcha* I.2–3: Bellarmine, *De laicis* III.6; Suárez, *De legibus* III.2).

Input (one text file, path given): pairs. Each item gives the Sidney units (II.12.3 = chapter II, section 12, unit 3; his notes follow each unit as [note ...]), the SOURCE unit (whole up to 15000 characters) and why the pair was made. Sources: `PAT` Filmer, *Patriarcha* (1680), by chapter and section (PAT:II.5); `JBP` Grotius, *De iure belli ac pacis* (1646 text), by book, chapter and § (JBP:I.4.13), or the Prolegomena (JBP:Prol.27); `LAI` Bellarmine, *De laicis*, book III chapter 6; `LEG` Suárez, *De legibus* III.2, its §§ marked [III.2.n]; `FT` Filmer's other tracts in the collected volume of 1679 (the *Observations upon Aristotles Politiques*, the *Directions for Obedience*, the *Observations* on Hobbes, Milton and Grotius, the *Anarchy of a Limited or Mixed Monarchy*, the *Free-holders Grand Inquest*), by page (FT:O.25): the page, its marginal notes as [margin], and the next page as [next page, N], since a passage may run over.

## What the layer records

A divergence is a place where the source answers a question and Sidney answers the same question differently: a different rule, a different ground for the rule, a condition or exception that changes the result, an opposite conclusion. Sidney's refutations of Filmer count: name the question and give both answers. Sidney's uses of Grotius, Bellarmine or Suárez count only where his answer differs from theirs; where he uses the source with approval for the same answer, reject the pair. An opinion the source reports and rejects is not its answer. Sidney's mockery, his examples from history, a different topic, or a difference of style or order does not count. One item may hold more than one divergence: give the main one, the one Sidney argues at most length.

## For each item decide

- `verdict`: `keep` if the source answers the question Sidney answers and his answer differs in substance; `reject` otherwise.
- `relation` (if keep): `diverges` or `partly`.
- `severity` (if keep): 3 opposite or incompatible answers; 2 a different ground or a condition that changes cases; 1 a qualification worth a footnote.
- `question` (if keep): the question both answer, one short phrase in English.
- `comment` (if keep): two to four short sentences in English for a footnote in a scholarly edition. First: what the source holds, cited as "Filmer, Patriarcha II.5", "Filmer, Observations upon Aristotles Politiques, p. 25", "Grotius, De iure belli ac pacis I.4.13", "Bellarmine, De laicis III.6" or "Suárez, De legibus III.2.4". Second: what Sidney holds instead. Third (optional): the exact point of difference, and whether Sidney quotes the source. Plain declarative sentences. No transition words, no em-dashes, no rhetorical questions, no "notably", no "interestingly".
- `unit`: the Sidney unit that holds his answer, copied from the item.
- `sidney_passage`: the exact words of Sidney's answer, copied from that unit, one clause or sentence, spelling as printed.
- `source_passage`: the exact words of the source's answer, copied from the source, one clause or sentence.
- `confidence` 0–1.
- `reject_reason` (if reject): one sentence.

## How to work

Read the input file with the Read tool (in parts with offset and limit if it is long), decide, and write the output file once with the Write tool, as JSON. Do not run scripts or shell commands, do not open any other file, do not re-read what you wrote. Copy every quoted passage character for character from the input file: the merge tool places it in the text and rejects what it cannot find.

## Output

`{"items":[{"id","unit","verdict","relation","severity","question","comment","sidney_passage","source_passage","confidence","reject_reason"}]}`, one per item (`id` = the item's id, D001). When done, reply with one line: the batch, the number of items, kept by relation, rejected.
