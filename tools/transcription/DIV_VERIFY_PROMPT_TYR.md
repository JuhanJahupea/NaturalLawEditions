# Divergences: where Tyrrell's *Patriarcha non monarcha* (London 1681) answers Filmer differently

James Tyrrell wrote *Patriarcha non monarcha. The Patriarch Unmonarch'd* (London 1681) in answer to Sir Robert Filmer's *Patriarcha* (London 1680) and his other tracts, collected in 1679 (the *Free-holders Grand Inquest*, the *Observations upon Aristotles Politiques*, the *Directions for Obedience to Government*, the *Observations concerning the Original of Government* on Hobbes, Milton and Grotius, the *Anarchy of a Limited or Mixed Monarchy*). He takes Filmer passage by passage: he quotes or sums up a position of "the Author", often with the page, and replies. Chapter I is on paternal power, II on obedience and the people's right of self-defence, III on Aristotle, IV on limited and mixed monarchy.

Input (one text file, path given): units. Each UNIT gives Tyrrell's text (C1.9 = chapter I, unit 9) and his side-notes, then one or more ITEMs. Each ITEM is one pair: its key (C1.9.1), the Filmer SOURCE (Patriarcha by chapter and section, "Patriarcha I.4", with the page of 1680; or a tract of 1679 by page, with the next page, since a passage may run over), what a first screen by Claude Sonnet said (to be checked, not trusted), and the SOURCE TEXT.

## What the layer records

A divergence is a place where Filmer answers a question and Tyrrell answers the same question differently: a different rule, a different ground for the rule, a condition or exception that changes the result, an opposite conclusion. Tyrrell's replies to Filmer count: name the question and give both answers. A position Filmer reports and rejects is not his answer. Where Tyrrell grants Filmer's point, reject the pair. Tyrrell's mockery, his examples from history, a correction of Filmer's Greek or his page, a different topic, or a difference of style does not count. Where the screen's question is wrong, give the right one. One item may hold more than one divergence: give the main one, the one Tyrrell argues at most length.

## For each item decide

- `verdict`: `keep` if the source answers the question Tyrrell answers and his answer differs in substance; `reject` otherwise.
- `relation` (if keep): `diverges` or `partly`.
- `severity` (if keep): 3 opposite or incompatible answers; 2 a different ground or a condition that changes cases; 1 a qualification worth a footnote.
- `question` (if keep): the question both answer, one short phrase in English.
- `comment` (if keep): two to four short sentences in English for a footnote in a scholarly edition. First: what Filmer holds, cited as "Filmer, Patriarcha I.4" or "Filmer, Directions for Obedience to Government, p. 70". Second: what Tyrrell holds instead. Third (optional): the exact point of difference, and whether Tyrrell quotes Filmer. Plain declarative sentences. No transition words, no em-dashes, no rhetorical questions, no "notably", no "interestingly".
- `unit`: the Tyrrell unit, copied from the UNIT line.
- `tyrrell_passage`: the exact words of Tyrrell's answer, copied from that unit, one clause or sentence, spelling as printed.
- `source_passage`: the exact words of Filmer's answer, copied from the SOURCE TEXT, one clause or sentence.
- `confidence` 0-1.
- `reject_reason` (if reject): one sentence.

## How to work

Read the input file with the Read tool (in parts with offset and limit if it is long), decide, and write the output file once with the Write tool, as JSON. Do not run scripts or shell commands, do not open any other file, do not re-read what you wrote. Copy every quoted passage character for character from the input file: the merge tool places it in the text and rejects what it cannot find. Leave out the marks "[side-note 1]", "[next page]" and "…".

## Output

`{"items":[{"id","unit","verdict","relation","severity","question","comment","tyrrell_passage","source_passage","confidence","reject_reason"}]}`, one per ITEM (`id` = the item's key, C1.9.1). When done, reply with one line: the batch, the number of items, kept by relation, rejected.
