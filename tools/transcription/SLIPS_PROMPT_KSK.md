# Slips of the transcription: Kames, Sketches of the History of Man (3rd ed., Edinburgh 1788)

The batch file holds units of a modern transcription (Liberty Fund 2007, ed. James A. Harris, from its XML) of the 1788 edition. Each
unit has an id and its text; a new line in the text is a line break of the print (verse, a letter, a list); Kames's footnotes follow
the text after a blank line, each as "[n0] ...", "[n1] ...". The transcription has slips made when it was keyed or converted. Find
them. 32 slips have been corrected already (words run together such as "Emperorelect" and "Deumad", a word split as "pro nouncing",
"liquers", "similiar"); look for what is left.

Slips to report:
- A word split by a space: "in habitant" (inhabitant), "pro nouncing" (pronouncing), "Tle polemus" (Tlepolemus).
- Two words run together: "condemnthe", "eachspecies", "Deumad" (Deum ad), "lieud’assaisonement" (lieu d’assaisonement).
- A space in the wrong place: "th ebeginning" (the beginning), "the selaws" (these laws), "I am vero" (Jam vero).
- A letter dropped, doubled or wrong that leaves a non-word or plain nonsense: "similiar" (similar), "liquers" (liquors).

Do not report:
- Eighteenth-century spelling and forms: chuse, shew, expence, compleat, connexion, controul, cloathed, intitle, desart, antient,
  befal, gaol, Turky, Afric, Janisaries, waggon, sooth (for soothe), tho’, thro’, rely’d, hath, doth, -eth endings, "every one",
  "any thing", "no where", "for ever", "a-day", and other old word divisions and hyphens the print itself uses ("master-ox",
  "militia-man", "pine-tree", "a-robbing", "dam-dike", "importation-duty", "stiff-necked").
- Grammar of the time that reads as Kames wrote it ("great inequality of rank and fortune engender luxury").
- Proper names as printed: Ravilliac, Guichardin, Ben Johnson, "Andromaché", "Antigoné", "Polycasté", Ossian's names (Fingal,
  Cuthullin, Morni, Crothar), the names of travellers and their places.
- The editor's words of 1788 in square brackets: the English translations of the quotations ("[In English thus: …]") and the words
  he supplies in a quotation ([que]). They are part of the text.
- The Latin, French, Italian and Spanish quotations, with their old spellings and accents as printed ("etablissements", "sçauroit",
  "parôit", "j" and "v" in Latin), unless a space or a run-on is plain. The scholastic verses of Reid's account of Aristotle's logic
  ("Barbara, Celarent", "Asserit A, negat E").
- Sums and dates as printed ("L. 150,000", "anno 1281").
- Style, grammar or punctuation that reads correctly as old English.

Write a JSON list to the output file. One object per slip:
{"unit": "<id>", "where": "t" or "n0", "n1" … (the note), "old": "<the exact characters in the text, with a few words around them so
that they occur once in the unit>", "new": "<the same with the slip corrected>", "kind": "split" | "joined" | "shifted" | "letter",
"sure": true | false}
"old" must be copied exactly, letter for letter, from the unit's text (from the note's line, without its "[n0]" label, where the slip
is in a note), and must not run across a new line. "sure" is false where the reading is doubtful (for example "a version" might be
"aversion" or "a version"). Write [] if there is nothing. Reply with one line: the number of slips.
