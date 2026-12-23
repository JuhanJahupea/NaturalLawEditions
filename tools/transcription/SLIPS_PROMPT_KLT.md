# Slips of the transcription: Kames, Historical Law-Tracts (4th ed., Edinburgh 1792)

The batch file holds units of a modern transcription (Liberty Fund 2019, ed. James A. Harris, from its XML) of the 1792 edition. Each
unit has an id and its text; a new line in the text is a line break of the print (verse, a letter, a list); Kames's footnotes follow
the text after a blank line, each as "[n0] ...", "[n1] ...". The transcription has
slips made when it was keyed or converted. Find them. 111 slips have been corrected already, most of them words run together
("hisdebts", "igitursuos"); look for what is left.

Slips to report:
- A word split by a space: "in habitant" (inhabitant), "domin ium" (dominium), "memora to" (memorato).
- Two words run together: "condemnthe", "eachspecies", "ineffect", "secundapostmeridiem".
- A space in the wrong place: "th ebeginning" (the beginning), "be token ssavage" (betokens savage), "the selaws" (these laws).
- A letter dropped, doubled or wrong that leaves a non-word or plain nonsense: "forefeited" (forfeited), "lmo" for "1mo",
  "Geo. ll." for "Geo. II.".

Do not report:
- Eighteenth-century spelling and forms: betwixt, chuse, shew, compleat, intitle, desart, antient, connexion, controul, expence,
  publick, hath, doth, -eth endings, "every one", "any thing", "no where", "for ever", and other old word divisions and hyphens the
  print itself uses ("man-slaughter", "good-will", "law-suit", "to-morrow", "justice-airs", "birth-right").
- Scots law terms and forms: heritor, wadset, tack, feu, multure, thirlage, annualrent, apprising, poinding, horning, caption,
  assize, dittay, justiciary, regality, stewartry, borgh, sasine, seisin, retour, brieve, spuilzie, deforcement, assythment, kirk,
  "the saids defenders", "as said is".
- The old Scots of the documents in the Appendix and of the statutes Kames quotes: thir, quhilk, quhair, quha, zeir, haiff, sall,
  aney, lyke, efter, maist, be (for "by"), -is plurals and past forms ("letteris", "landis"), proper names as printed
  ("Aberbrothick", "Forswameikleas", "Kirkcudbright").
- The Latin of the Roman law, of Tacitus and Caesar, and of the charters, with its medieval spellings ("presint", "michi", "e" for
  "ae", "-cio" for "-tio"), unless a space or a run-on is plain. Sums of money as printed: "L. 13 : 6 : 8".
- Style, grammar or punctuation that reads correctly as old English.

Write a JSON list to the output file. One object per slip:
{"unit": "<id>", "where": "t" or "n0", "n1" … (the note), "old": "<the exact characters in the text, with a few words around them so
that they occur once in the unit>", "new": "<the same with the slip corrected>", "kind": "split" | "joined" | "shifted" | "letter",
"sure": true | false}
"old" must be copied exactly, letter for letter, from the unit's text (from the note's line, without its "[n0]" label, where the slip
is in a note), and must not run across a new line. "sure" is false where the reading is doubtful (for example "a version" might be "aversion" or "a version"). Write [] if
there is nothing. Reply with one line: the number of slips.
