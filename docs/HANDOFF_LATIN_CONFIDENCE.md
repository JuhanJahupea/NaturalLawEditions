# Handoff: confidence against measured overlap on the Latin rows

Written 2026-12-16. Merged into main as PR #72 (commit 84d0245). Edition vattel-1773 1.24. The full report follows below.

## Question

Does the reader's `confidence` on Latin rows track a measured similarity? Is it calibrated against the audit verdicts?

## Answer

- Confidence predicts the audit verdict at AUC 0.89 (0.85–0.92).
- Overlap predicts it at 0.58–0.60 and adds nothing to confidence.
- Within one label, confidence and overlap do not correlate.
- Confidence runs low. Rows at 0.55 or more are 96–99% right. At 0.45–0.55, 78%. Below 0.45, 38%.
- No table row was changed.

## Files

- `reports/latin-confidence.md`: the report (copied below). Listed in `reports/index.json`.
- `audit/latin-confidence-2026-12-16.json`: 806 rows. Each row holds the passages, both machine translations (`mt_fr`, `mt_la`), the Luzac window, every route's overlap and `flagHighConfLowOverlap`. `results` holds every statistic with its interval.
- `audit/README.md`: section "Vattel 1773: confidence and measured overlap on the Latin rows".
- `tools/reuse_methods/latin_confidence.py`: stages `sample`, `mt_prepare`, `mt_collect`, `luzac`, `measure <date>`.
- `tools/reuse_methods/MT_PROMPT.md`: the blind translation prompt.

## To run it again

- The working files are in `work/rm/latin/`, which git ignores: `sample.json`, `mt.json`, `luzac.json`, `luzac1772_djvu.txt`, `mt_in/`. A new session does not have them.
- The audit JSON holds everything `measure` needs per row. Rebuild `sample.json` and `mt.json` from it rather than translating again.
- The machine translation: `mt_prepare` writes blind batches (`la_N.txt`, `fr_N.txt`). One lean-reader agent per batch, model haiku, follows `MT_PROMPT.md` and writes `out_la_N.json` or `out_fr_N.json`. `mt_collect` gathers them. 19 agents cost $0.26.
- Luzac: archive.org item `institutionsdudr00wolf`, file `_djvu.txt`. Both tomes are in one item.
- Machines that failed: Opus-MT `tc-big-itc-itc` and MADLAD-400 3B copied or invented text from Wolff's Latin. The Google Translate web endpoint returned HTTP 429. Do not try to get round its rate limit.

## Open points

- 330 unaudited possible rows have confidence 0.45–0.55 (*Jus gentium* 305, *Institutiones* 25). Audited rows in that band are 78% right. Whether to read them again or promote them is the user's decision.
- 438 unaudited match rows sit in the same band (*Jus gentium* 411, *Institutiones* 27).
- Overlap cannot screen Latin rows. It still serves the French tables.
- No 18th-century French *Jus gentium* is known. Luzac covers the *Institutiones* only.

## Working rules

- Work on the branch the session names. Commit, push, open a PR and merge with `gh api` REST: `POST repos/JuhanJahupea/NaturalLawEditions/pulls`, then `PUT .../pulls/<n>/merge` with `merge_method=merge`. `gh pr` fails: GraphQL is refused.
- Make the choices yourself. Report only the unsure cases. Answers short, facts only.
- Nothing already done is done again. No new editions where it can be avoided.
- Rank 4 (`docs/HANDOFF_RANK4.md`) has its own handoff and waits for its own session.

---

## Report: Confidence and overlap on the Latin rows: Vattel and Wolff

*Test report, 2026-12-16, on edition vattel-1773 1.24. Tables: Vattel × Wolff's* Jus gentium *(1749) and* Institutiones *(1750). Per-row results in `audit/latin-confidence-2026-12-16.json`. Code: `tools/reuse_methods/latin_confidence.py`.*

**Question.** Does the reader's `confidence` on Latin rows track a measured similarity? Is it calibrated against the audit verdicts?

**Sample.** 806 rows. All 506 audited rows (*Jus gentium* 437, *Institutiones* 69; 402 right, 87 weak, 17 wrong). 300 unaudited match or possible rows, drawn by label with at least 25 per label, seed 20261216.

**Measure.** `tools/transcription/label_overlap.py`: the share of the shorter passage's words found in the same order in the other. On the French tables its medians are verbatim 0.97, close paraphrase 0.58, loose paraphrase 0.23.

**Routes.**
1. Wolff's Latin put into French by machine, against Vattel.
2. a. The row's `french` (the reader's rendering of Wolff) against Vattel. b. Luzac's French *Institutions du droit de la nature et des gens* (Leyde 1772, archive.org `institutionsdudr00wolf`, OCR), *Institutiones* rows only.
3. Vattel's French put into Latin by the same machine, against Wolff, with j/i, v/u, ae/e, oe/e and &/et folded.

The machine was Claude Haiku 5.5 (`claude-haiku-5-5`), run blind: each batch held one language only, never the pair (`tools/reuse_methods/MT_PROMPT.md`). Cost $0.26. Opus-MT (`tc-big-itc-itc`) and MADLAD-400 3B copied or invented text on Wolff's Latin. Google Translate refused further requests after nine rows.

### Results

**Median overlap by label and route** (95% intervals for route 1):

| Route | Translation | Close paraphrase | Loose paraphrase | All |
|---|---|---|---|---|
| French tables, for reference | 0.97 (verbatim) | 0.58 | 0.23 | |
| 1. Machine French of Wolff | 0.40 (0.29–0.47) | 0.25 (0.24–0.26) | 0.18 (0.17–0.19) | 0.19 |
| 2a. The row's `french` | 0.50 | 0.28 | 0.19 | 0.21 |
| 2b. Luzac 1772 | 0.57 (3 rows) | 0.28 (28) | 0.17 (34) | 0.21 (87) |
| 3. Machine Latin of Vattel | 0.30 | 0.16 | 0.09 | 0.11 |
| Lower of 1 and 3 | 0.23 | 0.15 | 0.09 | 0.10 |
| Mean of 1 and 3 | 0.35 | 0.20 | 0.14 | 0.15 |
| Rows | 55 | 227 | 312 | 806 |

Two translations of the same Latin overlap at 0.74 (machine against `french`) and 0.47 (machine against Luzac). A Latin translation row cannot reach the French 0.97. The order of the labels holds on every route.

**Correlation.** Spearman of confidence with overlap, all rows: route 1 0.24 (0.18–0.30), 2a 0.28, 2b 0.42 (87 rows), 3 0.28, lower 0.28, mean 0.30. Within translation, close and loose paraphrase it runs from −0.09 to 0.19. Only routes 3 and the lower of 1 and 3 on close paraphrase exclude zero (0.19, 0.06–0.33). The correlation over all rows comes from the label.

**AUC against the audit** (right against weak and wrong, 506 rows):

| | Confidence | Route 1 | 2a | 3 | Lower | Mean |
|---|---|---|---|---|---|---|
| All audited (402 right) | 0.89 (0.85–0.92) | 0.58 (0.52–0.64) | 0.60 | 0.59 | 0.60 | 0.59 |
| Reading passes only (283; 213 right) | 0.89 | 0.57 | 0.58 | 0.58 | 0.60 | 0.58 |
| Word labels only (413; 364 right) | 0.86 | 0.52 | 0.54 | 0.59 | 0.59 | 0.55 |

On the 63 audited rows Luzac covers, confidence gives 0.95 and Luzac 0.77. Below confidence 0.5 (171 rows) confidence gives 0.73 and the lower overlap 0.46. At 0.5 or more (335 rows) they give 0.79 and 0.61.

**Overlap adds nothing.** A logistic regression of right on confidence and one overlap: likelihood-ratio p 0.47 (route 1), 0.66 (route 3), 0.50 (mean), 0.82 (2a). Cross-validated AUC: 0.884 with confidence alone, 0.883–0.886 with an overlap added, 0.57–0.59 with an overlap alone.

**Calibration.** Confidence ranks well and runs low. Rows at 0.45–0.55 are 78% right (125 rows). At 0.55–0.70, 96% (130). At 0.70 and above, 98–99% (138). Below 0.45, 38% (113).

**Routes agree in part.** Spearman, route 1 with 3: 0.54. Route 1 with 2a: 0.83. 2a with Luzac: 0.77.

### High confidence, low overlap

Confidence 0.75 or more with both machine routes in the lowest quarter (route 1 ≤ 0.13, route 3 ≤ 0.06): 8 rows. Three are citations ("Vide WOLF. Jus Gent. §§. 1022. 1023."), which share no wording by nature. The four audited ones are right. The ten below have the lowest mean of routes 1 and 3 at confidence 0.75 or more, citations left out. Seven were audited right. I read the other three (II.330, II.190, III.53): each holds. Vattel restates Wolff's rule in his own syntax. Word order does not survive.

1. II.158, § 408, translation, 0.85, right. Route 1 0.11, route 3 0.00. Vattel: "La lézion ne peut donc rendre un traité invalide." Wolff: "ob laesionem inter Gentes nullum rescinditur foedus, si in modo paciscendi vitium nullum haeret."
2. III.13, § 765, close paraphrase, 0.75, right. 0.03, 0.05. Vattel: "Cette capitulation regle & mesure des obligations & des droits respectifs des contractans, doit être observée religieusement." Wolff: "militibus conductitiis servanda sunt, quae iisdem promissa. Pactum autem istud Capitulatio appellari solet."
3. III.153, § 815, close paraphrase, 0.75, right. 0.09, 0.03. Vattel: "On retient donc les prisonniers de guerre, ou pour empêcher qu'ils n'aillent se rejoinde aux ennemis, ou pour obtenir de leur souverain une juste satisfaction." Wolff: "milites & praefecti militum tamdiu detinendi, donec bellum fuerit finitum, ne scilicet nocere … possint, qui vero per modum androlepsiae capti …, tamdiu detinendi sunt, donec jus fuerit redditum."
4. I.266, § 106, translation, 0.75, right. 0.14, 0.00. Vattel: "Enfin si les traités définissent quelque chose sur la question, il faut les observer." Wolff: "Quodsi res pactionibus definita, iis standum."
5. II.330, § 571, close paraphrase, 0.85, unaudited. 0.12, 0.03. Vattel: "Les conférences & les congrès sont donc encore une voie de conciliation, que la loi naturelle recommande aux nations." Wolff: "ideo Gentes controversiarum componendarum causa conventus celebrare & in colloquium venire tenentur."
6. III.119, *Institutiones* § 1182, loose paraphrase, 0.75, right. 0.08, 0.07. Vattel: "Le passage innocent est dû à toutes les nations avec lesquelles on vit en paix, … & ce devoir s'étend aux troupes comme aux particuliers." Wolff: "gens una copiis militaribus gentis alterius transitum sibi innoxium & transeuntibus tutum permittere debet."
7. III.247, § 928, close paraphrase, 0.85, right. 0.13, 0.05. Vattel: "le gouverneur, de son côté, ne peut profiter de la suspension d'armes, pour réparer les breches, ou pour élever de nouvelles fortifications." Wolff: "nec vallum tormentis hostis labefactatum reficere, nec auxilia aliaque necessaria urbi laboranti mittere licet."
8. II.190, § 420, close paraphrase, 0.75, unaudited. 0.14, 0.04. Vattel: "Tout souverain est présumé vouloir le salut & l'avantage de l'état qui lui est confié; on ne peut donc supposer qu'il ait consenti à le charger pour toujours d'une obligation onéreuse." Wolff: "qui supponuntur Genti suae optimo modo prospicere voluisse, nequaquam vero ultra quam necesse est eandem onerare."
9. II.101, § 300, close paraphrase, 0.8, right. 0.08, 0.11. Vattel: "l'étranger s'y soumet tacitement, dès qu'il entre dans le pays." Wolff: "Si peregrini ad territorium alienum accedunt, … tacite promittere intelliguntur … quod actiones suas legibus loci subjicere velint."
10. III.53, § 708, close paraphrase, 0.75, unaudited. 0.10, 0.09. Vattel: "on peut joindre à la demande du droit, que les Romains appelloient rerum repetitio, une déclaration de guerre conditionnelle." Wolff: "conditionata est, qua declaratur bellum illatum iri; nisi reddantur res, … consequenter ea cum repetitione rerum statim conjungi potest."

### Answer

Confidence tracks overlap only through the label. Within a label it does not. Confidence predicts the audit verdict well (AUC 0.89). Overlap predicts it weakly (0.58–0.60) and adds nothing to confidence. Confidence understates: rows from 0.55 up are 96–99% right. On Latin rows, overlap cannot check confidence. A high-confidence, low-overlap row is most often Wolff's rule restated, not an error.

### Limits

- The machine translation is a language model. It ran blind, one language per batch. A second machine would give other numbers.
- `french` was written by the reader, who saw Vattel's passage. Route 2a sits above route 1 (translation 0.50 against 0.40).
- Luzac covers the *Institutiones* only. Its window is found through `french`, so 2b depends on 2a. OCR noise lowers it.
- The audited rows are not a random sample. Audits drew rows by status, and rows added by the audits (steps A, C, V) were read twice. The reading-pass AUC is the same (0.89).
- The precision auditors (`tools/transcription/PRECISION_PROMPT.md`) saw the first reader's reason, not the confidence. The 61 rows re-read on 2026-12-16 were all possible rows, and the re-reader knew it.
- Small cells: 55 translation rows, 63 Luzac rows with a verdict, 104 rows weak or wrong.
