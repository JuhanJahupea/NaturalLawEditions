# Slips of the transcription: Kames, Elements of Criticism (6th ed., Edinburgh 1785)

The batch file holds units of a modern transcription (Liberty Fund 2005, ed. Peter Jones, from its XML) of the sixth edition of 1785.
Each unit has an id and its text; a new line in the text is a line break of the print (verse, a speech in a play, a letter, a list);
Kames's footnotes follow the text after a blank line, each as "[n0] ...", "[n1] ...". The transcription has slips made when it was
keyed or converted. Find them. 76 places have been corrected already, most of them words run together ("abrutal", "improvesdaily",
"Lestrésors") or split ("in ternal", "be holders"); look for what is left.

Slips to report:
- A word split by a space: "in habitant" (inhabitant), "in ternal" (internal), "be holders" (beholders), "sub stance".
- Two words run together: "condemnthe", "anaccent", "nothingis", "quiviennent", "perpaludes".
- A space in the wrong place: "the irafflictions" (their afflictions), "there quisites" (the requisites), "render sit" (renders it),
  "inflicte dupon" (inflicted upon).
- A letter dropped, doubled or wrong that leaves a non-word or plain nonsense: "simplicitly" (implicitly), "trivia;" (trivial;),
  "treesy" (trees), "bellu aimmanis" (bellua immanis).

Do not report:
- Eighteenth-century spelling and forms that the print uses: tho’, chuse, shew, intitled, receit, chearful, controul, cloaths, chace,
  bason, vallies, subtilty, chymist, burthen, depretiate, wo, farther, gaiety, Shakespear (and Shakespeare in quotations), hath, doth,
  -eth endings, elided past forms (employ’d, forc’d, display’d, dy’d, cry’d), "every thing", "any thing", "every one", "no where",
  "for ever", and other old word divisions and hyphens of the print ("water-fall", "co-operates", "book-oath", "rebel-angels",
  "fellow-creatures", "good-nature", "Whit-sun-week", "above mentioned", "tire-woman", "fairy-land").
- The old spelling and elisions of the poets Kames quotes (Shakespeare, Milton, Dryden, Pope, Ossian, the old ballads): flow’rs,
  heav’nly, glitt’ring, o’er, ne’er, th’, i’ th’, ’tis, e’en, thou art, thee, ye.
- The marks of Chapter XVIII on versification: the pause marks "‖" and "|" inside a verse line ("Qualis spelunca ‖ subitô com | mota
  columba"), the accents put on syllables to show the stress or the long vowel ("Smooth flow the wâves", "In thêse deep sôlitudes ‖
  and aŵful cells", "Sēnator", "Senātor"), and words divided by those marks.
- Kames's own brackets in verse examples: "[Better thus]", "[Or, better]".
- Style, grammar or punctuation that reads correctly as old English.
- Latin, French, Italian and Greek quotations (Virgil, Horace, Lucretius, Cicero, Quintilian, Racine, Corneille, Boileau, Voltaire,
  Tasso, Guarini, Metastasio), with their old spelling and accents ("connoît", "toûjours", "vûe", "flâme", "Ed’ ella", "che’l"),
  unless a space or a run-on is plain.
- Proper names as printed: Fingal, Ossian, Fovargormo, Cynaetha, Amalthea, Psammenitus, the Mareschal Saxe.

Write a JSON list to the output file. One object per slip:
{"unit": "<id>", "where": "t" or "n0", "n1" … (the note), "old": "<the exact characters in the text, with a few words around them so
that they occur once in the unit>", "new": "<the same with the slip corrected>", "kind": "split" | "joined" | "shifted" | "letter",
"sure": true | false}
"old" must be copied exactly, letter for letter, from the unit's text (from the note's line, without its "[n0]" label, where the slip
is in a note), and must not run across a new line. "sure" is false where the reading is doubtful (for example "a version" might be
"aversion" or "a version"). Write [] if there is nothing. Reply with one line: the number of slips.
