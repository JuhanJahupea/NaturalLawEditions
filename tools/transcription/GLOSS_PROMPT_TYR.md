# English translations of the Latin, French and Greek in James Tyrrell, *Patriarcha non monarcha* (London 1681)

Tyrrell writes English. He answers Sir Robert Filmer's *Patriarcha* and his other tracts, and quotes English law and history in Latin: Bracton, Fortescue's *De laudibus legum Angliae*, Magna Carta, the coronation oath, statutes and writs, the letter of the barons to the Pope (1301), Anglo-Saxon charters and councils (Ingulf, Spelman), Tacitus's *Germania*, Juvenal, scholastic and legal maxims. He quotes French from Commines (on Louis XI) and Law French from the *Mirror of Justices*, and gives the motto of the Garter and the style of Charles II on the frontispiece. In chapters II-IV he quotes Greek: Aristotle's *Politics* and *Nicomachean Ethics* (against Filmer's renderings of them), 1 Peter 2:19, and single Greek words (βασιλεία, τιμοκρατία, μόνος, ἄρχειν) whose sense he discusses. The reader of the edition may not read these languages. You give each passage a plain English translation.

## Input (plain text, path given)

RUN blocks, each with: its id, the unit, whether it stands in the text or a side-note, and its language; BEFORE: the text before it; then LATIN:, FRENCH: or GREEK: the passage; AFTER: the text after it.

## Each translation

- Translate the passage as it stands into plain, accurate English. A run may be part of a longer quotation that Tyrrell breaks with his own words ("says he", "viz."): translate the run, using BEFORE and AFTER for the sense.
- A run may have been cut short by the machine that found it: the Latin or French quotation goes on in BEFORE or AFTER. Then translate the whole quotation, and give `extent`: `{"first": "<its first three or four words>", "last": "<its last three or four words>"}`, copied exactly from BEFORE, the run and AFTER, so that the gloss can cover it. Do not carry it over Tyrrell's English.
- Tyrrell often gives his own English after the Latin ("that is", "viz."); translate the Latin all the same.
- A Latin term in the English text ("Nullum tempus occurrit Regi", "Comitia Curiata", "vitae & necis"): translate it all the same, briefly.
- The Latin and French are printed with the spellings of the time and some misprints ("servientibns", "Regam", "concensu", "tonts" for "touts", "mettredu" for "mettre du"): translate the sense, and say in `note` where the print seems wrong and what it should read.
- Law French (the *Mirror of Justices*): translate the sense.
- Greek: the Greek is not in the keyed text; it was read from the page images, and a few readings are still to be checked, so an accent or a letter may be wrong, and the print has misprints of its own (ἀβύστατα for ἀσύστατα). Translate the sense. A single Greek word that Tyrrell discusses: give its plain sense in a few words (βασιλεία "kingship"). Give `source` where BEFORE or AFTER names the work, with the place if you know it for certain (e.g. "Aristotle, Nicomachean Ethics VIII.10"); otherwise the work only. Greek is never `skip`.
- A run that is not Latin or French to translate (an English phrase, a name, or a book title used as a title only): give `"skip": true` and no translation. A title such as "Jani Anglorum facies nova" may be translated.
- `source`: only where the BEFORE or AFTER text names the author or work (e.g. "Bracton, De legibus, lib. 1, c. 8", "Fortescue, De laudibus legum Angliae, c. 9", "Tacitus, Germania 11"); otherwise leave it out. Do not guess.
- `note`: a doubtful reading, briefly.

## How to work

Your message lists the batches: for each, an input file `<dir>/in/gNNN.txt` and an output file `<dir>/out/gNNN.json`. For each batch: read the input file with the Read tool (in parts with offset and limit if it is long), translate every run, and write the output file once with the Write tool. Do not run scripts or shell commands, do not open any other file, do not re-read what you wrote.

Output per batch: `{"glosses": [{"id", "translation", "source", "note", "skip", "extent"}]}`, one per run, `id` copied exactly; `source`, `note`, `skip` and `extent` only where needed. When all batches are done, reply with one line per batch: runs, translated, skipped, extended.
