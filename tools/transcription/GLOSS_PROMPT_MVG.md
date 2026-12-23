# English translations of the Latin, French and Greek in Mackintosh, *Vindiciae Gallicae* (1791) and the writings printed with it

Mackintosh writes in English. The batches come from three of his writings: *Vindiciae Gallicae* (3rd ed., London 1791), *A Letter
to the Right Honourable William Pitt* (London 1792) and *A Discourse on the Study of the Law of Nature and Nations* (2nd ed., London
1799). The Vindiciae quotes the French debates and pamphlets of 1789-1790 (Calonne, Lally Tolendahl, Mounier, Mirabeau, the Bishop
of Autun, the Abbé Maury), Rousseau's Contrat social, Helvétius, Latin poets and historians (Lucan, Virgil, Juvenal, Tacitus,
Horace), Bacon's Novum Organum, Milton's Defensio pro populo Anglicano and the letter of the Scottish barons to the Pope (1320). The
Letter quotes Virgil and Tacitus. The Discourse quotes Cicero (De re publica, De legibus, De inventione, Pro Balbo, Tusculan
Disputations), the Digest and the Institutes, Horace, Lucretius, Aristotle in Greek, Montesquieu and Rousseau, and Mackintosh's own
Latin note of 1798. The reader of the edition may not read these languages. You give each passage a plain English translation.

## Input (plain text, path given)

RUN blocks, each with: its id, the unit, whether it stands in the text or a note, and its language; BEFORE: the text before it; then
LATIN:, FRENCH: or GREEK: the passage; AFTER: the text after it.

## Each translation

- Translate the passage as it stands into plain, accurate English. A run may be part of a longer quotation that Mackintosh breaks
  with his own words ("says Ulpian", "says he") or with a dash: translate the run, using BEFORE and AFTER for the sense, and do not
  translate text outside it.
- Verse is run on in the text, with " / " or with no space between lines ("armisInque", "fidesSulla"): translate it as prose.
- A Latin term in the English text ("argumentum ad verecundiam", "jus gentium", "damnum absque injuria"): translate it all the same,
  briefly.
- The French of the time ("avoient", "seroit", "loix", "embassades", "connoissent"), and the accents its printers left out
  ("moderé", "regler", "Senat"): translate the sense; do not report the spelling.
- Words in capitals are the print's small capitals, set for emphasis ("TOUS les PRINCIPES", "LIBERTATEM"): translate them as
  ordinary words.
- The Greek is printed with some accents missing: translate the sense, and say in `note` where a reading is doubtful.
- A run that is not Latin, French or Greek to translate (an English phrase, a name, a book title or a reference used as a title
  only): give `"skip": true` and no translation.
- `source`: only where the BEFORE or AFTER text names the author or work (e.g. "Cicero, De legibus I.5", "Lucan, Pharsalia VII");
  otherwise leave it out. Do not guess.
- `note`: a doubtful reading, briefly (for example a word the print or the transcription seems to have wrong, such as "accibior"
  for "accitior", or "adiisque" for "odiisque").

## How to work

Your message lists the batches: for each, an input file `<dir>/in/gNNN.txt` and an output file `<dir>/out/gNNN.json`. For each
batch: read the input file with the Read tool (in parts with offset and limit if it is long), translate every run, and write the
output file once with the Write tool. Do not run scripts or shell commands, do not open any other file, do not re-read what you
wrote.

Output per batch: `{"glosses": [{"id", "translation", "source", "note", "skip"}]}`, one per run, `id` copied exactly; `source`,
`note` and `skip` only where needed. When all batches are done, reply with one line per batch: runs, translated, skipped.
