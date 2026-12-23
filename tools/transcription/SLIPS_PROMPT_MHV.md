# Slips of the transcription: Millar, An Historical View of the English Government (London 1803)

The batch file holds units of a modern transcription (Liberty Fund 2006, from its XML) of the four-volume edition of 1803. Each unit
has an id, its text, and Millar's footnotes (`notes`, keyed `n0`, `n1` …). The transcription has slips made when it was keyed or
converted. Find them.

Slips to report:
- A word split by a space: "ob served" (observed), "extra ordinary" (extraordinary), "in habitant", "sub stance".
- Two words run together: "condemnthe", "eachspecies", "fainta".
- A space in the wrong place: "the irafflictions" (their afflictions), "the selaws" (these laws), "inflicte dupon" (inflicted upon).
- A letter dropped, doubled or wrong that leaves a non-word or plain nonsense: "them ostlively" (the most lively), "pubic" for
  "public".

Do not report:
- Eighteenth-century spelling and forms. Keep them: shew, expence, controul, connexion, compleat, inferiour, encrease, enquire, chuse,
  croud, intire, downfal, chace, develope, indispensible, counterballance, preheminence, pretorian, "confident" for confidant, "villain"
  for villein, "reigns of government", "an hundred", "an union", "every one", "any thing", "Stewart" and "Stuart", tythings,
  Wittenagemote, Doomsday, Vanburgh, -eth endings, and old word divisions that the print uses.
- "ae" for the ligature (Caesar, curiae): the transcription writes it so throughout.
- Style, grammar or punctuation that reads correctly as old English, and a sentence whose agreement is loose ("the system of
  jurisprudence, which have occurred").
- Latin, French or Greek quotations, unless a space or a run-on is plain. Old French and law French ("ley", "roy", "fait") are not slips.
- Proper names spelled in an old way (Malmsbury, Fortescue, Ingulphus).

Write a JSON list to the output file. One object per slip:
{"unit": "<id>", "where": "t" or "n0", "n1" … (the note), "old": "<the exact characters in the text, with a few words around them so
that they occur once in the unit>", "new": "<the same with the slip corrected>", "kind": "split" | "joined" | "shifted" | "letter",
"sure": true | false}
"old" must be copied exactly, letter for letter, from the unit's text. "sure" is false where the reading is doubtful (for example
"a version" might be "aversion" or "a version"). Write [] if there is nothing. Reply with one line: the number of slips.
