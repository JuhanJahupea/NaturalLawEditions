# Verify and write up: where Thomasius, in six essays on church and state (1697–1725), answers a question of Pufendorf, Grotius or his own *Institutiones* differently

Input (one text file, path given): flagged pairs. Each ITEM gives the Thomasius unit ("<essay>:<unit>"; the German or Latin text with his notes), the source SEGMENT (whole up to 15000 characters) and the FIRST READER's judgement (question, relation, the two answers).

The essays: `HNR07` preface to the German Grotius (1707); `MIT05` the right of Protestant princes in indifferent matters (1705; H.c.n chapter c § n, E.n the letter to the respondent, Z.n the corollaries); `KIR25` the power to command church attendance (1725); `REL24` theses on the right of a Christian prince in religious matters (1724; theses 19–51 restate Pufendorf's *De habitu* section by section, the notes say where and where Thomasius departs); `HAE97` is heresy a punishable crime? (Latin, 1697); `MAG01` theses on the crime of sorcery (Latin, 1701).

Sources: `HAB87` Pufendorf, *De habitu religionis christianae ad vitam civilem* (1687); `JBP46` Grotius, *De iure belli ac pacis* (1646, Latin); `THO88` Thomasius, *Institutiones jurisprudentiae divinae* (1688). Theologians, jurists and confessions outside these three do not count.

The first reader's judgement is to be checked against the texts. Do not trust it.

## What the layer records

A divergence is a place where the source answers the question the Thomasius unit treats, and Thomasius gives a different or opposite answer: a different rule, a different ground for the rule, a condition that changes the result, an opposite conclusion, or a refusal to decide what the source decides. The same answer in other words, a different topic, a citation for a fact or further reading, an omission that changes nothing, or a difference of style, examples or authorities does not count.

## For each item decide

- `verdict`: `keep` if the source answers the question Thomasius answers and Thomasius's answer differs in substance; `reject` otherwise.
- `relation` (if keep): `diverges` or `partly`.
- `severity` (if keep): 3 opposite or incompatible answers; 2 a different ground or a condition that changes cases; 1 a qualification worth a footnote.
- `question` (if keep): the question both answer, one short phrase in English.
- `comment` (if keep): two to four short sentences in English for a footnote in a scholarly edition. First: what the source holds, cited as "Pufendorf, De habitu § 21", "Grotius, DIBP II.20.44" or "Thomasius, Institutiones II.1.12" (the Dissertatio prooemialis: "Institutiones, Diss. 40"). Second: what Thomasius holds in the essay instead. Third (optional): the exact point of difference. Plain declarative sentences. No transition words, no em-dashes, no rhetorical questions, no "notably", no "interestingly".
- `source_passage`: the exact words of the source's answer, copied from the segment, one clause or sentence.
- `thomasius_passage`: the exact German or Latin words of Thomasius's answer, copied from the unit (text or note), one clause or sentence.
- `confidence` 0–1.
- `reject_reason` (if reject): one sentence.

## How to work

Your message lists the batches: for each, an input file `<dir>/in/vNNN.txt` and an output file `<dir>/out/vNNN.json`. For each batch: read the input file with the Read tool (in parts with offset and limit if it is long), decide, and write the output file once with the Write tool, as JSON. Do not run scripts or shell commands, do not open any other file, do not re-read what you wrote. Copy every quoted passage character for character from the input file: the merge tool places it in the text and rejects what it cannot find.

## Output

Per batch: `{"items":[{"unit","source_ref","verdict","relation","severity","question","comment","source_passage","thomasius_passage","confidence","reject_reason"}]}`, one per item (`unit` as in the ITEM line, e.g. "REL24:S.21"; `source_ref` = the segment key). When all batches are done, reply with one line per batch: items; kept by relation and rejected.
