# Slips of the transcription: De Lolme, The Constitution of England (4th ed., London 1784)

The batch file holds units of a modern transcription (Liberty Fund 2007, from its XML) of the 1784 edition. Each unit has an id and
its text. De Lolme's footnotes follow the text after a blank line, each headed [n0], [n1] … in order. The transcription has slips
made when it was keyed or converted. Find them.

Slips to report:
- A word split by a space: "in habitant" (inhabitant), "deserveen couragement" (deserve encouragement), "sub stance".
- Two words run together: "condemnthe", "eachspecies", "fainta".
- A space in the wrong place: "the irafflictions" (their afflictions), "the selaws" (these laws), "inflicte dupon" (inflicted upon).
- A letter dropped, doubled or wrong that leaves a non-word or plain nonsense: "them ostlively" (the most lively), "Generalissmo"
  (Generalissimo), "enemives" (enemies).

Do not report:
- Eighteenth-century spelling and forms, which De Lolme's printer uses: shew, shewn, chuse, intitled, enquire, enquiry, controul,
  uncontrouled, surprize, enterprize, expresly (beside expressly), dependance, falshood, stopt, dropt, hath, doth, "any thing",
  "every thing", "every one", "for ever" and other old word divisions. Keep them.
- ae for the æ of the print: Praetor, aera, Caesar, formulae, Lacedaemon. Keep them.
- Capitals on nouns (the Nation, the People, the Crown, Parliament, Men) and small capitals given as capitals (AIO, FEUDUM).
- Style, grammar or punctuation that reads correctly as old English.
- Latin, French or Greek quotations (Tully, Livy, Tacitus, Mezeray, the Rolls of Parliament, "Le Roy le veut"), unless a space or a
  run-on is plain.
- Names of persons and places in their old forms (Mezeray, Perigueux, Muraena, Woodfall).

Write a JSON list to the output file. One object per slip:
{"unit": "<id>", "where": "t" or "n0", "n1" … (the note), "old": "<the exact characters in the text, with a few words around them so
that they occur once in the unit>", "new": "<the same with the slip corrected>", "kind": "split" | "joined" | "shifted" | "letter",
"sure": true | false}
"old" must be copied exactly, letter for letter, from the unit's text or note, without the [n0] heading. "sure" is false where the
reading is doubtful (for example "a version" might be "aversion" or "a version"). Write [] if there is nothing. Reply with one line:
the number of slips.
