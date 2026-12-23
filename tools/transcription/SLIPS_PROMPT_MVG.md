# Slips of the transcription: James Mackintosh, Vindiciae Gallicae (1791) and the writings printed with it

The batch file holds units of a modern transcription (Liberty Fund 2006, ed. Donald Winch, from its XML) of one of four writings of
James Mackintosh: Vindiciae Gallicae (third edition, London 1791); A Letter to the Right Honourable William Pitt (London 1792); A
Discourse on the Study of the Law of Nature and Nations (second edition, London 1799); the end of his review "On the State of France
in 1815" (Edinburgh Review, February 1815). Each unit has an id, its text, and Mackintosh's footnotes (`notes`, keyed `n0`, `n1` …).
The transcription has slips made when it was keyed or converted. Find them.

Slips to report:
- A word split by a space: "ob served" (observed), "extra ordinary" (extraordinary), "in habitant", "sub stance".
- Two words run together: "condemnthe", "eachspecies", "fainta".
- A space in the wrong place: "the irafflictions" (their afflictions), "the selaws" (these laws), "inflicte dupon" (inflicted upon).
- A hyphen left inside a word that is not a compound: "legis-lation", "compla-cence" (the hyphen of a line end).
- A letter dropped, doubled or wrong that leaves a non-word or plain nonsense: "them ostlively" (the most lively), "pubic" for
  "public", "Go;n-vernment".

Do not report:
- Eighteenth-century spelling and forms. Keep them: chuse, shew, shewn, controul, connexion, expence, cotemporaries, apostacy,
  suspence, encrease, enquire, compleatly, indispensible, fervor, aera, oeconomy, phrenzy, negociation, cloathed, chearfully,
  controling, Bastile, Neckar, Antonietta, Puffendorff, Machiavel, Machiavelian, philosophize, civilized, -our endings (honour,
  labour), "an union", "an hundred", "every one", "any thing", and the old word divisions the print uses: with-held, with-hold,
  re-establish, re-action, co-operate, mis-government, common-places, four-fold, land-holder, pains-taking, short-lived,
  borough-mongers, stock-jobbers.
- Small capitals, which the transcription gives as capitals ("Mr. BURKE", "the ASSEMBLY", "GENERAL LIBERTY").
- Style, grammar or punctuation that reads correctly as old English, and a sentence whose agreement is loose.
- Latin, French or Greek quotations, unless a space or a run-on is plain. Old French spelling is not a slip: loix, connoissent,
  avoient, Françoise, embassades, "envoient & reçoivent". Accents missing in eighteenth-century French ("moderé",
  "regler", "legislation") are as printed.
- Proper names spelled in an old way (Lally Tolendahl, Syeyes, Bailli, Neckar, Puffendorff).
- Figures, page references and dates (Burke's pages, "p. 50", "Id. p. 53"): another check reads them.

Write a JSON list to the output file. One object per slip:
{"unit": "<id>", "where": "t" or "n0", "n1" … (the note), "old": "<the exact characters in the text, with a few words around them so
that they occur once in the unit>", "new": "<the same with the slip corrected>", "kind": "split" | "joined" | "shifted" | "letter" |
"hyphen", "sure": true | false}
"old" must be copied exactly, letter for letter, from the unit's text. "sure" is false where the reading is doubtful (for example
"a version" might be "aversion" or "a version"). Write [] if there is nothing. Reply with one line: the number of slips.
