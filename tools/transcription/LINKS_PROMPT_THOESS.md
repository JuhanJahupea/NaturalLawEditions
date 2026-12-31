# Incoming links to six essays of Christian Thomasius

The collection holds six essays of Thomasius: *An haeresis sit crimen?* (Latin, 1697), *De crimine magiae* (Latin, 1701), the *Abhandlung vom Recht Evangelischer Fürsten in Mittel-Dingen* (German, 1705; the German of the Latin disputation *De jure principis circa adiaphora*, Halle 1695, respondent Brenneisen, with Thomasius's "Erinnerung" to the respondent, units E.0 to E.19), the preface "Von der Historie des Rechts der Natur" to the German Grotius (1707), and two "Händel" of 1724 and 1725. A script searched the later texts of the collection for places that name Thomasius or one of these essays. You decide, for each place, whether the citing text cites or repeats one of the essays, and where.

## Input

A text file of candidates, each opening with "=== L<nnn>". Each gives:
- CITING: the later text, its date, and the unit and part (text or note) of the place.
- FOUND: the words the script found.
- CITING PASSAGE: the place with its context.
- ESSAY CANDIDATE: units of the essays that may hold what the place cites (a unit the place cites by number is marked first). The text of a long unit is cut at 1,500 characters.

## Task

For each candidate:
- `verdict`: "row" if the place cites one of the six essays (by title, by respondent, or by its number) or quotes its words, and one of the candidate units holds the point the place cites it for; "no row" otherwise. A mention of Thomasius that points to another of his works (the *Institutiones*, the *Fundamenta*, his notes on other books, other dissertations) is "no row". If the place cites an essay but no candidate unit holds the point, give "no row" and say so in `reason`.
- For a row:
  - `essay`: the essay's edition id, as given in the candidate (for example "thomasius-mitteldingen-1705").
  - `essayUnit`: the unit that holds the point.
  - `label`: "citation" (the place names the essay and gives its point in other words), "verbatim" (it quotes the essay's words), "close paraphrase" or "loose paraphrase".
  - `passage`: the citing text's words that the citation supports, copied exactly from CITING PASSAGE, one sentence or less (the words before the citation, not the citation itself).
  - `citation`: the citation as printed, copied exactly ("Thomasius de Jure Princ. circa adiap. §. 1.").
  - `source`: the words of the essay unit that hold the point, copied exactly from ESSAY CANDIDATE, one sentence or less.
  - `confidence`: 0.0 to 1.0.
- `reason`: one or two short sentences: what the place says and why the unit holds it, or why there is no row.

Copy words exactly, letter for letter, with the spelling, accents and punctuation of the input.

## Output

Write one JSON file to the output path, with the Write tool, once:

{"answers": [{"key": "L001", "verdict": "no row", "essay": "", "essayUnit": "", "label": "", "passage": "", "citation": "", "source": "", "confidence": 0.0, "reason": ""}]}

Do every candidate, in order. Do not run scripts, do not open other files, do not read your output again. When done, reply with one line: "<file name>: <n> candidates, <n> rows".
