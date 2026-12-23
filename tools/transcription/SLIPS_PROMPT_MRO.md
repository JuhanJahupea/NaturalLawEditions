# Slips of the transcription: Millar, The Origin of the Distinction of Ranks (Edinburgh 1806)

The batch file holds units of a modern transcription (Liberty Fund 2006, from its XML) of the fourth edition of 1806: John Craig's
Account of Millar (ids `Acc.`), Millar's Introduction and Chapters I–VI (ids `Int.`, `C1.` … `C6.`), and Millar's Preface to the first
edition of 1771 (ids `P71.`). Each unit has an id, its text, and its footnotes (`notes`, keyed `n0`, `n1` …). The transcription has
slips made when it was keyed or converted. Find them.

Slips to report:
- A word split by a space: "ob served" (observed), "extra ordinary" (extraordinary), "in habitant", "sub stance".
- Two words run together: "condemnthe", "eachspecies", "fainta".
- A space in the wrong place: "the irafflictions" (their afflictions), "the selaws" (these laws), "inflicte dupon" (inflicted upon).
- A hyphen left from a line end inside a word that the print sets solid: "vol-untary", "them-selves", "thir-teenth".
- A letter dropped, doubled or wrong that leaves a non-word or plain nonsense: "them ostlively" (the most lively), "pubic" for
  "public", "rein" for "rien" in French.

Do not report:
- The spelling of 1806 and of 1771. Keep it: shew, shewn, expence, controul, negociation, conveniencies, connexion and connection,
  dependance, analagous, occured, enquire and inquiry, cotemporary, oeconomy, rivetted, publick, "born" for "borne", "groupes",
  "Edinbugh" (a misprint of 1806 that the edition keeps), -our endings, "every one", "any thing", old word divisions the print uses.
- "Mr", "Mrs", "Dr", "St" without a period: the print sets them so.
- "ae" for the ligature (Caesar, praetor): the transcription writes it so throughout.
- Style, grammar or punctuation that reads correctly as English of the time.
- Latin, French or Greek quotations, unless a space, a run-on or a non-word is plain. Old French ("plustost", "estoit", "chasteau",
  "detournè", "Iongleoŭrs") and the spelling of French travel books of the time are not slips.
- Proper names spelled in an old way (Kamtschatka, Samoiedes, Hottentots, Malabar, Ossian's names).
- Square brackets in Millar's notes: they are his.

Write a JSON list to the output file. One object per slip:
{"unit": "<id>", "where": "t" or "n0", "n1" … (the note), "old": "<the exact characters in the text, with a few words around them so
that they occur once in the unit>", "new": "<the same with the slip corrected>", "kind": "split" | "joined" | "shifted" | "letter",
"sure": true | false}
"old" must be copied exactly, letter for letter, from the unit's text. "sure" is false where the reading is doubtful (for example
"a version" might be "aversion" or "a version"). Write [] if there is nothing. Reply with one line: the number of slips.
