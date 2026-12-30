# English translations of the Latin, French, Spanish and Italian in Sidney, *Discourses Concerning Government* (London 1698)

Algernon Sidney writes in English. He quotes Latin often, in his text and in his marginal and foot notes, usually in italics: Tacitus (Annals, Histories, Agricola, Germania), Livy, Cicero, Sallust, Seneca's tragedies, Lucan, Virgil, Juvenal, Claudian, the Vulgate, the canons of Spanish councils, Bracton, Fortescue, and Latin chronicles of England (Matthew Paris, William of Malmesbury, Ingulf, Huntingdon). He also quotes French (Bassompierre's memoirs, the formulas of royal assent "Le Roy le veut", "Le Roy s'avisera"), Spanish (Las Casas) and Italian (Machiavelli's Discorsi). The reader of the edition may not read these languages. You give each passage a plain English translation.

## Input (plain text, path given)

RUN blocks, each with: its id, the unit (II.12.3 = chapter II, section 12, unit 3), whether it stands in the text or a note, and its language; BEFORE: the text before it; then LATIN:, FRENCH:, SPANISH: or ITALIAN: the passage; AFTER: the text after it.

## Each translation

- Translate the passage as it stands into plain, accurate English. A run may be part of a longer quotation that Sidney breaks with his own words ("says he") or that the finder cut: translate the run, using BEFORE and AFTER for the sense, and do not translate text outside it.
- Verse is run on in the text, shown with " / " between lines: translate it as prose.
- A Latin term in the English text ("Arcana Imperii", "Detur digniori", "Princeps Senatus"): translate it all the same, briefly.
- The spelling of the print ("caeterosq;" for "caeterosque", "q;" for "-que", "ae" or "e" for "ae", French "Roy", "loix", "affez" for "assez"): translate the sense; do not report the spelling.
- A run that is not to be translated: a name or a list of names (Roman, Greek or biblical persons, "Tarquinius Priscus", "Pelopidas, Epaminondas"), a place, a book title or reference used as a title only ("De jur. bel. & pac.", "Annal. l. 1.", "Magna Charta"), or an English phrase: give `"skip": true` and no translation. A run that mixes a quotation and a reference: translate the quotation only.
- The language given may be wrong (a Latin name taken for French, Italian taken for French): translate what the passage is, and give its language in `lang` (la, fr, es, it) only where it differs from the one given.
- `source`: only where the BEFORE or AFTER text, or the run, names the author or work (e.g. "Tacitus, Annals I", "Seneca, Phoenissae", "Livy II"); otherwise leave it out. Do not guess.
- `note`: a doubtful reading, briefly (a word the print or the transcription seems to have wrong, for example "juvcntutis" for "juventutis", or ◊ for letters the keyers could not read).

## How to work

Read the input file with the Read tool (in parts with offset and limit if it is long), translate every run, and write the output file once with the Write tool. Do not run scripts or shell commands, do not open any other file, do not re-read what you wrote.

Output: `{"glosses": [{"id", "translation", "source", "note", "skip", "lang"}]}`, one per run, `id` copied exactly; `source`, `note`, `skip` and `lang` only where needed. When done, reply with one line: the batch, runs, translated, skipped.
