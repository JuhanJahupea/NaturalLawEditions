# Slips of the transcription: Turnbull, Observations upon Liberal Education, in All Its Branches (London 1742)

The batch file holds units of a modern transcription (Liberty Fund 2003, ed. Terrence O. Moore, Jr., from its XML) of the only
edition, London 1742: the dedication (ids `Ded.`), the Introduction (`Int.`), Part I, a dialogue (`P1.`), Part II, conversations
(`P2.`), Part III, An Essay on Liberal Education, chapters I–V (`P3.1.` … `P3.5.`), and the Conclusion (`Concl.`). Each unit has an
id, its text, and Turnbull's footnotes (`notes`, keyed `n0`, `n1` …). The transcription has slips made when it was keyed or
converted. Find them.

Slips to report:
- A word split by a space: "dan gers" (dangers), "com petent" (competent), "in habitant", "sub stance".
- Two words run together: "condemnthe", "eachspecies", "fainta". Do not report lines of verse run together after a punctuation
  mark or a capital ("rerum,Quid sumus", "meisChartis", "amicisOccurram") or a reference run on with the next sentence ("HOR. Art.
  Poet.But"): the edition joins verse lines so throughout.
- A space in the wrong place: "the irafflictions" (their afflictions), "the selaws" (these laws), "inflicte dupon" (inflicted upon).
- A hyphen left from a line end inside a word that the print sets solid: "vol-untary", "them-selves".
- A letter dropped, doubled or wrong that leaves a non-word or plain nonsense: "them ostlively" (the most lively), "pubic" for
  "public".

Do not report:
- The spelling of 1742. Keep it: shew, shewn, chuse, compleat, compleatly, publick, musick, tho’, ’tis, ’twas, learn’d, belong’d,
  apostrophiz’d and other elided past tenses, sollicitous, intitled, satyr (for satire), enquire and enquiry, controul, dependance,
  connexion, oeconomy, expence, atchievements, stile (for style), extasy, phrenzy, choak, rythm, sirname, carelesness,
  unattentiveness, malepertness, disintangling, civiler, sejoined, tyranical, idyllion, hath, doth, -our endings, "any thing",
  "every one", "every where", "some thing", "no body", "for ever", "my self" and other old word divisions the print uses.
- Old forms of names: Pufendorff, Rochefaucault, Chrysyppo, Cyropoedeia, Phaenix, Verulam.
- Style, grammar or punctuation that reads correctly as English of the time, and a sentence that begins with a number set as a
  word and a figure ("For 1. first of all"): the print has it.
- Quotation marks, single or double, and their place: the edition keeps the transcription's marks.
- Square brackets in the text: they are Turnbull's.
- Latin or Greek quotations, unless a space, a run-on inside a word or a non-word is plain. The Greek is printed without accents.

Write a JSON list to the output file. One object per slip:
{"unit": "<id>", "where": "t" or "n0", "n1" … (the note), "old": "<the exact characters in the text, with a few words around them so
that they occur once in the unit>", "new": "<the same with the slip corrected>", "kind": "split" | "joined" | "shifted" | "letter",
"sure": true | false}
"old" must be copied exactly, letter for letter, from the unit's text. "sure" is false where the reading is doubtful (for example
"a version" might be "aversion" or "a version"). Write [] if there is nothing. Reply with one line: the number of slips.
