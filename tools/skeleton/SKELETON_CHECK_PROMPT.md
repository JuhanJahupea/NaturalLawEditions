# Check of aligned section pairs (skeleton comparison)

A skeleton map pairs sections of Vattel's *Droit des gens* (1773) with §§ of Wolff's *Jus gentium* (1749) by their printed summaries and first sentences only. You judge a random sample of its pairs.

Input JSON (path given): `items` [{`key`, `vattel`: {`id`, `chapter`, `label` (Vattel's marginal summary), `lead` (his first sentence)}, `wolff`: {`id`, `chapter`, `label` (Wolff's Latin marginal summary), `labelFr` (a French rendering by a model), `lead` (his first words, Latin)}}].

For each pair decide what the two sections are about, from the labels, the leads and the chapter titles, and give a verdict:
- `same`: the same topic or question;
- `narrower` / `broader`: Vattel's section treats a part of Wolff's topic / Wolff's section a part of Vattel's;
- `related`: a neighbouring topic of the same subject;
- `different`: another topic.
Also say whether `labelFr` misrenders Wolff's Latin in a way that matters (`frWrong`: true / false).

Write with python3 a JSON file (path given): {"verdicts": [{"key", "verdict", "frWrong", "reason"}]}, `reason` one short sentence. Reply with one line: counts per verdict; frWrong count.
