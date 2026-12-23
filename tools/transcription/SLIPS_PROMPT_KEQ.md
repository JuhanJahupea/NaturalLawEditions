# Slips of the transcription: Kames, Principles of Equity (3rd ed., Edinburgh 1778)

The batch file holds units of a modern transcription (Liberty Fund 2014, ed. Michael Lobban, from its XML) of the 1778 edition, with
the Preliminary Discourse and the Notandum Bene of the second edition (1767) and the contents of 1760 and 1767. Each unit has an id
and its text; a new line in the text is a paragraph break of the print; Kames's footnotes follow the text after a blank line, each as
"[n0] ...", "[n1] ...". The transcription has slips made when it was keyed or converted. Find them. 118 slips have been corrected
already, most of them words of a later printing that the transcription had put for the words of 1778; look for what is left.

Slips to report:
- A word split by a space: "in habitant" (inhabitant), "persevera verit" (perseveraverit), "sub stance".
- Two words run together: "condemnthe", "hisdebts", "Bonafides" (Bona fides).
- A space in the wrong place: "th ebeginning" (the beginning), "the selaws" (these laws), "inflicte dupon" (inflicted upon).
- A letter dropped, doubled or wrong that leaves a non-word or plain nonsense: "pari assu" (pari passu), "the degree connection"
  (the degree of connection), "Aquilae" for "Aquiliae".

Do not report:
- Eighteenth-century spelling and forms: judgement, abridgement, acknowledgement, alledged, aliened, expence, ingrossed, inclosed,
  intitle, inforce, impower, chuse, shew, subtile, ouvert, conveniencies, inconveniencies, candor, rigor, inquire, farther, compleat,
  connexion, controul, antient, publick, encrease, tho', thro', hath, doth, -eth endings; past forms with an apostrophe (employ'd,
  forc'd, temper'd); "every one", "any thing", "no where", "where-ever", "for ever", and other old word divisions and hyphens the
  print itself uses ("market-place", "law-suit", "marriage-settlement", "decreet-arbitral", "Meikle-dean").
- Scots law terms and forms: heritor, wadset, reverser, tack, tacksman, feu, feuar, feu-duty, teind, multure, thirlage, annualrent,
  apprising, adjudication, adjudger, poinding, arrestment, arrester, evicter, horning, caption, inhibition, interdiction, decreet,
  homologate, reduction, sasine, infeftment, retour, tailzie, cautioner, cautionary, curator, tutor, pupil, minor, executry,
  heirship moveables, jus mariti, notour bankrupt, "the act 1621", "the act 1696", "contra" in the names of cases.
- Proper names of cases and places as printed ("Kinfauns", "Crosbies", "Swinside", "Culloden").
- The Latin of the Roman law and of the civilians, with its old spellings ("caeterum", "duntaxat", "quatuor", "conditio",
  "authore"), unless a space or a run-on is plain. Abbreviated references as printed: "l. 29. §3. ad leg. Aquil.", "De condict. indeb.".
  Sums of money as printed: "L. 100 Sterling".
- Style, grammar or punctuation that reads correctly as old English.

Write a JSON list to the output file. One object per slip:
{"unit": "<id>", "where": "t" or "n0", "n1" … (the note), "old": "<the exact characters in the text, with a few words around them so
that they occur once in the unit>", "new": "<the same with the slip corrected>", "kind": "split" | "joined" | "shifted" | "letter",
"sure": true | false}
"old" must be copied exactly, letter for letter, from the unit's text (from the note's line, without its "[n0]" label, where the slip
is in a note), and must not run across a new line. "sure" is false where the reading is doubtful (for example "a version" might be
"aversion" or "a version"). Write [] if there is nothing. Reply with one line: the number of slips.
